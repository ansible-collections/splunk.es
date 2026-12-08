# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Exercise the six actions through real argument and request helpers."""

import copy
import importlib
import json
from unittest.mock import MagicMock
from urllib.parse import parse_qs, urlsplit

import pytest
from ansible.errors import AnsibleActionFail
from ansible.playbook.task import Task
from ansible.template import Templar


@pytest.fixture
def source_flags():
    return {"disabled": True}


@pytest.fixture
def api(monkeypatch, source_flags):
    fields = {
        "asset": [{"name": "ip", "is_key": True, "is_tag": False, "is_mv": True, "mv_limit": 6}],
        "identity": [
            {"name": "identity", "is_key": True, "is_tag": False, "is_mv": True, "mv_limit": 25}
        ],
    }
    records = [{"_key": "A", "ip": "192.0.2.1", "priority": "low"}]
    calls = []
    projections = {}

    def response(content, name="company"):
        return 200, {
            "entry": [
                {
                    "name": name,
                    "content": copy.deepcopy(content),
                    "acl": {"app": "SA-IdentityManagement"},
                }
            ]
        }

    def send(method, uri, payload=None, headers=None):
        calls.append((method, uri, payload, headers))
        path = urlsplit(uri).path
        if path.endswith("/configs/conf-inputs/identity_manager"):
            if method == "POST":
                fields.update(json.loads(parse_qs(payload)["field_spec"][0]))
            return response({"field_spec": json.dumps(fields)})
        if path.endswith("/data/inputs/identity_manager"):
            return response(
                {
                    "target": "asset",
                    "url": "lookup://company",
                    **source_flags,
                    "rank": 1,
                    "category": "company",
                }
            )
        if "/data/inputs/identity_manager/" in path:
            return 200, {"entry": []}
        if "/configs/conf-transforms/" in path:
            name = path.rsplit("/", 1)[-1]
            projections[name] = parse_qs(payload)["fields_list"][0]
            return response({"fields_list": projections[name]}, name)
        if "/data/transforms/lookups/" in path:
            name = path.rsplit("/", 1)[-1]
            if name == "new_source":
                return 200, {"entry": []}
            return response(
                {
                    "external_type": "kvstore",
                    "collection": name,
                    "fields_list": projections.get(name, "_key,ip,priority"),
                },
                name,
            )
        if "/storage/collections/config/" in path:
            return 200, {"entry": []}
        if "/storage/collections/data/" in path:
            if path.endswith("/batch_save"):
                changed = json.loads(payload)
                records[:] = changed
                return 200, [item["_key"] for item in changed]
            items = copy.deepcopy(records)
            if "assets_by_" in path or "asset_lookup_" in path:
                for item in items:
                    item["_key"] = "canonical_42"
            return 200, items
        raise AssertionError((method, path))

    connection = MagicMock()
    connection.send_request.side_effect = send
    modules = {}
    for suffix in ("source", "source_info", "field", "field_info", "lookup", "lookup_info"):
        module = importlib.import_module(
            "ansible_collections.splunk.es.plugins.action.splunk_asset_identity_" + suffix
        )
        monkeypatch.setattr(module, "Connection", lambda *args: connection)
        modules[suffix] = module
    return modules, calls


def run(api, suffix, args=None, check_mode=False):
    module = api[0][suffix]
    task = MagicMock(Task)
    task.args = {"lookup_type": "asset", **copy.deepcopy(args or {})}
    task.action = "splunk.es.splunk_asset_identity_" + suffix
    task.check_mode = check_mode
    task.async_val = False
    action = module.ActionModule(
        task=task,
        connection=MagicMock(),
        play_context=MagicMock(),
        loader={},
        templar=Templar(loader={}),
        shared_loader_obj=None,
    )
    return action.run(task_vars={})


@pytest.mark.parametrize(
    "suffix,args",
    [
        ("source_info", {}),
        ("field_info", {}),
        ("lookup_info", {"name": "company"}),
    ],
)
def test_information_actions_only_read(api, suffix, args):
    result = run(api, suffix, args)
    assert result["changed"] is False
    assert all(call[0] == "GET" for call in api[1])


def test_field_lifecycle_preserves_standard_fields(api):
    assert run(api, "field", {"name": "cmdb_tag", "tag": True})["changed"]
    assert not run(api, "field", {"name": "cmdb_tag", "tag": True})["changed"]
    fields = run(api, "field_info")["fields"]
    assert {item["name"] for item in fields} == {"ip", "cmdb_tag"}
    assert run(api, "field", {"name": "cmdb_tag", "state": "absent"})["changed"]
    assert not run(api, "field", {"name": "cmdb_tag", "state": "absent"})["changed"]


