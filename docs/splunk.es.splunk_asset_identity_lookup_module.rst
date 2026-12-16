.. Created with antsibull-docs 2.23.0

splunk.es.splunk_asset_identity_lookup module -- Synchronize records in a Splunk ES asset or identity source
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

To use it in a playbook, specify: ``splunk.es.splunk_asset_identity_lookup``.

New in splunk.es 6.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Merge, replace, or delete records in one CSV or KV Store lookup registered as an ES source.
- Use one writer for each source.
- ES enrichment runs asynchronously. A source write does not confirm that enrichment is complete.
- KV Store updates across multiple requests are not atomic. A failure can leave partial changes.
- CSV writes require search access and permission to create temporary KV Store resources.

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
      <p>The lookup definition must belong to this app.</p>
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
      <div class="ansibleOptionAnchor" id="parameter-batch_size"></div>
      <p style="display: inline;"><strong>batch_size</strong></p>
      <a class="ansibleOptionLink" href="#parameter-batch_size" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The positive maximum number of documents in each native batch.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">500</code></p>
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
      <p>The desired typed source records.</p>
      <p>Each field member can contain at most 975 characters. Literal pipe separators are rejected.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/bunit"></div>
      <p style="display: inline;"><strong>bunit</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/bunit" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The bunit source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/category"></div>
      <p style="display: inline;"><strong>category</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/category" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The category values. An empty list clears this field.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/cim_entity_zone"></div>
      <p style="display: inline;"><strong>cim_entity_zone</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/cim_entity_zone" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The cim_entity_zone source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/city"></div>
      <p style="display: inline;"><strong>city</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/city" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The city source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/country"></div>
      <p style="display: inline;"><strong>country</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/country" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The country source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/custom_fields"></div>
      <p style="display: inline;"><strong>custom_fields</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/custom_fields" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Registered custom fields and their supplied values.</p>
      <p>Values must be strings or lists of strings.</p>
      <p>Register a field before supplying new values. The module preserves inactive custom values already present in the source.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/dns"></div>
      <p style="display: inline;"><strong>dns</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/dns" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The dns values. An empty list clears this field.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/email"></div>
      <p style="display: inline;"><strong>email</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/email" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The email source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/end_date"></div>
      <p style="display: inline;"><strong>end_date</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/end_date" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The end_date source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/first"></div>
      <p style="display: inline;"><strong>first</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/first" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The first source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/identity"></div>
      <p style="display: inline;"><strong>identity</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/identity" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The identity values. An empty list clears this field.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/ip"></div>
      <p style="display: inline;"><strong>ip</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/ip" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The ip values. An empty list clears this field.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/is_expected"></div>
      <p style="display: inline;"><strong>is_expected</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/is_expected" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>The is_expected flag. False explicitly clears the flag.</p>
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
      <div class="ansibleOptionAnchor" id="parameter-entries/last"></div>
      <p style="display: inline;"><strong>last</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/last" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The last source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/lat"></div>
      <p style="display: inline;"><strong>lat</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/lat" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The lat source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/long"></div>
      <p style="display: inline;"><strong>long</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/long" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The long source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/mac"></div>
      <p style="display: inline;"><strong>mac</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/mac" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The mac values. An empty list clears this field.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/managed_by"></div>
      <p style="display: inline;"><strong>managed_by</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/managed_by" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The managed_by source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/nick"></div>
      <p style="display: inline;"><strong>nick</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/nick" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The nick source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/nt_host"></div>
      <p style="display: inline;"><strong>nt_host</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/nt_host" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The nt_host values. An empty list clears this field.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/owner"></div>
      <p style="display: inline;"><strong>owner</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/owner" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The owner source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/pci_domain"></div>
      <p style="display: inline;"><strong>pci_domain</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/pci_domain" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The pci_domain values. An empty list clears this field.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/phone"></div>
      <p style="display: inline;"><strong>phone</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/phone" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>The phone values. An empty list clears this field.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/prefix"></div>
      <p style="display: inline;"><strong>prefix</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/prefix" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The prefix source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/priority"></div>
      <p style="display: inline;"><strong>priority</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/priority" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The priority source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/record_id"></div>
      <p style="display: inline;"><strong>record_id</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/record_id" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>The durable identifier within the selected source.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/requires_av"></div>
      <p style="display: inline;"><strong>requires_av</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/requires_av" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>The requires_av flag. False explicitly clears the flag.</p>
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
      <div class="ansibleOptionAnchor" id="parameter-entries/should_timesync"></div>
      <p style="display: inline;"><strong>should_timesync</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/should_timesync" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>The should_timesync flag. False explicitly clears the flag.</p>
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
      <div class="ansibleOptionAnchor" id="parameter-entries/should_update"></div>
      <p style="display: inline;"><strong>should_update</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/should_update" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>The should_update flag. False explicitly clears the flag.</p>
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
      <div class="ansibleOptionAnchor" id="parameter-entries/start_date"></div>
      <p style="display: inline;"><strong>start_date</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/start_date" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The start_date source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/suffix"></div>
      <p style="display: inline;"><strong>suffix</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/suffix" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The suffix source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/watchlist"></div>
      <p style="display: inline;"><strong>watchlist</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/watchlist" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>The watchlist flag. False explicitly clears the flag.</p>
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
      <div class="ansibleOptionAnchor" id="parameter-entries/work_city"></div>
      <p style="display: inline;"><strong>work_city</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/work_city" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The work_city source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/work_country"></div>
      <p style="display: inline;"><strong>work_country</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/work_country" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The work_country source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/work_lat"></div>
      <p style="display: inline;"><strong>work_lat</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/work_lat" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The work_lat source value.</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-entries/work_long"></div>
      <p style="display: inline;"><strong>work_long</strong></p>
      <a class="ansibleOptionLink" href="#parameter-entries/work_long" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The work_long source value.</p>
    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="parameter-expected_revision"></div>
      <p style="display: inline;"><strong>expected_revision</strong></p>
      <a class="ansibleOptionLink" href="#parameter-expected_revision" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Fail before writing if the complete source revision differs.</p>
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
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>The registered source name.</p>
      <p>Use a dedicated, unfiltered source with durable record identifiers.</p>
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
      <p>Identifiers to remove with state deleted.</p>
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
      <p>Merge supplied fields, replace one source snapshot, or delete selected identifiers.</p>
      <p><code class='docutils literal notranslate'>merged</code> preserves omitted fields. Supplied lists replace the corresponding field value.</p>
      <p>For <code class='docutils literal notranslate'>replaced</code>, supply the complete source snapshot. An empty <code class='docutils literal notranslate'>entries</code> list removes all records from this source.</p>
      <p style="margin-top: 8px;"><b>Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>&#34;merged&#34;</b></code> <span style="color: blue;">← (default)</span></p></li>
        <li><p><code>&#34;replaced&#34;</code></p></li>
        <li><p><code>&#34;deleted&#34;</code></p></li>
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

  * - .. _ansible_collections.splunk.es.splunk_asset_identity_lookup_module__attribute-check_mode:

      **check_mode**

    - Support: full



    -
      Read current state without applying resource mutations.






