.. _splunk.es.splunk_adaptive_response_notable_events_module:


*************************************************
splunk.es.splunk_adaptive_response_notable_events
*************************************************

**Manage Adaptive Responses notable events resource module**


Version added: 2.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------
- This module configures the notable event action on a correlation search. In Splunk Enterprise Security (ES) 8.x, this action creates a finding.


Parameters
----------

.. raw:: html

    <table  border=0 cellpadding=0 class="documentation-table">
        <tr>
            <th colspan="3">Parameter</th>
            <th>Choices/<font color="blue">Defaults</font></th>
            <th width="100%">Comments</th>
        </tr>
            <tr>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-config"></div>
                    <b>config</b>
                    <a class="ansibleOptionLink" href="#parameter-config" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">list</span>
                         / <span style="color: purple">elements=dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Configure the notable event action on a correlation search.</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/correlation_search_name"></div>
                    <b>correlation_search_name</b>
                    <a class="ansibleOptionLink" href="#parameter-config/correlation_search_name" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                         / <span style="color: red">required</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Name of correlation search to associate this notable event adaptive response with</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/default_owner"></div>
                    <b>default_owner</b>
                    <a class="ansibleOptionLink" href="#parameter-config/default_owner" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Default owner of the notable event, if unset it will default to Splunk System Defaults</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/default_status"></div>
                    <b>default_status</b>
                    <a class="ansibleOptionLink" href="#parameter-config/default_status" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <b>Choices:</b>
                        <ul style="margin: 0; padding: 0">
                                    <li>unassigned</li>
                                    <li>new</li>
                                    <li>in progress</li>
                                    <li>pending</li>
                                    <li>resolved</li>
                                    <li>closed</li>
                        </ul>
                </td>
                <td>
                        <div>Default status of the notable event, if unset it will default to Splunk System Defaults</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/description"></div>
                    <b>description</b>
                    <a class="ansibleOptionLink" href="#parameter-config/description" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Description of the notable event, this will populate the description field for the web console</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/drilldown_earliest_offset"></div>
                    <b>drilldown_earliest_offset</b>
                    <a class="ansibleOptionLink" href="#parameter-config/drilldown_earliest_offset" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <b>Default:</b><br/><div style="color: blue">"$info_min_time$"</div>
                </td>
                <td>
                        <div>Set the amount of time before the triggering event to search for related events. For example, 2h. Use &#x27;$info_min_time$&#x27; to set the drill-down time to match the earliest time of the search</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/drilldown_latest_offset"></div>
                    <b>drilldown_latest_offset</b>
                    <a class="ansibleOptionLink" href="#parameter-config/drilldown_latest_offset" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <b>Default:</b><br/><div style="color: blue">"$info_max_time$"</div>
                </td>
                <td>
                        <div>Set the amount of time after the triggering event to search for related events. For example, 1m. Use &#x27;$info_max_time$&#x27; to set the drill-down time to match the latest time of the search</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/drilldown_name"></div>
                    <b>drilldown_name</b>
                    <a class="ansibleOptionLink" href="#parameter-config/drilldown_name" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Name of the drill-down search. The name can include fields from the matching event.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/drilldown_search"></div>
                    <b>drilldown_search</b>
                    <a class="ansibleOptionLink" href="#parameter-config/drilldown_search" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Search to run from the finding. The search can include fields from the matching event.</div>
                        <div>On ES 8.3 and later, reapply the drill-down settings to convert the legacy fields to JSON in <code>drilldown_searches</code> for future findings. Custom offsets require a search.</div>
                        <div>The module manages one drill-down search per detection. It rejects changes that would overwrite multiple searches.</div>
                        <div>To check the ES version, the module needs read access to <code>/services/apps/local/SplunkEnterpriseSecuritySuite</code>.</div>
                        <div>Before ES 8.3, the module uses the legacy drill-down fields.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/extract_artifacts"></div>
                    <b>extract_artifacts</b>
                    <a class="ansibleOptionLink" href="#parameter-config/extract_artifacts" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Fields to extract from the event.</div>
                        <div>If you omit this option, <code>merged</code> keeps the existing extraction settings.</div>
                        <div>If you omit this option, <code>replaced</code> clears the extraction settings, even when the notable action is disabled.</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-config/extract_artifacts/asset"></div>
                    <b>asset</b>
                    <a class="ansibleOptionLink" href="#parameter-config/extract_artifacts/asset" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">list</span>
                         / <span style="color: purple">elements=string</span>
                    </div>
                </td>
                <td>
                        <b>Choices:</b>
                        <ul style="margin: 0; padding: 0">
                                    <li>src</li>
                                    <li>dest</li>
                                    <li>dvc</li>
                                    <li>orig_host</li>
                        </ul>
                </td>
                <td>
                        <div>Select one or more asset fields to extract.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-config/extract_artifacts/file"></div>
                    <b>file</b>
                    <a class="ansibleOptionLink" href="#parameter-config/extract_artifacts/file" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">list</span>
                         / <span style="color: purple">elements=string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>list of files to extract</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-config/extract_artifacts/identity"></div>
                    <b>identity</b>
                    <a class="ansibleOptionLink" href="#parameter-config/extract_artifacts/identity" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">list</span>
                         / <span style="color: purple">elements=string</span>
                    </div>
                </td>
                <td>
                        <b>Choices:</b>
                        <ul style="margin: 0; padding: 0">
                                    <li>user</li>
                                    <li>src_user</li>
                                    <li>src_user_id</li>
                                    <li>user_id</li>
                                    <li>src_user_role</li>
                                    <li>user_role</li>
                                    <li>vendor_account</li>
                        </ul>
                </td>
                <td>
                        <div>Select one or more identity fields to extract.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-config/extract_artifacts/url"></div>
                    <b>url</b>
                    <a class="ansibleOptionLink" href="#parameter-config/extract_artifacts/url" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">list</span>
                         / <span style="color: purple">elements=string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>list of URLs to extract</div>
                </td>
            </tr>

            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/investigation_profiles"></div>
                    <b>investigation_profiles</b>
                    <a class="ansibleOptionLink" href="#parameter-config/investigation_profiles" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">list</span>
                         / <span style="color: purple">elements=string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Investigation profile to associate the notable event with.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/name"></div>
                    <b>name</b>
                    <a class="ansibleOptionLink" href="#parameter-config/name" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Name of notable event</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/next_steps"></div>
                    <b>next_steps</b>
                    <a class="ansibleOptionLink" href="#parameter-config/next_steps" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">list</span>
                         / <span style="color: purple">elements=string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>List of adaptive responses that should be run next</div>
                        <div>Describe next steps and response actions that an analyst could take to address this threat.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/recommended_actions"></div>
                    <b>recommended_actions</b>
                    <a class="ansibleOptionLink" href="#parameter-config/recommended_actions" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">list</span>
                         / <span style="color: purple">elements=string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>List of adaptive responses that are recommended to be run next</div>
                        <div>Identifying Recommended Adaptive Responses will highlight those actions for the analyst when looking at the list of response actions available, making it easier to find them among the longer list of available actions.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/security_domain"></div>
                    <b>security_domain</b>
                    <a class="ansibleOptionLink" href="#parameter-config/security_domain" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <b>Choices:</b>
                        <ul style="margin: 0; padding: 0">
                                    <li>access</li>
                                    <li>endpoint</li>
                                    <li>network</li>
                                    <li><div style="color: blue"><b>threat</b>&nbsp;&larr;</div></li>
                                    <li>identity</li>
                                    <li>audit</li>
                        </ul>
                </td>
                <td>
                        <div>Splunk Security Domain</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-config/severity"></div>
                    <b>severity</b>
                    <a class="ansibleOptionLink" href="#parameter-config/severity" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <b>Choices:</b>
                        <ul style="margin: 0; padding: 0">
                                    <li>informational</li>
                                    <li>low</li>
                                    <li>medium</li>
                                    <li><div style="color: blue"><b>high</b>&nbsp;&larr;</div></li>
                                    <li>critical</li>
                                    <li>unknown</li>
                        </ul>
                </td>
                <td>
                        <div>Severity rating</div>
                </td>
            </tr>

            <tr>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-running_config"></div>
                    <b>running_config</b>
                    <a class="ansibleOptionLink" href="#parameter-running_config" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>The module, by default, will connect to the remote device and retrieve the current running-config to use as a base for comparing against the contents of source. There are times when it is not desirable to have the task get the current running-config for every task in a playbook.  The <em>running_config</em> argument allows the implementer to pass in the configuration to use as the base config for comparison. This value of this option should be the output received from device by executing command.</div>
                </td>
            </tr>
            <tr>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-state"></div>
                    <b>state</b>
                    <a class="ansibleOptionLink" href="#parameter-state" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <b>Choices:</b>
                        <ul style="margin: 0; padding: 0">
                                    <li><div style="color: blue"><b>merged</b>&nbsp;&larr;</div></li>
                                    <li>replaced</li>
                                    <li>deleted</li>
                                    <li>gathered</li>
                        </ul>
                </td>
                <td>
                        <div>The state the configuration should be left in</div>
                </td>
            </tr>
    </table>
    <br/>




