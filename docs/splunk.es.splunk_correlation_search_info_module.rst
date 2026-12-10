.. Created with antsibull-docs 2.23.0

splunk.es.splunk_correlation_search_info module -- Gather information about Splunk Enterprise Security Correlation Searches
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

To use it in a playbook, specify: ``splunk.es.splunk_correlation_search_info``.

New in splunk.es 3.0.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- This module allows for querying information about Splunk Enterprise Security Correlation Searches.
- Use this module to retrieve correlation search configurations without making changes.
- This module uses the httpapi connection plugin and does not require local Splunk SDK.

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
      <div class="ansibleOptionAnchor" id="parameter-enrich_annotations"></div>
      <p style="display: inline;"><strong>enrich_annotations</strong></p>
      <a class="ansibleOptionLink" href="#parameter-enrich_annotations" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Retrieve MITRE ATT&amp;CK technique names and tactics from the Splunk MITRE lookup.</p>
      <p>Requires permission to run searches and read <code class='docutils literal notranslate'>mitre_attack_lookup</code>.</p>
      <p>Runs one additional lookup search when technique IDs exist. This can increase execution time.</p>
      <p>If enrichment fails, return the saved configuration with a warning and omit enrichment output.</p>
      <p>Native technique names and tactic values are returned without changes.</p>
      <p style="margin-top: 8px;"><b">Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>false</b></code> <span style="color: blue;">← (default)</span></p></li>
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
      <p>Name of correlation search to query.</p>
      <p>If not specified, returns all correlation searches.</p>
    </td>
  </tr>
  </tbody>
  </table>






Examples
--------

.. code-block:: yaml

    - name: Query MITRE ATT&CK details
      splunk.es.splunk_correlation_search_info:
        name: "Detect Lateral Movement via SMB"
        enrich_annotations: true
      register: enriched_search

    - name: Display MITRE ATT&CK details
      ansible.builtin.debug:
        var: enriched_search.mitre_attack_details

    - name: Query specific correlation search by name
      splunk.es.splunk_correlation_search_info:
        name: "Brute Force Access Behavior Detected"
      register: result

    - name: Display the correlation search info
      debug:
        var: result.correlation_searches

    - name: Query all correlation searches
      splunk.es.splunk_correlation_search_info:
      register: all_searches

    - name: Display all correlation searches
      debug:
        var: all_searches.correlation_searches

    - name: Find searches containing specific keyword
      splunk.es.splunk_correlation_search_info:
      register: all_searches

    - set_fact:
        filtered_searches: "{{ all_searches.correlation_searches |
                              selectattr('name', 'search', 'Brute Force') | list }}"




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
      <div class="ansibleOptionAnchor" id="return-correlation_searches"></div>
      <p style="display: inline;"><strong>correlation_searches</strong></p>
      <a class="ansibleOptionLink" href="#return-correlation_searches" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Information about correlation search(es)</p>
      <p style="margin-top: 8px;"><b>Returned:</b> always</p>
      <p style="margin-top: 8px; color: blue; word-wrap: break-word; word-break: break-all;"><b style="color: black;">Sample:</b> <code>{&#34;entry&#34;: [{&#34;content&#34;: {&#34;description&#34;: &#34;Detects brute force behavior&#34;, &#34;disabled&#34;: 0, &#34;search&#34;: &#34;| from datamodel:Authentication&#34;}, &#34;name&#34;: &#34;Brute Force Access Behavior Detected&#34;}]}</code></p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-correlation_searches/entry"></div>
      <p style="display: inline;"><strong>entry</strong></p>
      <a class="ansibleOptionLink" href="#return-correlation_searches/entry" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>List of correlation search entries</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>

  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-mitre_attack_details"></div>
      <p style="display: inline;"><strong>mitre_attack_details</strong></p>
      <a class="ansibleOptionLink" href="#return-mitre_attack_details" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Technique details for each search, with search names as dictionary keys.</p>
      <p>Each value is a list of dictionaries with <code class='docutils literal notranslate'>technique_id</code>, <code class='docutils literal notranslate'>technique_name</code>, and <code class='docutils literal notranslate'>tactics</code>.</p>
      <p>Unmatched IDs have a null <code class='docutils literal notranslate'>technique_name</code> and an empty <code class='docutils literal notranslate'>tactics</code> list.</p>
      <p>Searches without technique IDs have empty lists. A missing search returns an empty dictionary.</p>
      <p>The raw <code class='docutils literal notranslate'>correlation_searches</code> response remains unchanged.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when enrich_annotations is true and enrichment succeeds</p>
      <p style="margin-top: 8px; color: blue; word-wrap: break-word; word-break: break-all;"><b style="color: black;">Sample:</b> <code>{&#34;Ansible Test Info&#34;: [{&#34;tactics&#34;: [&#34;execution&#34;], &#34;technique_id&#34;: &#34;T1059.001&#34;, &#34;technique_name&#34;: &#34;PowerShell&#34;}]}</code></p>
    </td>
  </tr>
  </tbody>
  </table>




Authors
~~~~~~~

- Ansible Security Automation Team (@ansible-security)


Collection links
~~~~~~~~~~~~~~~~

* `Issue Tracker <https://github.com/ansible\-collections/splunk.es/issues>`__
* `Repository (Sources) <https://github.com/ansible\-collections/splunk.es>`__
