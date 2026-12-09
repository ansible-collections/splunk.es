# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

import csv
import io

from copy import deepcopy

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase
from ansible.utils.display import Display

from ansible_collections.splunk.es.plugins.module_utils.lookup_table import (
    LOOKUP_RESOURCE,
    describe,
    namespace,
    read_rows,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec
from ansible_collections.splunk.es.plugins.modules.splunk_lookup_table_info import DOCUMENTATION


display = Display()


class ActionModule(ActionBase):
    """Manage lookup resources through the collection connection."""

    def fail_json(self, msg):
        """Report a native API failure."""

        raise AnsibleActionFail(msg)

    def run(self, tmp=None, task_vars=None):
        """Validate options and preserve arguments for task retries."""

        self._supports_check_mode = True
        arguments = deepcopy(self._task.args)
        result = super().run(tmp, task_vars)
        result["changed"] = False

        try:
            if not check_argspec(self, result, DOCUMENTATION, remove_empty=False):
                return result

            params = self._task.args

            display.vvv(
                f"splunk_lookup_table_info: name={params.get('name')}, check_mode={self._task.check_mode}"
            )

            request = SplunkRequest(self, Connection(self._connection.socket_path))

            return self._execute(request, params, result)
        except ValueError as error:
            raise AnsibleActionFail(str(error)) from error
        finally:
            self._task.args = arguments

    def _execute(self, request, params, result):
        """Return definitions and optional contents from their owning namespaces."""

        if params["offset"] < 0 or params["limit"] < 0:
            self.fail_json("offset and limit must not be negative.")

        base = namespace(params, wildcard=True)
        endpoint = request.resource_path(base, LOOKUP_RESOURCE, params.get("name"))
        tables = []

        for entry in request.get_resource_entries(endpoint):
            config = entry["content"]
            if not config.get("filename") and config.get("external_type") != "kvstore":
                continue

            acl = entry["acl"]
            # KV Store configuration requires the nobody namespace.
            storage_user = "nobody" if config.get("external_type") == "kvstore" else acl["owner"]
            context = namespace({"api_user": storage_user, "api_app": acl["app"]})
            table = describe(request, context, entry)
            if params.get("storage_type") and params["storage_type"] != table["storage_type"]:
                continue

            self._contents(request, context, table, params)
            tables.append(table)

        result.update(lookup_tables=tables, total_count=len(tables))

        return result

    @staticmethod
    def _csv_text(columns, rows):
        """Serialize parsed CSV values with their column order."""

        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

        return stream.getvalue()

    def _contents(self, request, context, table, params):
        """Read record counts and return only the requested page of contents."""

        rows = read_rows(request, context, table)
        table["entry_count"] = len(rows) if table["backing_exists"] else None
        columns = list(dict.fromkeys(key for row in rows for key in row))
        if table["storage_type"] == "csv":
            table["fields"] = [{"name": key, "type": "string"} for key in columns]

        if params["include_data"]:
            end = params["offset"] + params["limit"] if params["limit"] else None
            table["entries"] = rows[params["offset"] : end]
            if table["storage_type"] == "csv":
                table["csv_content"] = self._csv_text(columns, table["entries"]) if columns else ""
