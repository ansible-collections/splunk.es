#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
DOCUMENTATION = """
---
module: splunk_asset_identity_source_info
short_description: Read source settings and precedence for Splunk ES assets and identities
description:
  - Return source registration settings and the complete precedence order for the selected entity type.
  - Source registration does not confirm that ES has processed the source records.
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
      - The exact source name to select. Omit this option to read all sources.
    type: str
  limit:
    description:
      - The page size. Zero requests all matching records.
    type: int
    default: 1000
  offset:
    description:
      - The zero-based pagination offset.
      - Concurrent source changes can change pagination offsets.
    type: int
    default: 0
attributes:
  check_mode:
    support: full
    description: Read current state without applying resource mutations.

author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Read source registration and precedence
  splunk.es.splunk_asset_identity_source_info:
    lookup_type: asset
    name: company_assets
  register: sources
"""

RETURN = """
changed:
  description: Whether the requested state requires a change.
  returned: always
  type: bool
sources:
  description: The selected normalized source registrations.
  returned: success
  type: list
  elements: dict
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
ranking_order:
  description: The complete precedence order for the entity type.
  returned: success
  type: list
  elements: str
"""
