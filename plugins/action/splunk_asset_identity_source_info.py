# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Read asset or identity source registrations."""

from typing import Any, Optional

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase
from ansible.utils.display import Display

from ansible_collections.splunk.es.plugins.module_utils.asset_identity import (
    action_context,
    base_path,
    fail,
    validate_options,
)
from ansible_collections.splunk.es.plugins.module_utils.asset_identity_source import read_sources
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec

from ansible_collections.splunk.es.plugins.modules.splunk_asset_identity_source_info import (
    DOCUMENTATION,
)

display = Display()


class ActionModule(ActionBase):
    """Read asset or identity source registrations."""

    def fail_json(self, msg: str) -> None:
        """Raise a domain error for a failed REST request.

        Args:
            msg: The failure message from the request helper.
        """

        fail(msg)

    def run(
        self,
        tmp: Optional[str] = None,
        task_vars: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Run the action and preserve supplied arguments for task retries.

        Args:
            tmp: The temporary directory supplied by Ansible.
            task_vars: The variables available to the task.

        Returns:
            The action result, including validation or resource state.

        Raises:
            AnsibleActionFail: A resource operation raised a domain error.
        """

        with action_context(self._task, AnsibleActionFail):
            return self._execute(tmp, task_vars)

    def _execute(
        self,
        tmp: Optional[str],
        task_vars: Optional[dict[str, Any]],
    ) -> dict[str, Any]:
        """Validate task options and read asset or identity source registrations.

        Args:
            tmp: The temporary directory supplied by Ansible.
            task_vars: The variables available to the task.

        Returns:
            The combined Ansible result and source operation result.
        """

        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        result["changed"] = False

        if not check_argspec(
            self,
            result,
            DOCUMENTATION,
            remove_empty=False,
        ):
            return result

        params = self._task.args
        validate_options(params)

        display.vvv(
            "splunk_asset_identity_source_info: "
            f"lookup_type={params['lookup_type']}, name={params.get('name')}, "
            f"offset={params['offset']}, limit={params['limit']}"
        )

        connection = Connection(self._connection.socket_path)
        request = SplunkRequest(
            action_module=self,
            connection=connection,
        )

        source_result = self._source_info(
            request=request,
            base=base_path(params),
            params=params,
        )
        result.update(source_result)

        display.vvv(
            "splunk_asset_identity_source_info: "
            f"returned_count={result['returned_count']}, matched_count={result['matched_count']}"
        )

        return result

    def _source_info(self, request: Any, base: str, params: dict[str, Any]) -> dict[str, Any]:
        """Return source configuration and the complete current precedence order."""

        all_sources = read_sources(request, base, params["lookup_type"])
        sources = [
            item for item in all_sources if not params.get("name") or item["name"] == params["name"]
        ]
        start, limit = (params["offset"], params["limit"])
        page = sources[start : start + limit] if limit else sources[start:]
        next_offset = start + len(page)

        return {
            "changed": False,
            "sources": page,
            "total_count": len(all_sources),
            "matched_count": len(sources),
            "returned_count": len(page),
            "next_offset": next_offset if next_offset < len(sources) else None,
            "ranking_order": [item["name"] for item in all_sources],
        }