Notes
-----

- The module does not run adaptive response actions on existing findings.


Examples
--------

.. code-block:: yaml

    - name: Configure a drill-down search for new findings
      splunk.es.splunk_adaptive_response_notable_events:
        state: merged
        config:
          - correlation_search_name: Ansible Test
            name: Failed authentication
            description: Review related authentication events.
            drilldown_name: Events for this user
            drilldown_search: 'index=authentication user="$user$"'
            drilldown_earliest_offset: $info_min_time$
            drilldown_latest_offset: $info_max_time$

    # Using gathered
    # --------------

    - name: Gather adaptive response notable events config
      splunk.es.splunk_adaptive_response_notable_events:
        config:
          - correlation_search_name: Ansible Test
          - correlation_search_name: Ansible Test 2
        state: gathered

    # RUN output:
    # -----------

    # "gathered": [
    #     {
    #         "correlation_search_name": "Ansible Test",
    #         "description": "test notable event",
    #         "drilldown_earliest_offset": "$info_min_time$",
    #         "drilldown_latest_offset": "$info_max_time$",
    #         "drilldown_name": "test_drill_name",
    #         "drilldown_search": "test_drill",
    #         "extract_artifacts": {
    #             "asset": [
    #                 "src",
    #                 "dest",
    #                 "dvc",
    #                 "orig_host"
    #             ],
    #             "identity": [
    #                 "src_user",
    #                 "user",
    #                 "src_user_id",
    #                 "src_user_role",
    #                 "user_id",
    #                 "user_role",
    #                 "vendor_account"
    #             ]
    #         },
    #         "investigation_profiles": [
    #             "test profile 1",
    #             "test profile 2",
    #             "test profile 3"
    #         ],
    #         "next_steps": [
    #             "makestreams",
    #             "nbtstat",
    #             "nslookup"
    #         ],
    #         "name": "ansible_test_notable",
    #         "recommended_actions": [
    #             "email",
    #             "logevent",
    #             "makestreams",
    #             "nbtstat"
    #         ],
    #         "security_domain": "threat",
    #         "severity": "high"
    #     },
    #     { } # there is no configuration associated with "/var"
    # ]

    # Using merged
    # ------------

    - name: Example to add config
      splunk.es.splunk_adaptive_response_notable_events:
        config:
          - correlation_search_name: Ansible Test
            description: test notable event
            drilldown_earliest_offset: $info_min_time$
            drilldown_latest_offset: $info_max_time$
            extract_artifacts:
              asset:
                - src
                - dest
              identity:
                - src_user
                - user
                - src_user_id
            next_steps:
              - makestreams
            name: ansible_test_notable
            recommended_actions:
              - email
              - logevent
            security_domain: threat
            severity: high
        state: merged

    # RUN output:
    # -----------

    # "after": [
    #     {
    #         "correlation_search_name": "Ansible Test",
    #         "description": "test notable event",
    #         "drilldown_earliest_offset": "$info_min_time$",
    #         "drilldown_latest_offset": "$info_max_time$",
    #         "drilldown_name": "test_drill_name",
    #         "drilldown_search": "test_drill",
    #         "extract_artifacts": {
    #             "asset": [
    #                 "src",
    #                 "dest",
    #                 "dvc",
    #                 "orig_host"
    #             ],
    #             "identity": [
    #                 "src_user",
    #                 "user",
    #                 "src_user_id",
    #                 "src_user_role",
    #                 "user_id",
    #                 "user_role",
    #                 "vendor_account"
    #             ]
    #         },
    #         "investigation_profiles": [
    #             "test profile 1",
    #             "test profile 2",
    #             "test profile 3"
    #         ],
    #         "next_steps": [
    #             "makestreams",
    #             "nbtstat",
    #             "nslookup"
    #         ],
    #         "name": "ansible_test_notable",
    #         "recommended_actions": [
    #             "email",
    #             "logevent",
    #             "makestreams",
    #             "nbtstat"
    #         ],
    #         "security_domain": "threat",
    #         "severity": "high"
    #     }
    # ],
    # "before": [],

    # Using replaced
    # --------------

    - name: Example to Replace the config
      splunk.es.splunk_adaptive_response_notable_events:
        config:
          - correlation_search_name: Ansible Test
            description: test notable event
            drilldown_earliest_offset: $info_min_time$
            drilldown_latest_offset: $info_max_time$
            extract_artifacts:
              asset:
                - src
                - dest
              identity:
                - src_user
                - user
                - src_user_id
            next_steps:
              - makestreams
            name: ansible_test_notable
            recommended_actions:
              - email
              - logevent
            security_domain: threat
            severity: high
        state: replaced

    # RUN output:
    # -----------

    # "after": [
    #     {
    #         "correlation_search_name": "Ansible Test",
    #         "description": "test notable event",
    #         "drilldown_earliest_offset": "$info_min_time$",
    #         "drilldown_latest_offset": "$info_max_time$",
    #         "extract_artifacts": {
    #             "asset": [
    #                 "src",
    #                 "dest"
    #             ],
    #             "identity": [
    #                 "src_user",
    #                 "user",
    #                 "src_user_id"
    #             ]
    #         },
    #         "next_steps": [
    #             "makestreams"
    #         ],
    #         "name": "ansible_test_notable",
    #         "recommended_actions": [
    #             "email",
    #             "logevent"
    #         ],
    #         "security_domain": "threat",
    #         "severity": "high"
    #     }
    # ],
    # "before": [
    #     {
    #         "correlation_search_name": "Ansible Test",
    #         "description": "test notable event",
    #         "drilldown_earliest_offset": "$info_min_time$",
    #         "drilldown_latest_offset": "$info_max_time$",
    #         "drilldown_name": "test_drill_name",
    #         "drilldown_search": "test_drill",
    #         "extract_artifacts": {
    #             "asset": [
    #                 "src",
    #                 "dest",
    #                 "dvc",
    #                 "orig_host"
    #             ],
    #             "identity": [
    #                 "src_user",
    #                 "user",
    #                 "src_user_id",
    #                 "src_user_role",
    #                 "user_id",
    #                 "user_role",
    #                 "vendor_account"
    #             ]
    #         },
    #         "investigation_profiles": [
    #             "test profile 1",
    #             "test profile 2",
    #             "test profile 3"
    #         ],
    #         "next_steps": [
    #             "makestreams",
    #             "nbtstat",
    #             "nslookup"
    #         ],
    #         "name": "ansible_test_notable",
    #         "recommended_actions": [
    #             "email",
    #             "logevent",
    #             "makestreams",
    #             "nbtstat"
    #         ],
    #         "security_domain": "threat",
    #         "severity": "high"
    #     }
    # ],

    # USING DELETED
    # -------------

    - name: Example to remove the config
      splunk.es.splunk_adaptive_response_notable_events:
        config:
          - correlation_search_name: Ansible Test
        state: deleted

    # RUN output:
    # -----------

    # "after": [],
    # "before": [
    #     {
    #         "correlation_search_name": "Ansible Test",
    #         "description": "test notable event",
    #         "drilldown_earliest_offset": "$info_min_time$",
    #         "drilldown_latest_offset": "$info_max_time$",
    #         "drilldown_name": "test_drill_name",
    #         "drilldown_search": "test_drill",
    #         "extract_artifacts": {
    #             "asset": [
    #                 "src",
    #                 "dest",
    #                 "dvc",
    #                 "orig_host"
    #             ],
    #             "identity": [
    #                 "src_user",
    #                 "user",
    #                 "src_user_id",
    #                 "src_user_role",
    #                 "user_id",
    #                 "user_role",
    #                 "vendor_account"
    #             ]
    #         },
    #         "investigation_profiles": [
    #             "test profile 1",
    #             "test profile 2",
    #             "test profile 3"
    #         ],
    #         "next_steps": [
    #             "makestreams",
    #             "nbtstat",
    #             "nslookup"
    #         ],
    #         "name": "ansible_test_notable",
    #         "recommended_actions": [
    #             "email",
    #             "logevent",
    #             "makestreams",
    #             "nbtstat"
    #         ],
    #         "security_domain": "threat",
    #         "severity": "high"
    #     }
    # ]



