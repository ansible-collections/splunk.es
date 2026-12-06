# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Synchronize records in one asset or identity source."""

import datetime
import decimal
import json
import re

from typing import Any, Iterable, Optional
from urllib.parse import urlencode

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase
from ansible.utils.display import Display

from ansible_collections.splunk.es.plugins.module_utils.asset_identity import (
    AssetIdentityError,
    NATIVE_NAMES,
    action_context,
    base_path,
    builtin_fields,
    canonical,
    fail,
    revision,
    validate_identifier_field,
    validate_network,
    validate_options,
)
from ansible_collections.splunk.es.plugins.module_utils.asset_identity_field import read_spec
from ansible_collections.splunk.es.plugins.module_utils.asset_identity_lookup import (
    custom_definitions,
    decode,
    read_native,
    resolve,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec

from ansible_collections.splunk.es.plugins.modules.splunk_asset_identity_lookup import DOCUMENTATION

display = Display()


class ActionModule(ActionBase):
    """Synchronize records in one asset or identity source."""

    def fail_json(self, msg: str) -> None:
        """Raise a domain error for a failed REST request.

        Args:
            msg: The failure message from the request helper.
        """

        fail(msg)

    def run(
        self,
        tmp: Optional[str] = None,
        task_vars: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Run the action and preserve supplied arguments for task retries.

        Args:
            tmp: The temporary directory supplied by Ansible.
            task_vars: The variables available to the task.

        Returns:
            The action result, including validation or resource state.

        Raises:
            AnsibleActionFail: A resource operation raised a domain error.
        """

        with action_context(self._task, AnsibleActionFail):
            return self._execute(tmp, task_vars)

    def _execute(
        self,
        tmp: Optional[str],
        task_vars: Optional[dict[str, Any]],
    ) -> dict[str, Any]:
        """Validate task options and synchronize records in one asset or identity source.

        Args:
            tmp: The temporary directory supplied by Ansible.
            task_vars: The variables available to the task.

        Returns:
            The combined Ansible result and lookup operation result.
        """

        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        result["changed"] = False

        self._prepare(self._task.args)

        if not check_argspec(
            self,
            result,
            DOCUMENTATION,
            remove_empty=False,
        ):
            return result

        params = self._task.args
        validate_options(params)
        self._validate_lookup(params)

        display.vvv(
            "splunk_asset_identity_lookup: "
            f"lookup_type={params['lookup_type']}, name={params['name']}, "
            f"state={params['state']}, check_mode={self._task.check_mode}, "
            f"entries={len(params.get('entries') or [])}, "
            f"record_ids={len(params.get('record_ids') or [])}"
        )

        connection = Connection(self._connection.socket_path)
        request = SplunkRequest(
            action_module=self,
            connection=connection,
        )

        lookup_result = self._manage_lookup(
            request=request,
            base=base_path(params),
            params=params,
            check_mode=self._task.check_mode,
        )
        result.update(lookup_result)

        display.vvv(
            "splunk_asset_identity_lookup: "
            f"changed={result['changed']}, failed={result.get('failed', False)}, "
            f"added_count={result['added_count']}, updated_count={result['updated_count']}, "
            f"deleted_count={result['deleted_count']}"
        )

        return result

    def _prepare(self, params: dict[str, Any]) -> None:
        """Reject explicit null record values before argument defaults are applied.

        Args:
            params: The original task arguments before argument validation.
        """

        entries = params.get("entries")
        if not isinstance(entries, list):
            return

        for entry in entries:
            if not isinstance(entry, dict):
                continue

            if any((value is None for value in entry.values())):
                fail("Null record values are not supported. Use an explicit empty value.")

    def _validate_lookup(self, params: dict[str, Any]) -> None:
        """Check source mutation requirements before any native request."""

        if params["state"] == "deleted":
            self._require_input(params, "record_ids", "entries")
        else:
            self._require_input(params, "entries", "record_ids")

        allowed = builtin_fields(params["lookup_type"]) | {"record_id", "custom_fields"}

        for entry in params.get("entries") or []:
            supplied = {key: value for key, value in entry.items() if value is not None}
            entry.clear()
            entry.update(supplied)

            if set(entry) - allowed:
                fail("The entry contains a field from the wrong entity type.")

    def _require_input(self, params: dict[str, Any], required: str, forbidden: str) -> None:
        """Require the correct input collection for a mutation state."""

        if params.get(required) is None or params.get(forbidden) is not None:
            fail("This state requires " + required + " and does not accept " + forbidden + ".")

    def _encode(self, record: dict[str, Any], id_field: str) -> dict[str, Any]:
        """Convert a logical record to native source values.

        Encode lists with pipe separators and booleans with native text values.

        Args:
            record: The complete logical record, including record_id.
            id_field: The native column that stores record_id.

        Returns:
            The native row with its synchronization identifier and no server-maintained metadata.
        """

        result = {id_field: record["record_id"], "_key": record["record_id"]}
        fields = {
            NATIVE_NAMES.get(key, key): value
            for key, value in record.items()
            if key not in ("record_id", "custom_fields")
        }
        fields.update(record.get("custom_fields", {}))

        for key, value in fields.items():
            if isinstance(value, list):
                value = "|".join(value)
            elif isinstance(value, bool):
                value = "true" if value else ""

            result[key] = value

        return result

    def _source_records(
        self,
        request: Any,
        base: str,
        source: dict[str, Any],
        params: dict[str, Any],
        custom_schema: Optional[dict[str, Any]] = None,
    ) -> dict[str, dict[str, Any]]:
        """Read all source records and require unique durable identifiers.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            source: The resolved source and backing object settings.
            params: The validated record options, including entity type and CSV identifier column.
            custom_schema: The registered custom definitions, indexed by native field name.

        Returns:
            The complete normalized source, indexed by record_id.
        """

        native_id = "_key" if source["storage_type"] == "kvstore" else params["record_id_field"]
        rows = [
            decode(item, params["lookup_type"], native_id, custom_schema)
            for item in read_native(request, base, source)
        ]
        if any((not item["record_id"] for item in rows)):
            fail(
                "The source lacks durable identifiers. Prepare its record_id_field before synchronization."
            )

        if len({item["record_id"] for item in rows}) != len(rows):
            fail("The source contains duplicate synchronization identifiers.")

        return {item["record_id"]: item for item in rows}

    def _validate_result(
        self,
        records: dict[str, dict[str, Any]],
        key_fields: set[str],
        custom: dict[str, dict[str, Any]],
    ) -> None:
        """Require a remaining correlation key and valid custom cardinality."""

        for record in records.values():
            values = {
                NATIVE_NAMES.get(name, name): value
                for name, value in record.items()
                if name not in ("record_id", "custom_fields")
            }
            values.update(record.get("custom_fields", {}))
            if not any(
                any(value) if isinstance(value, list) else bool(value)
                for name, value in values.items()
                if name in key_fields
            ):
                fail("Every resulting record needs at least one correlation key.")

            for name, value in record.get("custom_fields", {}).items():
                if name in custom and isinstance(value, list) != bool(custom[name]["is_mv"]):
                    fail("A custom field value does not match its registered multivalue setting.")

    def _apply_records(
        self,
        request: Any,
        base: str,
        source: dict[str, Any],
        params: dict[str, Any],
        after: dict[str, dict[str, Any]],
        plan: dict[str, list[str]],
    ) -> None:
        """Apply a record plan through the selected storage backend.

        For KV Store, save changed records before deleting stale records. For CSV, publish the complete
        desired source.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            source: The resolved source and backing object settings.
            params: The validated record options, including batch size.
            after: The complete desired records, indexed by record_id.
            plan: The identifiers grouped as added, updated, and deleted.
        """

        id_field = "_key" if source["storage_type"] == "kvstore" else params["record_id_field"]
        if source["storage_type"] == "kvstore":
            self._ensure_projection(request, base, source, after, id_field)
            documents = [
                self._encode(after[key], id_field) for key in plan["added"] + plan["updated"]
            ]

            request.save_collection_records(
                base, source["collection"], documents, params["batch_size"]
            )
            self._delete_keys(
                request, base, source["collection"], plan["deleted"], params["batch_size"]
            )
        else:
            documents = [self._encode(after[key], id_field) for key in sorted(after)]
            columns = sorted(
                {key for record in documents for key in record if key != "_key"} | {id_field}
            )

            request.save_csv_records(
                base, source["filename"], documents, columns, params["batch_size"]
            )

    def _manage_lookup(
        self, request: Any, base: str, params: dict[str, Any], check_mode: bool
    ) -> dict[str, Any]:
        """Plan source changes and verify records after each logical write.

        Check mode returns the change plan without writing source records.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            params: The validated synchronization options.
            check_mode: Whether to predict changes without writing.

        Returns:
            Record counts, revisions, change status, and any requested plan or write failure.
        """

        source = resolve(request, base, params)
        spec = read_spec(request, base)
        custom = custom_definitions(spec, params["lookup_type"])
        key_fields = {field["name"] for field in spec[params["lookup_type"]] if field.get("is_key")}
        if source["storage_type"] == "csv":
            validate_identifier_field(params, custom)

        self._validate_entries(params.get("entries") or [], params["lookup_type"], custom)

        before = self._source_records(request, base, source, params, custom)
        if params.get("expected_revision") and params["expected_revision"] != revision(before):
            fail("The source content differs from expected_revision.")

        after, plan = self._reconcile(
            before, params.get("entries") or [], params["state"], params.get("record_ids") or []
        )
        self._validate_result(after, key_fields, custom)

        result = {
            "changed": any(plan.values()),
            "name": params["name"],
            "lookup_type": params["lookup_type"],
            "before_count": len(before),
            "after_count": len(after),
            "revision_before": revision(before),
            "revision_after": revision(after),
            **{key + "_count": len(value) for key, value in plan.items()},
        }
        if check_mode:
            result.update(self._describe_plan(before, after, plan))

            return result

        if result["changed"]:
            return self._verified_write(request, base, source, params, before, after, plan, result)

        return result

    def _verified_write(
        self,
        request: Any,
        base: str,
        source: dict[str, Any],
        params: dict[str, Any],
        before: dict[str, dict[str, Any]],
        after: dict[str, dict[str, Any]],
        plan: dict[str, list[str]],
        result: dict[str, Any],
    ) -> dict[str, Any]:
        """Apply source changes and report the observed remote state.

        After failure, report verified partial changes or mark the outcome as unknown.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            source: The resolved source and backing object settings.
            params: The validated synchronization options.
            before: The complete source before the write.
            after: The complete desired source.
            plan: The identifiers grouped by operation.
            result: The result to update with observed state or failure details.

        Returns:
            The updated operation result.
        """

        try:
            self._apply_records(request, base, source, params, after, plan)
            actual = self._source_records(
                request,
                base,
                source,
                params,
                custom_definitions(read_spec(request, base), params["lookup_type"]),
            )
            if actual != after:
                fail("Splunk did not retain the complete requested source state.")
        except AssetIdentityError as error:
            result.update(failed=True, msg=str(error))

            try:
                actual = self._source_records(
                    request,
                    base,
                    source,
                    params,
                    custom_definitions(read_spec(request, base), params["lookup_type"]),
                )
                result.update(
                    changed=actual != before,
                    revision_after=revision(actual),
                    after_count=len(actual),
                )
                result.update(self._operation_outcome(after, actual, plan))
            except AssetIdentityError:
                result.update(outcome="unknown", may_have_changed=True)

            return result

        result["enrichment_status"] = "pending"

        return result

    def _ensure_projection(
        self,
        request: Any,
        base: str,
        source: dict[str, Any],
        records: dict[str, dict[str, Any]],
        id_field: str,
    ) -> None:
        """Include newly registered custom fields in the KV lookup projection."""

        endpoint = request.resource_path(base, "data/transforms/lookups", source["lookup"])
        definition = request.get_resource(endpoint)["content"]
        existing = set(filter(None, (definition.get("fields_list") or "").split(",")))
        required = {key for row in records.values() for key in self._encode(row, id_field)}
        if required - existing:
            request.create_update(
                request.resource_path(base, "configs/conf-transforms", source["lookup"]),
                data={"fields_list": ",".join(sorted(existing | required))},
                json_payload=False,
                content_type="application/x-www-form-urlencoded",
            )

    def _operation_outcome(
        self,
        desired: dict[str, dict[str, Any]],
        actual: dict[str, dict[str, Any]],
        plan: dict[str, list[str]],
    ) -> dict[str, dict[str, list[str]]]:
        """Report completed and remaining identifiers after a partial write.

        Args:
            desired: The complete desired records.
            actual: The records observed after the write failed.
            plan: The identifiers grouped by planned operation.

        Returns:
            At most 100 successful and outstanding identifiers for each operation.
        """

        succeeded, outstanding = ({}, {})

        for operation, keys in plan.items():
            completed = [key for key in keys if actual.get(key) == desired.get(key)]
            remaining = sorted(set(keys) - set(completed))
            succeeded[operation] = completed[:100]
            outstanding[operation] = remaining[:100]

        return {"succeeded": succeeded, "outstanding": outstanding}

    def _describe_plan(
        self,
        before: dict[str, dict[str, Any]],
        after: dict[str, dict[str, Any]],
        plan: dict[str, list[str]],
    ) -> dict[str, Any]:
        """Bound operation identifiers and field names without returning record values."""

        selected = (plan["added"] + plan["updated"])[:100]
        fields = {
            key: sorted(
                (name for name in after[key] if before.get(key, {}).get(name) != after[key][name])
            )
            for key in selected
        }

        return {
            "plan": {operation: keys[:100] for operation, keys in plan.items()},
            "changed_fields": fields,
            "plan_truncated": any((len(keys) > 100 for keys in plan.values()))
            or len(plan["added"]) + len(plan["updated"]) > 100,
        }

    def _delete_keys(
        self, request: Any, base: str, collection: str, keys: list[str], batch_size: int
    ) -> None:
        """Delete only the selected document keys in bounded batches.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            collection: The target KV Store collection name.
            keys: The explicit document keys to delete.
            batch_size: The maximum key count per request.
        """

        endpoint = request.resource_path(base, "storage/collections/data", collection)

        for start in range(0, len(keys), batch_size):
            query = {"$or": [{"_key": key} for key in keys[start : start + batch_size]]}
            request.delete("/" + endpoint + "?" + urlencode({"query": json.dumps(query)}))

    def _validate_value(self, value: Any) -> None:
        """Validate each source value before native serialization."""

        if value is None:
            fail("Null values are not supported. Use an explicit empty value to clear a field.")

        values = value if isinstance(value, list) else [value]

        for item in values:
            if not isinstance(item, (str, bool)):
                fail("Source field values must be strings or booleans.")

            if len(str(item)) > 975:
                fail("Each source field value must contain at most 975 characters.")

            if isinstance(item, str) and "|" in item:
                fail("A source value must not contain the native pipe separator.")

    def _validate_entries(
        self, entries: list[dict[str, Any]], entity: str, custom_names: Iterable[str]
    ) -> None:
        """Reject invalid fields and duplicate synchronization identifiers."""

        seen = set()
        allowed = builtin_fields(entity) | {"record_id", "custom_fields"}

        for entry in entries:
            key = entry.get("record_id")
            if not key or key in seen:
                fail("Each entry requires a unique nonempty record_id.")

            seen.add(key)
            self._validate_record_formats(entry)
            self._validate_dates(entry)

            if set(entry) - allowed:
                fail("The entry contains fields that do not belong to the selected lookup type.")

            custom = entry.get("custom_fields", {})
            if set(custom) - set(custom_names):
                fail("Register custom fields before supplying their values.")

            self._validate_custom_values(custom)

            for name, value in entry.items():
                if name != "custom_fields":
                    self._validate_value(value)

            if entry.get("priority", "") not in (
                "",
                "unknown",
                "low",
                "medium",
                "high",
                "critical",
            ):
                fail("Use a documented text priority: unknown, low, medium, high, or critical.")

    def _reconcile(
        self,
        before: dict[str, dict[str, Any]],
        entries: list[dict[str, Any]],
        state: str,
        record_ids: list[str],
    ) -> tuple[dict[str, dict[str, Any]], dict[str, list[str]]]:
        """Calculate the desired source records and a complete change plan.

        Merge operations preserve omitted records and fields. Replacement operations retain only
        supplied records.

        Args:
            before: The current records, indexed by record_id.
            entries: The supplied records with logical field names.
            state: The requested merged, replaced, or deleted state.
            record_ids: The record identifiers selected for deletion.

        Returns:
            The desired records and sorted identifiers grouped as added, updated, and deleted.
        """

        after = {} if state == "replaced" else {key: dict(value) for key, value in before.items()}
        if state == "deleted":
            for key in record_ids:
                after.pop(key, None)
        else:
            for entry in entries:
                key = entry["record_id"]
                record = dict(after.get(key, {}))
                custom = dict(record.get("custom_fields", {}))
                custom.update(entry.get("custom_fields", {}))
                record.update(entry)

                if custom:
                    record["custom_fields"] = custom

                after[key] = canonical(record)

        added = sorted(after.keys() - before.keys())
        removed = sorted(before.keys() - after.keys())
        updated = sorted(
            (key for key in before.keys() & after.keys() if canonical(before[key]) != after[key])
        )

        return (after, {"added": added, "updated": updated, "deleted": removed})

    def _validate_record_formats(self, entry: dict[str, Any]) -> None:
        """Reject malformed correlation addresses and geographic coordinates."""

        zone = entry.get("cim_entity_zone", "")
        if zone and (zone != zone.lower() or any((character.isspace() for character in zone))):
            fail("Use a lowercase word without whitespace for cim_entity_zone.")

        for value in entry.get("ip", []):
            if not validate_network(value):
                fail(
                    "Use valid IPv4 addresses, IPv4 ranges, IPv4 CIDR values, or exact IPv6 addresses."
                )

        for key in ("lat", "long", "work_lat", "work_long"):
            if entry.get(key) in (None, ""):
                continue

            self._validate_coordinate(key, entry[key])

    def _validate_coordinate(self, key: str, value: str) -> None:
        """Reject nonfinite coordinates and values outside geographic bounds."""

        try:
            coordinate = decimal.Decimal(value)
            maximum = 90 if key.endswith("lat") else 180
            valid = coordinate.is_finite() and -maximum <= coordinate <= maximum
        except decimal.InvalidOperation:
            valid = False

        if not valid:
            fail("Use a finite latitude within 90 degrees or longitude within 180 degrees.")

    def _validate_dates(self, entry: dict[str, Any]) -> None:
        """Accept native epoch and documented date formats without inventing a timezone policy."""

        for key in ("start_date", "end_date"):
            value = entry.get(key)
            if not value:
                continue

            if re.fullmatch("-?[0-9]+", value):
                continue

            if not self._native_date(value):
                fail("Use epoch seconds or a documented native date such as 01/15/2026 09:00.")

    def _native_date(self, value: str) -> bool:
        """Check both documented calendar forms without modifying the supplied value."""

        for form in ("%m/%d/%Y %H:%M", "%m/%d/%y %H:%M"):
            try:
                datetime.datetime.strptime(value, form)

                return True
            except ValueError:
                continue

        return False

    def _validate_custom_values(self, custom: dict[str, Any]) -> None:
        """Require string members for registered custom attributes."""

        for value in custom.values():
            members = value if isinstance(value, list) else [value]
            if any((not isinstance(item, str) for item in members)):
                fail("Custom field values must be strings or lists of strings.")

            self._validate_value(value)
