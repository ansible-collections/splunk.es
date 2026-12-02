# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Helpers for native threat intelligence sources."""

import re
import shlex

from typing import Any, Optional
from urllib.parse import quote, unquote, unquote_plus, urlsplit

from ansible.module_utils.common.parameters import remove_values
from ansible.module_utils.parsing.convert_bool import boolean


# Writable settings for one native threat intelligence source.
SOURCE_FIELDS = (
    "description",
    "url",
    "type",
    "disabled",
    "interval",
    "weight",
    "is_threatintel",
    "sinkhole",
    "max_age",
    "file_parser",
    "post_args",
    "delim_regex",
    "extract_regex",
    "fields",
    "ignore_regex",
    "skip_header_lines",
    "encoding",
    "retries",
    "retry_interval",
    "timeout",
    "max_size",
    "initial_delay",
    "user_agent",
    "site_user",
    "site_user_realm",
    "proxy_server",
    "proxy_port",
    "proxy_user",
    "proxy_user_realm",
    "host",
    "index",
    "source",
    "sourcetype",
)

# Convert these values when Splunk returns strings.
BOOLEAN_FIELDS = ("disabled", "is_threatintel", "sinkhole")
INTEGER_FIELDS = (
    "weight",
    "skip_header_lines",
    "retries",
    "retry_interval",
    "timeout",
    "max_size",
    "initial_delay",
    "proxy_port",
)

SENSITIVE_FIELDS = ("post_args", "site_password", "proxy_password")
STATUS_FIELDS = ("download_status", "status", "last_download", "last_download_time")
REDACTED = "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER"


def build_source_api_path(api_app: str) -> str:
    """Build the source endpoint for shared app configuration.

    Args:
        api_app: The app that owns the source configuration.

    Returns:
        The endpoint with the app encoded as one URL segment.
    """
    return "servicesNS/nobody/" + quote(api_app, safe="") + "/data/inputs/threatlist"


def source_path(base: str, name: str) -> str:
    """Build the endpoint for one source.

    Args:
        base: The source collection endpoint.
        name: The source name returned by Splunk, including any API prefix.

    Returns:
        The endpoint with the complete source name encoded as one URL segment.
    """
    return base + "/" + quote(name, safe="")


def normalize_source(entry: dict[str, Any]) -> dict[str, Any]:
    """Convert one source entry to the public result format.

    Args:
        entry: An entry with a name and a dictionary of content fields.

    Returns:
        The bare source name and supported fields with normalized value types.
    """
    name = entry["name"]
    if name.startswith("threatlist://"):
        name = name.split("://", 1)[1]

    content = entry["content"]
    source = {"name": name}

    for key in SOURCE_FIELDS + STATUS_FIELDS + SENSITIVE_FIELDS:
        if key not in content or content[key] is None:
            continue

        value = content[key]
        if key in BOOLEAN_FIELDS:
            value = boolean(value, strict=True)
        elif key in INTEGER_FIELDS:
            if value == "":
                continue
            value = int(value)
        elif key == "interval":
            value = str(value)
            if re.fullmatch(r"-?\d+\.0+", value):
                value = value.split(".")[0]
        source[key] = value

    return source


def _normalize_source_entry(request: Any, entry: Any) -> tuple[str, dict[str, Any]]:
    """Validate and normalize one entry from a source response.

    Args:
        request: The request helper used to report API failures.
        entry: An entry returned by Splunk.

    Returns:
        The original server name and normalized source configuration.
    """
    if (
        not isinstance(entry, dict)
        or not isinstance(entry.get("name"), str)
        or not isinstance(entry.get("content"), dict)
    ):
        request.module.fail_json(msg="Splunk returned an invalid source entry.")

    try:
        source = normalize_source(entry)
    except (ValueError, TypeError):
        request.module.fail_json(msg="Splunk returned an invalid source field value.")

    return entry["name"], source


def _source_entries(request: Any, response: Any) -> list[dict[str, Any]]:
    """Validate the source response and return its entries."""
    if not isinstance(response, dict) or not isinstance(response.get("entry"), list):
        return request.module.fail_json(
            msg="Splunk did not return a source list. Check the TI app and endpoint.",
        )

    return response["entry"]


def _pagination_total(request: Any, response: dict[str, Any], default: int) -> int:
    """Validate pagination metadata and return the total number of sources.

    Omitted metadata uses the number of sources read so far.
    """
    paging = response.get("paging", {})
    if not isinstance(paging, dict):
        return request.module.fail_json(msg="Splunk returned invalid source pagination metadata.")

    total = paging.get("total", default)
    valid_type = isinstance(total, (int, str)) and not isinstance(total, bool)
    try:
        if valid_type and re.fullmatch(r"[0-9]+", str(total).strip()):
            return int(total)
    except ValueError:
        pass

    return request.module.fail_json(msg="Splunk returned an invalid source pagination total.")


