.. Created with antsibull-docs 2.23.0

splunk.es.splunk_asset_identity_lookup_info module -- Query source records and merged asset or identity data in Splunk ES
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

To use it in a playbook, specify: ``splunk.es.splunk_asset_identity_lookup_info``.

New in splunk.es 6.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Return raw records from one source or query merged entities produced by ES.
- Effective results reflect the latest completed ES processing. Source changes can appear later.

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
      <div class="ansibleOptionAnchor" id="parameter-api_app"></div>
      <p style="display: inline;"><strong>api_app</strong></p>
      <a class="ansibleOptionLink" href="#parameter-api_app" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The app that owns the source configuration.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">&#34;SA-IdentityManagement&#34;</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-api_user"></div>
      <p style="display: inline;"><strong>api_user</strong></p>
      <a class="ansibleOptionLink" href="#parameter-api_user" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The concrete API namespace owner.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">&#34;nobody&#34;</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-asset_match"></div>
      <p style="display: inline;"><strong>asset_match</strong></p>
      <a class="ansibleOptionLink" href="#parameter-asset_match" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The effective asset datasets to query.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;string&#34;</code></p></li>
        <li><p><code>&#34;cidr&#34;</code></p></li>
        <li><p><code>&#34;all&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-fields"></div>
      <p style="display: inline;"><strong>fields</strong></p>
      <a class="ansibleOptionLink" href="#parameter-fields" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Returned fields. The row identifier is always included.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter"></div>
      <p style="display: inline;"><strong>filter</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>AND across fields and OR across values within each field.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/bunit"></div>
      <p style="display: inline;"><strong>bunit</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/bunit" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for bunit.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/category"></div>
      <p style="display: inline;"><strong>category</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/category" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for category.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/cidr"></div>
      <p style="display: inline;"><strong>cidr</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/cidr" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for cidr.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/cim_entity_zone"></div>
      <p style="display: inline;"><strong>cim_entity_zone</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/cim_entity_zone" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for cim_entity_zone.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/dns"></div>
      <p style="display: inline;"><strong>dns</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/dns" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for dns.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/email"></div>
      <p style="display: inline;"><strong>email</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/email" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for email.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/identity"></div>
      <p style="display: inline;"><strong>identity</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/identity" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for identity.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/ip"></div>
      <p style="display: inline;"><strong>ip</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/ip" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for ip.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/mac"></div>
      <p style="display: inline;"><strong>mac</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/mac" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for mac.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/managed_by"></div>
      <p style="display: inline;"><strong>managed_by</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/managed_by" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for managed_by.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/nt_host"></div>
      <p style="display: inline;"><strong>nt_host</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/nt_host" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for nt_host.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/owner"></div>
      <p style="display: inline;"><strong>owner</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/owner" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for owner.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/priority"></div>
      <p style="display: inline;"><strong>priority</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/priority" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Exact values to match for priority.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filter/watchlist"></div>
      <p style="display: inline;"><strong>watchlist</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filter/watchlist" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>The watchlist flag to match.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-include_revision"></div>
      <p style="display: inline;"><strong>include_revision</strong></p>
      <a class="ansibleOptionLink" href="#parameter-include_revision" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Calculate the complete source content revision.</p>
      <p>Source revisions require unique, nonempty record identifiers.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>false</b></code> <span style="color: blue;">← (default)</span></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-limit"></div>
      <p style="display: inline;"><strong>limit</strong></p>
      <a class="ansibleOptionLink" href="#parameter-limit" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The page size. Zero requests all matching records.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">1000</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-lookup_type"></div>
      <div class="ansibleOptionAnchor" id="parameter-entity_type"></div>
      <p style="display: inline;"><strong>lookup_type</strong></p>
      <a class="ansibleOptionLink" href="#parameter-lookup_type" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;"><span style="color: darkgreen; white-space: normal;">aliases: entity_type</span></p>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>The entity type managed or queried by the module.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;asset&#34;</code></p></li>
        <li><p><code>&#34;identity&#34;</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-name"></div>
      <p style="display: inline;"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#parameter-name" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The source name. Required for source view.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-offset"></div>
      <p style="display: inline;"><strong>offset</strong></p>
      <a class="ansibleOptionLink" href="#parameter-offset" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The zero-based pagination offset.</p>
      <p>Concurrent updates can change pagination offsets.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">0</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-record_id_field"></div>
      <p style="display: inline;"><strong>record_id_field</strong></p>
      <a class="ansibleOptionLink" href="#parameter-record_id_field" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The CSV column that contains durable synchronization identifiers.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">&#34;ansible_record_id&#34;</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-record_ids"></div>
      <p style="display: inline;"><strong>record_ids</strong></p>
      <a class="ansibleOptionLink" href="#parameter-record_ids" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Source synchronization identifiers to select.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-view"></div>
      <p style="display: inline;"><strong>view</strong></p>
      <a class="ansibleOptionLink" href="#parameter-view" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Read raw source records or effective merged ES data.</p>
      <p>Source view requires the lookup definition to belong to <code class='docutils literal notranslate'>api_app</code>. Reading a CSV source requires search access.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>&#34;source&#34;</b></code> <span style="color: blue;">← (default)</span></p></li>
        <li><p><code>&#34;effective&#34;</code></p></li>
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

  * - .. _ansible_collections.splunk.es.splunk_asset_identity_lookup_info_module__attribute-check_mode:

      **check_mode**

    - Support: full



    -
      Read current state without applying resource mutations.






