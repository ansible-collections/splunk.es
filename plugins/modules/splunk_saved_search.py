#!/usr/bin/python
# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

DOCUMENTATION = r"""
module: splunk_saved_search
short_description: Manage Splunk saved searches
description:
- A saved search stores an SPL query in a Splunk app.
- Saved searches can run on a schedule and trigger alert actions.
- This module uses the Splunk platform REST API through the HTTPAPI connection.
version_added: 7.0.0
options:
  name:
    description:
    - The saved search name.
    type: str
    required: true
  app_context:
    description:
    - The app that contains the saved search. Wildcards are not permitted for writes.
    type: str
    default: search
  lookup_owner:
    description:
    - The current owner used to select a search. Supply this value when owners have duplicate names.
    type: str
  search:
    description:
    - The SPL query. Required for creation and replacement.
    type: str
  description:
    description:
    - The saved search description. An empty string clears the description.
    type: str
  disabled:
    description:
    - Whether the saved search is disabled.
    type: bool
  schedule:
    description:
    - The schedule settings.
    type: dict
    suboptions:
      cron_schedule:
        description:
        - Supply a nonempty cron expression when you enable scheduling.
        - With C(merged), you can use the existing expression.
        type: str
      is_scheduled:
        description:
        - Whether Splunk runs the search on a schedule.
        type: bool
      run_on_startup:
        description:
        - Whether Splunk runs the search after a restart.
        type: bool
  dispatch:
    description:
    - The search time range.
    type: dict
    suboptions:
      earliest_time:
        description:
        - The earliest search time, such as C(-1h).
        type: str
      latest_time:
        description:
        - The latest search time, such as C(now).
        type: str
      time_format:
        description:
        - The format used to interpret absolute search times.
        type: str
  alert_condition:
    description:
    - The conditions that trigger alert actions.
    type: dict
    suboptions:
      alert_type:
        description:
        - The result count type, or C(custom) for a conditional SPL query.
        type: str
        choices:
        - always
        - number_of_events
        - number_of_hosts
        - number_of_sources
        - custom
      alert_threshold:
        description:
        - The integer or percentage threshold, such as C(5) or C(90%).
        type: str
      alert_comparator:
        description:
        - The comparison applied to the threshold.
        type: str
        choices:
        - greater_than
        - less_than
        - equal_to
        - drops_by
        - rises_by
        - drops_by_perc
        - rises_by_perc
      condition:
        description:
        - The conditional SPL query evaluated against the search results. Required when the effective
          alert type is C(custom).
        type: str
  trigger_mode:
    description:
    - Run actions once for all results or separately for each result.
    type: str
    choices:
    - once
    - per_result
  track:
    description:
    - Whether Splunk records triggered alerts.
    - If you omit this option, Splunk uses its default on creation. Updates and replacements
      preserve the existing setting.
    - Splunk defaults to C(auto), which uses the tracking settings of the alert actions.
    - An explicit value requires read access to C(configs/conf-savedsearches) for the search.
      The saved search endpoint can report C(false) for both C(auto) and disabled tracking.
    type: bool
  throttle:
    description:
    - The alert suppression settings.
    type: dict
    suboptions:
      enabled:
        description:
        - Whether Splunk suppresses repeated alerts.
        type: bool
      period:
        description:
        - The suppression duration, such as C(5m).
        type: str
      fields:
        description:
        - The fields that identify repeated results for per-result suppression.
        type: list
        elements: str
  permissions:
    description:
    - The access control settings.
    type: dict
    suboptions:
      owner:
        description:
        - The desired owner. Required for creation. Changing this value can require administrator
          privileges.
        type: str
      sharing:
        description:
        - The visibility of the saved search.
        type: str
        choices:
        - user
        - app
        - global
      read_roles:
        description:
        - The roles with read access. An empty list removes explicit read roles.
        type: list
        elements: str
      write_roles:
        description:
        - The roles with write access. An empty list removes explicit write roles.
        type: list
        elements: str
  state:
    description:
    - Use C(merged) to change supplied settings.
    - Use C(replaced) to reset omitted supported settings and disable omitted actions.
    - Custom action parameters merge in both states. Omitted custom parameters remain unchanged.
    - Permissions and alert tracking remain unchanged unless supplied.
    - Use C(deleted) to remove the search.
    type: str
    choices:
    - merged
    - replaced
    - deleted
    default: merged
  alert_actions:
    description:
    - The alert actions. Duplicate action names are not permitted. Use an empty list with C(replaced)
      to disable all actions.
    type: list
    elements: dict
    suboptions:
      type:
        description:
        - The alert action type.
        type: str
        required: true
        choices:
        - email
        - webhook
        - script
        - custom
      enabled:
        description:
        - Whether the action is enabled. Defaults to true for supplied actions.
        type: bool
      to:
        description:
        - The email recipients. Instance SMTP configuration must already exist.
        type: list
        elements: str
      subject:
        description:
        - The email subject. Splunk tokens are supported.
        type: str
      message:
        description:
        - The email message for alerts.
        type: str
      report_message:
        description:
        - The email message for scheduled reports.
        type: str
      include_results:
        description:
        - Whether the email includes search results.
        type: bool
      url:
        description:
        - The webhook URL. The native webhook sends a fixed payload. The URL must satisfy the instance
          allow list. Returned URLs are masked.
        type: str
      filename:
        description:
        - The script filename on the Splunk server. The script action is deprecated by Splunk. Use
          an installed custom action where possible.
        type: str
      name:
        description:
        - The installed custom action name. Required for C(custom).
        type: str
      parameters:
        description:
        - Custom action parameters relative to C(action.<name>.), such as C(param.message).
        - Values must be strings, numbers, or booleans. Returned values are masked.
        - Parameters merge with stored values for both C(merged) and C(replaced).
        - Omitted parameters remain unchanged because the installed action defines its defaults.
        - To clear a parameter, supply an empty string if the installed action supports empty values.
        type: dict
author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = r"""
- name: Create a saved search
  splunk.es.splunk_saved_search:
    name: ansible-report
    search: "| makeresults"
    permissions:
      owner: admin
    schedule:
      is_scheduled: true
      cron_schedule: "*/5 * * * *"
    dispatch:
      earliest_time: "-1h"
      latest_time: now
    alert_condition:
      alert_type: number_of_events
      alert_comparator: greater_than
      alert_threshold: "0"

- name: Delete a saved search
  splunk.es.splunk_saved_search:
    name: ansible-report
    lookup_owner: admin
    state: deleted
"""

RETURN = r"""
saved_search:
  description: The saved search configuration before and after the operation. Sensitive
    action values are masked.
  type: dict
  returned: success
  contains:
    before:
      description: The previous configuration, or null for a new search.
      type: dict
    after:
      description: The resulting configuration, or null after deletion.
      type: dict
"""