@pytest.mark.parametrize(
    "suffix,args",
    [
        ("field", {"name": "cmdb_tag", "tag": True}),
        ("source", {"name": "new_source", "lookup": "company"}),
        ("lookup", {"name": "company", "entries": [{"record_id": "A", "priority": "critical"}]}),
    ],
)
def test_check_mode_never_writes(api, suffix, args):
    assert run(api, suffix, args, check_mode=True)["changed"]
    assert all(call[0] == "GET" for call in api[1])


def test_lookup_update_and_repeat_use_real_serialization(api):
    args = {"name": "company", "entries": [{"record_id": "A", "priority": "critical"}]}
    assert run(api, "lookup", args)["updated_count"] == 1
    writes = [call for call in api[1] if call[0] == "POST"]
    assert len(writes) == 1
    assert writes[0][3] == {"Content-Type": "application/json"}
    assert json.loads(writes[0][2])[0]["ip"] == "192.0.2.1"
    assert run(api, "lookup", args)["changed"] is False
    assert len([call for call in api[1] if call[0] == "POST"]) == 1


@pytest.mark.parametrize("name", ["asset_tag", "asset", "asset_id", "identity_tag", "identity_id"])
def test_generated_fields_are_rejected_without_requests(api, name):
    with pytest.raises(AnsibleActionFail, match="generated"):
        run(api, "field", {"name": name})
    assert api[1] == []


def test_wrong_entity_field_is_rejected_without_requests(api):
    with pytest.raises(AnsibleActionFail, match="wrong entity"):
        run(
            api,
            "lookup",
            {
                "name": "company",
                "lookup_type": "identity",
                "entries": [{"record_id": "A", "mac": ["00:11:22:33:44:55"]}],
            },
        )
    assert api[1] == []


def test_unknown_field_is_rejected_by_argument_spec(api):
    result = run(
        api, "lookup", {"name": "company", "entries": [{"record_id": "A", "nt_hots": ["host"]}]}
    )
    assert result["failed"]
    assert api[1] == []


def test_effective_queries_keep_native_identifiers_separate(api):
    result = run(api, "lookup_info", {"view": "effective", "asset_match": "string"})
    assert result["entries"][0]["entity_id"] == "canonical_42"
    assert "record_id" not in result["entries"][0]


def test_source_identifiers_are_rejected_for_effective_view(api):
    with pytest.raises(AnsibleActionFail, match="synchronization"):
        run(api, "lookup_info", {"view": "effective", "record_ids": ["A"]})
    assert api[1] == []


def test_retry_preserves_original_arguments(api, monkeypatch):
    module = api[0]["lookup_info"]
    original = module.ActionModule._execute
    results = []

    def repeat(self, tmp, task_vars):
        results.append(self._task.args.copy())
        return original(self, tmp, task_vars)

    monkeypatch.setattr(module.ActionModule, "_execute", repeat)
    task = MagicMock(Task)
    task.args = {"lookup_type": "asset", "view": "effective"}
    task.action = "splunk.es.splunk_asset_identity_lookup_info"
    task.check_mode = False
    task.async_val = False
    action = module.ActionModule(
        task=task,
        connection=MagicMock(),
        play_context=MagicMock(),
        loader={},
        templar=Templar(loader={}),
        shared_loader_obj=None,
    )
    assert not action.run(task_vars={}).get("failed")
    assert not action.run(task_vars={}).get("failed")
    assert results == [{"lookup_type": "asset", "view": "effective"}] * 2


def test_lookup_check_mode_returns_identifiers_and_field_names_without_values(api):
    result = run(
        api,
        "lookup",
        {"name": "company", "entries": [{"record_id": "A", "priority": "critical"}]},
        check_mode=True,
    )
    assert result["changed_fields"] == {"A": ["priority"]}
    assert result["plan_truncated"] is False
    assert result["plan"] == {"added": [], "updated": ["A"], "deleted": []}
    assert "diff" not in result
    assert all(call[0] == "GET" for call in api[1])


