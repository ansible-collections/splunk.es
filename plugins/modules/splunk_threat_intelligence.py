#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
DOCUMENTATION = """
---
module: splunk_threat_intelligence
short_description: Manage native Splunk Enterprise Security threat intelligence sources
description:
  - Manage native source configuration through the httpapi connection.
  - Use C(ansible_connection=httpapi) and C(ansible_network_os=splunk.es.splunk).
  - Support URL feeds, TAXII 1, TAXII 2, STIX, OpenIOC, CSV, local files, and lookup sources.
  - Event-based sources use lookups populated by existing searches.
  - Updates preserve unspecified source properties. Explicit empty strings clear string settings.
  - For creation, provide a URL and a type. Other omitted settings use Splunk defaults.
  - Polling and indicator processing occur separately from source configuration.
  - This module does not upload files, edit lookup contents, or manage individual indicators.
  - Global proxy and parser settings are outside this module.
  - This module does not manage Threat Intelligence Management (Cloud).
  - Use M(splunk.es.splunk_threat_intelligence_info) to query source configuration.
version_added: "6.1.0"
options:
  name:
    description:
      - The source name, without the C(threatlist://) prefix.
      - Use only letters, numbers, hyphens, and underscores.
    type: str
    required: true
  description:
    description:
      - The description of the source.
    type: str
  url:
    description:
      - The feed URL, local file URL, or lookup URL.
      - Use C(lookup://definition_name) for an existing lookup.
      - Local files and lookup definitions must already exist.
    type: str
  type:
    description:
      - The native source type.
      - Use C(threatlist) for ordinary threat feeds, C(taxii) for TAXII 1, or C(taxii2) for TAXII 2.
      - Custom type values are also accepted.
      - TAXII sources ignore line parsing options.
    type: str
  disabled:
    description:
      - Whether the source is disabled.
      - For a new source, this setting is applied with a separate request after creation.
    type: bool
  interval:
    description:
      - The polling interval in seconds or a cron schedule.
      - Splunk supplies the default when the source is created.
    type: str
  weight:
    description:
      - The source weight, from 1 through 100.
      - Higher weights increase risk scores for matching indicators.
    type: int
  is_threatintel:
    description:
      - Whether Splunk processes the source as threat intelligence.
      - Set this to false for generic intelligence.
    type: bool
  sinkhole:
    description:
      - Whether Splunk deletes downloaded files after processing.
      - Splunk does not apply this setting to local files or lookup sources.
    type: bool
  max_age:
    description:
      - The retention period as a relative time, such as C(-30d).
      - Retention also depends on source processing.
      - TAXII feeds do not use this setting.
    type: str
  file_parser:
    description:
      - The native file parser.
      - Documented values include C(auto), C(line), C(ioc), C(stix), C(stix 2), and C(stix_taxii).
      - CSV uses line parsing. OpenIOC uses IOC parsing.
      - Splunk validates parser values for the installed ES version.
    type: str
  post_args:
    description:
      - Space-separated POST arguments in the native format C(key="value").
      - TAXII 1 supports C(collection), C(earliest), C(taxii_username), C(taxii_password), and C(taxii_username_realm).
      - TAXII 1 and TAXII 2 support C(earliest), C(cert_file), and C(key_file).
      - Certificate and key files must already exist in the source app.
      - Other feeds can use credential references such as C(key=$user:username,realm:realm$).
      - This value is redacted from results because it can contain credentials.
    type: str
  delim_regex:
    description:
      - The regular expression that separates fields in a line.
      - For line parsing, use this option or O(extract_regex).
      - Set this to an empty string when switching to extraction.
    type: str
  extract_regex:
    description:
      - The regular expression that extracts fields from a line.
      - For line parsing, use this option or O(delim_regex).
      - Set this to an empty string when switching to delimiters.
    type: str
  fields:
    description:
      - The native field mapping, such as C(ip:$1,description:$2).
      - This setting maps source columns to indicator fields.
      - Include a description in line-based threat intelligence mappings.
    type: str
  ignore_regex:
    description:
      - The regular expression that identifies lines to ignore.
    type: str
  skip_header_lines:
    description:
      - The number of header lines to skip.
    type: int
  encoding:
    description:
      - The intelligence file encoding.
      - Use this option when the source encoding is not ASCII or UTF-8.
    type: str
  retries:
    description:
      - The maximum number of download retries.
    type: int
  retry_interval:
    description:
      - The delay between download retries, in seconds.
    type: int
  timeout:
    description:
      - The download timeout, in seconds.
    type: int
  max_size:
    description:
      - The maximum download size, in bytes.
    type: int
  initial_delay:
    description:
      - The delay before the first download, in seconds.
    type: int
  user_agent:
    description:
      - The HTTP user agent, in the format C(name/version).
      - TAXII feeds do not use this setting.
    type: str
  site_user:
    description:
      - The remote site user in Splunk Credential Management.
    type: str
  site_user_realm:
    description:
      - The realm of the remote site credential.
    type: str
  proxy_server:
    description:
      - The proxy hostname or IP address.
      - Do not include a URL scheme.
    type: str
  proxy_port:
    description:
      - The proxy port.
    type: int
  proxy_user:
    description:
      - The proxy user in Splunk Credential Management.
      - TAXII feeds do not support authenticated proxies.
    type: str
  proxy_user_realm:
    description:
      - The realm of the proxy credential.
    type: str
  host:
    description:
      - The host value for input events.
    type: str
  index:
    description:
      - The index for input events.
    type: str
  source:
    description:
      - The source value for input events.
    type: str
  sourcetype:
    description:
      - The source type for input events.
    type: str
  state:
    description:
      - Use C(present) to create or update the source.
      - Use C(absent) to delete the source configuration.
      - Source deletion does not delete stored indicators.
    type: str
    choices:
      - present
      - absent
    default: present
  api_app:
    description:
      - The app that owns the source configuration.
      - Set this option to manage sources in another app.
    type: str
    default: SA-ThreatIntelligence
seealso:
  - name: Configure native threat intelligence sources
    link: "https://help.splunk.com/en/splunk-enterprise-security-8/\\
      administer/8.5/threat-intelligence/add-new-threat-intelligence-sources-in-splunk-enterprise-security"
    description: Official Splunk documentation.
  - name: Source retention rules
    link: "https://help.splunk.com/en/splunk-enterprise-security-8/\\
      administer/8.5/threat-intelligence/modify-existing-intelligence-sources-in-splunk-enterprise-security"
    description: Official Splunk documentation.
  - name: Threat Intelligence framework
    link: https://dev.splunk.com/enterprise/docs/devtools/enterprisesecurity/threatintelligenceframework/
    description: Official Splunk documentation.
attributes:
  check_mode:
    support: full
    description: Predict configuration changes without applying them.

author: Ron Gershburg (@rgershbu)
"""

