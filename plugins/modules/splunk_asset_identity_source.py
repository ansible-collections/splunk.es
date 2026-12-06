#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
DOCUMENTATION = """
---
module: splunk_asset_identity_source
short_description: Manage Splunk ES asset and identity sources
description:
  - Manage Splunk ES asset and identity sources.
  - Use the existing httpapi connection and native ES source interfaces.
  - Use one writer for each source and its shared precedence configuration.
  - ES processes sources asynchronously. A source change does not confirm that enrichment is complete.
  - Source removal retains lookup definitions and backing data.
  - New registrations start disabled. Populate a new source before enabling the source.
  - Create the lookup with C(splunk_lookup_table) before registering the source.
  - Some ES 8.x releases report C(identity_manager) errors for KV Store sources.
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
      - The source registration name.
    type: str
    required: true
  state:
    description:
      - Ensure source registration exists or is absent. Removal preserves backing data.
    type: str
    choices:
      - present
      - absent
    default: present
  lookup:
    description:
      - An existing lookup definition to register. Required for a new registration.
    type: str
  description:
    description:
      - The source description.
    type: str
  category:
    description:
      - The source classification, separate from record categories.
    type: str
  enabled:
    description:
      - Whether ES processes this source. New sources are disabled by default.
    type: bool
  rank_before:
    description:
      - A source that must follow this source.
    type: str
  rank_after:
    description:
      - A source that must precede this source.
    type: str
  field_exclusions:
    description:
      - Fields excluded from this source during merging.
    type: list
    elements: str
  exclude_from_replication:
    description:
      - Exclude the source file from indexer bundle replication.
    type: bool
attributes:
  check_mode:
    support: full
    description: Read current state without applying resource mutations.

author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Register an existing lookup
  splunk.es.splunk_asset_identity_source:
    lookup_type: asset
    name: company_assets
    lookup: company_assets_lookup

- name: Enable the populated source after the static source
  splunk.es.splunk_asset_identity_source:
    lookup_type: asset
    name: company_assets
    enabled: true
    rank_after: static_assets

- name: Unregister the source and retain its data
  splunk.es.splunk_asset_identity_source:
    lookup_type: asset
    name: company_assets
    state: absent
"""

RETURN = """
changed:
  description: Whether the requested state requires a change.
  returned: always
  type: bool
before:
  description: The previous source configuration. Null identifies an absent source.
  returned: success
  type: dict
after:
  description: The resulting source configuration. Null identifies an absent source.
  returned: success
  type: dict
completed_steps:
  description: Completed mutation steps. An empty list identifies a read or an unchanged task.
  returned: always
  type: list
  elements: str
remaining_sources:
  description: The remaining named source registrations after an interrupted write.
  returned: failed write with a successful read
  type: list
  elements: dict
may_have_changed:
  description: A request can have changed remote state before the connection failed.
  returned: uncertain write
  type: bool
"""
