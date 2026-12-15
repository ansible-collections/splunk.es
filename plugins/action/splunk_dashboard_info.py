# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Query Splunk dashboards through the collection HTTPAPI connection."""

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.dashboard import describe, read_views
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec
from ansible_collections.splunk.es.plugins.modules.splunk_dashboard_info import DOCUMENTATION


class ActionModule(ActionBase):
    """Read dashboards that match the selected filters."""

    _supports_check_mode = True

    def fail_json(self, msg):
        """Report a Splunk request failure to Ansible."""

        raise AnsibleActionFail(msg)

    def run(self, tmp=None, task_vars=None):
        """Apply the same filters in normal and check mode. Include read-only legacy views."""

        result = super().run(tmp, task_vars)
        result["changed"] = False

        if not check_argspec(
            self,
            result,
            DOCUMENTATION,
            remove_empty=False,
            schema_conditionals={"mutually_exclusive": [["name", "name_pattern"]]},
        ):
            return result

        request = SplunkRequest(self, Connection(self._connection.socket_path))

        try:
            entries = read_views(request, self._task.args)
        except ValueError as error:
            raise AnsibleActionFail(str(error)) from error

        dashboards = []
        for entry in entries:
            try:
                dashboards.append(describe(entry))
            except ValueError as error:
                acl = entry["acl"]
                result.setdefault("warnings", []).append(
                    f"Skipped dashboard '{entry['name']}' in app '{acl['app']}' "
                    f"for owner '{acl['owner']}'. {error}"
                )

        dashboards.sort(key=lambda item: (item["app_context"], item["owner"], item["name"]))
        result["dashboards"] = dashboards
        return result
