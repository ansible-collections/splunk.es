# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Read saved searches through the collection HTTPAPI connection."""

import re

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.saved_search import (
    INCOMPLETE_LISTING,
    INVALID_LISTING,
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

        if msg in (INVALID_LISTING, INCOMPLETE_LISTING):
            raise AnsibleActionFail(msg)

        status = re.match(r"Splunk httpapi returned error ([0-9]{3}) with message ", msg)
        if status:
            raise AnsibleActionFail(f"The saved search query failed with HTTP {status[1]}.")

        if msg.startswith("certificate "):
            raise AnsibleActionFail("The saved search query failed. Check the TLS certificate.")

        raise AnsibleActionFail("The saved search query failed. Check the Splunk connection.")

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

        for field in ("name", "name_pattern"):
            if field in args and not args[field].strip():
                result.update(failed=True, msg=f"Use a nonempty {field}.")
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
