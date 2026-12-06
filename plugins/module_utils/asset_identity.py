# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Shared rules for asset and identity actions."""

import hashlib
import ipaddress
import json
import re

from contextlib import contextmanager
from copy import deepcopy
from typing import Any, Iterable, Iterator, NoReturn
from urllib.parse import quote


class AssetIdentityError(Exception):
    """Report a native resource or validation failure to its action plugin."""


ASSET_LISTS = ("ip", "dns", "nt_host", "mac", "category", "pci_domain")
IDENTITY_LISTS = ("identity", "category", "phone")
FLAGS = ("is_expected", "should_timesync", "should_update", "requires_av", "watchlist")
COMMON = ("priority", "bunit", "cim_entity_zone")
ASSET_STRINGS = ("owner", "lat", "long", "city", "country")
IDENTITY_STRINGS = (
    "prefix",
    "nick",
    "first",
    "last",
    "suffix",
    "email",
    "managed_by",
    "start_date",
    "end_date",
    "work_city",
    "work_country",
    "work_lat",
    "work_long",
)
NATIVE_NAMES = {"managed_by": "managedBy", "start_date": "startDate", "end_date": "endDate"}
RESERVED = {
    "asset",
    "asset_id",
    "asset_tag",
    "identity_id",
    "identity_tag",
    "_key",
    "_delete",
    "_user",
}


@contextmanager
def action_context(task: Any, error_type: type[Exception]) -> Iterator[None]:
    """Restore task arguments and convert domain errors after action execution.

    Args:
        task: The Ansible task supplied to the action plugin.
        error_type: The exception class used to report domain failures.

    Yields:
        Control to the action operation.
    """

    arguments = deepcopy(task.args)

    try:
        yield
    except AssetIdentityError as error:
        raise error_type(str(error)) from error
    finally:
        task.args = arguments


def validate_options(params: dict[str, Any]) -> None:
    """Check shared bounds and protect the synchronization identifier column."""

    for key in ("limit", "offset"):
        if params.get(key, 0) < 0:
            fail(key + " must not be negative.")

    if params.get("batch_size", 1) < 1:
        fail("batch_size must be positive.")

    if params.get("record_id_field"):
        validate_identifier_field(params)


def validate_identifier_field(params: dict[str, Any], custom_fields: Iterable[str] = ()) -> None:
    """Keep the synchronization column separate from ES input and output fields."""

    identifier(params["record_id_field"])
    native = {NATIVE_NAMES.get(key, key) for key in builtin_fields(params["lookup_type"])}
    if params["record_id_field"] in native | RESERVED | set(custom_fields):
        fail("record_id_field must not replace a standard, custom, or generated ES field.")


def base_path(params: dict[str, Any]) -> str:
    """Build a concrete namespace without accepting wildcard ownership."""

    parts = [params["api_user"], params["api_app"]]
    if any((not value or value in ("-", "*") or "/" in value for value in parts)):
        fail("Use concrete API user and app values without path separators.")

    return "servicesNS/" + "/".join((quote(value, safe="") for value in parts))


def fail(message: str) -> NoReturn:
    """Stop an invalid operation before applying changes."""

    raise AssetIdentityError(message)


def identifier(value: str) -> str:
    """Require a name that is safe in configuration and generated searches."""

    if not isinstance(value, str) or not re.fullmatch("[A-Za-z][A-Za-z0-9_]*", value):
        fail(
            "Use a name that starts with a letter and contains only letters, digits, and underscores."
        )

    return value


def builtin_fields(entity: str) -> set[str]:
    """Return the standard input fields for one entity type."""

    if entity == "asset":
        return set(COMMON + ASSET_STRINGS + ASSET_LISTS + FLAGS[:4])

    return set(COMMON + IDENTITY_STRINGS + IDENTITY_LISTS + FLAGS[4:])


def canonical(value: Any) -> Any:
    """Normalize unordered field members without changing scalar values."""

    if isinstance(value, list):
        if all((isinstance(item, (str, int, bool)) for item in value)):
            return sorted(set(value))

        return sorted(
            (canonical(item) for item in value), key=lambda item: json.dumps(item, sort_keys=True)
        )

    if isinstance(value, dict):
        return {key: canonical(item) for key, item in sorted(value.items())}

    return value


def revision(records: dict[str, Any]) -> str:
    """Hash the complete normalized source content."""

    payload = json.dumps(canonical(records), sort_keys=True, ensure_ascii=False)

    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def validate_network(value: str) -> bool:
    """Validate native IPv4 ranges, IPv4 CIDR values, and exact IPv6 addresses."""

    try:
        if "-" in value:
            first, last = value.split("-", 1)

            return ipaddress.IPv4Address(first) <= ipaddress.IPv4Address(last)

        if "/" in value:
            return ipaddress.ip_network(value, strict=False).version == 4

        ipaddress.ip_address(value)

        return True
    except ValueError:
        return False
