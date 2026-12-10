#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright 2022 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
DOCUMENTATION = """
---
module: splunk_correlation_search_info
short_description: Gather information about Splunk Enterprise Security Correlation Searches
description:
  - This module allows for querying information about Splunk Enterprise Security Correlation Searches.
  - Use this module to retrieve correlation search configurations without making changes.
  - This module uses the httpapi connection plugin and does not require local Splunk SDK.
version_added: "3.0.0"
options:
  name:
    description:
      - Name of correlation search to query.
      - If not specified, returns all correlation searches.
    required: false
    type: str

  enrich_annotations:
    description:
      - Retrieve MITRE ATT&CK technique names and tactics from the Splunk MITRE lookup.
      - Requires permission to run searches and read C(mitre_attack_lookup).
      - Runs one additional lookup search when technique IDs exist. This can increase execution time.
      - If enrichment fails, return the saved configuration with a warning and omit enrichment output.
      - Native technique names and tactic values are returned without changes.
    type: bool
    default: false

author: Ansible Security Automation Team (@ansible-security)
"""

EXAMPLES = """
- name: Query MITRE ATT&CK details
  splunk.es.splunk_correlation_search_info:
    name: "Detect Lateral Movement via SMB"
    enrich_annotations: true
  register: enriched_search

- name: Display MITRE ATT&CK details
  ansible.builtin.debug:
    var: enriched_search.mitre_attack_details

- name: Query specific correlation search by name
  splunk.es.splunk_correlation_search_info:
    name: "Brute Force Access Behavior Detected"
  register: result

- name: Display the correlation search info
  debug:
    var: result.correlation_searches

- name: Query all correlation searches
  splunk.es.splunk_correlation_search_info:
  register: all_searches

- name: Display all correlation searches
  debug:
    var: all_searches.correlation_searches

- name: Find searches containing specific keyword
  splunk.es.splunk_correlation_search_info:
  register: all_searches

- set_fact:
    filtered_searches: "{{ all_searches.correlation_searches |
                          selectattr('name', 'search', 'Brute Force') | list }}"
"""

RETURN = """
mitre_attack_details:
  description:
    - Technique details for each search, with search names as dictionary keys.
    - Each value is a list of dictionaries with C(technique_id), C(technique_name), and C(tactics).
    - Unmatched IDs have a null C(technique_name) and an empty C(tactics) list.
    - Searches without technique IDs have empty lists. A missing search returns an empty dictionary.
    - The raw C(correlation_searches) response remains unchanged.
  returned: when enrich_annotations is true and enrichment succeeds
  type: dict
  sample:
    Ansible Test Info:
      - technique_id: T1059.001
        technique_name: PowerShell
        tactics:
          - execution

correlation_searches:
  description: Information about correlation search(es)
  returned: always
  type: dict
  contains:
    entry:
      description: List of correlation search entries
      type: list
      elements: dict
  sample:
    entry:
      - name: "Brute Force Access Behavior Detected"
        content:
          description: "Detects brute force behavior"
          search: "| from datamodel:Authentication"
          disabled: 0
"""
