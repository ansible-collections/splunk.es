# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Query native threat intelligence sources."""

from typing import Any

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec
from ansible_collections.splunk.es.plugins.module_utils.threat_intelligence import (
    build_source_api_path,
    read_sources,
    redact_source,
)
from ansible_collections.splunk.es.plugins.modules.splunk_threat_intelligence_info import (
    DOCUMENTATION,
)


class ActionModule(ActionBase):
    """Read source configuration without changing it."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.api_object = None

    def fail_json(self, msg: str) -> None:
        """Raise an action failure for a source query."""
        raise AnsibleActionFail(msg)

    def _configure_api(self) -> None:
        """Validate the app selection and build the source endpoint."""
        api_app = self._task.args["api_app"]
        if not api_app:
            self.fail_json(msg="The API app must not be empty.")

        self.api_object = build_source_api_path(api_app)

    def get_sources(self, conn_request: SplunkRequest) -> list[dict[str, Any]]:
        """Read sources and apply all supplied filters.

        Args:
            conn_request: The Splunk request helper.

        Returns:
            Matching source configurations with sensitive values masked.
        """
        filters = {
            key: self._task.args[key]
            for key in ("name", "type", "disabled")
            if self._task.args.get(key) is not None
        }
        sources = []

        for _server_name, source in read_sources(conn_request, self.api_object):
            if all(source.get(key) == value for key, value in filters.items()):
                sources.append(redact_source(source))

        return sources

    def run(self, tmp=None, task_vars=None):
        """Validate arguments and return matching source configurations."""
        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        result["changed"] = False

        if not check_argspec(self, result, DOCUMENTATION, remove_empty=False):
            return result

        self._configure_api()
        conn_request = SplunkRequest(
            action_module=self,
            connection=Connection(self._connection.socket_path),
        )

        result["sources"] = self.get_sources(conn_request)
        return result
