.. Document meta

:orphan:

.. |antsibull-internal-nbsp| unicode:: 0xA0
    :trim:

.. meta::
  :antsibull-docs: 2.23.0

.. Anchors

.. _ansible_collections.splunk.es.splunk_saved_search_info_module:

.. Anchors: short name for ansible.builtin

.. Title

splunk.es.splunk_saved_search_info module -- Read Splunk saved searches
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

.. Collection note

.. note::
    This module is part of the `splunk.es collection <https://galaxy.ansible.com/ui/repo/published/splunk/es/>`_ (version 6.0.1).

    It is not included in ``ansible-core``.
    To check whether it is installed, run :code:`ansible-galaxy collection list`.

    To install it, use: :code:`ansible\-galaxy collection install splunk.es`.

    To use it in a playbook, specify: :code:`splunk.es.splunk_saved_search_info`.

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

- A saved search stores an SPL query in a Splunk app.
- Saved searches can run on a schedule and trigger alert actions.
- This module uses the Splunk platform REST API through the HTTPAPI connection.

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

      .. _ansible_collections.splunk.es.splunk_saved_search_info_module__parameter-app_context:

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

      The exact app name. Omit this field to query all accessible apps.


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-name"></div>

      .. _ansible_collections.splunk.es.splunk_saved_search_info_module__parameter-name:

      .. rst-class:: ansible-option-title

      **name**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-name" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`string`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      The exact saved search name. Supply a nonempty value. Mutually exclusive with :literal:`name\_pattern`.


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-name_pattern"></div>

      .. _ansible_collections.splunk.es.splunk_saved_search_info_module__parameter-name_pattern:

      .. rst-class:: ansible-option-title

      **name_pattern**

      .. raw:: html

        <a class="ansibleOptionLink" href="#parameter-name_pattern" title="Permalink to this option"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`string`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      A nonempty, case\-sensitive shell wildcard pattern for saved search names.


      .. raw:: html

        </div>

  * - .. raw:: html

        <div class="ansible-option-cell">
        <div class="ansibleOptionAnchor" id="parameter-owner"></div>

      .. _ansible_collections.splunk.es.splunk_saved_search_info_module__parameter-owner:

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

      The exact owner. Omit this field to query all accessible owners.


      .. raw:: html

        </div>


.. Attributes


.. Notes


.. Seealso


.. Examples

Examples
--------

.. code-block:: yaml+jinja

    - name: Read saved searches
      splunk.es.splunk_saved_search_info:
        app_context: search
        name_pattern: "ansible-*"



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
        <div class="ansibleOptionAnchor" id="return-saved_searches"></div>

      .. _ansible_collections.splunk.es.splunk_saved_search_info_module__return-saved_searches:

      .. rst-class:: ansible-option-title

      **saved_searches**

      .. raw:: html

        <a class="ansibleOptionLink" href="#return-saved_searches" title="Permalink to this return value"></a>

      .. ansible-option-type-line::

        :ansible-option-type:`list` / :ansible-option-elements:`elements=dictionary`

      .. raw:: html

        </div>

    - .. raw:: html

        <div class="ansible-option-cell">

      The matching saved searches, including configuration, permissions, disabled state, and next scheduled time. Sensitive action values are masked. The :literal:`track` field shows the boolean that Splunk returns. Splunk can return :literal:`false` for both automatic and disabled tracking.


      .. rst-class:: ansible-option-line

      :ansible-option-returned-bold:`Returned:` always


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
