.. Created with antsibull-docs 2.23.0

splunk.es.splunk_dashboard module -- Manage Splunk dashboards and role permissions
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

To use it in a playbook, specify: ``splunk.es.splunk_dashboard``.

New in splunk.es 6.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Create, update, or delete one SimpleXML or Dashboard Studio dashboard through the Splunk HTTPAPI connection.
- Supply only the settings to change. A definition replaces the complete dashboard content.
- Use \ `splunk.es.splunk\_dashboard\_info <splunk.es.splunk_dashboard_info_module.rst>`__ to read dashboards, including legacy views.
- Splunk saves the definition and permissions separately. If a permission change fails, the definition can already have changed.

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
      <div class="ansibleOptionAnchor" id="parameter-app_context"></div>
      <p style="display: inline;"><strong>app_context</strong></p>
      <a class="ansibleOptionLink" href="#parameter-app_context" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The app that owns the dashboard.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">&#34;search&#34;</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-dashboard_type"></div>
      <p style="display: inline;"><strong>dashboard_type</strong></p>
      <a class="ansibleOptionLink" href="#parameter-dashboard_type" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The dashboard format. The module detects the format from the definition if you omit this option.</p>
      <p>Updates must use the existing dashboard format.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;simplexml&#34;</code></p></li>
        <li><p><code>&#34;dashboard_studio&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-definition"></div>
      <p style="display: inline;"><strong>definition</strong></p>
      <a class="ansibleOptionLink" href="#parameter-definition" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">any</span>
      </p>
    </td>
    <td valign="top">
      <p>A complete SimpleXML dashboard or form, a Dashboard Studio JSON string, or a Studio dictionary.</p>
      <p>Creation requires a definition. For a file on the controller, use the <a href='https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/file_lookup.html' class='module'>ansible.builtin.file</a> lookup.</p>
      <p>Supply a <code class='docutils literal notranslate'>layout</code> dictionary in the Studio definition. The module adds the XML that Splunk requires.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-label"></div>
      <p style="display: inline;"><strong>label</strong></p>
      <a class="ansibleOptionLink" href="#parameter-label" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The dashboard title. This value overrides the title in the definition.</p>
      <p>If the definition omits the title, the module retains the current title or uses the new dashboard ID.</p>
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
      <p>The dashboard ID in Splunk. This ID is independent of the display title.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-owner"></div>
      <p style="display: inline;"><strong>owner</strong></p>
      <a class="ansibleOptionLink" href="#parameter-owner" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Select the current owner. Supply the owner if the same app and ID match several dashboards.</p>
      <p>New dashboards use the authenticated user by default. This option does not transfer ownership.</p>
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
      <p>Set access to the dashboard. Omitted settings retain their current values.</p>
      <p>Role lists apply to <code class='docutils literal notranslate'>app</code> and <code class='docutils literal notranslate'>global</code> sharing. Private dashboards have no role grants.</p>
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
      <p>Roles that can read a shared dashboard. An empty list clears explicit read access.</p>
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
      <p>Set the sharing scope. New dashboards are private by default.</p>
      <p>Use <code class='docutils literal notranslate'>user</code> for private dashboards, <code class='docutils literal notranslate'>app</code> for one app, or <code class='docutils literal notranslate'>global</code> for all apps.</p>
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
      <p>Roles that can change a shared dashboard. An empty list clears explicit write access.</p>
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
      <p>Use <code class='docutils literal notranslate'>present</code> to create or update a dashboard. Use <code class='docutils literal notranslate'>absent</code> to remove it.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>&#34;present&#34;</b></code> <span style="color: blue;">← (default)</span></p></li>
        <li><p><code>&#34;absent&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  </tbody>
  </table>




Attributes
----------

.. list-table::
  :widths: auto
  :header-rows: 1

  * - Attribute
    - Support
    - Description

  * - .. _ansible_collections.splunk.es.splunk_dashboard_module__attribute-check_mode:

      **check_mode**

    - Support: full



    -
      Predict changes without writing to Splunk.






Examples
--------

.. code-block:: yaml

    - name: Deploy a dashboard with a search panel
      splunk.es.splunk_dashboard:
        name: event_count
        definition: |
          <dashboard version="1.1">
            <label>Event count</label>
            <row><panel><single><search>
              <query>index=_internal earliest=-1h | stats count</query>
            </search></single></panel></row>
          </dashboard>

    - name: Deploy a Dashboard Studio definition from a file
      splunk.es.splunk_dashboard:
        name: authentication_overview
        app_context: SplunkEnterpriseSecuritySuite
        dashboard_type: dashboard_studio
        definition: "{{ lookup('ansible.builtin.file', 'authentication.json') }}"

    - name: Share the existing dashboard with the app
      splunk.es.splunk_dashboard:
        name: event_count
        permissions:
          sharing: app
          read_roles: ['*']
          write_roles: [admin]

    - name: Delete the dashboard
      splunk.es.splunk_dashboard:
        name: event_count
        state: absent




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
      <div class="ansibleOptionAnchor" id="return-changed"></div>
      <p style="display: inline;"><strong>changed</strong></p>
      <a class="ansibleOptionLink" href="#return-changed" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether the dashboard requires a change.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> always</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboard"></div>
      <p style="display: inline;"><strong>dashboard</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboard" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Dashboard settings in the format that <a href='splunk.es.splunk_dashboard_info_module.rst' class='module'>splunk.es.splunk_dashboard_info</a> returns.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboard/after"></div>
      <p style="display: inline;"><strong>after</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboard/after" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The resulting dashboard or null after deletion. Check mode returns the predicted settings.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboard/before"></div>
      <p style="display: inline;"><strong>before</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboard/before" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The previous dashboard or null if it did not exist.</p>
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
