.. Document meta

:orphan:

.. |antsibull-internal-nbsp| unicode:: 0xA0
    :trim:

.. Anchors

.. _ansible_collections.splunk.es.splunk_dashboard_module:

.. Anchors: short name for ansible.builtin

.. Title

splunk.es.splunk_dashboard module -- Manage Splunk dashboards and role permissions
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

.. Collection note

.. note::
    This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

    It is not included in ``ansible-core``.
    To check whether it is installed, run :code:`ansible-galaxy collection list`.

    To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

    To use it in a playbook, specify: :code:`splunk.es.splunk_dashboard`.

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

- Create, update, or delete one SimpleXML or Dashboard Studio dashboard through the Splunk HTTPAPI connection.
- Supply only the settings to change. A definition replaces the complete dashboard content.
- Use :ref:`splunk.es.splunk\_dashboard\_info <ansible_collections.splunk.es.splunk_dashboard_info_module>` to read dashboards, including legacy views.
- Splunk saves the definition and permissions separately. If a permission change fails, the definition can already have changed.

.. note::
    This module has a corresponding :ref:`action plugin <action_plugins>`.

.. Aliases


.. Requirements






.. Options

Parameters
----------

.. tabularcolumns:: \X{1}{3}\X{2}{3}

.. list-table::
  :width: 100%
  :widths: auto
  :header-rows: 1
  :class: longtable ansible-option-table

  * - Parameter
    - Comments

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-app_context"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-app_context:

      .. rst-class:: ansible-option-title

      **app_context**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-app_context" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`string`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      The app that owns the dashboard.


      .. rst-class:: ansible-option-line

      :ansible-option-default-bold:`Default:` :ansible-option-default:`"search"`

      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-dashboard_type"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-dashboard_type:

      .. rst-class:: ansible-option-title

      **dashboard_type**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-dashboard_type" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`string`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      The dashboard format. The module detects the format from the definition if you omit this option.

      Updates must use the existing dashboard format.


      .. rst-class:: ansible-option-line

      :ansible-option-choices:`Choices:`

      - :ansible-option-choices-entry:`"simplexml"`
      - :ansible-option-choices-entry:`"dashboard\_studio"`


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-definition"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-definition:

      .. rst-class:: ansible-option-title

      **definition**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-definition" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`any`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      A complete SimpleXML dashboard or form, a Dashboard Studio JSON string, or a Studio dictionary.

      Creation requires a definition. For a file on the controller, use the :ref:`ansible.builtin.file <ansible_collections.ansible.builtin.file_lookup>` lookup.

      Supply a :literal:`layout` dictionary in the Studio definition. The module adds the XML that Splunk requires.


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-label"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-label:

      .. rst-class:: ansible-option-title

      **label**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-label" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`string`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      The dashboard title. This value overrides the title in the definition.

      If the definition omits the title, the module retains the current title or uses the new dashboard ID.


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-name"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-name:

      .. rst-class:: ansible-option-title

      **name**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-name" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`string` / :ansible-option-required:`required`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      The dashboard ID in Splunk. This ID is independent of the display title.


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-owner"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-owner:

      .. rst-class:: ansible-option-title

      **owner**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-owner" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`string`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      Select the current owner. Supply the owner if the same app and ID match several dashboards.

      New dashboards use the authenticated user by default. This option does not transfer ownership.


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-permissions"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-permissions:

      .. rst-class:: ansible-option-title

      **permissions**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-permissions" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`dictionary`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      Set access to the dashboard. Omitted settings retain their current values.

      Role lists apply to :literal:`app` and :literal:`global` sharing. Private dashboards have no role grants.


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-indent"></div><div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-permissions/read_roles"></div>

      .. raw:: latex

        \hspace{0.02\textwidth}\begin{minipage}[t]{0.3\textwidth}

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-permissions/read_roles:

      .. rst-class:: ansible-option-title

      **read_roles**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-permissions/read_roles" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`list` / :ansible-option-elements:`elements=string`

      .. raw:: html

        </div>

      .. raw:: latex

        \end{minipage}

    - .. raw:: html

        <div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">

      Roles that can read a shared dashboard. An empty list clears explicit read access.


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-indent"></div><div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-permissions/sharing"></div>

      .. raw:: latex

        \hspace{0.02\textwidth}\begin{minipage}[t]{0.3\textwidth}

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-permissions/sharing:

      .. rst-class:: ansible-option-title

      **sharing**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-permissions/sharing" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`string`

      .. raw:: html

        </div>

      .. raw:: latex

        \end{minipage}

    - .. raw:: html

        <div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">

      Set the sharing scope. New dashboards are private by default.

      Use :literal:`user` for private dashboards, :literal:`app` for one app, or :literal:`global` for all apps.


      .. rst-class:: ansible-option-line

      :ansible-option-choices:`Choices:`

      - :ansible-option-choices-entry:`"user"`
      - :ansible-option-choices-entry:`"app"`
      - :ansible-option-choices-entry:`"global"`


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-indent"></div><div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-permissions/write_roles"></div>

      .. raw:: latex

        \hspace{0.02\textwidth}\begin{minipage}[t]{0.3\textwidth}

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-permissions/write_roles:

      .. rst-class:: ansible-option-title

      **write_roles**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-permissions/write_roles" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`list` / :ansible-option-elements:`elements=string`

      .. raw:: html

        </div>

      .. raw:: latex

        \end{minipage}

    - .. raw:: html

        <div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">

      Roles that can change a shared dashboard. An empty list clears explicit write access.


      .. raw:: html

        </div>


  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-state"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__parameter-state:

      .. rst-class:: ansible-option-title

      **state**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-state" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`string`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      Use :literal:`present` to create or update a dashboard. Use :literal:`absent` to remove it.


      .. rst-class:: ansible-option-line

      :ansible-option-choices:`Choices:`

      - :ansible-option-choices-entry-default:`"present"` :ansible-option-choices-default-mark:`← (default)`
      - :ansible-option-choices-entry:`"absent"`


      .. raw:: html

        </div>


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

      .. _ansible_collections.splunk.es.splunk_dashboard_module__attribute-check_mode:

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

      Predict changes without writing to Splunk.


      .. raw:: html

        </div>



