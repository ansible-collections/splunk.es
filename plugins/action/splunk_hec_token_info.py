# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Query native HTTP Event Collector token configuration."""

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.hec import (
    HecRequest,
    build_api_path,
    read_token,
    read_tokens,
    redact_token,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import check_argspec
from ansible_collections.splunk.es.plugins.modules.splunk_hec_token_info import DOCUMENTATION


class ActionModule(ActionBase):
    """Read token settings with secret retrieval disabled by default."""

    def fail_json(self, msg):
        """Raise an action failure with a safe message."""
        raise AnsibleActionFail(msg)

    def run(self, tmp=None, task_vars=None):
        """Return matching tokens without changing Splunk configuration."""
        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        result["changed"] = False

        if not check_argspec(self, result, DOCUMENTATION, remove_empty=False):
            return result

        args = self._task.args
        base = build_api_path(args)
        request = HecRequest(self, Connection(self._connection.socket_path))

        if args.get("name") is not None:
            token = read_token(request, base, args["name"])
            tokens = [token] if token is not None else []
        else:
            tokens = read_tokens(request, base)

        if args.get("disabled") is not None:
            tokens = [token for token in tokens if token.get("disabled") == args["disabled"]]

        if args["include_token"]:
            self._task.no_log = True
            self._play_context.no_log = True
            result["_ansible_no_log"] = True
            result["tokens"] = tokens
        else:
            result["tokens"] = [redact_token(token) for token in tokens]

        return result
