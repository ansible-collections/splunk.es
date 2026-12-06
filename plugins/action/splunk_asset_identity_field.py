# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Manage one custom asset or identity field."""

import json

from typing import Any, Optional

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase
from ansible.utils.display import Display

from ansible_collections.splunk.es.plugins.module_utils.asset_identity import (
    AssetIdentityError,
    NATIVE_NAMES,
    RESERVED,
    action_context,
    base_path,
    builtin_fields,
    fail,
    identifier,
    validate_options,
)
from ansible_collections.splunk.es.plugins.module_utils.asset_identity_field import (
    FIELD_FLAGS,
    read_spec,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec

from ansible_collections.splunk.es.plugins.modules.splunk_asset_identity_field import DOCUMENTATION

display = Display()


class ActionModule(ActionBase):
    """Manage one custom asset or identity field."""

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
        """Validate task options and manage one custom asset or identity field.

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
            "splunk_asset_identity_field: "
            f"lookup_type={params['lookup_type']}, name={params['name']}, "
            f"state={params['state']}, check_mode={self._task.check_mode}"
        )

        connection = Connection(self._connection.socket_path)
        request = SplunkRequest(
            action_module=self,
            connection=connection,
        )

        field_result = self._manage_field(
            request=request,
            base=base_path(params),
            params=params,
            check_mode=self._task.check_mode,
        )
        result.update(field_result)

        display.vvv(
            "splunk_asset_identity_field: "
            f"changed={result['changed']}, failed={result.get('failed', False)}"
        )

        return result

    def _field_present(
        self, before: Optional[dict[str, Any]], params: dict[str, Any]
    ) -> dict[str, Any]:
        """Build the desired field definition from supplied settings."""

        after = dict(
            before
            or {
                "name": params["name"],
                "is_key": False,
                "is_tag": False,
                "is_mv": False,
                "mv_limit": 25,
            }
        )

        for key, native in FIELD_FLAGS.items():
            if params.get(key) is not None:
                after[native] = params[key]

        if not after["is_mv"] and params.get("multivalue_limit") is not None:
            fail("multivalue_limit requires a multivalue field.")

        maximum = 25 if after["is_key"] and params["lookup_type"] == "asset" else 100
        if not 1 <= after["mv_limit"] <= maximum:
            fail("The multivalue limit exceeds the supported field range.")

        return after

    def _manage_field(
        self, request: Any, base: str, params: dict[str, Any], check_mode: bool
    ) -> dict[str, Any]:
        """Apply one custom field change and preserve unrelated definitions.

        Check mode returns predicted field state without writing configuration.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            params: The validated custom field options.
            check_mode: Whether to predict the change without writing.

        Returns:
            The previous and resulting field definitions, change status, and any write failure.
        """

        builtins = self._validate_field_name(params)

        spec = read_spec(request, base)
        entity = params["lookup_type"]
        before = next((item for item in spec[entity] if item["name"] == params["name"]), None)
        after = None if params["state"] == "absent" else self._field_present(before, params)
        self._check_custom_capacity(spec[entity], builtins, before, after)
        changed = before != after
        if changed and (not check_mode):
            failure = self._persist_field(request, base, params, spec, before, after)
            if failure:
                return failure

        return {
            "changed": changed,
            "before": before,
            "after": after,
            "enrichment_status": "pending" if changed else "unchanged",
        }

    def _validate_field_name(self, params: dict[str, Any]) -> set[str]:
        """Protect generated and built-in fields before reading shared state."""

        name = identifier(params["name"])
        builtins = {NATIVE_NAMES.get(key, key) for key in builtin_fields(params["lookup_type"])}
        if name in RESERVED or name in builtins:
            fail("Built-in and generated ES fields cannot be managed as custom fields.")

        if params["lookup_type"] == "identity" and params.get("key"):
            fail("Custom identity key changes are not supported by this module.")

        return builtins

    def _check_custom_capacity(
        self,
        fields: list[dict[str, Any]],
        builtins: set[str],
        before: Optional[dict[str, Any]],
        after: Optional[dict[str, Any]],
    ) -> None:
        """Enforce the shared field ceiling only when adding a definition."""

        if after is None or before is not None:
            return

        if sum((item["name"] not in builtins for item in fields)) >= 20:
            fail("The entity type already has 20 custom fields.")

    def _write_spec(
        self, request: Any, base: str, before: dict[str, Any], after: dict[str, Any]
    ) -> None:
        """Check shared field state before and after one native write.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            before: The complete specification read before planning.
            after: The complete desired specification, including unchanged entity types.
        """

        if read_spec(request, base) != before:
            fail("The shared field configuration changed. Run the task again with one writer.")

        request.create_update(
            base + "/configs/conf-inputs/identity_manager",
            data={"field_spec": json.dumps(after)},
            json_payload=False,
            content_type="application/x-www-form-urlencoded",
        )

        if read_spec(request, base) != after:
            fail("Splunk did not retain the requested field configuration.")

    def _failed_field_write(
        self,
        request: Any,
        base: str,
        params: dict[str, Any],
        before: Optional[dict[str, Any]],
        error: AssetIdentityError,
    ) -> dict[str, Any]:
        """Read the actual field definition after an interrupted shared write."""

        result = {"failed": True, "before": before, "msg": str(error)}

        try:
            fields = read_spec(request, base)[params["lookup_type"]]
            after = next((item for item in fields if item["name"] == params["name"]), None)
            result.update(changed=before != after, after=after)
        except AssetIdentityError:
            result.update(changed=True, may_have_changed=True, outcome="unknown")

        return result

    def _persist_field(
        self,
        request: Any,
        base: str,
        params: dict[str, Any],
        spec: dict[str, Any],
        before: Optional[dict[str, Any]],
        after: Optional[dict[str, Any]],
    ) -> Optional[dict[str, Any]]:
        """Change one definition while retaining all unrelated native field settings."""

        entity = params["lookup_type"]
        desired = dict(spec)
        desired[entity] = [item for item in spec[entity] if item["name"] != params["name"]]
        if after:
            desired[entity].append(after)

        try:
            self._write_spec(request, base, spec, desired)
        except AssetIdentityError as error:
            return self._failed_field_write(request, base, params, before, error)

        return None
