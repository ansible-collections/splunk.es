# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function


__metaclass__ = type
"""Splunk module utilities for Ansible."""

# (c) 2018, Adam Miller (admiller@redhat.com)
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

import json
import re
import time
import uuid

from typing import Any, Optional


try:
    from ssl import CertificateError
except ImportError:
    from backports.ssl_match_hostname import CertificateError

from urllib.parse import quote, urlencode

from ansible.module_utils.common.text.converters import to_text
from ansible.module_utils.connection import ConnectionError as AnsibleConnectionError


try:
    from ansible_collections.ansible.utils.plugins.module_utils.common.argspec_validate import (
        AnsibleArgSpecValidator,
    )

    HAS_ANSIBLE_UTILS = True
except ImportError:
    HAS_ANSIBLE_UTILS = False
    AnsibleArgSpecValidator = None  # type: ignore[assignment,misc]

from ansible_collections.splunk.es.plugins.module_utils import dict_utils as utils
from ansible_collections.splunk.es.plugins.module_utils.splunk_utils import (
    DEFAULT_API_APP_SECURITY_SUITE,
)


FORM_CONTENT_TYPE = "application/x-www-form-urlencoded"


def check_argspec(
    action_module,
    result,
    documentation,
    remove_empty=True,
    schema_conditionals=None,
):
    """Validate module arguments against the argspec.

    Common helper function for action plugins to validate arguments.

    Args:
        action_module: The action plugin instance (self in ActionModule).
        result: The result dictionary to update on validation failure.
        documentation: The DOCUMENTATION string from the module.
        remove_empty: Remove empty values before validation when true.
        schema_conditionals: Optional argument validation settings.

    Returns:
        True if validation passed, False if validation failed.
    """
    if not HAS_ANSIBLE_UTILS:
        result["failed"] = True
        result["msg"] = (
            "The 'ansible.utils' collection is required but could not be imported. "
            "Install it with: ansible-galaxy collection install ansible.utils"
        )
        return False
    aav = AnsibleArgSpecValidator(
        data=(
            utils.remove_empties(action_module._task.args)
            if remove_empty
            else action_module._task.args
        ),
        schema=documentation,
        schema_format="doc",
        schema_conditionals=schema_conditionals,
        name=action_module._task.action,
    )
    valid, errors, action_module._task.args = aav.validate()
    if not valid:
        result["failed"] = True
        result["msg"] = errors
        return False
    return True


