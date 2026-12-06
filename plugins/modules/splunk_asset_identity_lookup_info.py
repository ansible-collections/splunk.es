#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
DOCUMENTATION = """
---
module: splunk_asset_identity_lookup_info
short_description: Read source records and effective Splunk ES entities
description:
  - Read source records and effective Splunk ES entities.
  - Use the existing httpapi connection and native ES source interfaces.
  - Source view returns raw source records. Effective view returns the merged entities produced by ES.
  - Effective results reflect the latest completed ES processing. Source changes can appear later.
  - For source view, the lookup definition must belong to the selected C(api_app).
  - Reading a CSV source requires search access.
  - Concurrent updates can change pagination offsets.
  - Source revisions require unique, nonempty record identifiers.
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
      - The source name. Required for source view.
    type: str
  view:
    description:
      - Read raw source records or effective merged ES data.
    type: str
    choices:
      - source
      - effective
    default: source
  asset_match:
    description:
      - The effective asset datasets to query.
    type: str
    choices:
      - string
      - cidr
      - all
  record_ids:
    description:
      - Source synchronization identifiers to select.
    type: list
    elements: str
  record_id_field:
    description:
      - The CSV column that contains durable synchronization identifiers.
    type: str
    default: ansible_record_id
  filter:
    description:
      - AND across fields and OR across values within each field.
    type: dict
    suboptions:
      ip:
        description:
          - Exact values to match for ip.
        type: list
        elements: str
      dns:
        description:
          - Exact values to match for dns.
        type: list
        elements: str
      nt_host:
        description:
          - Exact values to match for nt_host.
        type: list
        elements: str
      mac:
        description:
          - Exact values to match for mac.
        type: list
        elements: str
      bunit:
        description:
          - Exact values to match for bunit.
        type: list
        elements: str
      priority:
        description:
          - Exact values to match for priority.
        type: list
        elements: str
      category:
        description:
          - Exact values to match for category.
        type: list
        elements: str
      owner:
        description:
          - Exact values to match for owner.
        type: list
        elements: str
      identity:
        description:
          - Exact values to match for identity.
        type: list
        elements: str
      email:
        description:
          - Exact values to match for email.
        type: list
        elements: str
      managed_by:
        description:
          - Exact values to match for managed_by.
        type: list
        elements: str
      cim_entity_zone:
        description:
          - Exact values to match for cim_entity_zone.
        type: list
        elements: str
      cidr:
        description:
          - Exact values to match for cidr.
        type: list
        elements: str
      watchlist:
        description:
          - The watchlist flag to match.
        type: bool
  fields:
    description:
      - Returned fields. The row identifier is always included.
    type: list
    elements: str
  include_revision:
    description:
      - Calculate the complete source content revision.
    type: bool
    default: false
  limit:
    description:
      - The page size. Zero requests all matching records.
    type: int
    default: 1000
  offset:
    description:
      - The zero-based pagination offset.
    type: int
    default: 0
attributes:
  check_mode:
    support: full
    description: Read current state without applying resource mutations.

author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Read source records and their complete revision
  splunk.es.splunk_asset_identity_lookup_info:
    lookup_type: asset
    name: company_assets
    record_ids: [ci-1]
    include_revision: true
  register: source_records

- name: Read exact and subnet context after normal ES processing
  splunk.es.splunk_asset_identity_lookup_info:
    lookup_type: asset
    view: effective
    filter:
      ip: [192.0.2.1]
    limit: 100
  register: effective_assets

- name: Read effective identity context
  splunk.es.splunk_asset_identity_lookup_info:
    lookup_type: identity
    view: effective
    filter:
      identity: [alex@example.invalid]
  register: effective_identities
"""

RETURN = """
changed:
  description: Whether the requested state requires a change.
  returned: always
  type: bool
entries:
  description: Normalized source records or native effective entities.
  returned: success
  type: list
  elements: dict
lookup_type:
  description: The entity type.
  returned: success
  type: str
view:
  description: The selected source or effective view.
  returned: success
  type: str
total_count:
  description: The complete dataset size before selection.
  returned: success
  type: int
matched_count:
  description: The row count after selection and before pagination.
  returned: success
  type: int
returned_count:
  description: The row count in this page.
  returned: success
  type: int
next_offset:
  description: The next page offset. Null identifies the last page.
  returned: success
  type: int
field_schema:
  description: The declared source input schema or the observed effective schema.
  returned: success
  type: list
  elements: dict
queried_datasets:
  description: The source lookup or effective lookup definitions examined.
  returned: success
  type: list
  elements: str
revision:
  description: The complete source revision before selection and pagination.
  returned: include_revision=true
  type: str
last_modified:
  description: The data modification time. Null means that a reliable value is unavailable.
  returned: success
  type: str
last_modified_basis:
  description: The observation basis for the data modification time.
  returned: success
  type: str
"""
