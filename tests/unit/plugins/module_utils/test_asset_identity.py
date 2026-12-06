# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Test shared asset and identity rules and source protections."""

import pytest

from ansible_collections.splunk.es.plugins.module_utils import asset_identity_lookup as lookup_utils
from ansible_collections.splunk.es.plugins.module_utils.asset_identity import (
    AssetIdentityError,
    identifier,
    revision,
    validate_network,
)
from ansible_collections.splunk.es.plugins.module_utils.asset_identity_source import (
    validate_backing,
)


def test_revision_ignores_field_and_member_order():
    assert revision({"A": {"dns": ["b", "a"]}}) == revision({"A": {"dns": ["a", "b"]}})


@pytest.mark.parametrize(
    "value,valid",
    [
        ("192.0.2.1", True),
        ("192.0.2.0/24", True),
        ("2001:db8::1", True),
        ("2001:db8::/64", False),
        ("192.0.2.5-192.0.2.2", False),
        ("invalid", False),
    ],
)
def test_native_address_formats(value, valid):
    assert validate_network(value) is valid


def test_schema_hash_supports_native_field_definition_arrays():
    fields = {"asset": [{"name": "ip", "is_mv": True}], "identity": []}
    assert len(revision(fields)) == 64


@pytest.mark.parametrize(
    "lookup,collection",
    [
        ("asset_lookup_by_str", "owned"),
        ("alias", "assets_by_cidr"),
        ("alias", "identities_expanded"),
    ],
)
def test_generated_backing_objects_cannot_be_changed(lookup, collection):
    with pytest.raises(AssetIdentityError, match="Generated"):
        validate_backing({"lookup": lookup, "collection": collection})


def test_foreign_lookup_namespace_is_rejected_before_data_access(monkeypatch):
    from unittest.mock import MagicMock

    source = {
        "name": "company",
        "lookup_type": "asset",
        "storage_type": "kvstore",
        "lookup": "company",
        "collection": "shared_name",
        "lookup_app": "another_app",
    }
    monkeypatch.setattr(
        lookup_utils,
        "read_sources",
        lambda request, base, entity: [source] if entity == "asset" else [],
    )
    request = MagicMock()
    with pytest.raises(AssetIdentityError, match="another app"):
        lookup_utils.resolve(
            request,
            "base",
            {"name": "company", "lookup_type": "asset", "api_app": "SA-IdentityManagement"},
        )
    request.get_by_path.assert_not_called()


@pytest.mark.parametrize("value", ["asset", "Asset_123", "A0_"])
def test_identifiers_accept_ascii_names(value):
    assert identifier(value) == value


@pytest.mark.parametrize("value", ["_asset", "1asset", "asset_é", "asset_١", "asset-name"])
def test_identifiers_reject_non_ascii_or_invalid_names(value):
    with pytest.raises(AssetIdentityError, match="name"):
        identifier(value)


@pytest.mark.parametrize(
    "value,expected", [("TRUE", True), ("1", True), ("false", False), ("", False)]
)
def test_decode_preserves_native_list_and_flag_values(value, expected):
    result = lookup_utils.decode(
        {"_key": "A", "ip": "192.0.2.1|192.0.2.2", "requires_av": value},
        "asset",
        "_key",
    )
    assert result["ip"] == ["192.0.2.1", "192.0.2.2"]
    assert result["requires_av"] is expected
