.. Created with antsibull-docs 2.23.0

splunk.es.splunk_threat_intelligence module -- Manage native Splunk Enterprise Security threat intelligence sources
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

To use it in a playbook, specify: ``splunk.es.splunk_threat_intelligence``.

New in splunk.es 6.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Manage native source configuration through the httpapi connection.
- Use :literal:`ansible\_connection=httpapi` and :literal:`ansible\_network\_os=splunk.es.splunk`.
- Support URL feeds, TAXII 1, TAXII 2, STIX, OpenIOC, CSV, local files, and lookup sources.
- Event\-based sources use lookups populated by existing searches.
- Updates preserve unspecified source properties. Explicit empty strings clear string settings.
- For creation, provide a URL and a type. Other omitted settings use Splunk defaults.
- Polling and indicator processing occur separately from source configuration.
- This module does not upload files, edit lookup contents, or manage individual indicators.
- Global proxy and parser settings are outside this module.
- This module does not manage Threat Intelligence Management (Cloud).
- Use \ `splunk.es.splunk\_threat\_intelligence\_info <splunk.es.splunk_threat_intelligence_info_module.rst>`__ to query source configuration.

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
      <p>Set this option to manage sources in another app.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">&#34;SA-ThreatIntelligence&#34;</code></p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-delim_regex"></div>
      <p style="display: inline;"><strong>delim_regex</strong></p>
      <a class="ansibleOptionLink" href="#parameter-delim_regex" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The regular expression that separates fields in a line.</p>
      <p>For line parsing, use this option or <code class="ansible-option literal notranslate"><strong><a class="reference internal" href="#parameter-extract_regex"><span class="std std-ref"><span class="pre">extract_regex</span></span></a></strong></code>.</p>
      <p>Set this to an empty string when switching to extraction.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-description"></div>
      <p style="display: inline;"><strong>description</strong></p>
      <a class="ansibleOptionLink" href="#parameter-description" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The description of the source.</p>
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
      <p>Whether the source is disabled.</p>
      <p>For a new source, this setting is applied with a separate request after creation.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-encoding"></div>
      <p style="display: inline;"><strong>encoding</strong></p>
      <a class="ansibleOptionLink" href="#parameter-encoding" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The intelligence file encoding.</p>
      <p>Use this option when the source encoding is not ASCII or UTF-8.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-extract_regex"></div>
      <p style="display: inline;"><strong>extract_regex</strong></p>
      <a class="ansibleOptionLink" href="#parameter-extract_regex" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The regular expression that extracts fields from a line.</p>
      <p>For line parsing, use this option or <code class="ansible-option literal notranslate"><strong><a class="reference internal" href="#parameter-delim_regex"><span class="std std-ref"><span class="pre">delim_regex</span></span></a></strong></code>.</p>
      <p>Set this to an empty string when switching to delimiters.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-fields"></div>
      <p style="display: inline;"><strong>fields</strong></p>
      <a class="ansibleOptionLink" href="#parameter-fields" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The native field mapping, such as <code class='docutils literal notranslate'>ip:$1,description:$2</code>.</p>
      <p>This setting maps source columns to indicator fields.</p>
      <p>Include a description in line-based threat intelligence mappings.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-file_parser"></div>
      <p style="display: inline;"><strong>file_parser</strong></p>
      <a class="ansibleOptionLink" href="#parameter-file_parser" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The native file parser.</p>
      <p>Documented values include <code class='docutils literal notranslate'>auto</code>, <code class='docutils literal notranslate'>line</code>, <code class='docutils literal notranslate'>ioc</code>, <code class='docutils literal notranslate'>stix</code>, <code class='docutils literal notranslate'>stix 2</code>, and <code class='docutils literal notranslate'>stix_taxii</code>.</p>
      <p>CSV uses line parsing. OpenIOC uses IOC parsing.</p>
      <p>Splunk validates parser values for the installed ES version.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-host"></div>
      <p style="display: inline;"><strong>host</strong></p>
      <a class="ansibleOptionLink" href="#parameter-host" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The host value for input events.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-ignore_regex"></div>
      <p style="display: inline;"><strong>ignore_regex</strong></p>
      <a class="ansibleOptionLink" href="#parameter-ignore_regex" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The regular expression that identifies lines to ignore.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-index"></div>
      <p style="display: inline;"><strong>index</strong></p>
      <a class="ansibleOptionLink" href="#parameter-index" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The index for input events.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-initial_delay"></div>
      <p style="display: inline;"><strong>initial_delay</strong></p>
      <a class="ansibleOptionLink" href="#parameter-initial_delay" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The delay before the first download, in seconds.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-interval"></div>
      <p style="display: inline;"><strong>interval</strong></p>
      <a class="ansibleOptionLink" href="#parameter-interval" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The polling interval in seconds or a cron schedule.</p>
      <p>Splunk supplies the default when the source is created.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-is_threatintel"></div>
      <p style="display: inline;"><strong>is_threatintel</strong></p>
      <a class="ansibleOptionLink" href="#parameter-is_threatintel" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether Splunk processes the source as threat intelligence.</p>
      <p>Set this to false for generic intelligence.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-max_age"></div>
      <p style="display: inline;"><strong>max_age</strong></p>
      <a class="ansibleOptionLink" href="#parameter-max_age" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The retention period as a relative time, such as <code class='docutils literal notranslate'>-30d</code>.</p>
      <p>Retention also depends on source processing.</p>
      <p>TAXII feeds do not use this setting.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-max_size"></div>
      <p style="display: inline;"><strong>max_size</strong></p>
      <a class="ansibleOptionLink" href="#parameter-max_size" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The maximum download size, in bytes.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-name"></div>
      <p style="display: inline;"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#parameter-name" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>The source name, without the <code class='docutils literal notranslate'>threatlist://</code> prefix.</p>
      <p>Use only letters, numbers, hyphens, and underscores.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-post_args"></div>
      <p style="display: inline;"><strong>post_args</strong></p>
      <a class="ansibleOptionLink" href="#parameter-post_args" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Space-separated POST arguments in the native format <code class='docutils literal notranslate'>key="value"</code>.</p>
      <p>TAXII 1 supports <code class='docutils literal notranslate'>collection</code>, <code class='docutils literal notranslate'>earliest</code>, <code class='docutils literal notranslate'>taxii_username</code>, <code class='docutils literal notranslate'>taxii_password</code>, and <code class='docutils literal notranslate'>taxii_username_realm</code>.</p>
      <p>TAXII 1 and TAXII 2 support <code class='docutils literal notranslate'>earliest</code>, <code class='docutils literal notranslate'>cert_file</code>, and <code class='docutils literal notranslate'>key_file</code>.</p>
      <p>Certificate and key files must already exist in the source app.</p>
      <p>Other feeds can use credential references such as <code class='docutils literal notranslate'>key=$user:username,realm:realm$</code>.</p>
      <p>This value is redacted from results because it can contain credentials.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-proxy_port"></div>
      <p style="display: inline;"><strong>proxy_port</strong></p>
      <a class="ansibleOptionLink" href="#parameter-proxy_port" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The proxy port.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-proxy_server"></div>
      <p style="display: inline;"><strong>proxy_server</strong></p>
      <a class="ansibleOptionLink" href="#parameter-proxy_server" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The proxy hostname or IP address.</p>
      <p>Do not include a URL scheme.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-proxy_user"></div>
      <p style="display: inline;"><strong>proxy_user</strong></p>
      <a class="ansibleOptionLink" href="#parameter-proxy_user" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The proxy user in Splunk Credential Management.</p>
      <p>TAXII feeds do not support authenticated proxies.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-proxy_user_realm"></div>
      <p style="display: inline;"><strong>proxy_user_realm</strong></p>
      <a class="ansibleOptionLink" href="#parameter-proxy_user_realm" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The realm of the proxy credential.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-retries"></div>
      <p style="display: inline;"><strong>retries</strong></p>
      <a class="ansibleOptionLink" href="#parameter-retries" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The maximum number of download retries.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-retry_interval"></div>
      <p style="display: inline;"><strong>retry_interval</strong></p>
      <a class="ansibleOptionLink" href="#parameter-retry_interval" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The delay between download retries, in seconds.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-sinkhole"></div>
      <p style="display: inline;"><strong>sinkhole</strong></p>
      <a class="ansibleOptionLink" href="#parameter-sinkhole" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether Splunk deletes downloaded files after processing.</p>
      <p>Splunk does not apply this setting to local files or lookup sources.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-site_user"></div>
      <p style="display: inline;"><strong>site_user</strong></p>
      <a class="ansibleOptionLink" href="#parameter-site_user" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The remote site user in Splunk Credential Management.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-site_user_realm"></div>
      <p style="display: inline;"><strong>site_user_realm</strong></p>
      <a class="ansibleOptionLink" href="#parameter-site_user_realm" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The realm of the remote site credential.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-skip_header_lines"></div>
      <p style="display: inline;"><strong>skip_header_lines</strong></p>
      <a class="ansibleOptionLink" href="#parameter-skip_header_lines" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The number of header lines to skip.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-source"></div>
      <p style="display: inline;"><strong>source</strong></p>
      <a class="ansibleOptionLink" href="#parameter-source" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The source value for input events.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-sourcetype"></div>
      <p style="display: inline;"><strong>sourcetype</strong></p>
      <a class="ansibleOptionLink" href="#parameter-sourcetype" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The source type for input events.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-state"></div>
      <p style="display: inline;"><strong>state</strong></p>
      <a class="ansibleOptionLink" href="#parameter-state" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Use <code class='docutils literal notranslate'>present</code> to create or update the source.</p>
      <p>Use <code class='docutils literal notranslate'>absent</code> to delete the source configuration.</p>
      <p>Source deletion does not delete stored indicators.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>&#34;present&#34;</b></code> <span style="color: blue;">← (default)</span></p></li>
        <li><p><code>&#34;absent&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-timeout"></div>
      <p style="display: inline;"><strong>timeout</strong></p>
      <a class="ansibleOptionLink" href="#parameter-timeout" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The download timeout, in seconds.</p>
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
      <p>The native source type.</p>
      <p>Use <code class='docutils literal notranslate'>threatlist</code> for ordinary threat feeds, <code class='docutils literal notranslate'>taxii</code> for TAXII 1, or <code class='docutils literal notranslate'>taxii2</code> for TAXII 2.</p>
      <p>Custom type values are also accepted.</p>
      <p>TAXII sources ignore line parsing options.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-url"></div>
      <p style="display: inline;"><strong>url</strong></p>
      <a class="ansibleOptionLink" href="#parameter-url" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The feed URL, local file URL, or lookup URL.</p>
      <p>Use <code class='docutils literal notranslate'>lookup://definition_name</code> for an existing lookup.</p>
      <p>Local files and lookup definitions must already exist.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-user_agent"></div>
      <p style="display: inline;"><strong>user_agent</strong></p>
      <a class="ansibleOptionLink" href="#parameter-user_agent" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The HTTP user agent, in the format <code class='docutils literal notranslate'>name/version</code>.</p>
      <p>TAXII feeds do not use this setting.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-weight"></div>
      <p style="display: inline;"><strong>weight</strong></p>
      <a class="ansibleOptionLink" href="#parameter-weight" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The source weight, from 1 through 100.</p>
      <p>Higher weights increase risk scores for matching indicators.</p>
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

  * - .. _ansible_collections.splunk.es.splunk_threat_intelligence_module__attribute-check_mode:

      **check_mode**

    - Support: full



    -
      Predict configuration changes without applying them.