class SplunkRequest:
    """Handle HTTP requests to the Splunk REST API."""

    def __init__(
        self,
        action_module,
        connection,
        keymap=None,
        not_rest_data_keys=None,
    ):
        """Initialize SplunkRequest for action plugin usage.

        :param action_module: The action plugin module instance
        :param connection: The connection object to use for API requests
        :param keymap: Optional mapping of module params to API params
        :param not_rest_data_keys: List of keys to exclude from REST data
        """
        self.connection = connection
        self.connection.load_platform_plugins("splunk.es.splunk")
        self.module = action_module

        # The Splunk REST API endpoints often use keys that aren't pythonic so
        # we need to handle that with a mapping to allow keys to be proper
        # variables in the module argspec
        if keymap is None:
            self.keymap = {}
        else:
            self.keymap = keymap

        # This allows us to exclude specific argspec keys from being included by
        # the rest data that don't follow the splunk_* naming convention
        if not_rest_data_keys is None:
            self.not_rest_data_keys = []
        else:
            self.not_rest_data_keys = not_rest_data_keys
        self.not_rest_data_keys.append("validate_certs")

    def _httpapi_error_handle(self, method, uri, payload=None, headers=None):
        try:
            request_options = {"headers": headers} if headers is not None else {}
            code, response = self.connection.send_request(
                method,
                uri,
                payload=payload,
                **request_options,
            )

            if code == 404:
                if to_text("Object not found") in to_text(response) or to_text(
                    "Could not find object",
                ) in to_text(response):
                    return {}

            if not 200 <= code < 300:
                self.module.fail_json(
                    msg=f"Splunk httpapi returned error {code} with message {response}",
                )
                return None

            return response

        except AnsibleConnectionError as e:
            self.module.fail_json(
                msg=f"connection error occurred: {e}",
            )
            return None
        except CertificateError as e:
            self.module.fail_json(
                msg=f"certificate error occurred: {e}",
            )
            return None
        except ValueError as e:
            try:
                self.module.fail_json(
                    msg=f"certificate not found: {e}",
                )
            except AttributeError:
                pass
            return None

    def get(self, url, **kwargs):
        """Perform a GET request to the Splunk API."""
        return self._httpapi_error_handle("GET", url, **kwargs)

    def put(self, url, **kwargs):
        """Perform a PUT request to the Splunk API."""
        return self._httpapi_error_handle("PUT", url, **kwargs)

    def post(self, url, **kwargs):
        """Perform a POST request to the Splunk API."""
        return self._httpapi_error_handle("POST", url, **kwargs)

    def delete(self, url, **kwargs):
        """Perform a DELETE request to the Splunk API."""
        return self._httpapi_error_handle("DELETE", url, **kwargs)

    def get_data(self, config):
        """
        Get the valid fields that should be passed to the REST API as urlencoded
        data so long as the argument specification to the module follows the
        convention:
            - the key to the argspec item does not start with splunk_
            - the key does not exist in the not_data_keys list

        :param config: Configuration dictionary to transform
        :return: Dictionary with transformed data for REST API
        """
        try:
            splunk_data = {}
            for param in config:
                if (config[param]) is not None and (param not in self.not_rest_data_keys):
                    if param in self.keymap:
                        splunk_data[self.keymap[param]] = config[param]
                    else:
                        splunk_data[param] = config[param]

            return splunk_data

        except TypeError as e:
            self.module.fail_json(
                msg=f"invalid data type provided: {e}",
            )
            return None

    def get_urlencoded_data(self, config):
        """Get data as URL-encoded string for REST API requests."""
        return urlencode(self.get_data(config))

    def get_by_path(self, rest_path, query_params=None):
        """
        Perform a GET request to a Splunk REST API path.

        Args:
            rest_path: REST API path without a leading slash.
            query_params: Optional dictionary of query parameters to append.
                Values of None are omitted.

        Returns:
            Parsed response from the httpapi connection plugin.
        """
        params = {"output_mode": "json"}
        if query_params and isinstance(query_params, dict):
            for k, v in query_params.items():
                if v is not None:
                    params[k] = v

        return self.get(f"/{rest_path}?{urlencode(params, doseq=True)}")

    def delete_by_path(self, rest_path):
        """
        DELETE attributes of a monitor by rest path
        """

        return self.delete(f"/{rest_path}?output_mode=json")

    def create_update(
        self, rest_path, data, query_params=None, json_payload=False, content_type=None
    ):
        """
        Create or Update a resource in Splunk using POST.

        :param rest_path: The REST API path
        :param data: Data dictionary to send
        :param query_params: Optional dictionary of query parameters to append.
        :param json_payload: If True, encode dictionaries and lists as JSON.
        :param content_type: Optional Content-Type header. Preserve the default when omitted.
        :return: API response
        """
        if json_payload and isinstance(data, (dict, list)):
            data = json.dumps(data)
        elif isinstance(data, dict):
            data = self.get_urlencoded_data(data)

        params = {"output_mode": "json"}
        if query_params and isinstance(query_params, dict):
            for k, v in query_params.items():
                if v is not None:
                    params[k] = v

        request_options = {"headers": {"Content-Type": content_type}} if content_type else {}
        return self.post(
            f"/{rest_path}?{urlencode(params, doseq=True)}",
            payload=data,
            **request_options,
        )

    def update_by_path(self, rest_path, data, query_params=None, json_payload=False):
        """
        Update a resource in Splunk using PUT.

        :param rest_path: The REST API path (without leading slash)
        :param data: Data dictionary to send
        :param query_params: Optional dictionary of query parameters to append.
        :param json_payload: If True, send as JSON. If False, send as URL-encoded (default).
        :return: API response
        """
        # Apply keymap transformation if data is a dictionary
        if data is not None and isinstance(data, dict):
            if json_payload:
                data = json.dumps(data)
            else:
                data = self.get_urlencoded_data(data)

        params = {"output_mode": "json"}
        if query_params and isinstance(query_params, dict):
            for k, v in query_params.items():
                if v is not None:
                    params[k] = v

        return self.put(
            f"/{rest_path}?{urlencode(params, doseq=True)}",
            payload=data,
        )

    @staticmethod
    def resource_path(base: str, resource: str, name: Optional[str] = None) -> str:
        """Encode a resource name as a single REST path component."""

        result = base + "/" + resource

        return result if name is None else result + "/" + quote(name, safe="")

    def get_resource_entries(self, endpoint: str) -> list[dict[str, Any]]:
        """Read all entries from a native resource response.

        Args:
            endpoint: The REST path without a leading slash.

        Returns:
            The complete entries after response and count validation.
        """

        result = self.get_by_path(endpoint, {"count": 0})
        if result == {}:
            return []

        if not isinstance(result, dict) or not isinstance(result.get("entry"), list):
            self.module.fail_json(msg="Splunk did not return a valid resource listing.")

        total = int(result.get("paging", {}).get("total", len(result["entry"])))
        if total != len(result["entry"]):
            self.module.fail_json(msg="Splunk returned an incomplete resource listing.")

        return result["entry"]

    def get_resource(self, endpoint: str) -> Optional[dict[str, Any]]:
        """Read one resource or return None for a confirmed missing object."""

        found = self.get_resource_entries(endpoint)
        if len(found) > 1:
            self.module.fail_json(msg="The resource query returned more than one object.")

        return found[0] if found else None

    def get_es_version(self) -> tuple[int, ...]:
        """Return the installed Enterprise Security app version as numeric components."""
        entry = self.get_resource(f"services/apps/local/{DEFAULT_API_APP_SECURITY_SUITE}")
        content = (entry or {}).get("content")
        version = content.get("version") if isinstance(content, dict) else None
        if not isinstance(version, str) or not re.fullmatch(r"\d+(?:\.\d+)+", version, re.ASCII):
            self.module.fail_json(msg="Splunk did not return a valid Enterprise Security version.")
        return tuple(int(part) for part in version.split("."))

    def run_search(self, base: str, spl: str) -> list[dict[str, Any]]:
        """Run an internal search and read its complete results.

        Remove the search job after success or failure.

        Args:
            base: The API namespace for the collection.
            spl: The internal Splunk search text.

        Returns:
            All result rows after completion and result-count verification.
        """

        endpoint = base + "/search/jobs"
        job = self.create_update(
            endpoint,
            data={"search": spl, "exec_mode": "normal"},
            json_payload=False,
            content_type=FORM_CONTENT_TYPE,
        )
        if not isinstance(job, dict) or not job.get("sid"):
            self.module.fail_json(msg="Splunk did not return a search job identifier.")

        endpoint = self.resource_path(base, "search/jobs", job["sid"])

        try:
            content = self._wait_for_search(endpoint)
            result = self.get_by_path(endpoint + "/results", {"count": 0})
            if any((item.get("type") in ("ERROR", "FATAL") for item in result.get("messages", []))):
                self.module.fail_json(
                    msg="The internal search failed. Inspect the Splunk search job diagnostics."
                )

            rows = result.get("results", [])
            if "resultCount" in content and len(rows) != int(content["resultCount"]):
                self.module.fail_json(msg="Splunk returned incomplete search results.")

            return rows
        finally:
            self.delete_by_path(endpoint)

    def _wait_for_search(self, endpoint: str) -> dict[str, Any]:
        """Wait for successful search completion within the execution deadline."""

        deadline = time.monotonic() + 90

        while time.monotonic() < deadline:
            job = self.get_resource(endpoint)
            if not job:
                self.module.fail_json(msg="The internal search disappeared before verification.")

            content = job["content"]
            if content.get("isFailed") or content.get("dispatchState") == "FAILED":
                self.module.fail_json(msg="The internal search failed. Inspect its search log.")

            if content.get("isDone"):
                return content

            time.sleep(0.25)

        self.module.fail_json(msg="The internal search exceeded its execution deadline.")

    def get_collection_records(self, base: str, collection: str) -> list[dict[str, Any]]:
        """Read every document with deterministic pagination."""

        endpoint = self.resource_path(base, "storage/collections/data", collection)
        records = []

        while True:
            page = self.get_by_path(endpoint, {"limit": 1000, "skip": len(records), "sort": "_key"})
            if not isinstance(page, list):
                self.module.fail_json(msg="Splunk returned invalid KV Store records.")

            records.extend(page)

            if len(page) < 1000:
                return records

    def save_collection_records(
        self, base: str, collection: str, documents: list[dict[str, Any]], batch_size: int
    ) -> None:
        """Save complete changed documents in bounded native batches.

        Args:
            base: The API namespace for the collection.
            collection: The target KV Store collection name.
            documents: The complete native documents to save.
            batch_size: The maximum document count per request.
        """

        endpoint = self.resource_path(base, "storage/collections/data", collection) + "/batch_save"

        for start in range(0, len(documents), batch_size):
            chunk = documents[start : start + batch_size]
            saved = self.create_update(
                endpoint, data=chunk, json_payload=True, content_type="application/json"
            )
            if len(saved) != len(chunk):
                self.module.fail_json(msg="Splunk did not confirm every document in the batch.")

    def save_csv_records(
        self,
        base: str,
        filename: str,
        documents: list[dict[str, Any]],
        columns: list[str],
        batch_size: int,
    ) -> None:
        """Stage complete records and publish them through the native CSV writer.

        Remove confirmed staging resources after success or failure. The caller verifies the published
        contents.

        Args:
            base: The concrete servicesNS namespace.
            filename: The target CSV filename.
            documents: The complete native documents for the desired source.
            columns: The CSV columns in their requested order.
            batch_size: The maximum document count per staging batch.
        """

        name = "ansible_stage_" + uuid.uuid4().hex
        created = []

        try:
            self.create_update(
                base + "/storage/collections/config",
                data={"name": name},
                json_payload=False,
                content_type=FORM_CONTENT_TYPE,
            )
            created.append("storage/collections/config")

            self.create_update(
                base + "/data/transforms/lookups",
                data={
                    "name": name,
                    "external_type": "kvstore",
                    "collection": name,
                    "fields_list": ",".join(["_key"] + columns),
                },
                json_payload=False,
                content_type=FORM_CONTENT_TYPE,
            )
            created.append("data/transforms/lookups")

            self.save_collection_records(base, name, documents, batch_size)

            fields = " ".join(json.dumps(column) for column in columns)
            excluded = " ".join(
                field for field in ("_key", "_user", "_raw", "_time") if field not in columns
            )

            # Streaming selection avoids the reporting limit imposed by table.
            self.run_search(
                base,
                "| inputlookup "
                + name
                + " | fields "
                + fields
                + (" | fields - " + excluded if excluded else "")
                + " | outputlookup append=false create_empty=true override_if_empty=true createinapp=true "
                + json.dumps(filename),
            )
        finally:
            for resource in reversed(created):
                self.delete_by_path(self.resource_path(base, resource, name))
