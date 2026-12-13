# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Manage one native HTTP Event Collector token."""

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.hec import (
    FIELDS,
    HecError,
    HecRequest,
    api_payload,
    build_api_path,
    normalize_indexes,
    read_token,
    redact_token,
    token_changes,
    token_path,
    validate_name,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import check_argspec
from ansible_collections.splunk.es.plugins.modules.splunk_hec_token import DOCUMENTATION


class ActionModule(ActionBase):
    """Create, update, or delete a token without changing the shared listener."""

    def fail_json(self, msg):
        """Raise an action failure with a caller-supplied safe message."""
        raise AnsibleActionFail(msg)

    def _desired(self):
        """Read supplied settings and preserve explicit false and empty values."""
        args = self._task.args
        desired = {key: args[key] for key in FIELDS if args.get(key) is not None}
        desired["name"] = args["name"]

        if "allowed_indexes" in desired:
            indexes = desired["allowed_indexes"]

            if any(not item.strip() or "," in item for item in indexes):
                self.fail_json("Each allowed index must be a nonempty name without commas.")

            desired["allowed_indexes"] = normalize_indexes(indexes)

        return desired

    def _verify(self, request, base, desired, before=None):
        """Read back settings and verify that ordinary writes preserve the secret.

        Args:
            request: The HEC request helper.
            base: The selected collection endpoint.
            desired: Settings that Splunk must apply.
            before: The configuration before an update, if the token existed.

        Returns:
            The configuration returned after the write.
        """
        after = read_token(request, base, desired["name"])

        if after is None or token_changes(after, desired):
            self.fail_json("Splunk did not apply the requested HEC token settings.")

        if before and before.get("token") != after.get("token"):
            self.fail_json("Splunk changed the HEC token value during a configuration update.")

        return after

    def _set_disabled(self, request, base, desired):
        """Apply the disabled state only when the current state differs."""
        if "disabled" not in desired:
            return

        current = read_token(request, base, desired["name"])

        if current is None:
            self.fail_json("Splunk did not return the HEC token after creation or update.")

        if current.get("disabled") == desired["disabled"]:
            return

        action = "disable" if desired["disabled"] else "enable"
        request.write(token_path(base, desired["name"]) + "/" + action, {})

    def _present(self, request, base, before, desired):
        """Create or partially update a token, or predict the result in check mode.

        Returns:
            The resulting configuration and whether a write is required.
        """
        if before is None and "allowed_indexes" in desired and "index" not in desired:
            self.fail_json("Token creation with allowed_indexes requires index.")

        changes = desired if before is None else token_changes(before, desired)
        after = {**(before or {}), **desired}

        if not changes or self._task.check_mode:
            return after, bool(changes)

        path = base if before is None else token_path(base, desired["name"])
        payload = api_payload(changes)

        if before is not None and "allowed_indexes" in changes:
            # Native HEC updates require the default index with the allowed indexes.
            if "index" not in after:
                self.fail_json("Splunk did not return the default index required for this update.")

            payload["index"] = after["index"]

        if payload:
            request.write(path, payload)

        self._set_disabled(request, base, desired)
        return self._verify(request, base, desired, before), True

    def _absent(self, request, base, before, name):
        """Delete an existing token, or predict deletion without a write."""
        if before is None:
            return None, False

        if not self._task.check_mode:
            request.delete_by_path(token_path(base, name))

            if read_token(request, base, name) is not None:
                self.fail_json("Splunk did not delete the requested HEC token.")

        return None, True

    def run(self, tmp=None, task_vars=None):
        """Validate arguments, apply one token state, and return masked results."""
        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        result["changed"] = False

        if not check_argspec(self, result, DOCUMENTATION, remove_empty=False):
            return result

        try:
            return self._run_validated(result)
        except HecError as error:
            raise AnsibleActionFail(str(error)) from error

    def _run_validated(self, result):
        """Process validated arguments through the native HEC API.

        Args:
            result: The initial action result with changed set to false.

        Returns:
            The action result after token configuration or query operations.

        Raises:
            HecError: The native API returns an invalid response or rejects a request.
        """
        desired = self._desired()
        validate_name(desired["name"])
        base = build_api_path(self._task.args)
        request = HecRequest(self, Connection(self._connection.socket_path))
        before = read_token(request, base, desired["name"])

        if self._task.args["state"] == "absent":
            after, changed = self._absent(request, base, before, desired["name"])
        else:
            after, changed = self._present(request, base, before, desired)

        result["changed"] = changed
        result["hec_token"] = {"before": redact_token(before), "after": redact_token(after)}
        return result
