#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = """
---
module: splunk_lookup_table
short_description: Manage CSV and KV Store lookup tables in Splunk
description:
  - Manage lookup definitions, backing storage, field schemas, permissions, and record contents.
  - Use C(splunk_asset_identity_source) to register a lookup with ES.
  - Use one writer for each table. KV Store updates across multiple requests are not atomic.
  - CSV operations require search access. Publication requires permission to create and delete temporary KV Store resources.
version_added: "6.1.0"
options:
  name:
    description:
      - The lookup definition name.
    type: str
    required: true
  storage_type:
    description:
      - The backing storage type.
      - This value cannot change after lookup creation.
    type: str
    choices:
      - csv
      - kvstore
  api_app:
    description:
      - The app that owns the lookup.
    type: str
    default: search
  api_user:
    description:
      - The owner used in the API namespace.
    type: str
    default: nobody
  state:
    description:
      - The requested table and content state.
      - C(merged) preserves unrelated records and omitted fields.
      - C(replaced) removes records absent from the supplied contents. Supply the complete desired contents.
      - Unregister ES sources before using C(deleted) to remove their lookup tables.
    type: str
    choices:
      - merged
      - replaced
      - deleted
    default: merged
  collection:
    description:
      - The backing collection. New collections default to the lookup name.
      - This value cannot change after lookup creation.
    type: str
  filename:
    description:
      - The backing CSV filename. New files default to the lookup name with a .csv suffix.
      - This value cannot change after lookup creation.
    type: str
  fields:
    description:
      - KV Store field definitions. Omitted definitions remain unchanged.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - The field name.
        type: str
        required: true
      type:
        description:
          - The field type.
        type: str
        choices:
          - string
          - number
          - boolean
          - time
        required: true
  entries:
    description:
      - KV Store records to merge or replace. Omitted records leave contents unchanged.
    type: list
    elements: dict
  csv_content:
    description:
      - CSV text with a header. A header without rows clears contents in replaced state.
    type: str
  key_field:
    description:
      - The unique string key used for merges. KV Store defaults to _key.
      - CSV merges require this option. KV Store keys must contain unique, nonempty strings.
    type: str
  batch_size:
    description:
      - The maximum number of changed KV Store records per request.
    type: int
    default: 500
  permissions:
    description:
      - Permissions applied to the lookup and backing storage. Omitted values remain unchanged.
    type: dict
    suboptions:
      sharing:
        description:
          - The sharing scope.
          - User sharing requires C(api_user) to identify a concrete user.
        type: str
        choices:
          - user
          - app
          - global
      read:
        description:
          - Roles with read access.
        type: list
        elements: str
      write:
        description:
          - Roles with write access.
        type: list
        elements: str
attributes:
  check_mode:
    support: full
    description: Read current state without changing lookup resources or data.
author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Create a collection and lookup definition
  splunk.es.splunk_lookup_table:
    name: reference_data
    storage_type: kvstore
    fields:
      - {name: reference_id, type: string}
      - {name: score, type: number}
      - {name: approved, type: boolean}
      - {name: observed, type: time}

- name: Import reference records
  splunk.es.splunk_lookup_table:
    name: reference_data
    key_field: reference_id
    entries:
      - {reference_id: item_1, score: 10, approved: true, observed: 1700000000}

- name: Create a CSV lookup
  splunk.es.splunk_lookup_table:
    name: exceptions
    storage_type: csv
    key_field: host
    csv_content: |
      host,reason
      example.invalid,maintenance

- name: Set lookup permissions
  splunk.es.splunk_lookup_table:
    name: reference_data
    permissions:
      sharing: app
      read: [admin]
      write: [admin]

- name: Remove a lookup and its collection
  splunk.es.splunk_lookup_table:
    name: reference_data
    storage_type: kvstore
    state: deleted
"""

RETURN = """
changed:
  description: Whether the requested state requires a change.
  returned: always
  type: bool
before:
  description: The lookup metadata. Null identifies an absent lookup.
  returned: success
  type: dict
after:
  description: The lookup metadata. Null identifies an absent lookup.
  returned: success
  type: dict
completed_steps:
  description: Completed operations before success or failure.
  returned: always
  type: list
  elements: str
updated_count:
  description:
    - The number of new or modified records selected for writing, including in check mode.
    - For CSV replacement without C(key_field), this counts all supplied rows when contents differ.
    - This count describes the plan. It does not confirm completion after a failure.
  returned: content synchronization
  type: int
deleted_count:
  description:
    - The number of individual KV Store records selected for deletion, including in check mode.
    - CSV replacement reports zero because publication replaces the file contents.
    - This count describes the plan. It does not confirm completion after a failure.
  returned: content synchronization
  type: int
may_have_changed:
  description: A failed operation can have changed remote state.
  returned: partial failure
  type: bool
"""