Return Values
-------------
Common return values are documented `here <https://docs.ansible.com/ansible/latest/reference_appendices/common_return_values.html#common-return-values>`_, the following are the fields unique to this module:

.. raw:: html

    <table border=0 cellpadding=0 class="documentation-table">
        <tr>
            <th colspan="1">Key</th>
            <th>Returned</th>
            <th width="100%">Description</th>
        </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-after"></div>
                    <b>after</b>
                    <a class="ansibleOptionLink" href="#return-after" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span>
                    </div>
                </td>
                <td>when changed</td>
                <td>
                            <div>The configuration as structured data after module completion.</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">The configuration returned will always be in the same format of the parameters above.</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-before"></div>
                    <b>before</b>
                    <a class="ansibleOptionLink" href="#return-before" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span>
                    </div>
                </td>
                <td>always</td>
                <td>
                            <div>The configuration as structured data prior to module invocation.</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">The configuration returned will always be in the same format of the parameters above.</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-gathered"></div>
                    <b>gathered</b>
                    <a class="ansibleOptionLink" href="#return-gathered" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span> / elements=dictionary
                    </div>
                </td>
                <td>when state is <em>gathered</em></td>
                <td>
                            <div>The notable event configuration for each requested correlation search.</div>
                            <div>If a detection has multiple drill-down searches, the module omits their fields and returns a warning.</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">[{"correlation_search_name": "Ansible Test", "severity": "low", "security_domain": "access"}]</div>
                </td>
            </tr>
    </table>
    <br/><br/>


Status
------


Authors
~~~~~~~

- Ansible Security Automation Team (@pranav-bhatt) <https://github.com/ansible-security>
