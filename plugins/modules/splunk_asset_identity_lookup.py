#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
DOCUMENTATION = """
---
module: splunk_asset_identity_lookup
short_description: Synchronize Splunk ES asset and identity source records
description:
  - Synchronize Splunk ES asset and identity source records.
  - Use the existing httpapi connection and native ES source interfaces.
  - Use one writer for each source.
  - ES enrichment runs asynchronously. A source write does not confirm that enrichment is complete.
  - Use a dedicated, unfiltered source with durable record identifiers.
  - The lookup definition must belong to the selected C(api_app).
  - CSV writes require search access and permission to create temporary KV Store resources.
  - KV Store updates across multiple requests are not atomic. A failure can leave partial changes.
  - Custom field values must be strings or lists of strings.
  - Each field member can contain at most 975 characters. Literal pipe separators are rejected.
  - An empty list with C(state=replaced) removes all records from this source. Supply the complete upstream snapshot.
  - Omitted fields remain unchanged in C(state=merged). Lists replace the corresponding field value.
  - The module preserves inactive custom values already present in the source. Register a field before supplying new values.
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
      - The registered source name.
    type: str
    required: true
  state:
    description:
      - Merge supplied fields, replace one source snapshot, or delete selected identifiers.
    type: str
    choices:
      - merged
      - replaced
      - deleted
    default: merged
  entries:
    description:
      - The desired typed source records.
    type: list
    elements: dict
    suboptions:
      record_id:
        description:
          - The durable identifier within the selected source.
        type: str
        required: true
      custom_fields:
        description:
          - Registered custom fields and their supplied values.
        type: dict
      priority:
        description:
          - The priority source value.
        type: str
      bunit:
        description:
          - The bunit source value.
        type: str
      cim_entity_zone:
        description:
          - The cim_entity_zone source value.
        type: str
      owner:
        description:
          - The owner source value.
        type: str
      lat:
        description:
          - The lat source value.
        type: str
      long:
        description:
          - The long source value.
        type: str
      city:
        description:
          - The city source value.
        type: str
      country:
        description:
          - The country source value.
        type: str
      prefix:
        description:
          - The prefix source value.
        type: str
      nick:
        description:
          - The nick source value.
        type: str
      first:
        description:
          - The first source value.
        type: str
      last:
        description:
          - The last source value.
        type: str
      suffix:
        description:
          - The suffix source value.
        type: str
      email:
        description:
          - The email source value.
        type: str
      managed_by:
        description:
          - The managed_by source value.
        type: str
      start_date:
        description:
          - The start_date source value.
        type: str
      end_date:
        description:
          - The end_date source value.
        type: str
      work_city:
        description:
          - The work_city source value.
        type: str
      work_country:
        description:
          - The work_country source value.
        type: str
      work_lat:
        description:
          - The work_lat source value.
        type: str
      work_long:
        description:
          - The work_long source value.
        type: str
      ip:
        description:
          - The ip values. An empty list clears this field.
        type: list
        elements: str
      dns:
        description:
          - The dns values. An empty list clears this field.
        type: list
        elements: str
      nt_host:
        description:
          - The nt_host values. An empty list clears this field.
        type: list
        elements: str
      mac:
        description:
          - The mac values. An empty list clears this field.
        type: list
        elements: str
      category:
        description:
          - The category values. An empty list clears this field.
        type: list
        elements: str
      pci_domain:
        description:
          - The pci_domain values. An empty list clears this field.
        type: list
        elements: str
      identity:
        description:
          - The identity values. An empty list clears this field.
        type: list
        elements: str
      phone:
        description:
          - The phone values. An empty list clears this field.
        type: list
        elements: str
      is_expected:
        description:
          - The is_expected flag. False explicitly clears the flag.
        type: bool
      should_timesync:
        description:
          - The should_timesync flag. False explicitly clears the flag.
        type: bool
      should_update:
        description:
          - The should_update flag. False explicitly clears the flag.
        type: bool
      requires_av:
        description:
          - The requires_av flag. False explicitly clears the flag.
        type: bool
      watchlist:
        description:
          - The watchlist flag. False explicitly clears the flag.
        type: bool
  record_ids:
    description:
      - Identifiers to remove with state deleted.
    type: list
    elements: str
  record_id_field:
    description:
      - The CSV column that contains durable synchronization identifiers.
    type: str
    default: ansible_record_id
  batch_size:
    description:
      - The positive maximum number of documents in each native batch.
    type: int
    default: 500
  expected_revision:
    description:
      - Fail before writing if the complete source revision differs.
    type: str
attributes:
  check_mode:
    support: full
    description: Read current state without applying resource mutations.

author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Replace the complete CMDB snapshot
  splunk.es.splunk_asset_identity_lookup:
    lookup_type: asset
    name: company_assets
    state: replaced
    entries:
      - record_id: ci-1
        ip: [192.0.2.1]
        dns: [web.example.invalid]
        priority: critical
        bunit: Operations
        custom_fields:
          cmdb_tag: [production, web]

- name: Update one attribute and preserve other attributes
  splunk.es.splunk_asset_identity_lookup:
    lookup_type: asset
    name: company_assets
    entries:
      - record_id: ci-1
        priority: high

- name: Remove selected records from this source
  splunk.es.splunk_asset_identity_lookup:
    lookup_type: asset
    name: company_assets
    state: deleted
    record_ids: [retired-ci]

- name: Retain termination context for an identity
  splunk.es.splunk_asset_identity_lookup:
    lookup_type: identity
    name: company_people
    entries:
      - record_id: employee-42
        identity: [alex, alex@example.invalid]
        end_date: '12/01/2026 17:00'
"""

RETURN = """
changed:
  description: Whether the requested state requires a change.
  returned: always
  type: bool
name:
  description: The source registration name.
  returned: success
  type: str
lookup_type:
  description: The entity type.
  returned: success
  type: str
before_count:
  description: The source record count before the operation.
  returned: success
  type: int
after_count:
  description: The verified or predicted source record count after the operation.
  returned: success
  type: int
added_count:
  description: The requested new record count.
  returned: success
  type: int
updated_count:
  description: The requested changed record count.
  returned: success
  type: int
deleted_count:
  description: The requested stale or selected record count.
  returned: success
  type: int
revision_before:
  description: The complete source revision before the operation.
  returned: success
  type: str
revision_after:
  description: The verified or predicted complete source revision after the operation.
  returned: success
  type: str
plan:
  description: At most 100 record identifiers for each operation. Counts describe the complete plan.
  returned: check mode
  type: dict
changed_fields:
  description: Changed field names for at most 100 added or updated records. Record values are excluded.
  returned: check mode
  type: dict
plan_truncated:
  description: Whether the bounded plan omits identifiers or changed field names.
  returned: check mode
  type: bool
enrichment_status:
  description: Pending after a successful source write. ES processing runs separately.
  returned: successful write
  type: str
succeeded:
  description: At most 100 verified successful identifiers for each operation.
  returned: failed write with a successful read
  type: dict
outstanding:
  description: At most 100 remaining identifiers for each operation.
  returned: failed write with a successful read
  type: dict
outcome:
  description: Unknown when the module cannot verify the remote state.
  returned: uncertain write
  type: str
may_have_changed:
  description: The remote state can differ after an interrupted request.
  returned: uncertain write
  type: bool
"""
