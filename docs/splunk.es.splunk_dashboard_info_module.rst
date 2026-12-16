.. Created with antsibull-docs 2.23.0

splunk.es.splunk_dashboard_info module -- Read Splunk dashboards, definitions, and permissions
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

To use it in a playbook, specify: ``splunk.es.splunk_dashboard_info``.

New in splunk.es 6.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Read all accessible dashboards that match every supplied filter through the Splunk HTTPAPI connection.
- The module skips each unreadable dashboard definition and issues a warning. This also applies to exact ID queries.
- Include legacy dashboards for inspection. \ `splunk.es.splunk\_dashboard <splunk.es.splunk_dashboard_module.rst>`__ manages SimpleXML and Dashboard Studio dashboards.

This module has a corresponding action plugin.







Parameters
----------

.. raw:: html

  <table style="width: 100%;">
  <thead>
    <tr>
    <th><p>Parameter</p></th>
    <th><p>Comments</p></th>
  </tr>
  </thead>
  <tbody>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-app_context"></div>
      <p style="display: inline;"><strong>app_context</strong></p>
      <a class="ansibleOptionLink" href="#parameter-app_context" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The exact name of the app that owns the dashboards. Omit this option to query all accessible apps.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-label"></div>
      <p style="display: inline;"><strong>label</strong></p>
      <a class="ansibleOptionLink" href="#parameter-label" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The exact dashboard title.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-name"></div>
      <p style="display: inline;"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#parameter-name" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The exact dashboard ID. Mutually exclusive with <code class="ansible-option literal notranslate"><strong><a class="reference internal" href="#parameter-name_pattern"><span class="std std-ref"><span class="pre">name_pattern</span></span></a></strong></code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-name_pattern"></div>
      <p style="display: inline;"><strong>name_pattern</strong></p>
      <a class="ansibleOptionLink" href="#parameter-name_pattern" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>A case-sensitive shell wildcard pattern for dashboard IDs. Mutually exclusive with <code class="ansible-option literal notranslate"><strong><a class="reference internal" href="#parameter-name"><span class="std std-ref"><span class="pre">name</span></span></a></strong></code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-owner"></div>
      <p style="display: inline;"><strong>owner</strong></p>
      <a class="ansibleOptionLink" href="#parameter-owner" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The exact dashboard owner. Omit this option to query all accessible owners.</p>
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

  * - .. _ansible_collections.splunk.es.splunk_dashboard_info_module__attribute-check_mode:

      **check_mode**

    - Support: full



    -
      Return the same dashboards in check mode.






Examples
--------

.. code-block:: yaml

    - name: List Enterprise Security dashboards
      splunk.es.splunk_dashboard_info:
        app_context: SplunkEnterpriseSecuritySuite
      register: es_dashboards

    - name: Find authentication dashboards by ID
      splunk.es.splunk_dashboard_info:
        name_pattern: "authentication_*"
        app_context: search

    - name: Read one dashboard and its permissions
      splunk.es.splunk_dashboard_info:
        name: event_count
        app_context: search
      register: dashboard_info




Return Values
-------------
The following are the fields unique to this module:

.. raw:: html

  <table style="width: 100%;">
  <thead>
    <tr>
    <th colspan="3"><p>Key</p></th>
    <th><p>Description</p></th>
  </tr>
  </thead>
  <tbody>
  <tr>
    <td colspan="3" valign="top">
      <div class="ansibleOptionAnchor" id="return-changed"></div>
      <p style="display: inline;"><strong>changed</strong></p>
      <a class="ansibleOptionLink" href="#return-changed" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Always false.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> always</p>
    </td>
  </tr>
  <tr>
    <td colspan="3" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards"></div>
      <p style="display: inline;"><strong>dashboards</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The module sorts readable dashboards by app, owner, and dashboard ID.</p>
      <p>An empty list means that no dashboards matched or that the module could not read any matching definitions.</p>
      <p>Check the warnings for skipped dashboards.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/app_context"></div>
      <p style="display: inline;"><strong>app_context</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/app_context" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The app that owns the dashboard.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/dashboard_type"></div>
      <p style="display: inline;"><strong>dashboard_type</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/dashboard_type" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The format, <code class='docutils literal notranslate'>simplexml</code>, <code class='docutils literal notranslate'>dashboard_studio</code>, or <code class='docutils literal notranslate'>legacy</code>.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/definition"></div>
      <p style="display: inline;"><strong>definition</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/definition" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The Studio JSON text or the original XML for SimpleXML and legacy dashboards.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/disabled"></div>
      <p style="display: inline;"><strong>disabled</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/disabled" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether Splunk has disabled this dashboard.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/label"></div>
      <p style="display: inline;"><strong>label</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/label" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The display title.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/name"></div>
      <p style="display: inline;"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/name" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The dashboard ID.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/owner"></div>
      <p style="display: inline;"><strong>owner</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/owner" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The dashboard owner.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/permissions"></div>
      <p style="display: inline;"><strong>permissions</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/permissions" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The sharing scope and the role lists.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/permissions/read_roles"></div>
      <p style="display: inline;"><strong>read_roles</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/permissions/read_roles" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Roles with read access.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/permissions/sharing"></div>
      <p style="display: inline;"><strong>sharing</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/permissions/sharing" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The sharing scope.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/permissions/write_roles"></div>
      <p style="display: inline;"><strong>write_roles</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/permissions/write_roles" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Roles with write access.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>

  <tr>
    <td></td>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-dashboards/updated"></div>
      <p style="display: inline;"><strong>updated</strong></p>
      <a class="ansibleOptionLink" href="#return-dashboards/updated" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The time of the last update.</p>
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
