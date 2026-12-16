.. Created with antsibull-docs 2.23.0

splunk.es.splunk_saved_search module -- Manage Splunk saved searches
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

To use it in a playbook, specify: ``splunk.es.splunk_saved_search``.

New in splunk.es 6.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- A saved search stores an SPL query in a Splunk app.
- Saved searches can run on a schedule and trigger alert actions.
- This module uses the Splunk platform REST API through the HTTPAPI connection.

This module has a corresponding action plugin.







Parameters
----------

.. raw:: html

  <table style="width: 100%;">
  <thead>
    <tr>
    <th colspan="2"><p>Parameter</p></th>
    <th><p>Comments</p></th>
  </tr>
  </thead>
  <tbody>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions"></div>
      <p style="display: inline;"><strong>alert_actions</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The alert actions. Duplicate action names are not permitted. Use an empty list with <code class='docutils literal notranslate'>replaced</code> to disable all actions.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/enabled"></div>
      <p style="display: inline;"><strong>enabled</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/enabled" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether the action is enabled. Defaults to true for supplied actions.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/filename"></div>
      <p style="display: inline;"><strong>filename</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/filename" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The script filename on the Splunk server. The script action is deprecated by Splunk. Use an installed custom action where possible.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/include_results"></div>
      <p style="display: inline;"><strong>include_results</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/include_results" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether the email includes search results.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/message"></div>
      <p style="display: inline;"><strong>message</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/message" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The email message for alerts.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/name"></div>
      <p style="display: inline;"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/name" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The installed custom action name. Required for <code class='docutils literal notranslate'>custom</code>.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/parameters"></div>
      <p style="display: inline;"><strong>parameters</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/parameters" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Custom action parameters relative to <code class='docutils literal notranslate'>action.&lt;name&gt;.</code>, such as <code class='docutils literal notranslate'>param.message</code>.</p>
      <p>Values must be strings, numbers, or booleans. Returned values are masked.</p>
      <p>Parameters merge with stored values for both <code class='docutils literal notranslate'>merged</code> and <code class='docutils literal notranslate'>replaced</code>.</p>
      <p>Omitted parameters remain unchanged because the installed action defines its defaults.</p>
      <p>To clear a parameter, supply an empty string if the installed action supports empty values.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/report_message"></div>
      <p style="display: inline;"><strong>report_message</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/report_message" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The email message for scheduled reports.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/subject"></div>
      <p style="display: inline;"><strong>subject</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/subject" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The email subject. Splunk tokens are supported.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/to"></div>
      <p style="display: inline;"><strong>to</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/to" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The email recipients. Instance SMTP configuration must already exist.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/type"></div>
      <p style="display: inline;"><strong>type</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/type" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>The alert action type.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;email&#34;</code></p></li>
        <li><p><code>&#34;webhook&#34;</code></p></li>
        <li><p><code>&#34;script&#34;</code></p></li>
        <li><p><code>&#34;custom&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_actions/url"></div>
      <p style="display: inline;"><strong>url</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_actions/url" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The webhook URL. The native webhook sends a fixed payload. The URL must satisfy the instance allow list. Returned URLs are masked.</p>
    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_condition"></div>
      <p style="display: inline;"><strong>alert_condition</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_condition" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The conditions that trigger alert actions.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_condition/alert_comparator"></div>
      <p style="display: inline;"><strong>alert_comparator</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_condition/alert_comparator" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The comparison applied to the threshold.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;greater_than&#34;</code></p></li>
        <li><p><code>&#34;less_than&#34;</code></p></li>
        <li><p><code>&#34;equal_to&#34;</code></p></li>
        <li><p><code>&#34;drops_by&#34;</code></p></li>
        <li><p><code>&#34;rises_by&#34;</code></p></li>
        <li><p><code>&#34;drops_by_perc&#34;</code></p></li>
        <li><p><code>&#34;rises_by_perc&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_condition/alert_threshold"></div>
      <p style="display: inline;"><strong>alert_threshold</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_condition/alert_threshold" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The integer or percentage threshold, such as <code class='docutils literal notranslate'>5</code> or <code class='docutils literal notranslate'>90%</code>.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_condition/alert_type"></div>
      <p style="display: inline;"><strong>alert_type</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_condition/alert_type" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The result count type, or <code class='docutils literal notranslate'>custom</code> for a conditional SPL query.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;always&#34;</code></p></li>
        <li><p><code>&#34;number_of_events&#34;</code></p></li>
        <li><p><code>&#34;number_of_hosts&#34;</code></p></li>
        <li><p><code>&#34;number_of_sources&#34;</code></p></li>
        <li><p><code>&#34;custom&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-alert_condition/condition"></div>
      <p style="display: inline;"><strong>condition</strong></p>
      <a class="ansibleOptionLink" href="#parameter-alert_condition/condition" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The conditional SPL query evaluated against the search results. Required when the effective alert type is <code class='docutils literal notranslate'>custom</code>.</p>
    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-app_context"></div>
      <p style="display: inline;"><strong>app_context</strong></p>
      <a class="ansibleOptionLink" href="#parameter-app_context" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The app that contains the saved search. Wildcards are not permitted for writes.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">&#34;search&#34;</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-description"></div>
      <p style="display: inline;"><strong>description</strong></p>
      <a class="ansibleOptionLink" href="#parameter-description" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The saved search description. An empty string clears the description.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-disabled"></div>
      <p style="display: inline;"><strong>disabled</strong></p>
      <a class="ansibleOptionLink" href="#parameter-disabled" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether the saved search is disabled.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-dispatch"></div>
      <p style="display: inline;"><strong>dispatch</strong></p>
      <a class="ansibleOptionLink" href="#parameter-dispatch" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The search time range.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-dispatch/earliest_time"></div>
      <p style="display: inline;"><strong>earliest_time</strong></p>
      <a class="ansibleOptionLink" href="#parameter-dispatch/earliest_time" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The earliest search time, such as <code class='docutils literal notranslate'>-1h</code>.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-dispatch/latest_time"></div>
      <p style="display: inline;"><strong>latest_time</strong></p>
      <a class="ansibleOptionLink" href="#parameter-dispatch/latest_time" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The latest search time, such as <code class='docutils literal notranslate'>now</code>.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-dispatch/time_format"></div>
      <p style="display: inline;"><strong>time_format</strong></p>
      <a class="ansibleOptionLink" href="#parameter-dispatch/time_format" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The format used to interpret absolute search times.</p>
    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-lookup_owner"></div>
      <p style="display: inline;"><strong>lookup_owner</strong></p>
      <a class="ansibleOptionLink" href="#parameter-lookup_owner" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The current owner used to select a search. Supply this value when owners have duplicate names.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-name"></div>
      <p style="display: inline;"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#parameter-name" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>The saved search name.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-permissions"></div>
      <p style="display: inline;"><strong>permissions</strong></p>
      <a class="ansibleOptionLink" href="#parameter-permissions" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The access control settings.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-permissions/owner"></div>
      <p style="display: inline;"><strong>owner</strong></p>
      <a class="ansibleOptionLink" href="#parameter-permissions/owner" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The desired owner. Required for creation. Changing this value can require administrator privileges.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-permissions/read_roles"></div>
      <p style="display: inline;"><strong>read_roles</strong></p>
      <a class="ansibleOptionLink" href="#parameter-permissions/read_roles" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The roles with read access. An empty list removes explicit read roles.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-permissions/sharing"></div>
      <p style="display: inline;"><strong>sharing</strong></p>
      <a class="ansibleOptionLink" href="#parameter-permissions/sharing" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The visibility of the saved search.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;user&#34;</code></p></li>
        <li><p><code>&#34;app&#34;</code></p></li>
        <li><p><code>&#34;global&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-permissions/write_roles"></div>
      <p style="display: inline;"><strong>write_roles</strong></p>
      <a class="ansibleOptionLink" href="#parameter-permissions/write_roles" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The roles with write access. An empty list removes explicit write roles.</p>
    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-schedule"></div>
      <p style="display: inline;"><strong>schedule</strong></p>
      <a class="ansibleOptionLink" href="#parameter-schedule" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The schedule settings.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-schedule/cron_schedule"></div>
      <p style="display: inline;"><strong>cron_schedule</strong></p>
      <a class="ansibleOptionLink" href="#parameter-schedule/cron_schedule" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Supply a nonempty cron expression when you enable scheduling.</p>
      <p>With <code class='docutils literal notranslate'>merged</code>, you can use the existing expression.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-schedule/is_scheduled"></div>
      <p style="display: inline;"><strong>is_scheduled</strong></p>
      <a class="ansibleOptionLink" href="#parameter-schedule/is_scheduled" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether Splunk runs the search on a schedule.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-schedule/run_on_startup"></div>
      <p style="display: inline;"><strong>run_on_startup</strong></p>
      <a class="ansibleOptionLink" href="#parameter-schedule/run_on_startup" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether Splunk runs the search after a restart.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-search"></div>
      <p style="display: inline;"><strong>search</strong></p>
      <a class="ansibleOptionLink" href="#parameter-search" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The SPL query. Required for creation and replacement.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-state"></div>
      <p style="display: inline;"><strong>state</strong></p>
      <a class="ansibleOptionLink" href="#parameter-state" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Use <code class='docutils literal notranslate'>merged</code> to change supplied settings.</p>
      <p>Use <code class='docutils literal notranslate'>replaced</code> to reset omitted supported settings and disable omitted actions.</p>
      <p>Custom action parameters merge in both states. Omitted custom parameters remain unchanged.</p>
      <p>Permissions and alert tracking remain unchanged unless supplied.</p>
      <p>Use <code class='docutils literal notranslate'>deleted</code> to remove the search.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>&#34;merged&#34;</b></code> <span style="color: blue;">← (default)</span></p></li>
        <li><p><code>&#34;replaced&#34;</code></p></li>
        <li><p><code>&#34;deleted&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-throttle"></div>
      <p style="display: inline;"><strong>throttle</strong></p>
      <a class="ansibleOptionLink" href="#parameter-throttle" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The alert suppression settings.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-throttle/enabled"></div>
      <p style="display: inline;"><strong>enabled</strong></p>
      <a class="ansibleOptionLink" href="#parameter-throttle/enabled" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether Splunk suppresses repeated alerts.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-throttle/fields"></div>
      <p style="display: inline;"><strong>fields</strong></p>
      <a class="ansibleOptionLink" href="#parameter-throttle/fields" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The fields that identify repeated results for per-result suppression.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-throttle/period"></div>
      <p style="display: inline;"><strong>period</strong></p>
      <a class="ansibleOptionLink" href="#parameter-throttle/period" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The suppression duration, such as <code class='docutils literal notranslate'>5m</code>.</p>
    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-track"></div>
      <p style="display: inline;"><strong>track</strong></p>
      <a class="ansibleOptionLink" href="#parameter-track" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether Splunk records triggered alerts.</p>
      <p>If you omit this option, Splunk uses its default on creation. Updates and replacements preserve the existing setting.</p>
      <p>Splunk defaults to <code class='docutils literal notranslate'>auto</code>, which uses the tracking settings of the alert actions.</p>
      <p>An explicit value requires read access to <code class='docutils literal notranslate'>configs/conf-savedsearches</code> for the search. The saved search endpoint can report <code class='docutils literal notranslate'>false</code> for both <code class='docutils literal notranslate'>auto</code> and disabled tracking.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-trigger_mode"></div>
      <p style="display: inline;"><strong>trigger_mode</strong></p>
      <a class="ansibleOptionLink" href="#parameter-trigger_mode" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Run actions once for all results or separately for each result.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;once&#34;</code></p></li>
        <li><p><code>&#34;per_result&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  </tbody>
  </table>






Examples
--------

.. code-block:: yaml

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




Return Values
-------------
The following are the fields unique to this module:

.. raw:: html

  <table style="width: 100%;">
  <thead>
    <tr>
    <th colspan="2"><p>Key</p></th>
    <th><p>Description</p></th>
  </tr>
  </thead>
  <tbody>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-saved_search"></div>
      <p style="display: inline;"><strong>saved_search</strong></p>
      <a class="ansibleOptionLink" href="#return-saved_search" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The saved search configuration before and after the operation. Sensitive action values are masked.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-saved_search/after"></div>
      <p style="display: inline;"><strong>after</strong></p>
      <a class="ansibleOptionLink" href="#return-saved_search/after" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The resulting configuration, or null after deletion.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-saved_search/before"></div>
      <p style="display: inline;"><strong>before</strong></p>
      <a class="ansibleOptionLink" href="#return-saved_search/before" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The previous configuration, or null for a new search.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>

  </tbody>
  </table>




Authors
~~~~~~~

- Ron Gershburg (@rgershbu)


Collection links
~~~~~~~~~~~~~~~~

* `Issue Tracker <https://github.com/ansible\-collections/splunk.es/issues>`__
* `Repository (Sources) <https://github.com/ansible\-collections/splunk.es>`__
