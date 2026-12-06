# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Test synchronization rules and verified outcomes of asset and identity operations."""

from unittest.mock import MagicMock

import pytest

from ansible_collections.splunk.es.plugins.action import (
    splunk_asset_identity_lookup as lookup_module,
)
from ansible_collections.splunk.es.plugins.action import (
    splunk_asset_identity_lookup_info as lookup_info_module,
)
from ansible_collections.splunk.es.plugins.action import (
    splunk_asset_identity_source as source_module,
)
from ansible_collections.splunk.es.plugins.action import splunk_asset_identity_field as field_module
from ansible_collections.splunk.es.plugins.module_utils.asset_identity import (
    AssetIdentityError,
    fail,
    revision,
)
from ansible_collections.splunk.es.plugins.module_utils.asset_identity_lookup import decode
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest


@pytest.fixture
def records():
    return {
        name: {"record_id": name, "ip": ["192.0.2." + str(index)], "priority": "critical"}
        for index, name in enumerate(("A", "B", "C"), 1)
    }


@pytest.fixture
def lookup_action():
    """Create an action for tests of methods without Ansible task dependencies."""
    return lookup_module.ActionModule.__new__(lookup_module.ActionModule)


@pytest.fixture
def lookup_info_action():
    """Create an action for tests of methods without Ansible task dependencies."""
    return lookup_info_module.ActionModule.__new__(lookup_info_module.ActionModule)


@pytest.fixture
def source_action():
    """Create an action for tests of methods without Ansible task dependencies."""
    return source_module.ActionModule.__new__(source_module.ActionModule)


@pytest.fixture
def field_action():
    """Create an action for tests of methods without Ansible task dependencies."""
    return field_module.ActionModule.__new__(field_module.ActionModule)


@pytest.fixture
def splunk_request():
    """Use the real request methods with controlled HTTP responses."""
    module = MagicMock()
    module.fail_json.side_effect = fail
    request = SplunkRequest(module, MagicMock())
    request.post = MagicMock()
    request.get_by_path = MagicMock()
    request.delete_by_path = MagicMock()
    return request


def test_merge_preserves_records_and_omitted_fields(records, lookup_action):
    after, plan = lookup_action._reconcile(
        records, [{"record_id": "B", "ip": ["198.51.100.1"]}], "merged", []
    )
    assert plan == {"added": [], "updated": ["B"], "deleted": []}
    assert after["B"]["priority"] == "critical"
    assert after["A"] == records["A"]
    assert after["B"]["ip"] == ["198.51.100.1"]


def test_replacement_removes_only_unselected_source_records(records, lookup_action):
    after, plan = lookup_action._reconcile(records, [records["B"]], "replaced", [])
    assert after == {"B": records["B"]}
    assert plan == {"added": [], "updated": [], "deleted": ["A", "C"]}


def test_selective_delete(records, lookup_action):
    after, plan = lookup_action._reconcile(records, [], "deleted", ["A", "missing"])
    assert set(after) == {"B", "C"}
    assert plan["deleted"] == ["A"]


def test_repeat_and_member_order_produce_no_changes(records, lookup_action):
    after = lookup_action._reconcile(
        records, [{"record_id": "B", "category": ["b", "a"]}], "merged", []
    )[0]
    result, plan = lookup_action._reconcile(
        after, [{"record_id": "B", "category": ["a", "b", "a"]}], "merged", []
    )
    assert result == after
    assert not any(plan.values())


def test_explicit_clearing_values_are_preserved(records, lookup_action):
    after = lookup_action._reconcile(
        records,
        [{"record_id": "B", "owner": "", "requires_av": False, "category": []}],
        "merged",
        [],
    )[0]
    assert after["B"]["owner"] == ""
    assert after["B"]["requires_av"] is False
    assert after["B"]["category"] == []


@pytest.mark.parametrize(
    "entity,entry",
    [
        ("asset", {"record_id": "A", "identity": ["user"]}),
        ("identity", {"record_id": "A", "mac": ["00:11:22:33:44:55"]}),
        ("asset", {"record_id": "A", "nt_hots": ["host"]}),
    ],
)
def test_wrong_entity_and_unknown_standard_fields_fail(entity, entry, lookup_action):
    with pytest.raises(AssetIdentityError):
        lookup_action._validate_entries([entry], entity, {})


@pytest.mark.parametrize("length,valid", [(975, True), (976, False)])
def test_per_member_character_boundary(length, valid, lookup_action):
    entry = {"record_id": "A", "dns": ["a" * length]}
    if valid:
        lookup_action._validate_entries([entry], "asset", {})
    else:
        with pytest.raises(AssetIdentityError, match="975"):
            lookup_action._validate_entries([entry], "asset", {})


