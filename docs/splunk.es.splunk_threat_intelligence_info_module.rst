.. Created with antsibull-docs 2.23.0

splunk.es.splunk_threat_intelligence_info module -- Query native Splunk Enterprise Security threat intelligence sources
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

To use it in a playbook, specify: ``splunk.es.splunk_threat_intelligence_info``.

New in splunk.es 6.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Return native source configuration without changing it.
- Filter sources by name, type, and enabled status. All supplied filters must match.
- Return available processing status fields supplied by Splunk.
- POST arguments are redacted because they can contain credentials.
- This module does not query indicators or Threat Intelligence Management (Cloud).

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
      <div class="ansibleOptionAnchor" id="parameter-api_app"></div>
      <p style="display: inline;"><strong>api_app</strong></p>
      <a class="ansibleOptionLink" href="#parameter-api_app" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The app that owns the source configuration.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">&#34;SA-ThreatIntelligence&#34;</code></p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-disabled"></div>
      <p style="display: inline;"><strong>disabled</strong></p>
      <a class="ansibleOptionLink" href="#parameter-disabled" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Select disabled sources when true or enabled sources when false.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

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
      <p>The exact source name to select.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-type"></div>
      <p style="display: inline;"><strong>type</strong></p>
      <a class="ansibleOptionLink" href="#parameter-type" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The exact native source type to select.</p>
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

  * - .. _ansible_collections.splunk.es.splunk_threat_intelligence_info_module__attribute-check_mode:

      **check_mode**

    - Support: full



    -
      Predict configuration changes without applying them.





See Also
--------

* `Configure native threat intelligence sources <https://help.splunk.com/en/splunk-enterprise-security-8/administer/8.5/threat-intelligence/add-new-threat-intelligence-sources-in-splunk-enterprise-security>`_

  Official Splunk documentation.

Examples
--------

