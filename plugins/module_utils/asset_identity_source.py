# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Shared source reads and protections for asset and identity actions."""

from typing import Any

from ansible.module_utils.parsing.convert_bool import boolean

from ansible_collections.splunk.es.plugins.module_utils.asset_identity import fail
from ansible_collections.splunk.es.plugins.module_utils.lookup_table import permissions


RESOURCE = "data/inputs/identity_manager"


def read_sources(request: Any, base: str, entity: str) -> list[dict[str, Any]]:
    """Read all registrations of the requested entity type."""

    result = []

    for entry in request.get_resource_entries(base + "/" + RESOURCE):
        if entry["content"].get("target") != entity:
            continue

        content = entry["content"]
        lookup = content["url"].removeprefix("lookup://")
        definition = request.get_resource(
            request.resource_path(base, "data/transforms/lookups", lookup)
        )

        try:
            disabled = boolean(content["disabled"], strict=True)
            excluded = boolean(content.get("denylist", content.get("blacklist", True)), strict=True)
        except TypeError:
            fail("Splunk returned an invalid Boolean flag for source " + entry["name"] + ".")

        source = {
            "name": entry["name"].removeprefix("identity_manager://"),
            "lookup": lookup,
            "lookup_type": content["target"],
            "enabled": not disabled,
            "category": content.get("category", ""),
            "description": content.get("description", ""),
            "rank": int(content.get("rank") or 0),
            "field_exclusions": sorted(
                filter(
                    None,
                    content.get("denylist_fields", content.get("blacklist_fields", "")).split(","),
                )
            ),
            "exclude_from_replication": excluded,
        }
        if definition:
            source["permissions"] = permissions(definition)
            source["lookup_app"] = (definition.get("acl") or {}).get("app")
            config = definition["content"]
            source["storage_type"] = (
                "kvstore" if config.get("external_type") == "kvstore" else "csv"
            )
            source.update(
                {
                    key: config[key]
                    for key in ("collection", "filename", "filter")
                    if config.get(key)
                }
            )
        else:
            source["storage_type"] = None

        result.append(source)

    return sorted(result, key=lambda item: (item["rank"], item["name"]))


def validate_backing(source: dict[str, Any]) -> None:
    """Protect generated ES data and reject filtered source projections."""

    reserved = {
        "asset_lookup_by_str",
        "asset_lookup_by_cidr",
        "identity_lookup_expanded",
        "assets_by_str",
        "assets_by_cidr",
        "identities_expanded",
    }
    if any((source.get(key) in reserved for key in ("lookup", "collection"))):
        fail("Generated ES lookups and collections cannot be managed as sources.")

    if source.get("filter"):
        fail("Filtered lookup definitions cannot be managed as complete sources.")
