#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = """
---
module: splunk_lookup_table_info
short_description: Read Splunk lookup tables
description:
  - Read lookup definitions, schema, permissions, and record counts.
  - Use the existing httpapi connection. CSV operations require search access.
  - Use splunk_asset_identity_source to register a lookup with ES.
  - CSV export returns parsed values. Original CSV formatting is not retained.
  - Empty CSV files can have no observable field metadata.
  - Modification metadata does not confirm the time of the latest data update.
version_added: "6.1.0"
options:
  name:
    description:
      - The lookup definition name.
    type: str
    required: false
  storage_type:
    description:
      - The backing storage type.
    type: str
    choices:
      - csv
      - kvstore
    required: false
  api_app:
    description:
      - The app that owns the lookup.
    type: str
    required: false
  api_user:
    description:
      - The owner used in the API namespace.
    type: str
    required: false
  include_data:
    description:
      - Return lookup contents with each definition.
    type: bool
    default: false
  offset:
    description:
      - The first record to return.
    type: int
    default: 0
  limit:
    description:
      - The maximum records per table. Zero returns all records.
    type: int
    default: 1000
attributes:
  check_mode:
    support: full
    description: Read current state without changing lookup resources or data.
author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Inspect a lookup and its contents
  splunk.es.splunk_lookup_table_info:
    name: company_assets
    api_app: SA-IdentityManagement
    include_data: true
"""

RETURN = """
changed:
  description: Whether the requested state requires a change.
  returned: always
  type: bool
lookup_tables:
  description: Matching lookup definitions and optional contents.
  returned: success
  type: list
  elements: dict
  contains:
    name:
      description: The lookup definition name.
      type: str
      returned: success
    storage_type:
      description: The backing storage type.
      type: str
      returned: success
    api_app:
      description: The owning app.
      type: str
      returned: success
    owner:
      description: The definition owner.
      type: str
      returned: success
    collection:
      description: The KV Store collection name, or null for CSV.
      type: str
      returned: success
    filename:
      description: The CSV filename, or null for KV Store.
      type: str
      returned: success
    fields:
      description: Field definitions with name and type.
      type: list
      returned: success
      elements: dict
    lookup_fields:
      description: Fields exposed by the lookup definition.
      type: list
      elements: str
      returned: success
    permissions:
      description: Sharing scope and roles with read and write access.
      type: dict
      returned: success
    backing_permissions:
      description: Permissions on the backing storage.
      type: dict
      returned: success
    backing_exists:
      description: Whether the backing storage exists.
      type: bool
      returned: success
    last_modified:
      description: Native modification metadata, or null when unavailable.
      type: str
      returned: success
    entry_count:
      description: The total record count, or null when backing storage is missing.
      type: int
      returned: success
    entries:
      description: The selected records when include_data is true.
      type: list
      returned: success
      elements: dict
    csv_content:
      description: Reconstructed CSV content when requested for a CSV table.
      type: str
      returned: success
total_count:
  description: The number of matching lookup definitions.
  returned: success
  type: int
"""
