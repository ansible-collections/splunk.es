# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Shared reads and normalization for lookup table actions."""

import json

from urllib.parse import quote


LOOKUP_RESOURCE = "data/transforms/lookups"
KVSTORE_CONFIG_RESOURCE = "storage/collections/config"
CSV_FILE_RESOURCE = "data/lookup-table-files"


def namespace(params, wildcard=False):
    """Build a namespace and reject unsafe write contexts."""

    values = [params.get("api_user") or "-", params.get("api_app") or "-"]
    if any(
        "/" in value or "\\" in value or (not wildcard and value in ("-", "*")) for value in values
    ):
        raise ValueError("Use concrete API user and app values for management operations.")

    return "servicesNS/" + "/".join(quote(value, safe="") for value in values)


def permissions(entry):
    """Normalize roles without changing their meaning."""

    acl = entry.get("acl") or {}
    roles = acl.get("perms") or {}

    return {
        "sharing": acl.get("sharing"),
        "read": sorted(roles.get("read") or []),
        "write": sorted(roles.get("write") or []),
    }


def describe(request, base, entry):
    """Read backing metadata for one native lookup definition."""

    config = entry["content"]
    storage = "kvstore" if config.get("external_type") == "kvstore" else "csv"
    backing = config.get("collection") if storage == "kvstore" else config.get("filename")
    resource = KVSTORE_CONFIG_RESOURCE if storage == "kvstore" else CSV_FILE_RESOURCE
    native = (
        request.get_resource(request.resource_path(base, resource, backing)) if backing else None
    )
    fields = [
        {"name": key[6:], "type": "boolean" if value == "bool" else value}
        for key, value in (native or {}).get("content", {}).items()
        if key.startswith("field.")
    ]
    acl = entry.get("acl") or {}

    return {
        "name": entry["name"],
        "storage_type": storage,
        "api_app": acl.get("app"),
        "owner": acl.get("owner"),
        "collection": config.get("collection"),
        "filename": config.get("filename"),
        "fields": sorted(fields, key=lambda field: field["name"]),
        "lookup_fields": sorted(filter(None, (config.get("fields_list") or "").split(","))),
        "permissions": permissions(entry),
        "backing_exists": native is not None,
        "backing_permissions": permissions(native or {}),
        "last_modified": (native or {}).get("updated"),
        "entry_count": None,
    }


def read_rows(request, base, table):
    """Read complete contents through the native storage interface."""

    if not table["backing_exists"]:
        return []

    if table["storage_type"] == "kvstore":
        rows = request.get_collection_records(base, table["collection"])

        return [{key: value for key, value in row.items() if key != "_user"} for row in rows]

    return request.run_search(base, "| inputlookup strict=true " + json.dumps(table["filename"]))
