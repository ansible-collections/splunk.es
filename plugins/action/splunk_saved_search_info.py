# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Read saved searches through the collection HTTPAPI connection."""

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.saved_search import (
    clean,
    list_searches,
    normalize,
    redact,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec
from ansible_collections.splunk.es.plugins.modules.splunk_saved_search_info import DOCUMENTATION


class ActionModule(ActionBase):
    """Return all accessible saved searches that satisfy the supplied filters."""

    def fail_json(self, msg):
        """Raise an action failure without exposing an arbitrary API response."""

        raise AnsibleActionFail(
            "The saved search query failed. Check connection access and API availability."
        )

    def run(self, tmp=None, task_vars=None):
        """Validate filters, read all pages, and return masked normalized resources."""

        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        if not check_argspec(self, result, DOCUMENTATION, remove_empty=False):
            return result

        args = clean(self._task.args)
        if "name" in args and "name_pattern" in args:
            result.update(failed=True, msg="name and name_pattern are mutually exclusive.")
            return result

        request = SplunkRequest(self, Connection(self._connection.socket_path))
        entries = list_searches(request, args)
        searches = [redact(normalize(entry)) for entry in entries]
        searches.sort(
            key=lambda item: (
                item["app_context"] or "",
                item["permissions"]["owner"] or "",
                item["name"],
            )
        )
        result.update(changed=False, saved_searches=searches)
        return result