EXAMPLES = """
- name: Configure a CSV feed
  splunk.es.splunk_threat_intelligence:
    name: company_feed
    type: threatlist
    url: https://intel.example.com/feed.csv
    file_parser: line
    delim_regex: ','
    fields: ip:$1,description:$2
    skip_header_lines: 1
    interval: '3600'
    weight: 60
    is_threatintel: true
    disabled: false

- name: Configure TAXII 1 with existing credentials and certificate files
  splunk.es.splunk_threat_intelligence:
    name: taxii_feed
    type: taxii
    url: https://intel.example.com/taxii
    post_args: 'collection="company" earliest="-1y" taxii_username="feed_user" taxii_username_realm="feeds" cert_file="client.crt" key_file="client.key"'
    interval: '43200'

- name: Configure a TAXII 2 collection
  splunk.es.splunk_threat_intelligence:
    name: taxii2_feed
    type: taxii2
    url: https://intel.example.com/taxii2/root/collections/company/
    site_user: feed_user
    site_user_realm: feeds
    post_args: 'earliest="-1y"'

- name: Configure a STIX feed
  splunk.es.splunk_threat_intelligence:
    name: stix_feed
    type: threatlist
    url: https://intel.example.com/feed.xml
    file_parser: stix

- name: Configure an OpenIOC feed
  splunk.es.splunk_threat_intelligence:
    name: openioc_feed
    type: threatlist
    url: https://intel.example.com/feed.ioc
    file_parser: ioc

- name: Configure an existing local file
  splunk.es.splunk_threat_intelligence:
    name: local_feed
    type: threatlist
    url: file:///opt/splunk/etc/apps/SA-ThreatIntelligence/lookups/company.csv
    file_parser: line
    delim_regex: ','
    fields: ip:$1,description:$2

- name: Configure an existing lookup populated by a search
  splunk.es.splunk_threat_intelligence:
    name: event_feed
    type: threatlist
    url: lookup://local_ip_intel
    file_parser: line
    delim_regex: ','
    fields: description:$1,ip:$2,weight:$3

- name: Change the weight without changing other settings
  splunk.es.splunk_threat_intelligence:
    name: company_feed
    weight: 80

- name: Delete a source configuration
  splunk.es.splunk_threat_intelligence:
    name: company_feed
    state: absent
"""

RETURN = """
threat_intelligence:
  description:
    - The source configuration before and after execution. Credentials are masked in returned values.
    - Both dictionaries use the C(sources) return schema documented by M(splunk.es.splunk_threat_intelligence_info).
    - Unavailable fields, null values, and empty optional integer settings are omitted from each dictionary.
  returned: success
  type: dict
  contains:
    before:
      description:
        - The previous source configuration, with the documented source keys and normalized value types.
        - This value is null when the source did not exist.
      type: dict
    after:
      description:
        - The resulting source configuration, with the documented source keys and normalized value types.
        - This value is null after deletion or when an absent source remains absent.
        - In check mode, this dictionary contains the predicted configuration and the fields known before execution.
        - For creation in check mode, Splunk defaults are unavailable and only supplied source settings are returned.
      type: dict
"""
