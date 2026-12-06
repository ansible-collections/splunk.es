#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
DOCUMENTATION = """
---
module: splunk_threat_intelligence_info
short_description: Query native Splunk Enterprise Security threat intelligence sources
description:
  - Return native source configuration without changing it.
  - Filter sources by name, type, and enabled status. All supplied filters must match.
  - Return available processing status fields supplied by Splunk.
  - POST arguments are redacted because they can contain credentials.
  - This module does not query indicators or Threat Intelligence Management (Cloud).
version_added: "6.1.0"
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
    link: "https://help.splunk.com/en/splunk-enterprise-security-8/\\
      administer/8.5/threat-intelligence/add-new-threat-intelligence-sources-in-splunk-enterprise-security"
    description: Official Splunk documentation.
attributes:
  check_mode:
    support: full
    description: Predict configuration changes without applying them.

author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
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

RETURN = """
sources:
  description:
    - The supported source configurations that match the filters.
    - Returned dictionaries contain only supported fields that Splunk supplies.
    - Unavailable fields, null values, and empty optional integer settings are omitted.
    - Boolean and integer settings use their documented types. The polling interval is a string.
    - Status fields retain the types and formats supplied by Splunk.
    - Credentials are masked in returned values.
  returned: success
  type: list
  elements: dict
  contains:
    name:
      description: The source name without the C(threatlist://) prefix.
      type: str
    description:
      description:
        - The description of the source.
      type: str
      returned: when available
    url:
      description:
        - The feed URL, local file URL, or lookup URL.
        - URL passwords and sensitive query values are masked.
      type: str
      returned: when available
    type:
      description:
        - The native source type.
      type: str
      returned: when available
    disabled:
      description:
        - Whether the source is disabled.
      type: bool
      returned: when available
    interval:
      description:
        - The polling interval in seconds or a cron schedule.
      type: str
      returned: when available
    weight:
      description:
        - The source weight, from 1 through 100.
      type: int
      returned: when available
    is_threatintel:
      description:
        - Whether Splunk processes the source as threat intelligence.
      type: bool
      returned: when available
    sinkhole:
      description:
        - Whether Splunk deletes downloaded files after processing.
      type: bool
      returned: when available
    max_age:
      description:
        - The retention period as a relative time, such as C(-30d).
      type: str
      returned: when available
    file_parser:
      description:
        - The native file parser.
      type: str
      returned: when available
    post_args:
      description:
        - Space-separated POST arguments in the native format C(key="value").
        - Nonempty values are masked because POST arguments can contain credentials.
      type: str
      returned: when available
    delim_regex:
      description:
        - The regular expression that separates fields in a line.
      type: str
      returned: when available
    extract_regex:
      description:
        - The regular expression that extracts fields from a line.
      type: str
      returned: when available
    fields:
      description:
        - The native field mapping, such as C(ip:$1,description:$2).
      type: str
      returned: when available
    ignore_regex:
      description:
        - The regular expression that identifies lines to ignore.
      type: str
      returned: when available
    skip_header_lines:
      description:
        - The number of header lines to skip.
      type: int
      returned: when available
    encoding:
      description:
        - The intelligence file encoding.
      type: str
      returned: when available
    retries:
      description:
        - The maximum number of download retries.
      type: int
      returned: when available
    retry_interval:
      description:
        - The delay between download retries, in seconds.
      type: int
      returned: when available
    timeout:
      description:
        - The download timeout, in seconds.
      type: int
      returned: when available
    max_size:
      description:
        - The maximum download size, in bytes.
      type: int
      returned: when available
    initial_delay:
      description:
        - The delay before the first download, in seconds.
      type: int
      returned: when available
    user_agent:
      description:
        - The HTTP user agent, in the format C(name/version).
      type: str
      returned: when available
    site_user:
      description:
        - The remote site user in Splunk Credential Management.
      type: str
      returned: when available
    site_user_realm:
      description:
        - The realm of the remote site credential.
      type: str
      returned: when available
    proxy_server:
      description:
        - The proxy hostname or IP address.
      type: str
      returned: when available
    proxy_port:
      description:
        - The proxy port.
      type: int
      returned: when available
    proxy_user:
      description:
        - The proxy user in Splunk Credential Management.
      type: str
      returned: when available
    proxy_user_realm:
      description:
        - The realm of the proxy credential.
      type: str
      returned: when available
    host:
      description:
        - The host value for input events.
      type: str
      returned: when available
    index:
      description:
        - The index for input events.
      type: str
      returned: when available
    source:
      description:
        - The source value for input events.
      type: str
      returned: when available
    sourcetype:
      description:
        - The source type for input events.
      type: str
      returned: when available
    download_status:
      description: The download status reported by Splunk.
      type: raw
      returned: when available
    status:
      description: The processing status reported by Splunk.
      type: raw
      returned: when available
    last_download:
      description: Data about the last download, as reported by Splunk.
      type: raw
      returned: when available
    last_download_time:
      description: The last download time reported by Splunk.
      type: raw
      returned: when available
    site_password:
      description: The remote site password, masked when nonempty.
      type: str
      returned: when available
    proxy_password:
      description: The proxy password, masked when nonempty.
      type: str
      returned: when available
"""
