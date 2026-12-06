# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Shared record conversion and storage for asset and identity actions."""

import json

from typing import Any, Optional

from ansible_collections.splunk.es.plugins.module_utils.asset_identity import (
    ASSET_LISTS,
    FLAGS,
    IDENTITY_LISTS,
    NATIVE_NAMES,
    builtin_fields,
    canonical,
    fail,
)
from ansible_collections.splunk.es.plugins.module_utils.asset_identity_source import (
    read_sources,
    validate_backing,
)


def custom_definitions(spec: dict[str, Any], entity: str) -> dict[str, dict[str, Any]]:
    """Identify registered custom fields from the effective specification."""

    standard = {NATIVE_NAMES.get(key, key) for key in builtin_fields(entity)}

    return {item["name"]: item for item in spec[entity] if item["name"] not in standard}


def _decode_standard(value: Any, name: str, list_fields: tuple[str, ...]) -> Any:
    """Convert native lists and flags for one standard field."""

    if name in list_fields:
        return value if isinstance(value, list) else list(filter(None, value.split("|")))

    if name in FLAGS:
        return str(value).lower() in ("true", "1")

    return value


def decode(
    record: dict[str, Any],
    entity: str,
    id_field: str,
    custom_schema: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Convert a native source row to logical module fields.

    Keep custom field names separate from standard field aliases.

    Args:
        record: The native source row, including its stored identifier.
        entity: The asset or identity entity type.
        id_field: The native column that stores record_id.
        custom_schema: The custom definitions, indexed by native field name.

    Returns:
        A normalized record with record_id and optional custom_fields.
    """

    reverse = {value: key for key, value in NATIVE_NAMES.items()}
    standard = {NATIVE_NAMES.get(name, name) for name in builtin_fields(entity)}
    lists = ASSET_LISTS if entity == "asset" else IDENTITY_LISTS
    result = {"record_id": record.get(id_field)}
    custom = {}

    for native, value in record.items():
        if native.startswith("_") or native == id_field:
            continue

        key = reverse.get(native, native)
        if native in standard:
            result[key] = _decode_standard(value, key, lists)
        else:
            specification = (custom_schema or {}).get(native, {})
            if specification.get("is_mv") and isinstance(value, str):
                value = list(filter(None, value.split("|")))

            custom[native] = value

    if custom:
        result["custom_fields"] = custom

    return canonical(result)


def resolve(request: Any, base: str, params: dict[str, Any]) -> dict[str, Any]:
    """Resolve a dedicated source in the selected API namespace.

    Args:
        request: The Splunk request helper.
        base: The concrete servicesNS namespace.
        params: The source name, entity type, and selected API app.

    Returns:
        The source settings after backing object and ownership validation.
    """

    sources = read_sources(request, base, "asset") + read_sources(request, base, "identity")
    source = next(
        (
            item
            for item in sources
            if item["name"] == params["name"] and item["lookup_type"] == params["lookup_type"]
        ),
        None,
    )
    if not source or not source.get("storage_type"):
        fail("The named source or its backing lookup does not exist.")

    validate_backing(source)

    if source.get("lookup_app") != params["api_app"]:
        fail(
            "The lookup definition belongs to another app. Use a dedicated lookup in the selected API app."
        )

    object_name = source.get("collection") or source.get("filename")
    if (
        sum(((item.get("collection") or item.get("filename")) == object_name for item in sources))
        != 1
    ):
        fail("The backing object must belong to one source.")

    return source


def read_native(request: Any, base: str, source: dict[str, Any]) -> list[dict[str, Any]]:
    """Read the selected backing object without modifying it."""

    if source["storage_type"] == "kvstore":
        return request.get_collection_records(base, source["collection"])

    return request.run_search(base, "| inputlookup strict=true " + json.dumps(source["filename"]))
