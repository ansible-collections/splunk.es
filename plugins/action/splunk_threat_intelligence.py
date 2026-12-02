# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Manage native threat intelligence source configuration."""

from typing import Any, Optional

from ansible.errors import AnsibleActionFail
from ansible.module_utils.common.parameters import remove_values
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec
from ansible_collections.splunk.es.plugins.module_utils.threat_intelligence import (
    SOURCE_FIELDS,
    build_source_api_path,
    normalize_source,
    read_sources,
    redact_source,
    sensitive_values,
    source_path,
    validate_source,
)
from ansible_collections.splunk.es.plugins.modules.splunk_threat_intelligence import DOCUMENTATION


class ActionModule(ActionBase):
    """Create, update, or delete one threat intelligence source."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.api_object = None
        self._sensitive_values = set()

    def fail_json(self, msg: str) -> None:
        """Raise an action failure after masking supplied and stored credentials."""
        values = self._sensitive_values.copy()
        values.update(sensitive_values(self._task.args))
        raise AnsibleActionFail(remove_values(msg, values))

    def _build_source_params(self) -> dict[str, Any]:
        """Build source parameters from the supplied task arguments.

        Keep explicit false, zero, and empty string values for updates.

        Returns:
            The source name and normalized source settings.
        """
        params = self._task.args
        content = {key: params[key] for key in SOURCE_FIELDS if params.get(key) is not None}
        source = normalize_source({"name": params["name"], "content": content})

        # Keep the submitted name so validation rejects the API prefix.
        source["name"] = params["name"]
        return source

    def _validate_params(self, source: dict[str, Any]) -> None:
        """Validate the source settings and require one app for management.

        Args:
            source: The normalized source parameters.
        """
        api_app = self._task.args["api_app"]
        if not api_app or api_app in ("-", "*"):
            self.fail_json(msg="Use a specific nonempty API app for source management.")

        error = validate_source(source)
        if error:
            self.fail_json(msg=error)

    @staticmethod
    def _get_source_changes(
        before: dict[str, Any],
        desired: dict[str, Any],
    ) -> dict[str, Any]:
        """Compare supplied settings with the existing source.

        Args:
            before: The existing source.
            desired: The settings to compare. Unspecified settings remain unchanged.

        Returns:
            The supplied settings that require a change.
        """
        changes = {}

        for key, value in desired.items():
            if key == "name":
                continue

            # Treat an omitted string setting as empty when comparing values.
            default = "" if isinstance(value, str) else None
            if before.get(key, default) != value:
                changes[key] = value

        return changes

    @staticmethod
    def _map_source_to_api(changes: dict[str, Any]) -> dict[str, Any]:
        """Convert changed source settings to native API form values.

        Args:
            changes: The source settings to send.

        Returns:
            A payload with boolean values encoded as 1 or 0.
        """
        payload = {}

        for key, value in changes.items():
            # The disabled state uses a separate action endpoint.
            if key == "disabled":
                continue
            if isinstance(value, bool):
                value = "1" if value else "0"
            payload[key] = value

        return payload

    def _get_source(
        self,
        conn_request: SplunkRequest,
        name: str,
    ) -> tuple[str, Optional[dict[str, Any]]]:
        """Get one source by its exact name in the selected app.

        Args:
            conn_request: The Splunk request helper.
            name: The source name without the API prefix.

        Returns:
            The server name and source configuration. An absent source has configuration None.
        """
        matches = [
            (server_name, source)
            for server_name, source in read_sources(conn_request, self.api_object)
            if source["name"] == name
        ]

        if len(matches) > 1:
            self.fail_json(msg="Multiple sources match the name in the selected app.")

        return matches[0] if matches else (name, None)

    def _verify_source_update(
        self,
        conn_request: SplunkRequest,
        name: str,
        changes: dict[str, Any],
    ) -> dict[str, Any]:
        """Read the source again and verify that Splunk applied the settings.

        Args:
            conn_request: The Splunk request helper.
            name: The source name without the API prefix.
            changes: The settings sent to Splunk.

        Returns:
            The source configuration returned by Splunk after the write.
        """
        matches = [
            source
            for _server_name, source in read_sources(conn_request, self.api_object)
            if source["name"] == name
        ]

        if len(matches) != 1:
            self.fail_json(msg="Splunk did not return the source after the configuration change.")

        after = matches[0]
        if self._get_source_changes(after, changes):
            self.fail_json(msg="Splunk did not apply the requested source settings.")

        return after

    def _validate_parser_options(
        self,
        desired: dict[str, Any],
        after: dict[str, Any],
    ) -> None:
        """Validate combined parser settings when a parser option is supplied.

        Args:
            desired: The supplied source parameters.
            after: The source configuration after applying the parameters.
        """
        if "delim_regex" not in desired and "extract_regex" not in desired:
            return

        parser_settings = {key: after.get(key) for key in ("name", "delim_regex", "extract_regex")}
        error = validate_source(parser_settings)
        if error:
            self.fail_json(msg=error)

    def _set_source_disabled(
        self,
        conn_request: SplunkRequest,
        name: str,
        settings: dict[str, Any],
    ) -> None:
        """Apply a supplied disabled state through the source action endpoint.

        Args:
            conn_request: The Splunk request helper.
            name: The source name without the API prefix.
            settings: Source settings that can include a disabled state.
        """
        if "disabled" not in settings:
            return

        server_name, current = self._get_source(conn_request, name)
        if current is None:
            return self.fail_json(
                msg="Splunk did not return the source after the configuration change.",
            )
        if current.get("disabled") == settings["disabled"]:
            return

        action = "disable" if settings["disabled"] else "enable"
        path = source_path(self.api_object, server_name) + "/" + action
        conn_request.create_update(path, data=None)

    def _create_source(
        self,
        conn_request: SplunkRequest,
        desired: dict[str, Any],
    ) -> tuple[dict[str, Any], bool]:
        """Create a source, or predict creation in check mode.

        Args:
            conn_request: The Splunk request helper.
            desired: The supplied source parameters, including the source name.

        Returns:
            The resulting source configuration and True for the creation change.
        """
        if not desired.get("url") or not desired.get("type"):
            self.fail_json(msg="Source creation requires url and type.")

        self._validate_parser_options(desired, desired)
        if self._task.check_mode:
            return desired.copy(), True

        payload = self._map_source_to_api(desired)
        conn_request.create_update(self.api_object, data=payload)
        self._set_source_disabled(conn_request, desired["name"], desired)
        after = self._verify_source_update(conn_request, desired["name"], desired)
        return after, True

    def _update_source(
        self,
        conn_request: SplunkRequest,
        server_name: str,
        desired: dict[str, Any],
        before: dict[str, Any],
    ) -> tuple[dict[str, Any], bool]:
        """Update supplied source settings, or predict the result in check mode.

        Args:
            conn_request: The Splunk request helper.
            server_name: The source name returned by the API.
            desired: The supplied source parameters.
            before: The existing source configuration.

        Returns:
            The resulting source configuration and whether a change is required.
        """
        after = before.copy()
        after.update(desired)
        self._validate_parser_options(desired, after)

        changes = self._get_source_changes(before, desired)
        changed = bool(changes)
        if not changed or self._task.check_mode:
            return after, changed

        path = source_path(self.api_object, server_name)
        payload = self._map_source_to_api(changes)
        if payload:
            # The edit handler requires these fields for every configuration update.
            payload.update(
                description=after.get("description", ""),
                type=after["type"],
                url=after["url"],
            )
            conn_request.create_update(path, data=payload)
        self._set_source_disabled(conn_request, desired["name"], changes)
        after = self._verify_source_update(conn_request, desired["name"], changes)
        return after, True

    def _ensure_present(
        self,
        conn_request: SplunkRequest,
        server_name: str,
        desired: dict[str, Any],
        before: Optional[dict[str, Any]],
    ) -> tuple[dict[str, Any], bool]:
        """Select source creation or update from the current configuration.

        Args:
            conn_request: The Splunk request helper.
            server_name: The source name returned by the API.
            desired: The supplied source parameters.
            before: The existing source, or None when the source is absent.

        Returns:
            The resulting source configuration and whether a change is required.
        """
        if before is None:
            return self._create_source(conn_request, desired)

        return self._update_source(conn_request, server_name, desired, before)

    def _ensure_absent(
        self,
        conn_request: SplunkRequest,
        server_name: str,
        before: Optional[dict[str, Any]],
    ) -> tuple[None, bool]:
        """Delete an existing source, or predict deletion in check mode.

        Args:
            conn_request: The Splunk request helper.
            server_name: The source name returned by the API.
            before: The existing source, or None when the source is absent.

        Returns:
            None for the resulting configuration and whether a change is required.
        """
        changed = before is not None
        if changed and not self._task.check_mode:
            conn_request.delete_by_path(source_path(self.api_object, server_name))

        return None, changed

    def run(self, tmp=None, task_vars=None):
        """Validate arguments, apply the requested state, and return source settings."""
        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        result["changed"] = False

        if not check_argspec(
            self,
            result,
            DOCUMENTATION,
            remove_empty=False,
            schema_conditionals={"argument_spec": {"post_args": {"no_log": True}}},
        ):
            return result

        desired = self._build_source_params()
        self._validate_params(desired)
        self.api_object = build_source_api_path(self._task.args["api_app"])

        conn_request = SplunkRequest(
            action_module=self,
            connection=Connection(self._connection.socket_path),
        )
        server_name, before = self._get_source(conn_request, desired["name"])
        self._sensitive_values = sensitive_values(before or {})

        if self._task.args["state"] == "absent":
            after, changed = self._ensure_absent(conn_request, server_name, before)
        else:
            after, changed = self._ensure_present(conn_request, server_name, desired, before)

        result["changed"] = changed
        result["threat_intelligence"] = {
            "before": redact_source(before),
            "after": redact_source(after),
        }
        return result
