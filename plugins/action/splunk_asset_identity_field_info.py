# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Read asset or identity field definitions."""

from typing import Any, Optional

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase
from ansible.utils.display import Display

from ansible_collections.splunk.es.plugins.module_utils.asset_identity import (
    NATIVE_NAMES,
    action_context,
    base_path,
    builtin_fields,
    fail,
    revision,
    validate_options,
)
from ansible_collections.splunk.es.plugins.module_utils.asset_identity_field import (
    FIELD_FLAGS,
    read_spec,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec

from ansible_collections.splunk.es.plugins.modules.splunk_asset_identity_field_info import (
    DOCUMENTATION,
)

display = Display()


class ActionModule(ActionBase):
    """Read asset or identity field definitions."""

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
        """Validate task options and read asset or identity field definitions.

        Args:
            tmp: The temporary directory supplied by Ansible.
            task_vars: The variables available to the task.

        Returns:
            The combined Ansible result and field operation result.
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
            "splunk_asset_identity_field_info: "
            f"lookup_type={params['lookup_type']}, name={params.get('name')}"
        )

        connection = Connection(self._connection.socket_path)
        request = SplunkRequest(
            action_module=self,
            connection=connection,
        )

        field_result = self._field_info(
            request=request,
            base=base_path(params),
            params=params,
        )
        result.update(field_result)

        display.vvv(f"splunk_asset_identity_field_info: returned_count={len(result['fields'])}")

        return result

    def _public_field(self, item: dict[str, Any], entity: str) -> dict[str, Any]:
        """Return the stable public names of one native field definition."""

        builtins = {NATIVE_NAMES.get(name, name) for name in builtin_fields(entity)}

        return {
            "name": item["name"],
            "builtin": item["name"] in builtins,
            "native_name": item["name"],
            "type": "list" if item.get("is_mv") else "str",
            "storage_type": "str",
            **{key: item[native] for key, native in FIELD_FLAGS.items() if native in item},
        }

    def _field_info(self, request: Any, base: str, params: dict[str, Any]) -> dict[str, Any]:
        """Read the selected field definitions and their content revision."""

        spec = read_spec(request, base)
        fields = [
            self._public_field(item, params["lookup_type"]) for item in spec[params["lookup_type"]]
        ]
        custom_count = sum((not item["builtin"] for item in fields))
        if params.get("name"):
            fields = [item for item in fields if item["name"] == params["name"]]

        return {
            "changed": False,
            "fields": fields,
            "revision": revision(spec),
            "custom_field_count": custom_count,
            "custom_field_limit": 20,
            "case_sensitive_matching": None,
            "case_sensitive_matching_basis": "unavailable",
        }