def read_source(
    request: Any,
    base: str,
    name: str,
) -> tuple[str, Optional[dict[str, Any]]]:
    """Read one source and retain the name used by the API.

    Args:
        request: The request helper used to read sources and report failures.
        base: The source collection endpoint.
        name: The source name, with or without the API prefix.

    Returns:
        The server name and normalized source, or None for an absent source.
    """
    response = request.get_by_path(source_path(base, name))
    if response == {}:
        # Confirm that the collection exists before accepting an absent source.
        probe = request.get_by_path(base, query_params={"count": 1})
        entries = _source_entries(request, probe)
        _pagination_total(request, probe, len(entries))
        return name, None

    entries = _source_entries(request, response)
    if not entries:
        return name, None
    if len(entries) > 1:
        return request.module.fail_json(
            msg="Multiple sources match the name in the selected app.",
        )

    server_name, source = _normalize_source_entry(request, entries[0])
    if source["name"] != name.removeprefix("threatlist://"):
        return request.module.fail_json(msg="Splunk returned a different source than requested.")

    return server_name, source


def read_sources(request: Any, base: str) -> list[tuple[str, dict[str, Any]]]:
    """Read all source pages and retain the names used by the API.

    Args:
        request: The request helper used to read sources and report failures.
        base: The source collection endpoint.

    Returns:
        Pairs of server names and normalized source configurations.
    """
    sources = []
    offset = 0

    while True:
        response = request.get_by_path(base, query_params={"count": 0, "offset": offset})
        entries = _source_entries(request, response)
        for entry in entries:
            sources.append(_normalize_source_entry(request, entry))

        # Follow paging if the server limits a count=0 request.
        offset += len(entries)
        total = _pagination_total(request, response, offset)
        if offset >= total:
            return sources
        if not entries:
            request.module.fail_json(msg="Splunk returned an incomplete source list.")


def sensitive_values(source: dict[str, Any]) -> set[str]:
    """Collect credentials that must be masked in results and errors.

    Args:
        source: Source settings that can contain credentials or a feed URL.

    Returns:
        Sensitive field values and credentials found in POST arguments or URLs.
    """
    values = {str(source[key]) for key in SENSITIVE_FIELDS if source.get(key)}
    secret_key = re.compile(r"password|passwd|secret|token|api.?key", re.I)

    # POST arguments can contain several credentials in one string.
    try:
        arguments = shlex.split(source.get("post_args") or "")
    except ValueError:
        arguments = []

    for argument in arguments:
        key, separator, value = argument.partition("=")
        if separator and value and secret_key.search(key):
            values.add(value)

    # Feed URLs can contain a password or sensitive query parameters.
    try:
        url = urlsplit(source.get("url") or "")
        if url.password:
            values.update((url.password, unquote(url.password)))
        for argument in url.query.split("&"):
            key, _separator, value = argument.partition("=")
            if value and secret_key.search(unquote_plus(key)):
                # Mask the original URL value and decoded copies in results or errors.
                values.update((value, unquote_plus(value)))
    except ValueError:
        pass

    return values


def redact_source(source: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    """Mask sensitive values in a copy of the source configuration.

    Keep the original values for change detection and API updates.

    Args:
        source: A source configuration, or None when the source is absent.

    Returns:
        The source with credentials masked, or None for an absent source.
    """
    if source is None:
        return None

    result = remove_values(source, sensitive_values(source))
    for key in SENSITIVE_FIELDS:
        if key in result and source[key]:
            result[key] = REDACTED

    return result


def validate_source(source: dict[str, Any]) -> Optional[str]:
    """Validate source names, numeric limits, and parser option conflicts.

    Splunk validates the remaining source settings for the installed version.

    Args:
        source: Source settings with normalized value types.

    Returns:
        The first validation error, or None when validation passes.
    """
    if not re.fullmatch(r"[A-Za-z0-9_-]+", source["name"]):
        return "The source name must contain only letters, numbers, hyphens, and underscores."

    if source.get("weight") is not None and not 1 <= source["weight"] <= 100:
        return "The source weight must be from 1 through 100."

    for key in INTEGER_FIELDS:
        if source.get(key) is not None and source[key] < 0:
            return "The source option %s must not be negative." % key

    if source.get("proxy_port") is not None and not 1 <= source["proxy_port"] <= 65535:
        return "The proxy port must be from 1 through 65535."

    if source.get("proxy_server") and "://" in source["proxy_server"]:
        return "The proxy server must be a hostname or IP address without a URL scheme."

    if source.get("delim_regex") and source.get("extract_regex"):
        return "Set only one of delim_regex and extract_regex. Clear the other option with an empty string."

    return None