Examples
--------

.. code-block:: yaml

    - name: Replace the complete CMDB snapshot
      splunk.es.splunk_asset_identity_lookup:
        lookup_type: asset
        name: company_assets
        state: replaced
        entries:
          - record_id: ci-1
            ip: [192.0.2.1]
            dns: [web.example.invalid]
            priority: critical
            bunit: Operations
            custom_fields:
              cmdb_tag: [production, web]

    - name: Update one attribute and preserve other attributes
      splunk.es.splunk_asset_identity_lookup:
        lookup_type: asset
        name: company_assets
        entries:
          - record_id: ci-1
            priority: high

    - name: Remove selected records from this source
      splunk.es.splunk_asset_identity_lookup:
        lookup_type: asset
        name: company_assets
        state: deleted
        record_ids: [retired-ci]

    - name: Retain termination context for an identity
      splunk.es.splunk_asset_identity_lookup:
        lookup_type: identity
        name: company_people
        entries:
          - record_id: employee-42
            identity: [alex, alex@example.invalid]
            end_date: '12/01/2026 17:00'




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
      <div class="ansibleOptionAnchor" id="return-added_count"></div>
      <p style="display: inline;"><strong>added_count</strong></p>
      <a class="ansibleOptionLink" href="#return-added_count" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The requested new record count.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-after_count"></div>
      <p style="display: inline;"><strong>after_count</strong></p>
      <a class="ansibleOptionLink" href="#return-after_count" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The verified or predicted source record count after the operation.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-before_count"></div>
      <p style="display: inline;"><strong>before_count</strong></p>
      <a class="ansibleOptionLink" href="#return-before_count" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The source record count before the operation.</p>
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
      <div class="ansibleOptionAnchor" id="return-changed_fields"></div>
      <p style="display: inline;"><strong>changed_fields</strong></p>
      <a class="ansibleOptionLink" href="#return-changed_fields" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Changed field names for at most 100 added or updated records. Record values are excluded.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> check mode</p>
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
      <p>The requested stale or selected record count.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-enrichment_status"></div>
      <p style="display: inline;"><strong>enrichment_status</strong></p>
      <a class="ansibleOptionLink" href="#return-enrichment_status" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Pending after a successful source write. ES processing runs separately.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> successful write</p>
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
      <div class="ansibleOptionAnchor" id="return-may_have_changed"></div>
      <p style="display: inline;"><strong>may_have_changed</strong></p>
      <a class="ansibleOptionLink" href="#return-may_have_changed" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>The remote state can differ after an interrupted request.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> uncertain write</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-name"></div>
      <p style="display: inline;"><strong>name</strong></p>
      <a class="ansibleOptionLink" href="#return-name" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The source registration name.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-outcome"></div>
      <p style="display: inline;"><strong>outcome</strong></p>
      <a class="ansibleOptionLink" href="#return-outcome" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Unknown when the module cannot verify the remote state.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> uncertain write</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-outstanding"></div>
      <p style="display: inline;"><strong>outstanding</strong></p>
      <a class="ansibleOptionLink" href="#return-outstanding" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>At most 100 remaining identifiers for each operation.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> failed write with a successful read</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-plan"></div>
      <p style="display: inline;"><strong>plan</strong></p>
      <a class="ansibleOptionLink" href="#return-plan" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>At most 100 record identifiers for each operation. Counts describe the complete plan.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> check mode</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-plan_truncated"></div>
      <p style="display: inline;"><strong>plan_truncated</strong></p>
      <a class="ansibleOptionLink" href="#return-plan_truncated" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether the bounded plan omits identifiers or changed field names.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> check mode</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-revision_after"></div>
      <p style="display: inline;"><strong>revision_after</strong></p>
      <a class="ansibleOptionLink" href="#return-revision_after" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The verified or predicted complete source revision after the operation.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-revision_before"></div>
      <p style="display: inline;"><strong>revision_before</strong></p>
      <a class="ansibleOptionLink" href="#return-revision_before" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The complete source revision before the operation.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-succeeded"></div>
      <p style="display: inline;"><strong>succeeded</strong></p>
      <a class="ansibleOptionLink" href="#return-succeeded" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>At most 100 verified successful identifiers for each operation.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> failed write with a successful read</p>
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
      <p>The requested changed record count.</p>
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
