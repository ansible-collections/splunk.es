#!/usr/bin/python
# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

DOCUMENTATION = r"""
module: splunk_dashboard_info
short_description: Read Splunk dashboards, definitions, and permissions
description:
  - Read all accessible dashboards that match every supplied filter through the Splunk HTTPAPI connection.
  - The module skips each unreadable dashboard definition and issues a warning. This also applies to exact ID queries.
  - Include legacy dashboards for inspection. M(splunk.es.splunk_dashboard) manages SimpleXML and Dashboard Studio dashboards.
version_added: "6.1.0"
options:
  name:
    description:
      - The exact dashboard ID. Mutually exclusive with O(name_pattern).
    type: str
  name_pattern:
    description:
      - A case-sensitive shell wildcard pattern for dashboard IDs. Mutually exclusive with O(name).
    type: str
  app_context:
    description:
      - The exact name of the app that owns the dashboards. Omit this option to query all accessible apps.
    type: str
  owner:
    description:
      - The exact dashboard owner. Omit this option to query all accessible owners.
    type: str
  label:
    description:
      - The exact dashboard title.
    type: str
attributes:
  check_mode:
    support: full
    description: Return the same dashboards in check mode.
author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = r"""
- name: List Enterprise Security dashboards
  splunk.es.splunk_dashboard_info:
    app_context: SplunkEnterpriseSecuritySuite
  register: es_dashboards

- name: Find authentication dashboards by ID
  splunk.es.splunk_dashboard_info:
    name_pattern: "authentication_*"
    app_context: search

- name: Read one dashboard and its permissions
  splunk.es.splunk_dashboard_info:
    name: event_count
    app_context: search
  register: dashboard_info
"""

RETURN = r"""
changed:
  description: Always false.
  type: bool
  returned: always
dashboards:
  description:
    - The module sorts readable dashboards by app, owner, and dashboard ID.
    - An empty list means that no dashboards matched or that the module could not read any matching definitions.
    - Check the warnings for skipped dashboards.
  type: list
  elements: dict
  returned: success
  contains:
    name:
      description: The dashboard ID.
      type: str
    app_context:
      description: The app that owns the dashboard.
      type: str
    owner:
      description: The dashboard owner.
      type: str
    dashboard_type:
      description: The format, C(simplexml), C(dashboard_studio), or C(legacy).
      type: str
    label:
      description: The display title.
      type: str
    definition:
      description: The Studio JSON text or the original XML for SimpleXML and legacy dashboards.
      type: str
    permissions:
      description: The sharing scope and the role lists.
      type: dict
      contains:
        sharing:
          description: The sharing scope.
          type: str
        read_roles:
          description: Roles with read access.
          type: list
          elements: str
        write_roles:
          description: Roles with write access.
          type: list
          elements: str
    updated:
      description: The time of the last update.
      type: str
    disabled:
      description: Whether Splunk has disabled this dashboard.
      type: bool
"""
