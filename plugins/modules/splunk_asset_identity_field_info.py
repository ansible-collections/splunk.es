#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
DOCUMENTATION = """
---
module: splunk_asset_identity_field_info
short_description: Read Splunk ES asset and identity field definitions
description:
  - Read Splunk ES asset and identity field definitions.
  - Use the existing httpapi connection and native ES source interfaces.
  - The global matching setting is unavailable. The module returns C(null) with C(case_sensitive_matching_basis=unavailable).
version_added: "6.1.0"
options:
  lookup_type:
    description:
      - The entity type managed or queried by the module.
    type: str
    required: true
    choices:
      - asset
      - identity
    aliases:
      - entity_type
  api_app:
    description:
      - The app that owns the source configuration.
    type: str
    default: SA-IdentityManagement
  api_user:
    description:
      - The concrete API namespace owner.
    type: str
    default: nobody
  name:
    description:
      - The exact native field name to select. Omit this option to read all fields.
    type: str
attributes:
  check_mode:
    support: full
    description: Read current state without applying resource mutations.

author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Read custom field flags and limits
  splunk.es.splunk_asset_identity_field_info:
    lookup_type: asset
    name: cmdb_tag
  register: field_configuration
"""

RETURN = """
changed:
  description: Whether the requested state requires a change.
  returned: always
  type: bool
fields:
  description: Field names, native names, types, key flags, tag flags, cardinality, limits, and built-in status.
  returned: success
  type: list
  elements: dict
revision:
  description: The SHA-256 revision of the complete shared field specification.
  returned: success
  type: str
custom_field_count:
  description: The custom field count for this entity type.
  returned: success
  type: int
custom_field_limit:
  description: The supported maximum custom field count for this entity type.
  returned: success
  type: int
case_sensitive_matching:
  description: The global matching setting. Null means that the setting is unavailable.
  returned: success
  type: bool
case_sensitive_matching_basis:
  description: The observation basis for the global matching setting.
  returned: success
  type: str
"""