def test_duplicate_ids_fail_before_a_write(lookup_action):
    with pytest.raises(AssetIdentityError, match="unique"):
        lookup_action._validate_entries([{"record_id": "A"}, {"record_id": "A"}], "asset", {})


def test_unregistered_custom_field_fails(lookup_action):
    with pytest.raises(AssetIdentityError, match="Register"):
        lookup_action._validate_entries(
            [{"record_id": "A", "custom_fields": {"unknown": "x"}}], "asset", {}
        )


def test_relative_order_is_a_relation_not_an_absolute_index(source_action):
    order = ["A", "B", "C"]
    assert source_action._relative_order(order, "C", after="A") == order
    assert source_action._relative_order(order, "C", before="A") == ["C", "A", "B"]
    assert source_action._relative_order(["C", "A", "B"], "C", before="A") == ["C", "A", "B"]


@pytest.mark.parametrize("before,after", [("A", None), ("missing", None), ("B", "C")])
def test_invalid_precedence_fails(before, after, source_action):
    with pytest.raises(AssetIdentityError):
        source_action._relative_order(["A", "B", "C"], "A", before, after)


@pytest.mark.parametrize("id_field", ["_key", "ansible_record_id"])
def test_native_record_round_trip(id_field, lookup_action):
    row = {
        "record_id": "A",
        "ip": ["192.0.2.1", "192.0.2.2"],
        "requires_av": False,
        "priority": "critical",
        "custom_fields": {"cmdb_tag": "fixture"},
    }
    assert decode(lookup_action._encode(row, id_field), "asset", id_field) == row


def test_effective_cidr_membership(lookup_info_action):
    row = {"match_type": "cidr", "cidr": "192.0.2.0/24"}
    assert lookup_info_action._matches(row, {"ip": ["192.0.2.1"]}, True)
    assert not lookup_info_action._matches(row, {"ip": ["198.51.100.1"]}, True)


@pytest.mark.parametrize(
    "state,entries,ids",
    [
        ("merged", None, None),
        ("replaced", None, None),
        ("deleted", [], ["A"]),
        ("deleted", None, None),
    ],
)
def test_state_requirements(state, entries, ids, lookup_action):
    with pytest.raises(AssetIdentityError):
        lookup_action._validate_lookup(
            {"state": state, "entries": entries, "record_ids": ids, "lookup_type": "asset"}
        )


def test_custom_field_capacity_allows_update_at_limit(field_action):
    fields = [{"name": "custom_" + str(index)} for index in range(20)]
    field_action._check_custom_capacity(fields, set(), fields[0], fields[0])
    with pytest.raises(AssetIdentityError, match="20"):
        field_action._check_custom_capacity(fields, set(), None, {"name": "new_field"})


def test_partial_write_returns_verified_remote_state(monkeypatch, records, lookup_action):
    from unittest.mock import MagicMock

    after = {**records, "D": {"record_id": "D", "dns": ["d.example.test"]}}

    def interrupted(*args):
        raise AssetIdentityError("The batch failed after committing a record.")

    monkeypatch.setattr(lookup_action, "_apply_records", interrupted)
    monkeypatch.setattr(lookup_action, "_source_records", lambda *args: after)
    monkeypatch.setattr(lookup_module, "read_spec", lambda *args: {"asset": []})
    result = lookup_action._verified_write(
        MagicMock(), "base", {}, {"lookup_type": "asset"}, records, after, {}, {"changed": False}
    )
    assert result["failed"]
    assert result["changed"]
    assert result["after_count"] == 4
    assert result["revision_after"] == revision(after)


def test_unknown_write_outcome_does_not_claim_no_changes(monkeypatch, records, lookup_action):
    from unittest.mock import MagicMock

    def disconnected(*args):
        raise AssetIdentityError("The connection was lost.")

    monkeypatch.setattr(lookup_action, "_apply_records", disconnected)
    monkeypatch.setattr(lookup_action, "_source_records", disconnected)
    monkeypatch.setattr(lookup_module, "read_spec", lambda *args: {"asset": []})
    result = lookup_action._verified_write(
        MagicMock(), "base", {}, {"lookup_type": "asset"}, records, {}, {}, {"changed": True}
    )
    assert result["outcome"] == "unknown"
    assert result["may_have_changed"]


@pytest.mark.parametrize("value", [True, [True], 1, ["ok", 1], None])
def test_custom_values_require_string_members(value, lookup_action):
    with pytest.raises(AssetIdentityError):
        lookup_action._validate_entries(
            [{"record_id": "A", "custom_fields": {"cmdb_tag": value}}], "asset", {"cmdb_tag": {}}
        )