@pytest.mark.parametrize("include_revision", [False, True])
def test_source_query_reads_definition_and_schema_once(api, include_revision):
    result = run(
        api,
        "lookup_info",
        {"name": "company", "include_revision": include_revision},
    )
    paths = [urlsplit(call[1]).path for call in api[1]]
    assert sum(path.endswith("/data/transforms/lookups/company") for path in paths) == 1
    assert sum(path.endswith("/configs/conf-inputs/identity_manager") for path in paths) == 1
    assert result["entries"] == [{"record_id": "A", "ip": ["192.0.2.1"], "priority": "low"}]
    assert result["field_schema"][0]["native_name"] == "_key"
    assert ("revision" in result) == include_revision


@pytest.mark.parametrize(
    "entity,asset_match,datasets",
    [
        ("asset", None, ["asset_lookup_by_str", "asset_lookup_by_cidr"]),
        ("asset", "string", ["asset_lookup_by_str"]),
        ("asset", "cidr", ["asset_lookup_by_cidr"]),
        ("identity", None, ["identity_lookup_expanded"]),
    ],
)
def test_effective_query_reuses_definitions_without_source_schema(
    api, entity, asset_match, datasets
):
    args = {"view": "effective", "lookup_type": entity}
    if asset_match:
        args["asset_match"] = asset_match
    result = run(api, "lookup_info", args)
    paths = [urlsplit(call[1]).path for call in api[1]]
    assert result["queried_datasets"] == datasets
    assert not any("/configs/conf-inputs/" in path for path in paths)
    definitions = [path.rsplit("/", 1)[-1] for path in paths if "/data/transforms/lookups/" in path]
    assert definitions == datasets
    schema = {field["name"]: field for field in result["field_schema"]}
    assert schema["entity_id"]["required"] is True
    assert schema["ip"]["multivalue"] is False
    assert schema["priority"]["type"] == "str"
    if entity == "asset" and asset_match != "string":
        assert "cidr" in schema


def test_empty_effective_query_preserves_declared_fields(api, monkeypatch):
    request_class = api[0]["lookup_info"].SplunkRequest
    monkeypatch.setattr(request_class, "get_collection_records", lambda *args: [])
    result = run(api, "lookup_info", {"view": "effective", "asset_match": "string"})
    schema = {field["name"]: field for field in result["field_schema"]}
    assert result["total_count"] == 0
    assert result["entries"] == []
    assert schema["ip"]["type"] is None
    assert schema["ip"]["multivalue"] is None
    assert schema["priority"]["required"] is False
    assert "_key" not in schema


def test_effective_schema_uses_returned_record_order(api, monkeypatch):
    def read_collection(self, base, collection):
        if collection.endswith("by_cidr"):
            return [{"_key": "A", "ip": "192.0.2.0/24", "priority": ["critical"]}]
        return [{"_key": "Z", "ip": "192.0.2.1", "priority": "high"}]

    request_class = api[0]["lookup_info"].SplunkRequest
    monkeypatch.setattr(request_class, "get_collection_records", read_collection)
    result = run(api, "lookup_info", {"view": "effective"})
    schema = {field["name"]: field for field in result["field_schema"]}
    assert [row["match_type"] for row in result["entries"]] == ["cidr", "string"]
    assert schema["priority"]["type"] == "str"
    assert schema["priority"]["multivalue"] is False


@pytest.mark.parametrize("multivalue,value", [(False, "SN-1"), (True, ["SN-1", "SN-2"])])
def test_custom_key_only_records_support_create_update_and_repeat(api, multivalue, value):
    run(api, "field", {"name": "serial_number", "key": True, "multivalue": multivalue})
    entries = [{"record_id": "B", "custom_fields": {"serial_number": value}}]
    created = run(api, "lookup", {"name": "company", "state": "replaced", "entries": entries})
    assert created["added_count"] == 1
    assert created["deleted_count"] == 1

    args = {"name": "company", "entries": [{"record_id": "B", "priority": "high"}]}
    assert run(api, "lookup", args)["updated_count"] == 1
    writes = sum(call[0] == "POST" for call in api[1])
    assert not run(api, "lookup", args)["changed"]
    assert sum(call[0] == "POST" for call in api[1]) == writes
    writes = sum(call[0] == "POST" for call in api[1])
    with pytest.raises(AnsibleActionFail, match="correlation key"):
        run(
            api,
            "lookup",
            {
                "name": "company",
                "entries": [
                    {"record_id": "B", "custom_fields": {"serial_number": [] if multivalue else ""}}
                ],
            },
        )
    assert sum(call[0] == "POST" for call in api[1]) == writes
    result = run(api, "lookup_info", {"name": "company"})
    assert result["entries"][0]["custom_fields"] == {"serial_number": value}


