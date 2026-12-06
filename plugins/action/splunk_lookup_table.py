# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

import csv
import io
import json

from copy import deepcopy
from urllib.parse import quote

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase
from ansible.utils.display import Display

from ansible_collections.splunk.es.plugins.module_utils.lookup_table import (
    describe,
    namespace,
    permissions,
    read_rows,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec
from ansible_collections.splunk.es.plugins.modules.splunk_lookup_table import DOCUMENTATION


display = Display()


class ActionModule(ActionBase):
    """Manage lookup resources through the collection connection."""

    def fail_json(self, msg):
        """Report a native API failure."""

        raise AnsibleActionFail(msg)

    def run(self, tmp=None, task_vars=None):
        """Validate options and preserve arguments for task retries."""

        self._supports_check_mode = True
        arguments = deepcopy(self._task.args)
        result = super().run(tmp, task_vars)
        result["changed"] = False

        try:
            if not check_argspec(self, result, DOCUMENTATION, remove_empty=False):
                return result

            params = self._task.args

            display.vvv(
                f"splunk_lookup_table: name={params.get('name')}, check_mode={self._task.check_mode}"
            )

            request = SplunkRequest(self, Connection(self._connection.socket_path))

            return self._execute(request, params, result)
        except ValueError as error:
            raise AnsibleActionFail(str(error)) from error
        finally:
            self._task.args = arguments

    def _post(self, request, endpoint, data, result, step):
        """Apply one configuration change and record its completion."""

        result["changed"] = True

        request.create_update(
            endpoint,
            data=data,
            json_payload=False,
            content_type="application/x-www-form-urlencoded",
        )
        result["completed_steps"].append(step)

    def _validate(self, params, current):
        """Reject incompatible inputs before applying changes."""

        storage = params.get("storage_type") or (current or {}).get("storage_type")
        if storage not in ("csv", "kvstore"):
            self.fail_json("storage_type is required when the lookup definition does not exist.")

        params["storage_type"] = storage
        if params["batch_size"] < 1:
            self.fail_json("batch_size must be positive.")

        self._validate_names(params)
        self._validate_storage(params, current, storage)
        self._validate_schema(params)

    def _validate_names(self, params):
        """Reject names that can address files outside lookup storage."""

        for key in ("name", "collection", "filename"):
            value = params.get(key)
            if value is not None and (not value or any(c in value for c in "/\\\n\r\x00")):
                self.fail_json(
                    key + " must be a name without path separators or control characters."
                )

    def _validate_schema(self, params):
        """Check field definitions and the selected permission scope."""

        if (params.get("permissions") or {}).get("sharing") == "user" and params[
            "api_user"
        ] == "nobody":
            self.fail_json("User sharing requires a concrete user owner.")

        fields = params.get("fields") or []
        if len({field["name"] for field in fields}) != len(fields):
            self.fail_json("Field definitions must have unique names.")

        for field in fields:
            if not field["name"] or field["name"].startswith("_"):
                self.fail_json(
                    "Schema field names must be nonempty and must not start with an underscore."
                )

    def _input(self, params, rows):
        """Construct complete desired rows and a keyed operation plan."""

        if params["storage_type"] == "csv":
            content = params.get("csv_content")
            columns, incoming = self._csv_rows(content) if content is not None else ([], None)
        else:
            incoming = params.get("entries")
            columns = []

        if incoming is None:
            return columns, rows, [], []

        key = params.get("key_field") or ("_key" if params["storage_type"] == "kvstore" else None)
        if key is None:
            if params["state"] == "merged":
                self.fail_json("CSV merges require key_field.")

            return columns, incoming, incoming if incoming != rows else [], []

        return self._merge_rows(params, rows, incoming, key, columns)

    def _indexed(self, rows, key):
        """Require unique string identifiers for keyed synchronization."""

        result = {}

        for row in rows:
            value = row.get(key)
            if not isinstance(value, str) or not value or value in result:
                self.fail_json("Each row requires a unique, nonempty string in key_field.")

            if "_user" in row:
                self.fail_json("The server maintains _user. Remove it from the input.")

            result[value] = row

        return result

    def _configuration(self, request, base, params, current, result):
        """Create or update backing storage and its lookup definition."""

        storage = params["storage_type"]
        name = params["name"]
        backing = (
            params.get("collection") or name
            if storage == "kvstore"
            else params.get("filename") or name + ".csv"
        )
        if current:
            backing = current["collection"] if storage == "kvstore" else current["filename"]

        fields = params.get("fields") or []
        if storage == "kvstore":
            self._configure_collection(request, base, params, backing, fields, result)
            definition = {
                "external_type": "kvstore",
                "collection": backing,
                "fields_list": self._projection(request, base, params, fields),
            }
        else:
            self._configure_file(request, base, params, backing, current, result)
            definition = {"filename": backing}

        endpoint = request.resource_path(base, "data/transforms/lookups", name)
        entry = request.get_resource(endpoint)

        changes = {
            key: value
            for key, value in definition.items()
            if (entry or {}).get("content", {}).get(key) != value
        }
        if entry is None:
            changes["name"] = name

        if changes:
            self._post(
                request,
                (
                    request.resource_path(base, "configs/conf-transforms", name)
                    if entry
                    else base + "/data/transforms/lookups"
                ),
                changes,
                result,
                "lookup_configured",
            )

    def _permissions(self, request, base, params, table, result):
        """Apply explicit permissions to both objects and preserve omitted values."""

        desired = params.get("permissions") or {}
        if not desired:
            return

        resource = (
            "storage/collections/config"
            if table["storage_type"] == "kvstore"
            else "data/lookup-table-files"
        )
        backing = table["collection"] or table["filename"]

        for kind, name in (("data/transforms/lookups", table["name"]), (resource, backing)):
            endpoint = request.resource_path(base, kind, name)
            entry = request.get_resource(endpoint)

            before = permissions(entry)
            after = {
                **before,
                **{
                    key: sorted(set(value)) if isinstance(value, list) else value
                    for key, value in desired.items()
                    if value is not None
                },
            }
            if before != after:
                payload = {
                    "owner": entry["acl"]["owner"],
                    "sharing": after["sharing"],
                    "perms.read": ",".join(after["read"]),
                    "perms.write": ",".join(after["write"]),
                }
                self._post(request, endpoint + "/acl", payload, result, "permissions_updated")

    def _delete(self, request, base, params, current, result):
        """Remove backing storage before removing the lookup definition."""

        storage = params["storage_type"]
        backing = (current or {}).get("collection" if storage == "kvstore" else "filename")
        backing = backing or (
            params.get("collection") or params["name"]
            if storage == "kvstore"
            else params.get("filename") or params["name"] + ".csv"
        )

        for entry in request.get_resource_entries(base + "/data/transforms/lookups"):
            config = entry["content"]
            if entry["name"] != params["name"] and backing == config.get(
                "collection" if storage == "kvstore" else "filename"
            ):
                self.fail_json("Another lookup definition uses the backing storage.")

        return self._remove_objects(request, base, params, storage, backing, result)

    def _owned(self, entry, params):
        """Prevent writes to definitions inherited from another app."""

        if entry.get("acl", {}).get("app") != params["api_app"]:
            self.fail_json("The lookup resource belongs to another app.")

    def _execute(self, request, params, result):
        """Read current state, compute changes, and verify the resulting contents."""

        base = namespace(params)
        endpoint = request.resource_path(base, "data/transforms/lookups", params["name"])
        entry = request.get_resource(endpoint)
        if entry:
            self._owned(entry, params)

        current = describe(request, base, entry) if entry else None
        self._validate(params, current)
        result.update(before=current, after=current, completed_steps=[])

        if params["state"] == "deleted":
            try:
                return self._delete(request, base, params, current, result)
            except AnsibleActionFail as error:
                if not result["changed"]:
                    raise

                result.update(failed=True, msg=str(error), may_have_changed=True)

                return result

        if (
            params["storage_type"] == "csv"
            and (not current or not current["backing_exists"])
            and params.get("csv_content") is None
        ):
            self.fail_json("Creating CSV storage requires csv_content with a header.")

        rows = read_rows(request, base, current) if current else []
        columns, desired, upserts, stale = self._input(params, rows)
        self._plan_changes(params, current, rows, desired, upserts, stale, result)

        if self._task.check_mode or not result["changed"]:
            return result

        return self._apply(
            request, base, endpoint, params, current, columns, rows, desired, upserts, stale, result
        )

    def _write_rows(
        self, request, base, params, table, columns, before, desired, upserts, stale, result
    ):
        """Save changed rows before deleting stale identifiers."""

        if table["storage_type"] == "kvstore":
            request.save_collection_records(
                base, table["collection"], upserts, params["batch_size"]
            )

            for key in stale:
                request.delete_by_path(
                    request.resource_path(base, "storage/collections/data", table["collection"])
                    + "/"
                    + quote(key, safe="")
                )
        elif before != desired and "storage_created" not in result["completed_steps"]:
            columns = list(dict.fromkeys(columns + [key for row in desired for key in row]))

            request.save_csv_records(
                base, table["filename"], desired, columns, params["batch_size"]
            )

        observed = read_rows(request, base, table)

        def ordered(values):
            return sorted(values, key=lambda row: json.dumps(row, sort_keys=True))

        if ordered(observed) != ordered(desired):
            self.fail_json("Splunk did not retain the requested lookup contents.")

        result["completed_steps"].append("contents_verified")

    @staticmethod
    def _csv_rows(content):
        """Parse CSV text and reject incomplete rows or duplicate columns."""

        reader = csv.DictReader(io.StringIO(content))
        columns = reader.fieldnames or []
        rows = list(reader)
        if not columns or any(not name for name in columns) or len(set(columns)) != len(columns):
            raise ValueError("CSV content requires unique, nonempty column names.")

        if any(None in row or None in row.values() for row in rows):
            raise ValueError("Each CSV row must match the header.")

        return columns, rows

    def _configure_collection(self, request, base, params, backing, fields, result):
        """Apply explicit schema definitions to the selected collection."""

        endpoint = request.resource_path(base, "storage/collections/config", backing)
        entry = request.get_resource(endpoint)

        schema = {
            "field." + field["name"]: "bool" if field["type"] == "boolean" else field["type"]
            for field in fields
        }
        if entry is None:
            schema.update({"replicate": "true", "enforceTypes": "true"})
        else:
            self._owned(entry, params)

        changes = {
            key: value
            for key, value in schema.items()
            if str((entry or {}).get("content", {}).get(key)).lower() != value
        }
        if entry is None:
            changes["name"] = backing

        if changes:
            self._post(
                request,
                endpoint if entry else base + "/storage/collections/config",
                changes,
                result,
                "storage_configured",
            )

    def _projection(self, request, base, params, fields):
        """Keep existing lookup fields and include fields required by supplied records."""

        name = params["name"]
        old = request.get_resource(request.resource_path(base, "data/transforms/lookups", name))

        projection = set(
            filter(None, ((old or {}).get("content", {}).get("fields_list") or "").split(","))
        )
        projection.update(field["name"] for field in fields)

        for row in params.get("entries") or []:
            projection.update(row)

        return ",".join(sorted(projection | {"_key"}))

    def _configure_file(self, request, base, params, backing, current, result):
        """Create missing CSV storage after checking ownership."""

        native = request.get_resource(
            request.resource_path(base, "data/lookup-table-files", backing)
        )
        if native:
            self._owned(native, params)

        if not current or not current["backing_exists"]:
            columns, rows = self._csv_rows(params["csv_content"])
            result["changed"] = True

            request.save_csv_records(base, backing, rows, columns, params["batch_size"])
            result["completed_steps"].append("storage_created")

    def _validate_storage(self, params, current, storage):
        """Reject settings that do not match the selected storage."""

        if storage == "csv" and any(
            params.get(key) is not None for key in ("entries", "fields", "collection")
        ):
            self.fail_json(
                "CSV lookups accept csv_content and filename, without KV Store settings."
            )

        if storage == "kvstore" and any(
            params.get(key) is not None for key in ("csv_content", "filename")
        ):
            self.fail_json("KV Store lookups accept entries and collection, without CSV settings.")

        if current:
            for key in ("storage_type", "collection", "filename"):
                if params.get(key) is not None and params[key] != current.get(key):
                    self.fail_json("The storage type and backing object name cannot be changed.")

    def _merge_rows(self, params, rows, incoming, key, columns):
        """Compare keyed records and preserve native identifiers."""

        before = self._indexed(rows, key)
        supplied = self._indexed(incoming, key)
        desired = deepcopy(before) if params["state"] == "merged" else {}
        native_owners = (
            {row["_key"]: identity for identity, row in before.items()}
            if params["storage_type"] == "kvstore"
            else {}
        )

        for identity, row in supplied.items():
            desired[identity] = (
                {**before.get(identity, {}), **row} if params["state"] == "merged" else dict(row)
            )
            if params["storage_type"] == "kvstore":
                native_key = before.get(identity, {}).get("_key", identity)
                if native_key in native_owners and native_owners[native_key] != identity:
                    self.fail_json("The selected key conflicts with another record's native _key.")

                desired[identity]["_key"] = native_key

        changed = [row for identity, row in desired.items() if row != before.get(identity)]
        stale = [
            row["_key"]
            for identity, row in before.items()
            if identity not in desired and params["storage_type"] == "kvstore"
        ]

        return columns, list(desired.values()), changed, stale

    def _plan_changes(self, params, current, rows, desired, upserts, stale, result):
        """Compare supplied metadata and contents without changing resources."""

        fields = params.get("fields") or []
        schema_changed = any(field not in (current or {}).get("fields", []) for field in fields)
        projection_changed = self._projection_changed(params, current, fields)
        acl = {
            key: sorted(set(value)) if isinstance(value, list) else value
            for key, value in (params.get("permissions") or {}).items()
            if value is not None
        }
        acl_changed = any(
            (current or {}).get(scope, {}).get(key) != value
            for scope in ("permissions", "backing_permissions")
            for key, value in acl.items()
        )
        contents_changed = (
            bool(upserts or stale) if params["storage_type"] == "kvstore" else rows != desired
        )
        result.update(
            changed=not current
            or not current["backing_exists"]
            or contents_changed
            or schema_changed
            or projection_changed
            or acl_changed,
            updated_count=len(upserts),
            deleted_count=len(stale),
        )

    def _apply(
        self,
        request,
        base,
        endpoint,
        params,
        current,
        columns,
        rows,
        desired,
        upserts,
        stale,
        result,
    ):
        """Apply planned writes and retain failure details after partial changes."""

        try:
            self._configuration(request, base, params, current, result)
            table = describe(request, base, request.get_resource(endpoint))
            self._write_rows(
                request, base, params, table, columns, rows, desired, upserts, stale, result
            )
            self._permissions(request, base, params, table, result)
            result["after"] = describe(request, base, request.get_resource(endpoint))
            result["after"]["entry_count"] = len(read_rows(request, base, result["after"]))
            self._verify_configuration(params, result["after"])
        except AnsibleActionFail as error:
            result.update(failed=True, msg=str(error), may_have_changed=True)

        return result

    def _remove_objects(self, request, base, params, storage, backing, result):
        """Remove only the selected resources and retain progress for retries."""

        kind = "storage/collections/config" if storage == "kvstore" else "data/lookup-table-files"

        for resource, name in ((kind, backing), ("data/transforms/lookups", params["name"])):
            endpoint = request.resource_path(base, resource, name)
            entry = request.get_resource(endpoint)
            if entry:
                self._owned(entry, params)
                result["changed"] = True
                if not self._task.check_mode:
                    request.delete_by_path(endpoint)
                    result["completed_steps"].append(
                        "storage_removed" if resource == kind else "lookup_removed"
                    )

        result["after"] = None

        return result

    def _projection_changed(self, params, current, fields):
        """Detect fields hidden by an incomplete KV Store lookup definition."""

        if params["storage_type"] != "kvstore":
            return False

        required = {field["name"] for field in fields}

        for row in params.get("entries") or []:
            required.update(row)

        return bool(required - set((current or {}).get("lookup_fields", [])))

    def _verify_configuration(self, params, table):
        """Confirm supplied schema and permissions after native writes."""

        if not table["backing_exists"]:
            self.fail_json("Splunk did not retain the lookup backing storage.")

        if any(field not in table["fields"] for field in params.get("fields") or []):
            self.fail_json("Splunk did not retain the requested field definitions.")

        for scope in ("permissions", "backing_permissions"):
            for key, value in (params.get("permissions") or {}).items():
                expected = sorted(set(value)) if isinstance(value, list) else value
                if value is not None and table[scope].get(key) != expected:
                    self.fail_json("Splunk did not retain the requested permissions.")