.. Notes


.. Seealso


.. Examples

Examples
--------

.. code-block:: yaml+jinja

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



.. Facts


.. Return values

Return Values
-------------
Common return values are documented :ref:`here <common_return_values>`, the following are the fields unique to this module:

.. tabularcolumns:: \X{1}{3}\X{2}{3}

.. list-table::
  :width: 100%
  :widths: auto
  :header-rows: 1
  :class: longtable ansible-option-table

  * - Key
    - Description

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="return-changed"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__return-changed:

      .. rst-class:: ansible-option-title

      **changed**

      .. raw:: html

        <a class="ansibleOptionLink" href="#return-changed" title="Permalink to this return value"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`boolean`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      Whether the dashboard requires a change.


      .. rst-class:: ansible-option-line

      :ansible-option-returned-bold:`Returned:` always


      .. raw:: html

        </div>


  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="return-dashboard"></div>

      .. _ansible_collections.splunk.es.splunk_dashboard_module__return-dashboard:

      .. rst-class:: ansible-option-title

      **dashboard**

      .. raw:: html

        <a class="ansibleOptionLink" href="#return-dashboard" title="Permalink to this return value"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`dictionary`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      Dashboard settings in the format that :ref:`splunk.es.splunk\_dashboard\_info <ansible_collections.splunk.es.splunk_dashboard_info_module>` returns.


      .. rst-class:: ansible-option-line

      :ansible-option-returned-bold:`Returned:` success


      .. raw:: html

        </div>


  * - .. raw:: html

        <div class="ansible-option-indent"></div><div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="return-dashboard/after"></div>

      .. raw:: latex

        \hspace{0.02\textwidth}\begin{minipage}[t]{0.3\textwidth}

      .. _ansible_collections.splunk.es.splunk_dashboard_module__return-dashboard/after:

      .. rst-class:: ansible-option-title

      **after**

      .. raw:: html

        <a class="ansibleOptionLink" href="#return-dashboard/after" title="Permalink to this return value"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`dictionary`

      .. raw:: html

        </div>

      .. raw:: latex

        \end{minipage}

    - .. raw:: html

        <div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">

      The resulting dashboard or null after deletion. Check mode returns the predicted settings.


      .. rst-class:: ansible-option-line

      :ansible-option-returned-bold:`Returned:` success


      .. raw:: html

        </div>


  * - .. raw:: html

        <div class="ansible-option-indent"></div><div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="return-dashboard/before"></div>

      .. raw:: latex

        \hspace{0.02\textwidth}\begin{minipage}[t]{0.3\textwidth}

      .. _ansible_collections.splunk.es.splunk_dashboard_module__return-dashboard/before:

      .. rst-class:: ansible-option-title

      **before**

      .. raw:: html

        <a class="ansibleOptionLink" href="#return-dashboard/before" title="Permalink to this return value"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`dictionary`

      .. raw:: html

        </div>

      .. raw:: latex

        \end{minipage}

    - .. raw:: html

        <div class="ansible-option-indent-desc"></div><div class="ansible-option-cell">

      The previous dashboard or null if it did not exist.


      .. rst-class:: ansible-option-line

      :ansible-option-returned-bold:`Returned:` success


      .. raw:: html

        </div>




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