See Also
--------

* `Configure native threat intelligence sources <https://help.splunk.com/en/splunk-enterprise-security-8/administer/8.5/threat-intelligence/add-new-threat-intelligence-sources-in-splunk-enterprise-security>`_

  Official Splunk documentation.
* `Source retention rules <https://help.splunk.com/en/splunk-enterprise-security-8/administer/8.5/threat-intelligence/modify-existing-intelligence-sources-in-splunk-enterprise-security>`_

  Official Splunk documentation.
* `Threat Intelligence framework <https://dev.splunk.com/enterprise/docs/devtools/enterprisesecurity/threatintelligenceframework/>`_

  Official Splunk documentation.

Examples
--------

.. code-block:: yaml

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
      <div class="ansibleOptionAnchor" id="return-threat_intelligence"></div>
      <p style="display: inline;"><strong>threat_intelligence</strong></p>
      <a class="ansibleOptionLink" href="#return-threat_intelligence" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The source configuration before and after execution. Credentials are masked in returned values.</p>
      <p>Both dictionaries use the <code class='docutils literal notranslate'>sources</code> return schema documented by <a href='splunk.es.splunk_threat_intelligence_info_module.rst' class='module'>splunk.es.splunk_threat_intelligence_info</a>.</p>
      <p>Unavailable fields, null values, and empty optional integer settings are omitted from each dictionary.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-threat_intelligence/after"></div>
      <p style="display: inline;"><strong>after</strong></p>
      <a class="ansibleOptionLink" href="#return-threat_intelligence/after" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The resulting source configuration, with the documented source keys and normalized value types.</p>
      <p>This value is null after deletion or when an absent source remains absent.</p>
      <p>In check mode, this dictionary contains the predicted configuration and the fields known before execution.</p>
      <p>For creation in check mode, Splunk defaults are unavailable and only supplied source settings are returned.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-threat_intelligence/before"></div>
      <p style="display: inline;"><strong>before</strong></p>
      <a class="ansibleOptionLink" href="#return-threat_intelligence/before" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The previous source configuration, with the documented source keys and normalized value types.</p>
      <p>This value is null when the source did not exist.</p>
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
