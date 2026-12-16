.. _splunk.es.splunk_response_plan_execution_info_module:


*********************************************
splunk.es.splunk_response_plan_execution_info
*********************************************

**Gather information about applied response plans on an investigation**


Version added: 5.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------
- This module retrieves information about response plans applied to a Splunk Enterprise Security investigation.
- Returns the complete structure of applied response plans including phases and task statuses.
- Use this module to query the current state of response plan execution without making changes.




Parameters
----------

.. raw:: html

    <table  border=0 cellpadding=0 class="documentation-table">
        <tr>
            <th colspan="1">Parameter</th>
            <th>Choices/<font color="blue">Defaults</font></th>
            <th width="100%">Comments</th>
        </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-api_app"></div>
                    <b>api_app</b>
                    <a class="ansibleOptionLink" href="#parameter-api_app" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <b>Default:</b><br/><div style="color: blue">"missioncontrol"</div>
                </td>
                <td>
                        <div>The app portion of the Splunk API path.</div>
                        <div>Override this if your environment uses a different app name.</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-api_namespace"></div>
                    <b>api_namespace</b>
                    <a class="ansibleOptionLink" href="#parameter-api_namespace" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <b>Default:</b><br/><div style="color: blue">"servicesNS"</div>
                </td>
                <td>
                        <div>The namespace portion of the Splunk API path.</div>
                        <div>Override this if your environment uses a different namespace.</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-api_user"></div>
                    <b>api_user</b>
                    <a class="ansibleOptionLink" href="#parameter-api_user" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <b>Default:</b><br/><div style="color: blue">"nobody"</div>
                </td>
                <td>
                        <div>The user portion of the Splunk API path.</div>
                        <div>Override this if your environment requires a different user context.</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-investigation_ref_id"></div>
                    <b>investigation_ref_id</b>
                    <a class="ansibleOptionLink" href="#parameter-investigation_ref_id" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                         / <span style="color: red">required</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>The investigation UUID to query for applied response plans.</div>
                        <div>This is the unique identifier of the investigation (incident).</div>
                </td>
            </tr>
    </table>
    <br/>




Examples
--------

.. code-block:: yaml

    - name: Get applied response plans for an investigation
      splunk.es.splunk_response_plan_execution_info:
        investigation_ref_id: "590afa9c-23d5-4377-b909-cd2cfa1bc0f1"
      register: result

    - name: Display applied response plans
      debug:
        var: result.applied_response_plans

    - name: Query with custom API path
      splunk.es.splunk_response_plan_execution_info:
        investigation_ref_id: "590afa9c-23d5-4377-b909-cd2cfa1bc0f1"
        api_namespace: "{{ es_namespace | default('servicesNS') }}"
        api_user: "{{ es_user | default('nobody') }}"
        api_app: "{{ es_app | default('missioncontrol') }}"
      register: custom_result



Return Values
-------------
Common return values are documented `here <https://docs.ansible.com/ansible/latest/reference_appendices/common_return_values.html#common-return-values>`_, the following are the fields unique to this module:

.. raw:: html

    <table border=0 cellpadding=0 class="documentation-table">
        <tr>
            <th colspan="4">Key</th>
            <th>Returned</th>
            <th width="100%">Description</th>
        </tr>
            <tr>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans"></div>
                    <b>applied_response_plans</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span>
                       / <span style="color: purple">elements=dictionary</span>
                    </div>
                </td>
                <td>always</td>
                <td>
                            <div>List of response plans applied to the investigation</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">[{&#x27;id&#x27;: &#x27;b9e54dd3-d99c-4a17-bfde-17321d973511&#x27;, &#x27;name&#x27;: &#x27;Incident Response Plan&#x27;, &#x27;description&#x27;: &#x27;Standard incident response procedure&#x27;, &#x27;source_template_id&#x27;: &#x27;77b3888b-a25e-4def-89fa-071fdcc10e47&#x27;, &#x27;phases&#x27;: [{&#x27;id&#x27;: &#x27;1ad365e7-ae1e-4023-99c1-eb58dd11b250&#x27;, &#x27;name&#x27;: &#x27;Investigation Phase&#x27;, &#x27;tasks&#x27;: [{&#x27;id&#x27;: &#x27;3226b3dc-a31b-4987-b76c-3cdb32135f37&#x27;, &#x27;name&#x27;: &#x27;Initial Triage&#x27;, &#x27;description&#x27;: &#x27;Perform initial assessment&#x27;, &#x27;status&#x27;: &#x27;started&#x27;, &#x27;owner&#x27;: &#x27;admin&#x27;, &#x27;is_note_required&#x27;: False}, {&#x27;id&#x27;: &#x27;2c73e6c5-35ec-454a-bba0-aa12a3297d56&#x27;, &#x27;name&#x27;: &#x27;Gather Evidence&#x27;, &#x27;description&#x27;: &#x27;Collect relevant logs&#x27;, &#x27;status&#x27;: &#x27;pending&#x27;, &#x27;owner&#x27;: &#x27;unassigned&#x27;, &#x27;is_note_required&#x27;: False}]}]}]</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/description"></div>
                    <b>description</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/description" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>Description of the response plan</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/id"></div>
                    <b>id</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/id" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>The unique ID of the applied response plan instance</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/name"></div>
                    <b>name</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/name" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>Name of the response plan</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases"></div>
                    <b>phases</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span>
                       / <span style="color: purple">elements=dictionary</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>List of phases in the applied response plan</div>
                    <br/>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases/id"></div>
                    <b>id</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases/id" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>The unique ID of the phase</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases/name"></div>
                    <b>name</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases/name" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>Name of the phase</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases/tasks"></div>
                    <b>tasks</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases/tasks" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span>
                       / <span style="color: purple">elements=dictionary</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>List of tasks in the phase</div>
                    <br/>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases/tasks/description"></div>
                    <b>description</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases/tasks/description" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>Description of the task</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases/tasks/id"></div>
                    <b>id</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases/tasks/id" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>The unique ID of the task</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases/tasks/is_note_required"></div>
                    <b>is_note_required</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases/tasks/is_note_required" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>Whether a note is required when completing the task</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases/tasks/name"></div>
                    <b>name</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases/tasks/name" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>Name of the task</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases/tasks/owner"></div>
                    <b>owner</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases/tasks/owner" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>Owner/assignee of the task. Use <code>admin</code> for the administrator user. Use <code>unassigned</code> when no owner is assigned.</div>
                    <br/>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/phases/tasks/status"></div>
                    <b>status</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/phases/tasks/status" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>Current status of the task. Values are <code>pending</code>, <code>started</code>, or <code>ended</code>.</div>
                    <br/>
                </td>
            </tr>


            <tr>
                    <td class="elbow-placeholder">&nbsp;</td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="return-applied_response_plans/source_template_id"></div>
                    <b>source_template_id</b>
                    <a class="ansibleOptionLink" href="#return-applied_response_plans/source_template_id" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">string</span>
                    </div>
                </td>
                <td></td>
                <td>
                            <div>The ID of the response plan template this was created from</div>
                    <br/>
                </td>
            </tr>

            <tr>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="return-changed"></div>
                    <b>changed</b>
                    <a class="ansibleOptionLink" href="#return-changed" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>always</td>
                <td>
                            <div>Always returns false as this is an info module</div>
                    <br/>
                </td>
            </tr>
    </table>
    <br/><br/>


Status
------


Authors
~~~~~~~

- Ron Gershburg (@rgershbu)
