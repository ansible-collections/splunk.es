#!/usr/bin/python
# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

DOCUMENTATION = r"""
module: splunk_dashboard
short_description: Manage Splunk dashboards and role permissions
description:
  - Create, update, or delete one SimpleXML or Dashboard Studio dashboard through the Splunk HTTPAPI connection.
  - Supply only the settings to change. A definition replaces the complete dashboard content.
  - Use M(splunk.es.splunk_dashboard_info) to read dashboards, including legacy views.
  - Splunk saves the definition and permissions separately. If a permission change fails, the definition can already have changed.
version_added: "7.0.0"
options:
  name:
    description:
      - The dashboard ID in Splunk. This ID is independent of the display title.
    type: str
    required: true
  app_context:
    description:
      - The app that owns the dashboard.
    type: str
    default: search
  owner:
    description:
      - Select the current owner. Supply the owner if the same app and ID match several dashboards.
      - New dashboards use the authenticated user by default. This option does not transfer ownership.
    type: str
  dashboard_type:
    description:
      - The dashboard format. The module detects the format from the definition if you omit this option.
      - Updates must use the existing dashboard format.
    type: str
    choices: [simplexml, dashboard_studio]
  definition:
    description:
      - A complete SimpleXML dashboard or form, a Dashboard Studio JSON string, or a Studio dictionary.
      - Creation requires a definition. For a file on the controller, use the P(ansible.builtin.file#lookup) lookup.
      - Supply a C(layout) dictionary in the Studio definition. The module adds the XML that Splunk requires.
    type: raw
  label:
    description:
      - The dashboard title. This value overrides the title in the definition.
      - If the definition omits the title, the module retains the current title or uses the new dashboard ID.
    type: str
  permissions:
    description:
      - Set access to the dashboard. Omitted settings retain their current values.
      - Role lists apply to C(app) and C(global) sharing. Private dashboards have no role grants.
    type: dict
    suboptions:
      sharing:
        description:
          - Set the sharing scope. New dashboards are private by default.
          - Use C(user) for private dashboards, C(app) for one app, or C(global) for all apps.
        type: str
        choices: [user, app, global]
      read_roles:
        description:
          - Roles that can read a shared dashboard. An empty list clears explicit read access.
        type: list
        elements: str
      write_roles:
        description:
          - Roles that can change a shared dashboard. An empty list clears explicit write access.
        type: list
        elements: str
  state:
    description:
      - Use C(present) to create or update a dashboard. Use C(absent) to remove it.
    type: str
    choices: [present, absent]
    default: present
attributes:
  check_mode:
    support: full
    description: Predict changes without writing to Splunk.
author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = r"""
- name: Deploy a dashboard with a search panel
  splunk.es.splunk_dashboard:
    name: event_count
    definition: |
      <dashboard version="1.1">
        <label>Event count</label>
        <row><panel><single><search>
          <query>index=_internal earliest=-1h | stats count</query>
        </search></single></panel></row>
      </dashboard>

- name: Deploy a Dashboard Studio definition from a file
  splunk.es.splunk_dashboard:
    name: authentication_overview
    app_context: SplunkEnterpriseSecuritySuite
    dashboard_type: dashboard_studio
    definition: "{{ lookup('ansible.builtin.file', 'authentication.json') }}"

- name: Share the existing dashboard with the app
  splunk.es.splunk_dashboard:
    name: event_count
    permissions:
      sharing: app
      read_roles: ['*']
      write_roles: [admin]

- name: Delete the dashboard
  splunk.es.splunk_dashboard:
    name: event_count
    state: absent
"""

RETURN = r"""
changed:
  description: Whether the dashboard requires a change.
  type: bool
  returned: always
dashboard:
  description: Dashboard settings in the format that M(splunk.es.splunk_dashboard_info) returns.
  type: dict
  returned: success
  contains:
    before:
      description: The previous dashboard or null if it did not exist.
      type: dict
    after:
      description: The resulting dashboard or null after deletion. Check mode returns the predicted settings.
      type: dict
"""