def test_legacy_source_flag_names_follow_the_installed_schema(source_action, splunk_request):
    request = splunk_request
    request.get_by_path.return_value = {
        "entry": [{"content": {"endpoint": {"args": {"blacklist": {}, "blacklist_fields": {}}}}}]
    }
    data = {"denylist": "false", "denylist_fields": "owner"}
    source_action._adapt_source_flags(request, "base", data)
    assert data == {"blacklist": "false", "blacklist_fields": "owner"}


def test_partial_operation_ids_include_only_verified_changes(lookup_action):
    result = lookup_action._operation_outcome(
        {"A": {"priority": "high"}, "B": {}},
        {"A": {"priority": "high"}},
        {"added": ["A", "B"], "updated": [], "deleted": ["C"]},
    )
    assert result["succeeded"] == {"added": ["A"], "updated": [], "deleted": ["C"]}
    assert result["outstanding"]["added"] == ["B"]


def test_source_failure_reports_completed_steps_without_deleting_resources(
    monkeypatch, source_action
):
    from unittest.mock import MagicMock

    def interrupted(request, base, params, check_mode):
        params["_mutation_attempted"] = True
        params["_completed_steps"].append("lookup_created")
        raise AssetIdentityError("Registration failed.")

    monkeypatch.setattr(source_action, "_source_operation", interrupted)
    monkeypatch.setattr(source_module, "read_sources", lambda *args: [])
    request = MagicMock()
    result = source_action._manage_source(
        request, "base", {"lookup_type": "asset", "name": "owned"}, False
    )
    assert result["failed"]
    assert result["changed"]
    assert result["completed_steps"] == ["lookup_created"]
    request.delete_by_path.assert_not_called()


@pytest.mark.parametrize(
    "value,valid", [("my_zone", True), ("", True), ("Zone", False), ("two zones", False)]
)
def test_zone_format(value, valid, lookup_action):
    entry = {"record_id": "A", "cim_entity_zone": value}
    if valid:
        lookup_action._validate_entries([entry], "asset", {})
    else:
        with pytest.raises(AssetIdentityError, match="cim_entity_zone"):
            lookup_action._validate_entries([entry], "asset", {})


@pytest.mark.parametrize("value", ["invalid", "192.0.2.0/24", "192.0.2.1-192.0.2.2"])
def test_effective_ip_selectors_require_exact_addresses(value, lookup_info_action):
    with pytest.raises(AssetIdentityError, match="selector"):
        lookup_info_action._validate_query_addresses(
            {"view": "effective", "filter": {"ip": [value]}}
        )


def test_effective_native_identity_field_names(lookup_info_action):
    assert lookup_info_action._matches(
        {"managedBy": "manager", "watchlist": "true"},
        {"managed_by": ["manager"], "watchlist": True},
        True,
    )


@pytest.mark.parametrize("rows", [[{"record_id": None}], [{"record_id": "A"}, {"record_id": "A"}]])
def test_incomplete_source_identifiers_cannot_produce_revision(rows, lookup_info_action):
    with pytest.raises(AssetIdentityError, match="unique"):
        lookup_info_action._validate_revision_rows(rows)


def test_failed_field_write_reports_actual_definition(monkeypatch, field_action):
    from unittest.mock import MagicMock

    after = {"name": "cmdb_tag", "is_tag": True}
    monkeypatch.setattr(field_module, "read_spec", lambda *args: {"asset": [after]})
    result = field_action._failed_field_write(
        MagicMock(),
        "base",
        {"lookup_type": "asset", "name": "cmdb_tag"},
        None,
        AssetIdentityError("Read-back failed."),
    )
    assert result["failed"]
    assert result["changed"]
    assert result["after"] == after


def test_change_plan_marks_truncated_identifiers(lookup_action):
    after = {str(index): {"record_id": str(index), "priority": "critical"} for index in range(101)}
    result = lookup_action._describe_plan(
        {}, after, {"added": sorted(after), "updated": [], "deleted": []}
    )
    assert len(result["plan"]["added"]) == 100
    assert len(result["changed_fields"]) == 100
    assert result["plan_truncated"]


@pytest.mark.parametrize(
    "filters,expected",
    [
        ({"dns": ["host"]}, "asset_lookup_by_str"),
        ({"cidr": ["192.0.2.0/24"]}, "asset_lookup_by_cidr"),
    ],
)
def test_effective_dataset_selection_follows_the_correlation_key(
    filters, expected, lookup_info_action
):
    assert [
        item[1]
        for item in lookup_info_action._effective_datasets(
            {"lookup_type": "asset", "filter": filters}
        )
    ] == [expected]


