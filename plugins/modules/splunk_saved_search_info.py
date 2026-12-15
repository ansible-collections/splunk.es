#!/usr/bin/python
# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

DOCUMENTATION = r"""
module: splunk_saved_search_info
short_description: Read Splunk saved searches
description:
- A saved search stores an SPL query in a Splunk app.
- Saved searches can run on a schedule and trigger alert actions.
- This module uses the Splunk platform REST API through the HTTPAPI connection.
version_added: 6.1.0
options:
  name:
    description:
    - The exact saved search name. Supply a nonempty value. Mutually exclusive with C(name_pattern).
    type: str
  app_context:
    description:
    - The exact app name. Omit this field to query all accessible apps.
    type: str
  owner:
    description:
    - The exact owner. Omit this field to query all accessible owners.
    type: str
  name_pattern:
    description:
    - A nonempty, case-sensitive shell wildcard pattern for saved search names.
    type: str
author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = r"""
- name: Read saved searches
  splunk.es.splunk_saved_search_info:
    app_context: search
    name_pattern: "ansible-*"
"""

RETURN = r"""
saved_searches:
  description: The matching saved searches, including configuration, permissions,
    disabled state, and next scheduled time. Sensitive action values are masked.
    The C(track) field shows the boolean that Splunk returns. Splunk can return C(false)
    for both automatic and disabled tracking.
  type: list
  elements: dict
  returned: always
"""