Examples
--------

.. code-block:: yaml

    - name: Read source records and their complete revision
      splunk.es.splunk_asset_identity_lookup_info:
        lookup_type: asset
        name: company_assets
        record_ids: [ci-1]
        include_revision: true
      register: source_records

    - name: Read exact and subnet context after normal ES processing
      splunk.es.splunk_asset_identity_lookup_info:
        lookup_type: asset
        view: effective
        filter:
          ip: [192.0.2.1]
        limit: 100
      register: effective_assets

    - name: Read effective identity context
      splunk.es.splunk_asset_identity_lookup_info:
        lookup_type: identity
        view: effective
        filter:
          identity: [alex@example.invalid]
      register: effective_identities




Return Values
-------------
The following are the fields unique to this module:

.. raw:: html

  <table style="width: 100%;">
  <thead>
    <tr>
    <th><p>Key</p></th>
    <th><p>Description</p></th>
  </tr>
  </thead>
  <tbody>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-changed"></div>
      <p style="display: inline;"><strong>changed</strong></p>
      <a class="ansibleOptionLink" href="#return-changed" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether the requested state requires a change.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> always</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-entries"></div>
      <p style="display: inline;"><strong>entries</strong></p>
      <a class="ansibleOptionLink" href="#return-entries" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Normalized source records or native effective entities.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-field_schema"></div>
      <p style="display: inline;"><strong>field_schema</strong></p>
      <a class="ansibleOptionLink" href="#return-field_schema" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The declared source input schema or the observed effective schema.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-last_modified"></div>
      <p style="display: inline;"><strong>last_modified</strong></p>
      <a class="ansibleOptionLink" href="#return-last_modified" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The data modification time. Null means that a reliable value is unavailable.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-last_modified_basis"></div>
      <p style="display: inline;"><strong>last_modified_basis</strong></p>
      <a class="ansibleOptionLink" href="#return-last_modified_basis" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The observation basis for the data modification time.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-lookup_type"></div>
      <p style="display: inline;"><strong>lookup_type</strong></p>
      <a class="ansibleOptionLink" href="#return-lookup_type" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The entity type.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-matched_count"></div>
      <p style="display: inline;"><strong>matched_count</strong></p>
      <a class="ansibleOptionLink" href="#return-matched_count" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The row count after selection and before pagination.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-next_offset"></div>
      <p style="display: inline;"><strong>next_offset</strong></p>
      <a class="ansibleOptionLink" href="#return-next_offset" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The next page offset. Null identifies the last page.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-queried_datasets"></div>
      <p style="display: inline;"><strong>queried_datasets</strong></p>
      <a class="ansibleOptionLink" href="#return-queried_datasets" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The source lookup or effective lookup definitions examined.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-returned_count"></div>
      <p style="display: inline;"><strong>returned_count</strong></p>
      <a class="ansibleOptionLink" href="#return-returned_count" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The row count in this page.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-revision"></div>
      <p style="display: inline;"><strong>revision</strong></p>
      <a class="ansibleOptionLink" href="#return-revision" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The complete source revision before selection and pagination.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> include_revision=true</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-total_count"></div>
      <p style="display: inline;"><strong>total_count</strong></p>
      <a class="ansibleOptionLink" href="#return-total_count" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The complete dataset size before selection.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-view"></div>
      <p style="display: inline;"><strong>view</strong></p>
      <a class="ansibleOptionLink" href="#return-view" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The selected source or effective view.</p>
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