@pytest.mark.parametrize(
    "value,valid",
    [
        ("1767225600", True),
        ("-1767225600", True),
        ("١٧٦٧٢٢٥٦٠٠", False),
        ("01/15/2026 09:00", True),
        ("01/15/26 09:00", True),
        ("2026-01-15T09:00:00Z", False),
        ("02/30/2026 09:00", False),
    ],
)
def test_identity_date_formats(value, valid, lookup_action):
    entry = {"record_id": "A", "end_date": value}
    if valid:
        lookup_action._validate_entries([entry], "identity", {})
    else:
        with pytest.raises(AssetIdentityError, match="date"):
            lookup_action._validate_entries([entry], "identity", {})


@pytest.mark.parametrize(
    "name,value", [("lat", "91"), ("long", "-181"), ("work_lat", "NaN"), ("work_long", "Infinity")]
)
def test_geographic_coordinates_are_finite_and_bounded(name, value, lookup_action):
    entity = "identity" if name.startswith("work_") else "asset"
    with pytest.raises(AssetIdentityError, match="finite"):
        lookup_action._validate_entries([{"record_id": "A", name: value}], entity, {})


@pytest.mark.parametrize("length,valid", [(975, True), (976, False)])
def test_custom_attribute_names_do_not_skip_value_limits(length, valid, lookup_action):
    entry = {"record_id": "A", "custom_fields": {"custom_fields": "x" * length}}
    if valid:
        lookup_action._validate_entries([entry], "asset", {"custom_fields": {}})
    else:
        with pytest.raises(AssetIdentityError, match="975"):
            lookup_action._validate_entries([entry], "asset", {"custom_fields": {}})


def test_custom_native_names_remain_separate_from_standard_aliases(lookup_action):
    record = {
        "record_id": "person-1",
        "identity": ["person"],
        "managed_by": "manager",
        "custom_fields": {"managed_by": "custom manager", "start_date": "custom text"},
    }
    native = lookup_action._encode(record, "_key")
    assert native["managedBy"] == "manager"
    assert native["managed_by"] == "custom manager"
    assert decode(native, "identity", "_key") == record


def test_custom_names_from_another_entity_keep_their_native_spelling(
    lookup_action, lookup_info_action
):
    record = {
        "record_id": "A",
        "ip": ["192.0.2.1"],
        "custom_fields": {"managedBy": ["custom manager"]},
    }
    spec = {"managedBy": {"name": "managedBy", "is_mv": True}}
    assert decode(lookup_action._encode(record, "_key"), "asset", "_key", spec) == record
    schema = lookup_info_action._source_schema(list(spec.values()), "asset", "_key")
    assert schema[1]["name"] == "managedBy"
    assert schema[1]["type"] == "list"


@pytest.mark.parametrize("fields_list", [None, "_key"])
def test_projection_extension_preserves_lookup_storage(lookup_action, fields_list):
    request = MagicMock()
    request.resource_path.side_effect = SplunkRequest.resource_path
    request.get_resource.return_value = {
        "content": {"external_type": "kvstore", "collection": "company", "fields_list": fields_list}
    }

    lookup_action._ensure_projection(
        request,
        "servicesNS/nobody/SA-IdentityManagement",
        {"lookup": "company"},
        {"A": {"record_id": "A", "ip": ["192.0.2.1"]}},
        "_key",
    )

    request.create_update.assert_called_once_with(
        "servicesNS/nobody/SA-IdentityManagement/configs/conf-transforms/company",
        data={"fields_list": "_key,ip"},
        json_payload=False,
        content_type="application/x-www-form-urlencoded",
    )


@pytest.mark.parametrize(
    "definition",
    [
        None,
        {"content": {"filename": "company.csv"}},
        {"content": {"collection": "company", "external_type": "kvstore"}},
    ],
)
def test_source_creation_validates_the_attached_lookup(source_action, definition):
    request = MagicMock()
    request.get_resource.return_value = definition
    if definition is None:
        with pytest.raises(AssetIdentityError, match="does not exist"):
            source_action._validate_creation(request, "base", {"lookup": "company"}, None)
    else:
        source_action._validate_creation(request, "base", {"lookup": "company"}, None)
    request.create_update.assert_not_called()


def test_source_creation_requires_a_lookup_name(source_action):
    request = MagicMock()
    with pytest.raises(AssetIdentityError, match="requires lookup"):
        source_action._validate_creation(request, "base", {}, None)
    request.get_resource.assert_not_called()


def test_existing_source_skips_creation_validation(source_action):
    request = MagicMock()
    source_action._validate_creation(request, "base", {}, {"name": "company"})
    request.get_resource.assert_not_called()
