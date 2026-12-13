#!/usr/bin/python
# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = """
---
module: splunk_hec_token
short_description: Manage HTTP Event Collector tokens
description:
  - Manage named HTTP Event Collector (HEC) tokens through the native Splunk management API.
  - HEC tokens authorize applications to send events to a shared HTTP receiver.
  - This module manages token configuration. It does not configure the shared HEC listener or send events.
  - Use the httpapi connection with management credentials. HEC tokens do not replace management credentials.
  - Splunk generates token values. This module does not rotate token values or use the Cloud ACS API.
  - Use M(splunk.es.splunk_hec_token_info) to query token configuration.
version_added: "6.1.0"
options:
  name:
    description:
      - The token name without the C(http://) prefix.
      - Reserved HEC endpoint names cannot be used.
    type: str
    required: true
  description:
    description:
      - The description of the token.
      - An empty string clears the description.
    type: str
  index:
    description:
      - The default event index when the sender does not specify an index.
      - The index must already exist.
    type: str
  allowed_indexes:
    description:
      - The indexes that this token permits.
      - An empty list permits any index. An omitted list preserves the existing setting.
      - List order does not affect change detection.
      - When creating a token, also specify O(index).
    type: list
    elements: str
  host:
    description:
      - The default host value for events.
    type: str
  source:
    description:
      - The default source value for events.
    type: str
  sourcetype:
    description:
      - The default source type for events.
    type: str
  use_ack:
    description:
      - Whether HEC provides indexer acknowledgment for this token.
      - Senders must supply a channel identifier when acknowledgment is enabled.
    type: bool
  disabled:
    description:
      - Whether the token is disabled.
      - Changing this setting preserves the token value.
      - A new token uses the server default when this setting is omitted.
    type: bool
  state:
    description:
      - Use C(present) to create or update the named token.
      - Updates preserve omitted settings and the token value.
      - Use C(absent) to delete the named token.
    type: str
    choices: [present, absent]
    default: present
  api_namespace:
    description:
      - The namespace portion of the management API path.
    type: str
    default: servicesNS
  api_user:
    description:
      - The user context for the management API path.
    type: str
    default: nobody
  api_app:
    description:
      - The app that owns the token configuration.
    type: str
    default: splunk_httpinput
attributes:
  check_mode:
    support: full
    description: Predict changes without changing configuration.
seealso:
  - name: Native HEC management API
    link: https://help.splunk.com/en/splunk-enterprise/get-data-in/collect-http-event-data/use-curl-to-manage-http-event-collector-tokens-events-and-services
    description: Official Splunk documentation for HEC token management.
author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Create an enabled HEC token
  splunk.es.splunk_hec_token:
    name: application_events
    index: main
    allowed_indexes:
      - main
    sourcetype: _json
    disabled: false

- name: Disable an existing token
  splunk.es.splunk_hec_token:
    name: application_events
    disabled: true

- name: Delete a token
  splunk.es.splunk_hec_token:
    name: application_events
    state: absent
"""

RETURN = """
hec_token:
  description: Token configurations before and after execution. Secrets are masked. Unavailable fields are omitted.
  returned: success
  type: dict
  contains:
    before:
      description: The previous token configuration, or null when the token was absent.
      type: dict
      contains:
        name:
          description: The bare token name.
          type: str
        description:
          description: The description of the token.
          type: str
        index:
          description: The default event index.
          type: str
        allowed_indexes:
          description: The permitted indexes. An empty list permits any index.
          type: list
          elements: str
        host:
          description: The default event host.
          type: str
        source:
          description: The default event source.
          type: str
        sourcetype:
          description: The default event source type.
          type: str
        use_ack:
          description: Whether indexer acknowledgment is enabled.
          type: bool
        disabled:
          description: Whether the token is disabled.
          type: bool
        token:
          description: The token value, masked unless secret retrieval is explicitly enabled.
          type: str
    after:
      description: The resulting configuration, or null after deletion. Check mode returns predicted supplied settings.
      type: dict
      contains:
        name:
          description: The bare token name.
          type: str
        description:
          description: The description of the token.
          type: str
        index:
          description: The default event index.
          type: str
        allowed_indexes:
          description: The permitted indexes. An empty list permits any index.
          type: list
          elements: str
        host:
          description: The default event host.
          type: str
        source:
          description: The default event source.
          type: str
        sourcetype:
          description: The default event source type.
          type: str
        use_ack:
          description: Whether indexer acknowledgment is enabled.
          type: bool
        disabled:
          description: Whether the token is disabled.
          type: bool
        token:
          description: The token value, masked unless secret retrieval is explicitly enabled.
          type: str
"""