@pytest.mark.parametrize("is_key,value", [(False, "SN-1"), (True, ""), (True, []), (True, [""])])
def test_nonkey_or_empty_custom_values_do_not_satisfy_correlation(api, is_key, value):
    run(
        api,
        "field",
        {"name": "serial_number", "key": is_key, "multivalue": isinstance(value, list)},
    )
    writes = sum(call[0] == "POST" for call in api[1])
    with pytest.raises(AnsibleActionFail, match="correlation key"):
        run(
            api,
            "lookup",
            {
                "name": "company",
                "state": "replaced",
                "entries": [{"record_id": "B", "custom_fields": {"serial_number": value}}],
            },
        )
    assert sum(call[0] == "POST" for call in api[1]) == writes


@pytest.mark.parametrize(
    "suffix", ["source", "source_info", "field", "field_info", "lookup", "lookup_info"]
)
@pytest.mark.parametrize("outcome", ["success", "domain_error", "unexpected_error"])
def test_actions_restore_nested_arguments_after_execution(api, monkeypatch, suffix, outcome):
    from ansible_collections.splunk.es.plugins.module_utils.asset_identity import AssetIdentityError

    arguments = {"entries": [{"custom_fields": {"serial_number": ["SN-1"]}}]}
    action = api[0][suffix].ActionModule.__new__(api[0][suffix].ActionModule)
    action._task = MagicMock(args=copy.deepcopy(arguments))
    error = (
        AssetIdentityError("domain failure")
        if outcome == "domain_error"
        else RuntimeError("unexpected failure")
    )

    def execute(tmp, task_vars):
        action._task.args["entries"][0]["custom_fields"]["serial_number"].append("SN-2")
        action._task.args = {"defaulted": True}
        if outcome != "success":
            raise error
        return {"changed": False}

    monkeypatch.setattr(action, "_execute", execute)
    if outcome == "success":
        assert action.run(task_vars={}) == {"changed": False}
    else:
        expected = AnsibleActionFail if outcome == "domain_error" else RuntimeError
        with pytest.raises(expected) as raised:
            action.run(task_vars={})
        if outcome == "domain_error":
            assert raised.value.__cause__ is error
        else:
            assert raised.value is error
    assert action._task.args == arguments


def test_disabled_standard_key_does_not_satisfy_correlation(api, monkeypatch):
    module = api[0]["lookup"]
    original = module.read_spec

    def read_spec(*args):
        spec = original(*args)
        spec["asset"][0]["is_key"] = False
        return spec

    monkeypatch.setattr(module, "read_spec", read_spec)
    with pytest.raises(AnsibleActionFail, match="correlation key"):
        run(api, "lookup", {"name": "company", "entries": [{"record_id": "A", "priority": "high"}]})
    assert all(call[0] == "GET" for call in api[1])


@pytest.mark.parametrize(
    "suffix", ["field", "field_info", "source", "source_info", "lookup", "lookup_info"]
)
def test_shared_failure_handler_accepts_the_request_keyword(api, suffix):
    from ansible_collections.splunk.es.plugins.module_utils.asset_identity import AssetIdentityError

    action = api[0][suffix].ActionModule.__new__(api[0][suffix].ActionModule)
    with pytest.raises(AssetIdentityError, match="native request failed"):
        action.fail_json(msg="native request failed")


@pytest.mark.parametrize("check_mode", [False, True])
def test_string_source_flags_are_idempotent(api, source_flags, check_mode):
    source_flags.update(disabled="0", denylist="0")

    result = run(
        api,
        "source",
        {
            "name": "company",
            "enabled": True,
            "exclude_from_replication": False,
        },
        check_mode=check_mode,
    )

    assert result["changed"] is False
    assert result["before"]["enabled"] is True
    assert result["before"]["exclude_from_replication"] is False
    assert all(call[0] == "GET" for call in api[1])


def test_description_update_preserves_enabled_source(api, source_flags):
    source_flags.update(disabled="0")

    result = run(api, "source", {"name": "company", "description": "Updated description"})

    assert result["changed"] is True
    assert any(call[0] == "POST" and "/enable?" in call[1] for call in api[1])
    assert not any("/disable" in call[1] for call in api[1])


def test_source_information_normalizes_string_flags(api, source_flags):
    source_flags.update(disabled="0", blacklist="0")

    result = run(api, "source_info", {"name": "company"})

    assert result["sources"][0]["enabled"] is True
    assert result["sources"][0]["exclude_from_replication"] is False
    assert all(call[0] == "GET" for call in api[1])
