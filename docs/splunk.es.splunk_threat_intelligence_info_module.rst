.. Document meta

:orphan:

.. |antsibull-internal-nbsp| unicode:: 0xA0
    :trim:

.. Anchors

.. _ansible_collections.splunk.es.splunk_threat_intelligence_info_module:

.. Anchors: short name for ansible.builtin

.. Title

splunk.es.splunk_threat_intelligence_info module -- Query native Splunk Enterprise Security threat intelligence sources
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

.. Collection note

.. note::
    This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

    It is not included in ``ansible-core``.
    To check whether it is installed, run :code:`ansible-galaxy collection list`.

    To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

    To use it in a playbook, specify: :code:`splunk.es.splunk_threat_intelligence_info`.

.. version_added

.. rst-class:: ansible-version-added

New in splunk.es 6.1.0

.. contents::
   :local:
   :depth: 1

.. Deprecated


Synopsis
--------

.. Description

- Return native source configuration without changing it.
- Filter sources by name, type, and enabled status. All supplied filters must match.
- Return available processing status fields supplied by Splunk.
- POST arguments are redacted because they can contain credentials.
- This module does not query indicators or Threat Intelligence Management (Cloud).

.. note::
    This module has a corresponding :ref:`action plugin <action_plugins>`.

.. Aliases


.. Requirements






.. Options

Parameters
----------

.. raw:: html

  <table class="colwidths-auto ansible-option-table docutils align-default" style="width: 100%">
  <thead>
  <tr class="row-odd">
    <th class="head"><p>Parameter</p></th>
    <th class="head"><p>Comments</p></th>
  </tr>
  </thead>
  <tbody>
  <tr class="row-even">
    <td><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="parameter-api_app"></div>
      <p class="ansible-option-title"><strong>api_app</strong></p>
      <a class="ansibleOptionLink" href="#parameter-api_app" title="Permalink to this option"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-cell">
      <p>The app that owns the source configuration.</p>
      <p class="ansible-option-line"><strong class="ansible-option-default-bold">Default:</strong> <code class="ansible-value literal notranslate ansible-option-default">&#34;SA-ThreatIntelligence&#34;</code></p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="parameter-disabled"></div>
      <p class="ansible-option-title"><strong>disabled</strong></p>
      <a class="ansibleOptionLink" href="#parameter-disabled" title="Permalink to this option"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">boolean</span>
      </p>
    </div></td>
    <td><div class="ansible-option-cell">
      <p>Select disabled sources when true or enabled sources when false.</p>
      <p class="ansible-option-line"><strong class="ansible-option-choices">Choices:</strong></p>
      <ul class="simple">
        <li><p><code class="ansible-value literal notranslate ansible-option-choices-entry">false</code></p></li>
        <li><p><code class="ansible-value literal notranslate ansible-option-choices-entry">true</code></p></li>
      </ul>

    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="parameter-name"></div>
      <p class="ansible-option-title"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#parameter-name" title="Permalink to this option"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-cell">
      <p>The exact source name to select.</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="parameter-type"></div>
      <p class="ansible-option-title"><strong>type</strong></p>
      <a class="ansibleOptionLink" href="#parameter-type" title="Permalink to this option"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-cell">
      <p>The exact native source type to select.</p>
    </div></td>
  </tr>
  </tbody>
  </table>



.. Attributes


Attributes
----------

.. tabularcolumns:: \X{2}{10}\X{3}{10}\X{5}{10}

.. list-table::
  :width: 100%
  :widths: auto
  :header-rows: 1
  :class: longtable ansible-option-table

  * - Attribute
    - Support
    - Description

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="attribute-check_mode"></div>

      .. _ansible_collections.splunk.es.splunk_threat_intelligence_info_module__attribute-check_mode:

      .. rst-class:: ansible-option-title

      **check_mode**

      .. raw:: html

        <a class="ansibleOptionLink" href="#attribute-check_mode" title="Permalink to this attribute"></a>

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      :ansible-attribute-support-label:`Support: \ `\ :ansible-attribute-support-full:`full`


      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      Predict configuration changes without applying them.


      .. raw:: html

        </div>


  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="attribute-diff_mode"></div>

      .. _ansible_collections.splunk.es.splunk_threat_intelligence_info_module__attribute-diff_mode:

      .. rst-class:: ansible-option-title

      **diff_mode**

      .. raw:: html

        <a class="ansibleOptionLink" href="#attribute-diff_mode" title="Permalink to this attribute"></a>

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      :ansible-attribute-support-label:`Support: \ `\ :ansible-attribute-support-none:`none`


      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      Return before and after values in the module result.


      .. raw:: html

        </div>



