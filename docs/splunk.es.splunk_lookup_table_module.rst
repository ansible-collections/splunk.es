.. Created with antsibull-docs 2.23.0

splunk.es.splunk_lookup_table module -- Manage CSV and KV Store lookup tables in Splunk
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

To use it in a playbook, specify: ``splunk.es.splunk_lookup_table``.

New in splunk.es 6.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Manage lookup definitions, backing storage, field schemas, permissions, and record contents.
- Use :literal:`splunk\_asset\_identity\_source` to register a lookup with ES.
- Use one writer for each table. KV Store updates across multiple requests are not atomic.
- CSV operations require search access. Publication requires permission to create and delete temporary KV Store resources.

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
      <p>The app that owns the lookup.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">&#34;search&#34;</code></p>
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
      <p>The owner used in the API namespace.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">&#34;nobody&#34;</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-batch_size"></div>
      <p style="display: inline;"><strong>batch_size</strong></p>
      <a class="ansibleOptionLink" href="#parameter-batch_size" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The maximum number of changed KV Store records per request.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">500</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-collection"></div>
      <p style="display: inline;"><strong>collection</strong></p>
      <a class="ansibleOptionLink" href="#parameter-collection" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The backing collection. New collections default to the lookup name.</p>
      <p>This value cannot change after lookup creation.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-csv_content"></div>
      <p style="display: inline;"><strong>csv_content</strong></p>
      <a class="ansibleOptionLink" href="#parameter-csv_content" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>CSV text with a header. A header without rows clears contents in replaced state.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries"></div>
      <p style="display: inline;"><strong>entries</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>KV Store records to merge or replace. Omitted records leave contents unchanged.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-fields"></div>
      <p style="display: inline;"><strong>fields</strong></p>
      <a class="ansibleOptionLink" href="#parameter-fields" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>KV Store field definitions. Omitted definitions remain unchanged.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-fields/name"></div>
      <p style="display: inline;"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#parameter-fields/name" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>The field name.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-fields/type"></div>
      <p style="display: inline;"><strong>type</strong></p>
      <a class="ansibleOptionLink" href="#parameter-fields/type" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>The field type.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;string&#34;</code></p></li>
        <li><p><code>&#34;number&#34;</code></p></li>
        <li><p><code>&#34;boolean&#34;</code></p></li>
        <li><p><code>&#34;time&#34;</code></p></li>
      </ul>

    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-filename"></div>
      <p style="display: inline;"><strong>filename</strong></p>
      <a class="ansibleOptionLink" href="#parameter-filename" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The backing CSV filename. New files default to the lookup name with a .csv suffix.</p>
      <p>This value cannot change after lookup creation.</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-key_field"></div>
      <p style="display: inline;"><strong>key_field</strong></p>
      <a class="ansibleOptionLink" href="#parameter-key_field" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The unique string key used for merges. KV Store defaults to _key.</p>
      <p>CSV merges require this option. KV Store keys must contain unique, nonempty strings.</p>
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
      <p>The lookup definition name.</p>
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
      <p>Permissions applied to the lookup and backing storage. Omitted values remain unchanged.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-permissions/read"></div>
      <p style="display: inline;"><strong>read</strong></p>
      <a class="ansibleOptionLink" href="#parameter-permissions/read" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Roles with read access.</p>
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
      <p>The sharing scope.</p>
      <p>User sharing requires <code class='docutils literal notranslate'>api_user</code> to identify a concrete user.</p>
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
      <div class="ansibleOptionAnchor" id="parameter-permissions/write"></div>
      <p style="display: inline;"><strong>write</strong></p>
      <a class="ansibleOptionLink" href="#parameter-permissions/write" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Roles with write access.</p>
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
      <p>The requested table and content state.</p>
      <p><code class='docutils literal notranslate'>merged</code> preserves unrelated records and omitted fields.</p>
      <p><code class='docutils literal notranslate'>replaced</code> removes records absent from the supplied contents. Supply the complete desired contents.</p>
      <p>Unregister ES sources before using <code class='docutils literal notranslate'>deleted</code> to remove their lookup tables.</p>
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
      <div class="ansibleOptionAnchor" id="parameter-storage_type"></div>
      <p style="display: inline;"><strong>storage_type</strong></p>
      <a class="ansibleOptionLink" href="#parameter-storage_type" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The backing storage type.</p>
      <p>This value cannot change after lookup creation.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code>&#34;csv&#34;</code></p></li>
        <li><p><code>&#34;kvstore&#34;</code></p></li>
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

  * - .. _ansible_collections.splunk.es.splunk_lookup_table_module__attribute-check_mode:

      **check_mode**

    - Support: full



    -
      Read current state without changing lookup resources or data.






Examples
--------

.. code-block:: yaml

    - name: Create a collection and lookup definition
      splunk.es.splunk_lookup_table:
        name: reference_data
        storage_type: kvstore
        fields:
          - {name: reference_id, type: string}
          - {name: score, type: number}
          - {name: approved, type: boolean}
          - {name: observed, type: time}

    - name: Import reference records
      splunk.es.splunk_lookup_table:
        name: reference_data
        key_field: reference_id
        entries:
          - {reference_id: item_1, score: 10, approved: true, observed: 1700000000}

    - name: Create a CSV lookup
      splunk.es.splunk_lookup_table:
        name: exceptions
        storage_type: csv
        key_field: host
        csv_content: |
          host,reason
          example.invalid,maintenance

    - name: Set lookup permissions
      splunk.es.splunk_lookup_table:
        name: reference_data
        permissions:
          sharing: app
          read: [admin]
          write: [admin]

    - name: Remove a lookup and its collection
      splunk.es.splunk_lookup_table:
        name: reference_data
        storage_type: kvstore
        state: deleted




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
      <div class="ansibleOptionAnchor" id="return-after"></div>
      <p style="display: inline;"><strong>after</strong></p>
      <a class="ansibleOptionLink" href="#return-after" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The lookup metadata. Null identifies an absent lookup.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-before"></div>
      <p style="display: inline;"><strong>before</strong></p>
      <a class="ansibleOptionLink" href="#return-before" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The lookup metadata. Null identifies an absent lookup.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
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
      <div class="ansibleOptionAnchor" id="return-completed_steps"></div>
      <p style="display: inline;"><strong>completed_steps</strong></p>
      <a class="ansibleOptionLink" href="#return-completed_steps" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>Completed operations before success or failure.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> always</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-deleted_count"></div>
      <p style="display: inline;"><strong>deleted_count</strong></p>
      <a class="ansibleOptionLink" href="#return-deleted_count" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The number of individual KV Store records selected for deletion, including in check mode.</p>
      <p>CSV replacement reports zero because publication replaces the file contents.</p>
      <p>This count describes the plan. It does not confirm completion after a failure.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> content synchronization</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-may_have_changed"></div>
      <p style="display: inline;"><strong>may_have_changed</strong></p>
      <a class="ansibleOptionLink" href="#return-may_have_changed" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>A failed operation can have changed remote state.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> partial failure</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-updated_count"></div>
      <p style="display: inline;"><strong>updated_count</strong></p>
      <a class="ansibleOptionLink" href="#return-updated_count" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The number of new or modified records selected for writing, including in check mode.</p>
      <p>For CSV replacement without <code class='docutils literal notranslate'>key_field</code>, this counts all supplied rows when contents differ.</p>
      <p>This count describes the plan. It does not confirm completion after a failure.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> content synchronization</p>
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
