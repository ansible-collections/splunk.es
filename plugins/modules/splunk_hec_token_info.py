#!/usr/bin/python
# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = """
---
module: splunk_hec_token_info
short_description: Query HTTP Event Collector tokens
description:
  - Read named HTTP Event Collector (HEC) token configuration through the native Splunk management API.
  - HEC tokens authorize applications to send events to a shared HTTP receiver.
  - This module does not change configuration or return shared listener configuration.
  - Use the httpapi connection with management credentials. The Cloud ACS API is outside this module.
version_added: "6.1.0"
options:
  name:
    description:
      - The exact bare token name to query.
      - When omitted, return all visible tokens in the selected API context.
    type: str
  disabled:
    description:
      - Filter tokens by their configured disabled state.
      - This value does not describe the shared listener state or confirm successful event ingestion.
    type: bool
  include_token:
    description:
      - Whether to return token secrets.
      - Secrets are masked by default. Explicit secret retrieval suppresses normal task output.
      - Use C(no_log=true) on subsequent tasks that use these secrets.
    type: bool
    default: false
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
- name: Query all HEC tokens with secrets masked
  splunk.es.splunk_hec_token_info:
  register: hec_configuration

- name: Query a disabled token
  splunk.es.splunk_hec_token_info:
    name: application_events
    disabled: true

- name: Retrieve a token secret for an application
  splunk.es.splunk_hec_token_info:
    name: application_events
    include_token: true
  no_log: true
  register: application_token
"""

RETURN = """
tokens:
  description:
    - The module sorts matching tokens by bare name in ascending, case-sensitive order.
    - The module omits unavailable fields. A missing name returns an empty list.
  returned: success
  type: list
  elements: dict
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
