# Copyright 2024 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


from __future__ import absolute_import, division, print_function


__metaclass__ = type
"""
The action plugin file for splunk_correlation_search_info
"""

import json
import re

from urllib.parse import quote

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.splunk import (
    SplunkRequest,
    check_argspec,
)
from ansible_collections.splunk.es.plugins.modules.splunk_correlation_search_info import (
    DOCUMENTATION,
)


class ActionModule(ActionBase):
    """action module"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._result = None
        self.api_object = "servicesNS/nobody/SplunkEnterpriseSecuritySuite/saved/searches"

    def fail_json(self, msg):
        """Replace the AnsibleModule fail_json here
        :param msg: The message for the failure
        :type msg: str
        """
        msg = msg.replace("(basic.py)", self._task.action)
        raise AnsibleActionFail(msg)

    def run(self, tmp=None, task_vars=None):
        self._supports_check_mode = True
        self._result = super().run(tmp, task_vars)

        if not check_argspec(self, self._result, DOCUMENTATION):
            return self._result

        conn = Connection(self._connection.socket_path)

        conn_request = SplunkRequest(
            action_module=self,
            connection=conn,
            not_rest_data_keys=["name", "enrich_annotations"],
        )

        search_name = self._task.args.get("name")

        try:
            if search_name:
                # Query specific correlation search by name
                query_dict = conn_request.get_by_path(
                    f"{self.api_object}/{quote(search_name)}",
                )
            else:
                # Query all correlation searches
                query_dict = conn_request.get_by_path(self.api_object)

            self._result["changed"] = False
            self._result["correlation_searches"] = query_dict

        except Exception as e:
            # Handle 404 or other errors gracefully
            error_msg = str(e)
            if "404" in error_msg or "not found" in error_msg.lower():
                self._result["changed"] = False
                self._result["correlation_searches"] = {}
            else:
                self.fail_json(
                    msg=f"Failed to query correlation search(es): {error_msg}",
                )

        if self._task.args.get("enrich_annotations"):
            try:
                self._result["mitre_attack_details"] = self._enrich_annotations(
                    conn_request, self._result["correlation_searches"]
                )
            except Exception as error:
                self._result.setdefault("warnings", []).append(
                    f"MITRE ATT&CK enrichment was omitted: {error}"
                )

        return self._result

    @staticmethod
    def _annotation_technique_ids(entry):
        """Parse and validate technique IDs from one saved search."""
        raw = entry.get("content", {}).get("action.correlationsearch.annotations")
        annotations = json.loads(raw) if raw else {}
        if not isinstance(annotations, dict):
            raise ValueError(f"Invalid annotations for search {entry['name']}.")
        ids = annotations.get("mitre_attack", [])
        if not isinstance(ids, list) or any(
            not isinstance(value, str)
            or not re.fullmatch(r"T\d{4}(?:\.\d{3})?", value, flags=re.ASCII)
            for value in ids
        ):
            raise ValueError(f"Invalid MITRE technique IDs for search {entry['name']}.")
        return list(dict.fromkeys(ids))

    def _enrich_annotations(self, request, response):
        """Read technique details without changing the saved configuration."""
        searches = {
            entry["name"]: self._annotation_technique_ids(entry)
            for entry in response.get("entry", [])
        }

        technique_ids = sorted({value for ids in searches.values() for value in ids})
        details = {}
        if technique_ids:
            rows = request.run_search(
                "servicesNS/nobody/SplunkEnterpriseSecuritySuite",
                "| inputlookup strict=true mitre_attack_lookup"
                " | search mitre_technique_id IN ("
                + ", ".join(json.dumps(value) for value in technique_ids)
                + ") | stats values(mitre_technique) as technique_name"
                " values(mitre_tactic) as tactics by mitre_technique_id"
                " | eval technique_name=mvindex(technique_name, 0)",
            )
            for row in rows:
                tactics = row.get("tactics") or []
                details[row["mitre_technique_id"]] = {
                    "technique_name": row.get("technique_name") or None,
                    "tactics": sorted(set(tactics if isinstance(tactics, list) else [tactics])),
                }

        return {
            name: [
                {
                    "technique_id": value,
                    **details.get(value, {"technique_name": None, "tactics": []}),
                }
                for value in ids
            ]
            for name, ids in searches.items()
        }
