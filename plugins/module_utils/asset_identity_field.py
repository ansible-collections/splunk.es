# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Shared field definitions for asset and identity actions."""

import json

from typing import Any

from ansible_collections.splunk.es.plugins.module_utils.asset_identity import fail

FIELD_FLAGS = {
    "key": "is_key",
    "tag": "is_tag",
    "multivalue": "is_mv",
    "multivalue_limit": "mv_limit",
}


def read_spec(request: Any, base: str) -> dict[str, Any]:
    """Read the effective field configuration without assuming legacy flag names."""

    result = request.get_resource(base + "/configs/conf-inputs/identity_manager")
    if not result:
        fail("The identity_manager field configuration is missing.")

    spec = json.loads(result["content"]["field_spec"])
    if not {"asset", "identity"} <= set(spec):
        fail("Splunk returned an unsupported field specification.")

    return spec