.. Notes


.. Seealso

See Also
--------

.. seealso::

   `Configure native threat intelligence sources <https://help.splunk.com/en/splunk-enterprise-security-8/administer/8.5/threat-intelligence/add-new-threat-intelligence-sources-in-splunk-enterprise-security>`_
       Official Splunk documentation.

.. Examples

Examples
--------

.. code-block:: yaml+jinja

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



.. Facts


.. Return values

Return Values
-------------
Common return values are documented :ref:`here <common_return_values>`, the following are the fields unique to this module:

.. raw:: html

  <table class="colwidths-auto ansible-option-table docutils align-default" style="width: 100%">
  <thead>
  <tr class="row-odd">
    <th class="head"><p>Key</p></th>
    <th class="head"><p>Description</p></th>
  </tr>
  </thead>
  <tbody>
  <tr class="row-even">
    <td><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources"></div>
      <p class="ansible-option-title"><strong>sources</strong></p>
      <a class="ansibleOptionLink" href="#return-sources" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">list</span>
        / <span class="ansible-option-elements">elements=dictionary</span>
      </p>
    </div></td>
    <td><div class="ansible-option-cell">
      <p>The supported source configurations that match the filters.</p>
      <p>Returned dictionaries contain only supported fields that Splunk supplies.</p>
      <p>Unavailable fields, null values, and empty optional integer settings are omitted.</p>
      <p>Boolean and integer settings use their documented types. The polling interval is a string.</p>
      <p>Status fields retain the types and formats supplied by Splunk.</p>
      <p>Credentials are masked in returned values.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> success</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/delim_regex"></div>
      <p class="ansible-option-title"><strong>delim_regex</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/delim_regex" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The regular expression that separates fields in a line.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/description"></div>
      <p class="ansible-option-title"><strong>description</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/description" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The description of the source.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/disabled"></div>
      <p class="ansible-option-title"><strong>disabled</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/disabled" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">boolean</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>Whether the source is disabled.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/download_status"></div>
      <p class="ansible-option-title"><strong>download_status</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/download_status" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">any</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The download status reported by Splunk.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/encoding"></div>
      <p class="ansible-option-title"><strong>encoding</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/encoding" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The intelligence file encoding.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/extract_regex"></div>
      <p class="ansible-option-title"><strong>extract_regex</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/extract_regex" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The regular expression that extracts fields from a line.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/fields"></div>
      <p class="ansible-option-title"><strong>fields</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/fields" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The native field mapping, such as <code class='docutils literal notranslate'>ip:$1,description:$2</code>.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/file_parser"></div>
      <p class="ansible-option-title"><strong>file_parser</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/file_parser" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The native file parser.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/host"></div>
      <p class="ansible-option-title"><strong>host</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/host" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The host value for input events.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/ignore_regex"></div>
      <p class="ansible-option-title"><strong>ignore_regex</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/ignore_regex" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The regular expression that identifies lines to ignore.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/index"></div>
      <p class="ansible-option-title"><strong>index</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/index" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The index for input events.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/initial_delay"></div>
      <p class="ansible-option-title"><strong>initial_delay</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/initial_delay" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">integer</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The delay before the first download, in seconds.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/interval"></div>
      <p class="ansible-option-title"><strong>interval</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/interval" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The polling interval in seconds or a cron schedule.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/is_threatintel"></div>
      <p class="ansible-option-title"><strong>is_threatintel</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/is_threatintel" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">boolean</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>Whether Splunk processes the source as threat intelligence.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/last_download"></div>
      <p class="ansible-option-title"><strong>last_download</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/last_download" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">any</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>Data about the last download, as reported by Splunk.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/last_download_time"></div>
      <p class="ansible-option-title"><strong>last_download_time</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/last_download_time" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">any</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The last download time reported by Splunk.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/max_age"></div>
      <p class="ansible-option-title"><strong>max_age</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/max_age" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The retention period as a relative time, such as <code class='docutils literal notranslate'>-30d</code>.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/max_size"></div>
      <p class="ansible-option-title"><strong>max_size</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/max_size" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">integer</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The maximum download size, in bytes.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/name"></div>
      <p class="ansible-option-title"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/name" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The source name without the <code class='docutils literal notranslate'>threatlist://</code> prefix.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> success</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/post_args"></div>
      <p class="ansible-option-title"><strong>post_args</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/post_args" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>Space-separated POST arguments in the native format <code class='docutils literal notranslate'>key="value"</code>.</p>
      <p>Nonempty values are masked because POST arguments can contain credentials.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_password"></div>
      <p class="ansible-option-title"><strong>proxy_password</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_password" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The proxy password, masked when nonempty.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_port"></div>
      <p class="ansible-option-title"><strong>proxy_port</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_port" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">integer</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The proxy port.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_server"></div>
      <p class="ansible-option-title"><strong>proxy_server</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_server" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The proxy hostname or IP address.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_user"></div>
      <p class="ansible-option-title"><strong>proxy_user</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_user" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The proxy user in Splunk Credential Management.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/proxy_user_realm"></div>
      <p class="ansible-option-title"><strong>proxy_user_realm</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/proxy_user_realm" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The realm of the proxy credential.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/retries"></div>
      <p class="ansible-option-title"><strong>retries</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/retries" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">integer</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The maximum number of download retries.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/retry_interval"></div>
      <p class="ansible-option-title"><strong>retry_interval</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/retry_interval" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">integer</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The delay between download retries, in seconds.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/sinkhole"></div>
      <p class="ansible-option-title"><strong>sinkhole</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/sinkhole" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">boolean</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>Whether Splunk deletes downloaded files after processing.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/site_password"></div>
      <p class="ansible-option-title"><strong>site_password</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/site_password" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The remote site password, masked when nonempty.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/site_user"></div>
      <p class="ansible-option-title"><strong>site_user</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/site_user" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The remote site user in Splunk Credential Management.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/site_user_realm"></div>
      <p class="ansible-option-title"><strong>site_user_realm</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/site_user_realm" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The realm of the remote site credential.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/skip_header_lines"></div>
      <p class="ansible-option-title"><strong>skip_header_lines</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/skip_header_lines" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">integer</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The number of header lines to skip.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/source"></div>
      <p class="ansible-option-title"><strong>source</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/source" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The source value for input events.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/sourcetype"></div>
      <p class="ansible-option-title"><strong>sourcetype</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/sourcetype" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The source type for input events.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/status"></div>
      <p class="ansible-option-title"><strong>status</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/status" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">any</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The processing status reported by Splunk.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/timeout"></div>
      <p class="ansible-option-title"><strong>timeout</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/timeout" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">integer</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The download timeout, in seconds.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/type"></div>
      <p class="ansible-option-title"><strong>type</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/type" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The native source type.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/url"></div>
      <p class="ansible-option-title"><strong>url</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/url" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The feed URL, local file URL, or lookup URL.</p>
      <p>URL passwords and sensitive query values are masked.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-odd">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/user_agent"></div>
      <p class="ansible-option-title"><strong>user_agent</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/user_agent" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">string</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The HTTP user agent, in the format <code class='docutils literal notranslate'>name/version</code>.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>
  <tr class="row-even">
    <td><div class="ansible-option-indent"></div><div class="ansible-option-cell">
      <div class="ansibleOptionAnchor" id="return-sources/weight"></div>
      <p class="ansible-option-title"><strong>weight</strong></p>
      <a class="ansibleOptionLink" href="#return-sources/weight" title="Permalink to this return value"></a>
      <p class="ansible-option-type-line">
        <span class="ansible-option-type">integer</span>
      </p>
    </div></td>
    <td><div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">
      <p>The source weight, from 1 through 100.</p>
      <p class="ansible-option-line"><strong class="ansible-option-returned-bold">Returned:</strong> when available</p>
    </div></td>
  </tr>

  </tbody>
  </table>



..  Status (Presently only deprecated)


.. Authors

Authors
~~~~~~~

- Ron Gershburg (@rgershbu)


.. Extra links

Collection links
~~~~~~~~~~~~~~~~

.. ansible-links::

  - title: "Issue Tracker"
    url: "https://github.com/ansible-collections/splunk.es/issues"
    external: true
  - title: "Repository (Sources)"
    url: "https://github.com/ansible-collections/splunk.es"
    external: true


.. Parsing errors
