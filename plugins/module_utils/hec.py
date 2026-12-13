# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Helpers for native HTTP Event Collector token configuration."""

import copy

from urllib.parse import quote

from ansible.errors import AnsibleActionFail
from ansible.module_utils.parsing.convert_bool import boolean

from ansible_collections.splunk.es.plugins.module_utils.splunk import (
    FORM_CONTENT_TYPE,
    SplunkRequest,
)


FIELDS = (
    "description",
    "index",
    "allowed_indexes",
    "host",
    "source",
    "sourcetype",
    "use_ack",
    "disabled",
)
KEYMAP = {"allowed_indexes": "indexes", "use_ack": "useACK"}
REDACTED = "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER"
RESERVED = {"http", "enable", "disable", "connections", "_new", "_reload", ".", ".."}


def validate_name(name):
    """Reject empty names and names that address shared configuration or actions.

    Args:
        name: The bare token name supplied by the caller.
    """
    if not name or name.lower() in RESERVED or name.startswith(("http://", "_")):
        raise AnsibleActionFail("Use a nonempty bare token name that is not a reserved HEC name.")


def build_api_path(args):
    """Build an endpoint within one explicit API context.

    Args:
        args: Validated module arguments with namespace, user, and app settings.

    Returns:
        The native token collection path without a leading slash.
    """
    parts = [args[key] for key in ("api_namespace", "api_user", "api_app")]

    if any(not part or part in ("-", "*") for part in parts):
        raise AnsibleActionFail("Use a specific nonempty API namespace, user, and app.")

    return "/".join(quote(part, safe="") for part in parts) + "/data/inputs/http"


def token_path(base, name):
    """Encode one bare token name as a single endpoint segment."""
    validate_name(name)
    return base + "/" + quote(name, safe="")


def normalize_indexes(value):
    """Return a sorted index list without duplicates.

    Args:
        value: A native comma-separated string or a list of index names.

    Returns:
        Index names in a stable order. An empty value means unrestricted indexes.
    """
    values = value.split(",") if isinstance(value, str) else value

    if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
        raise ValueError("Invalid HEC index list.")

    return sorted(set(item.strip() for item in values if item.strip()))


def normalize_token(entry):
    """Convert an API entry to supported public fields.

    Args:
        entry: A native entry with a name and a content dictionary.

    Returns:
        A token configuration, or None for the shared global configuration.
    """
    name = entry["name"]

    if name == "http":
        return None

    name = name.removeprefix("http://")
    token = {"name": name}
    content = entry["content"]

    for key in FIELDS + ("token",):
        value = content.get(KEYMAP.get(key, key))

        if value is None:
            continue

        if key in ("disabled", "use_ack"):
            value = boolean(value, strict=True)
        elif key == "allowed_indexes":
            value = normalize_indexes(value)
        elif not isinstance(value, str):
            raise ValueError("Invalid HEC string field.")

        token[key] = value

    return token


def redact_token(token):
    """Return a copy of a token configuration with its secret masked."""
    result = copy.deepcopy(token)

    if result and "token" in result:
        result["token"] = REDACTED

    return result


def token_changes(before, desired):
    """Compare supplied settings while preserving omitted settings.

    Args:
        before: The current normalized token configuration.
        desired: Supplied settings with normalized value types.

    Returns:
        Only settings that differ from the existing configuration.
    """
    changes = {}

    for key, value in desired.items():
        if key == "name":
            continue

        default = "" if isinstance(value, str) else None

        if key == "allowed_indexes":
            default = []

        if before.get(key, default) != value:
            changes[key] = value

    return changes


def api_payload(settings):
    """Map public settings to native form fields.

    Args:
        settings: Supplied settings that require creation or update.

    Returns:
        Form fields with native names. Disabled state uses a separate action.
    """
    payload = {}

    for key, value in settings.items():
        if key == "disabled":
            continue

        if key == "allowed_indexes":
            value = ",".join(value)
        elif isinstance(value, bool):
            value = "1" if value else "0"

        payload[KEYMAP.get(key, key)] = value

    return payload


class HecRequest(SplunkRequest):
    """Use the shared transport without exposing native responses in failures."""

    def _httpapi_error_handle(self, method, uri, payload=None, headers=None):
        """Send one request and report status without response bodies.

        Native responses can contain token secrets, including on error paths.
        Only named lookups may accept a missing object response.
        """
        try:
            options = {"headers": headers} if headers is not None else {}
            code, response = self.connection.send_request(method, uri, payload=payload, **options)
        except Exception:
            raise AnsibleActionFail(
                "HEC transport failed. Check the management connection and certificates."
            ) from None

        if code == 404:
            raise HecNotFound("HEC endpoint or token was not found.")

        if not 200 <= code < 300:
            raise AnsibleActionFail("HEC management request failed with HTTP status %s." % code)

        return response

    def write(self, path, settings):
        """Send a native POST request with an explicit form content type."""
        return self.create_update(path, data=settings, content_type=FORM_CONTENT_TYPE)


class HecNotFound(AnsibleActionFail):
    """Identify HTTP 404 responses without inspecting response messages."""


def _entries(response):
    """Require the native entry list before interpreting a response."""
    if not isinstance(response, dict) or not isinstance(response.get("entry"), list):
        raise AnsibleActionFail("Splunk returned an invalid HEC token response.")

    return response["entry"]


def _normalize_entry(entry):
    """Validate one entry without including raw values in failure messages."""
    try:
        if not isinstance(entry["name"], str) or not isinstance(entry["content"], dict):
            raise ValueError

        return normalize_token(entry)
    except (KeyError, TypeError, ValueError):
        raise AnsibleActionFail("Splunk returned an invalid HEC token entry.") from None


def read_tokens(request, base):
    """Read every page of tokens and exclude shared global configuration.

    Args:
        request: The HEC request helper.
        base: The native collection endpoint.

    Returns:
        All normalized tokens visible in the selected API context.
    """
    tokens = []
    offset = 0

    while True:
        response = request.get_by_path(base, {"count": 100, "offset": offset})
        entries = _entries(response)

        try:
            total = int(response.get("paging", {}).get("total", offset + len(entries)))
        except (TypeError, ValueError, AttributeError):
            raise AnsibleActionFail("Splunk returned invalid HEC pagination metadata.") from None

        for entry in entries:
            token = _normalize_entry(entry)

            if token is not None:
                tokens.append(token)

        offset += len(entries)

        if total < offset or (not entries and offset < total):
            raise AnsibleActionFail("Splunk returned incomplete HEC pagination results.")

        if offset >= total:
            return tokens


def read_token(request, base, name):
    """Read one token and confirm that the collection exists after a missing lookup.

    Returns:
        The normalized token, or None when only the requested token is absent.
    """
    try:
        entries = _entries(request.get_by_path(token_path(base, name)))
    except HecNotFound:
        _entries(request.get_by_path(base, {"count": 1}))
        return None

    if not entries:
        return None

    if len(entries) != 1:
        raise AnsibleActionFail("Splunk returned multiple HEC tokens for one name.")

    token = _normalize_entry(entries[0])

    if token is None or token["name"] != name:
        raise AnsibleActionFail("Splunk returned a different HEC token than requested.")

    return token
