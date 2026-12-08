#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
DOCUMENTATION = """
---
module: splunk_asset_identity_field
short_description: Manage custom field definitions for Splunk ES assets and identities
description:
  - Create, update, or remove custom field definitions, including matching keys, tags, and multivalue limits.
  - Use one writer for the shared field configuration.
version_added: "6.1.0"
options:
  lookup_type:
    description:
      - The entity type managed or queried by the module.
      - Each entity type supports at most 20 custom fields.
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
      - The native name of the custom field.
    type: str
    required: true
  state:
    description:
      - Ensure the custom field exists or is absent.
      - Removing a field definition retains existing source values.
    type: str
    choices:
      - present
      - absent
    default: present
  key:
    description:
      - Use the custom asset field for entity matching.
    type: bool
  tag:
    description:
      - Include the custom field in generated ES tag values.
      - ES generates C(asset_tag). Register a custom field such as C(cmdb_tag) with C(tag=true) to supply classifications.
    type: bool
  multivalue:
    description:
      - Whether the custom field contains multiple values.
    type: bool
  multivalue_limit:
    description:
      - The positive limit for a field with multiple values.
    type: int
attributes:
  check_mode:
    support: full
    description: Read current state without applying resource mutations.

author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Register CMDB classifications for generated ES tags
  splunk.es.splunk_asset_identity_field:
    lookup_type: asset
    name: cmdb_tag
    tag: true
    multivalue: true
    multivalue_limit: 25

- name: Remove the custom definition and retain source values
  splunk.es.splunk_asset_identity_field:
    lookup_type: asset
    name: retired_cmdb_field
    state: absent
"""

RETURN = """
changed:
  description: Whether the requested state requires a change.
  returned: always
  type: bool
before:
  description: The previous native custom field definition. Null identifies an absent definition.
  returned: success
  type: dict
after:
  description: The resulting native custom field definition. Null identifies an absent definition.
  returned: success
  type: dict
enrichment_status:
  description: Pending after a configuration change. Unchanged when no change is required.
  returned: success
  type: str
"""
