# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Read source records or effective ES entities."""

import ipaddress

from typing import Any, Optional

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase
from ansible.utils.display import Display

from ansible_collections.splunk.es.plugins.module_utils.asset_identity import (
    ASSET_LISTS,
    FLAGS,
    IDENTITY_LISTS,
    NATIVE_NAMES,
    action_context,
    base_path,
    builtin_fields,
    fail,
    revision,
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

from ansible_collections.splunk.es.plugins.modules.splunk_asset_identity_lookup_info import (
    DOCUMENTATION,
)

display = Display()


class ActionModule(ActionBase):
    """Read source records or effective ES entities."""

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
        """Validate task options and read source records or effective ES entities.

        Args:
            tmp: The temporary directory supplied by Ansible.
            task_vars: The variables available to the task.

        Returns:
            The combined Ansible result and lookup operation result.
        """

        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        result["changed"] = False

        if not check_argspec(
            self,
            result,
            DOCUMENTATION,
            remove_empty=False,
        ):
            return result

        params = self._task.args
        validate_options(params)
        self._validate_query(params)

        display.vvv(
            "splunk_asset_identity_lookup_info: "
            f"lookup_type={params['lookup_type']}, name={params.get('name')}, "
            f"view={params['view']}, offset={params['offset']}, limit={params['limit']}"
        )

        connection = Connection(self._connection.socket_path)
        request = SplunkRequest(
            action_module=self,
            connection=connection,
        )

        lookup_result = self._lookup_info(
            request=request,
            base=base_path(params),
            params=params,
        )
        result.update(lookup_result)

        display.vvv(
            "splunk_asset_identity_lookup_info: "
            f"returned_count={result['returned_count']}, matched_count={result['matched_count']}"
        )

        return result

    def _validate_query(self, params: dict[str, Any]) -> None:
        """Keep source identifiers separate from effective entity queries."""

        if params["view"] == "source":
            if not params.get("name"):
                fail("Source view requires name.")
        elif any((params.get(key) for key in ("name", "record_ids", "include_revision"))):
            fail(
                "Effective view does not accept source names, source revisions, or synchronization identifiers."
            )

        self._validate_query_fields(params)
        self._validate_query_addresses(params)

        params["filter"] = {
            key: value for key, value in (params.get("filter") or {}).items() if value is not None
        }

    def _validate_query_fields(self, params: dict[str, Any]) -> None:
        """Reject incompatible selectors before opening a connection."""

        if params.get("asset_match") and (
            params["view"] != "effective" or params["lookup_type"] != "asset"
        ):
            fail("asset_match is valid only for effective asset queries.")

        allowed = builtin_fields(params["lookup_type"])
        if params["view"] == "effective" and params["lookup_type"] == "asset":
            allowed.add("cidr")

        provided = {key for key, value in (params.get("filter") or {}).items() if value is not None}
        if provided - allowed:
            fail("The filter contains fields that do not belong to the selected dataset.")

    def _validate_query_addresses(self, params: dict[str, Any]) -> None:
        """Reject malformed address selectors before CIDR matching."""

        filters = params.get("filter") or {}

        for value in filters.get("ip") or []:
            valid = (
                validate_network(value)
                if params["view"] == "source"
                else self._exact_address(value)
            )
            if not valid:
                fail("Use a valid IP selector. Effective IP selectors must be exact addresses.")

        self._validate_cidr_selector(filters, params.get("asset_match"))

        if params.get("asset_match") == "cidr" and any(
            (filters.get(key) for key in ("dns", "nt_host", "mac"))
        ):
            fail("String asset selectors cannot query only the CIDR dataset.")

    def _exact_address(self, value: str) -> bool:
        """Accept one IPv4 or IPv6 address without a range or subnet prefix."""

        try:
            ipaddress.ip_address(value)

            return True
        except ValueError:
            return False

    def _validate_cidr_selector(self, filters: dict[str, Any], asset_match: Optional[str]) -> None:
        """Keep subnet selectors on a dataset that contains subnets."""

        for value in filters.get("cidr") or []:
            if "/" not in value or not validate_network(value):
                fail("Use an IPv4 subnet for the cidr selector.")

        if filters.get("cidr") and asset_match == "string":
            fail("The cidr selector cannot query the string asset dataset.")

    def _value_matches(self, value: Any, requested: Any) -> bool:
        """Apply exact membership to scalar and multivalue fields."""

        if isinstance(requested, bool):
            return (str(value).lower() in ("true", "1")) == requested

        members = value if isinstance(value, list) else [value]

        return any((item in requested for item in members))

    def _matches(self, record: dict[str, Any], filters: dict[str, Any], effective: bool) -> bool:
        """Apply exact field filters and effective CIDR membership checks."""

        for key, requested in filters.items():
            if key == "ip" and effective and (record.get("match_type") == "cidr"):
                network = ipaddress.ip_network(record["cidr"], strict=False)
                if not any((ipaddress.ip_address(item) in network for item in requested)):
                    return False
            elif not self._value_matches(
                record.get(NATIVE_NAMES.get(key, key) if effective else key), requested
            ):
                return False

        return True

    def _effective_records(
        self, request: Any, base: str, params: dict[str, Any]
    ) -> tuple[list[dict[str, Any]], list[str], set[str]]:
        """Read generated ES records through their resolved lookup definitions."""

        datasets = self._effective_datasets(params)
        rows = []
        columns = set()

        for kind, name in datasets:
            definition = request.get_resource(
                request.resource_path(base, "data/transforms/lookups", name)
            )
            if not definition or definition["content"].get("external_type") != "kvstore":
                fail("The effective lookup does not resolve to a supported KV Store collection.")

            columns.update((definition["content"].get("fields_list") or "").split(","))
            items = request.get_collection_records(base, definition["content"]["collection"])
            rows.extend(
                (
                    self._effective_row(item, kind)
                    for item in items
                    if str(item.get("_delete", "")).lower() != "true"
                )
            )

        return (rows, [dataset[1] for dataset in datasets], columns)

    def _lookup_info(self, request: Any, base: str, params: dict[str, Any]) -> dict[str, Any]:
        """Read, select, and paginate source records or effective entities.

        Calculate counts before pagination and source revisions before selection.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            params: The validated query, projection, and pagination options.

        Returns:
            The selected page, complete counts, schema, and available revision metadata.
        """

        rows, datasets, key, schema = self._query_records(request, base, params)
        matched = self._select_records(rows, params)
        start, limit = (params["offset"], params["limit"])
        page = matched[start : start + limit] if limit else matched[start:]
        next_offset = start + len(page)
        result = {
            "changed": False,
            "entries": self._project(page, params.get("fields"), key),
            "lookup_type": params["lookup_type"],
            "view": params["view"],
            "total_count": len(rows),
            "matched_count": len(matched),
            "returned_count": len(page),
            "next_offset": next_offset if next_offset < len(matched) else None,
            "queried_datasets": datasets,
            "last_modified": None,
            "last_modified_basis": "unavailable",
            "field_schema": schema,
        }
        if params.get("include_revision"):
            self._validate_revision_rows(rows)

            result["revision"] = revision({item["record_id"]: item for item in rows})

        return result

    def _project(
        self, rows: list[dict[str, Any]], fields: Optional[list[str]], key: str
    ) -> list[dict[str, Any]]:
        """Return a requested projection while retaining the row identifier."""

        if not fields:
            return rows

        return [{name: item[name] for name in set(fields) | {key} if name in item} for item in rows]

    def _effective_datasets(self, params: dict[str, Any]) -> list[tuple[str, str]]:
        """Choose all applicable effective datasets without omitting subnet matches."""

        if params["lookup_type"] == "identity":
            return [("identity", "identity_lookup_expanded")]

        datasets = [("string", "asset_lookup_by_str"), ("cidr", "asset_lookup_by_cidr")]
        selected = params.get("asset_match") or "all"
        filters = params.get("filter") or {}
        if filters.get("cidr"):
            selected = "cidr"
        elif any((filters.get(key) for key in ("dns", "nt_host", "mac"))):
            selected = "string"

        return [item for item in datasets if selected in ("all", item[0])]

    def _effective_row(self, item: dict[str, Any], kind: str) -> dict[str, Any]:
        """Keep canonical identifiers separate from source identifiers."""

        row = {key: value for key, value in item.items() if not key.startswith("_")}
        row.update(entity_id=item["_key"], match_type=kind)

        if kind == "cidr":
            value = item["ip"]
            row["cidr"] = value[0] if isinstance(value, list) else value

        return row

    def _query_records(
        self, request: Any, base: str, params: dict[str, Any]
    ) -> tuple[list[dict[str, Any]], list[str], str, list[dict[str, Any]]]:
        """Read and sort records through the selected source or effective view.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            params: The validated query options.

        Returns:
            The complete rows, dataset names, row identifier, and field schema.
        """

        if params["view"] == "effective":
            rows, datasets, columns = self._effective_records(request, base, params)
            rows.sort(key=lambda item: (item.get("match_type", ""), item.get("entity_id") or ""))
            schema = self._effective_schema(params, rows, columns)

            return (rows, datasets, "entity_id", schema)

        source = resolve(request, base, params)
        native_id = "_key" if source["storage_type"] == "kvstore" else params["record_id_field"]
        spec = read_spec(request, base)
        custom_schema = custom_definitions(spec, params["lookup_type"])
        rows = [
            decode(item, params["lookup_type"], native_id, custom_schema)
            for item in read_native(request, base, source)
        ]

        rows.sort(key=lambda item: item.get("record_id") or "")
        schema = self._source_schema(spec[params["lookup_type"]], params["lookup_type"], native_id)

        return (rows, [source["lookup"]], "record_id", schema)

    def _select_records(
        self, rows: list[dict[str, Any]], params: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """Select records with field filters and optional source identifiers."""

        effective = params["view"] == "effective"
        requested = params.get("record_ids")
        selected = [
            item for item in rows if self._matches(item, params.get("filter") or {}, effective)
        ]
        if requested:
            selected = [item for item in selected if item.get("record_id") in requested]

        return selected

    def _effective_schema(
        self,
        params: dict[str, Any],
        rows: list[dict[str, Any]],
        columns: set[str],
    ) -> list[dict[str, Any]]:
        """Describe effective fields from the definitions and records already read.

        Args:
            params: The validated query options.
            rows: The complete rows used to observe effective value types.
            columns: The columns declared by the selected lookup definitions.

        Returns:
            Field names, types, and cardinality for the effective view.
        """

        columns = {name for name in columns if name and not name.startswith("_")}
        columns.update(("entity_id", "match_type"))

        if params["lookup_type"] == "asset" and params.get("asset_match") != "string":
            columns.add("cidr")

        values = {key: value for row in rows for key, value in row.items()}

        return [
            {
                "name": name,
                "native_name": name,
                "type": self._observed_type(values.get(name)),
                "storage_type": self._observed_type(values.get(name)),
                "multivalue": None if name not in values else isinstance(values[name], list),
                "required": name == "entity_id",
            }
            for name in sorted(columns)
        ]

    def _source_schema(
        self, spec: list[dict[str, Any]], entity: str, native_id: str
    ) -> list[dict[str, Any]]:
        """Describe typed source fields and their native names."""

        reverse = {value: key for key, value in NATIVE_NAMES.items()}
        lists = ASSET_LISTS if entity == "asset" else IDENTITY_LISTS
        result = [
            {
                "name": "record_id",
                "native_name": native_id,
                "type": "str",
                "storage_type": "str",
                "multivalue": False,
                "required": True,
            }
        ]
        standard = {NATIVE_NAMES.get(name, name) for name in builtin_fields(entity)}

        for item in spec:
            name = item["name"]
            if name in standard:
                name = reverse.get(name, name)
                kind = "list" if name in lists else "bool" if name in FLAGS else "str"
            else:
                kind = "list" if item["is_mv"] else "str"

            result.append(
                {
                    "name": name,
                    "native_name": item["name"],
                    "type": kind,
                    "storage_type": "str",
                    "required": False,
                    "multivalue": kind == "list",
                }
            )

        return result

    def _observed_type(self, value: Any) -> Optional[str]:
        """Return the observed value type, or None when no value is available."""

        if value is None:
            return None

        if isinstance(value, list):
            return "list"

        if isinstance(value, bool):
            return "bool"

        if isinstance(value, int):
            return "int"

        if isinstance(value, float):
            return "float"

        return "str"

    def _validate_revision_rows(self, rows: list[dict[str, Any]]) -> None:
        """Require complete durable identifiers before calculating a source revision."""

        identifiers = [row["record_id"] for row in rows]
        if any((not value for value in identifiers)) or len(set(identifiers)) != len(identifiers):
            fail("A source revision requires unique durable record identifiers.")
