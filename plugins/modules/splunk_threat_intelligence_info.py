#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = r"""
---
module: splunk_threat_intelligence_info
short_description: Query native Splunk Enterprise Security threat intelligence sources
description:
- Return native source configuration without changing it.
- Filter sources by name, type, and enabled status. All supplied filters must match.
- Return available processing status fields supplied by Splunk.
- POST arguments are redacted because they can contain credentials.
- This module does not query indicators or Threat Intelligence Management (Cloud).
version_added: 6.1.0
author: Ron Gershburg (@rgershbu)
options:
  name:
    description:
    - The exact source name to select.
    type: str
  type:
    description:
    - The exact native source type to select.
    type: str
  disabled:
    description:
    - Select disabled sources when true or enabled sources when false.
    type: bool
  api_app:
    description:
    - The app that owns the source configuration.
    type: str
    default: SA-ThreatIntelligence
seealso:
- name: Configure native threat intelligence sources
  link: "https://help.splunk.com/en/splunk-enterprise-security-8/\
    administer/8.5/threat-intelligence/add-new-threat-intelligence-sources-in-splunk-enterprise-security"
  description: Official Splunk documentation.
attributes:
  check_mode:
    support: full
    description: Predict configuration changes without applying them.
  diff_mode:
    support: none
    description: Return before and after values in the module result.
"""

EXAMPLES = r"""
- name: Query all sources in the native TI app
  splunk.es.splunk_threat_intelligence_info:

- name: Query enabled TAXII sources
  splunk.es.splunk_threat_intelligence_info:
    type: taxii
    disabled: false

- name: Query one source in another app
  splunk.es.splunk_threat_intelligence_info:
    name: company_feed
    api_app: DA-ESS-ThreatIntelligence
"""

RETURN = r"""
sources:
  description: The matching source configurations. POST arguments are redacted.
  returned: success
  type: list
  elements: dict
  contains:
    name:
      description: The source name.
      type: str
    url:
      description: The source URL.
      type: str
    type:
      description: The native source type.
      type: str
    disabled:
      description: Whether the source is disabled.
      type: bool
    download_status:
      description: The download status, when Splunk supplies it.
      type: str
"""