.. code-block:: yaml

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
      <div class="ansibleOptionAnchor" id="return-sources"></div>
      <p style="display: inline;"><strong>sources</strong></p>
      <a class="ansibleOptionLink" href="#return-sources" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The supported source configurations that match the filters.</p>
      <p>Returned dictionaries contain only supported fields that Splunk supplies.</p>
      <p>Unavailable fields, null values, and empty optional integer settings are omitted.</p>
      <p>Boolean and integer settings use their documented types. The polling interval is a string.</p>
      <p>Status fields retain the types and formats supplied by Splunk.</p>
      <p>Credentials are masked in returned values.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/delim_regex"></div>
      <p style="display: inline;"><strong>delim_regex</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/delim_regex" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The regular expression that separates fields in a line.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/description"></div>
      <p style="display: inline;"><strong>description</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/description" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The description of the source.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/disabled"></div>
      <p style="display: inline;"><strong>disabled</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/disabled" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether the source is disabled.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/download_status"></div>
      <p style="display: inline;"><strong>download_status</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/download_status" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">any</span>
      </p>
    </td>
    <td valign="top">
      <p>The download status reported by Splunk.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/encoding"></div>
      <p style="display: inline;"><strong>encoding</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/encoding" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The intelligence file encoding.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/extract_regex"></div>
      <p style="display: inline;"><strong>extract_regex</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/extract_regex" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The regular expression that extracts fields from a line.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/fields"></div>
      <p style="display: inline;"><strong>fields</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/fields" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The native field mapping, such as <code class='docutils literal notranslate'>ip:$1,description:$2</code>.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/file_parser"></div>
      <p style="display: inline;"><strong>file_parser</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/file_parser" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The native file parser.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/host"></div>
      <p style="display: inline;"><strong>host</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/host" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The host value for input events.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/ignore_regex"></div>
      <p style="display: inline;"><strong>ignore_regex</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/ignore_regex" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The regular expression that identifies lines to ignore.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/index"></div>
      <p style="display: inline;"><strong>index</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/index" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The index for input events.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/initial_delay"></div>
      <p style="display: inline;"><strong>initial_delay</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/initial_delay" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The delay before the first download, in seconds.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/interval"></div>
      <p style="display: inline;"><strong>interval</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/interval" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The polling interval in seconds or a cron schedule.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/is_threatintel"></div>
      <p style="display: inline;"><strong>is_threatintel</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/is_threatintel" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether Splunk processes the source as threat intelligence.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/last_download"></div>
      <p style="display: inline;"><strong>last_download</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/last_download" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">any</span>
      </p>
    </td>
    <td valign="top">
      <p>Data about the last download, as reported by Splunk.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/last_download_time"></div>
      <p style="display: inline;"><strong>last_download_time</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/last_download_time" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">any</span>
      </p>
    </td>
    <td valign="top">
      <p>The last download time reported by Splunk.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/max_age"></div>
      <p style="display: inline;"><strong>max_age</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/max_age" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The retention period as a relative time, such as <code class='docutils literal notranslate'>-30d</code>.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/max_size"></div>
      <p style="display: inline;"><strong>max_size</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/max_size" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The maximum download size, in bytes.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/name"></div>
      <p style="display: inline;"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/name" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The source name without the <code class='docutils literal notranslate'>threatlist://</code> prefix.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/post_args"></div>
      <p style="display: inline;"><strong>post_args</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/post_args" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Space-separated POST arguments in the native format <code class='docutils literal notranslate'>key="value"</code>.</p>
      <p>Nonempty values are masked because POST arguments can contain credentials.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_password"></div>
      <p style="display: inline;"><strong>proxy_password</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_password" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The proxy password, masked when nonempty.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_port"></div>
      <p style="display: inline;"><strong>proxy_port</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_port" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The proxy port.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_server"></div>
      <p style="display: inline;"><strong>proxy_server</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_server" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The proxy hostname or IP address.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_user"></div>
      <p style="display: inline;"><strong>proxy_user</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_user" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The proxy user in Splunk Credential Management.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_user_realm"></div>
      <p style="display: inline;"><strong>proxy_user_realm</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_user_realm" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The realm of the proxy credential.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/retries"></div>
      <p style="display: inline;"><strong>retries</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/retries" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The maximum number of download retries.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/retry_interval"></div>
      <p style="display: inline;"><strong>retry_interval</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/retry_interval" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The delay between download retries, in seconds.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/sinkhole"></div>
      <p style="display: inline;"><strong>sinkhole</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/sinkhole" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether Splunk deletes downloaded files after processing.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/site_password"></div>
      <p style="display: inline;"><strong>site_password</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/site_password" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The remote site password, masked when nonempty.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/site_user"></div>
      <p style="display: inline;"><strong>site_user</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/site_user" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The remote site user in Splunk Credential Management.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/site_user_realm"></div>
      <p style="display: inline;"><strong>site_user_realm</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/site_user_realm" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The realm of the remote site credential.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/skip_header_lines"></div>
      <p style="display: inline;"><strong>skip_header_lines</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/skip_header_lines" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The number of header lines to skip.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/source"></div>
      <p style="display: inline;"><strong>source</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/source" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The source value for input events.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/sourcetype"></div>
      <p style="display: inline;"><strong>sourcetype</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/sourcetype" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The source type for input events.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/status"></div>
      <p style="display: inline;"><strong>status</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/status" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">any</span>
      </p>
    </td>
    <td valign="top">
      <p>The processing status reported by Splunk.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/timeout"></div>
      <p style="display: inline;"><strong>timeout</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/timeout" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The download timeout, in seconds.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/type"></div>
      <p style="display: inline;"><strong>type</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/type" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The native source type.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/url"></div>
      <p style="display: inline;"><strong>url</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/url" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The feed URL, local file URL, or lookup URL.</p>
      <p>URL passwords and sensitive query values are masked.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/user_agent"></div>
      <p style="display: inline;"><strong>user_agent</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/user_agent" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The HTTP user agent, in the format <code class='docutils literal notranslate'>name/version</code>.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-sources/weight"></div>
      <p style="display: inline;"><strong>weight</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/weight" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The source weight, from 1 through 100.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when available</p>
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
