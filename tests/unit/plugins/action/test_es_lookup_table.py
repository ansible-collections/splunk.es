# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Verify lookup synchronization, validation, and partial failure behavior."""

from unittest.mock import MagicMock

import pytest

from ansible.errors import AnsibleActionFail

from ansible_collections.splunk.es.plugins.action.splunk_lookup_table import ActionModule
from ansible_collections.splunk.es.plugins.action.splunk_lookup_table_info import (
    ActionModule as InfoAction,
)
from ansible_collections.splunk.es.plugins.module_utils.lookup_table import describe, namespace


@pytest.fixture
def action():
    instance = ActionModule.__new__(ActionModule)
    instance._task = MagicMock(check_mode=False)
    return instance


@pytest.mark.parametrize("state,expected", [("merged", {"A", "B", "C"}), ("replaced", {"A", "C"})])
def test_keyed_sync_preserves_native_keys(action, state, expected):
    before = [{"id": "A", "_key": "native", "value": 1}, {"id": "B", "_key": "other"}]
    params = {
        "storage_type": "kvstore",
        "state": state,
        "key_field": "id",
        "entries": [{"id": "A", "value": 2}, {"id": "C", "values": [2, 1]}],
    }
    columns, rows, changed, stale = action._input(params, before)
    assert {row["id"] for row in rows} == expected
    assert next(row for row in rows if row["id"] == "A")["_key"] == "native"
    assert next(row for row in rows if row["id"] == "C")["values"] == [2, 1]
    assert len(changed) == 2
    assert stale == (["other"] if state == "replaced" else [])
    assert action._input(params, rows)[2:] == ([], [])


@pytest.mark.parametrize("rows", [[{}], [{"id": ""}], [{"id": 1}], [{"id": "A"}, {"id": "A"}]])
def test_bad_keys_fail_before_writes(action, rows):
    with pytest.raises(AnsibleActionFail, match="unique"):
        action._indexed(rows, "id")


@pytest.mark.parametrize("content", ["", "a,a\n1,2\n", "a,b\n1\n", "a\n1,2\n"])
def test_invalid_csv_is_rejected(content, action):
    with pytest.raises(ValueError):
        action._csv_rows(content)


def test_csv_round_trip_preserves_values(action):
    columns = ["id", "value"]
    rows = [{"id": "A", "value": 'commas, quotes " and\nnewlines'}]
    assert action._csv_rows(InfoAction._csv_text(columns, rows)) == (columns, rows)


def test_csv_merge_updates_by_key_and_preserves_columns(action):
    params = {
        "storage_type": "csv",
        "state": "merged",
        "key_field": "id",
        "csv_content": "id,value\nA,new\n",
    }
    columns, rows, changed, stale = action._input(
        params, [{"id": "A", "value": "old", "keep": "yes"}, {"id": "B", "value": "stay"}]
    )
    assert rows == [{"id": "A", "value": "new", "keep": "yes"}, {"id": "B", "value": "stay"}]


def test_partial_save_does_not_delete_stale_rows(action):
    request = MagicMock()
    request.save_collection_records.side_effect = AnsibleActionFail("partial batch")
    with pytest.raises(AnsibleActionFail, match="partial batch"):
        action._write_rows(
            request,
            "base",
            {"batch_size": 2},
            {"storage_type": "kvstore", "collection": "table"},
            [],
            [],
            [],
            [{"_key": "A"}],
            ["B"],
            {},
        )
    request.delete_by_path.assert_not_called()


def test_shared_backing_blocks_deletion(action):
    request = MagicMock()
    request.get_resource_entries.return_value = [
        {"name": "other", "content": {"collection": "table"}}
    ]
    with pytest.raises(AnsibleActionFail, match="Another lookup"):
        action._delete(request, "base", {"name": "table", "storage_type": "kvstore"}, None, {})
    request.delete_by_path.assert_not_called()


@pytest.mark.parametrize(
    "key,value", [("api_app", "-"), ("api_user", "*"), ("api_app", "bad/path")]
)
def test_writes_require_concrete_namespace(key, value):
    with pytest.raises(ValueError):
        namespace({"api_app": "search", "api_user": "nobody", key: value})


def test_other_app_resources_are_read_only(action):
    with pytest.raises(AnsibleActionFail, match="another app"):
        action._owned({"acl": {"app": "other"}}, {"api_app": "search"})


def test_omitted_contents_preserve_data(action):
    rows = [{"_key": "A", "values": [2, 1]}]
    assert action._input({"storage_type": "kvstore", "state": "replaced"}, rows) == (
        [],
        rows,
        [],
        [],
    )


def test_schema_maps_boolean_to_native_type(action):
    request = MagicMock()
    request.get_resource.return_value = None
    params = {
        "name": "table",
        "storage_type": "kvstore",
        "fields": [
            {"name": "label", "type": "string"},
            {"name": "score", "type": "number"},
            {"name": "approved", "type": "boolean"},
            {"name": "observed", "type": "time"},
        ],
        "api_app": "search",
    }
    result = {"changed": False, "completed_steps": []}
    action._configuration(request, "base", params, None, result)
    payload = request.create_update.call_args_list[0].kwargs["data"]
    assert payload == {
        "name": "table",
        "field.label": "string",
        "field.score": "number",
        "field.approved": "bool",
        "field.observed": "time",
        "enforceTypes": "true",
        "replicate": "true",
    }
    assert result["completed_steps"] == ["storage_configured", "lookup_configured"]


@pytest.mark.parametrize("storage", ["csv", "kvstore"])
def test_check_mode_creation_does_not_write(action, storage):
    request = MagicMock()
    request.get_resource.return_value = None
    action._task.check_mode = True
    params = {
        "name": "table",
        "api_app": "search",
        "api_user": "nobody",
        "storage_type": storage,
        "state": "merged",
        "batch_size": 2,
        "csv_content": "id\n" if storage == "csv" else None,
        "key_field": "id",
    }
    result = action._execute(request, params, {"changed": False})
    assert result["changed"]
    request.create_update.assert_not_called()
    request.save_csv_records.assert_not_called()
    request.save_collection_records.assert_not_called()
    request.delete_by_path.assert_not_called()


def test_check_mode_deletion_preserves_resources(action):
    request = MagicMock()
    request.get_resource_entries.return_value = []
    request.get_resource.return_value = {"acl": {"app": "search"}}
    action._task.check_mode = True
    result = action._delete(
        request,
        "base",
        {"name": "table", "api_app": "search", "storage_type": "kvstore"},
        None,
        {"changed": False},
    )
    assert result["changed"]
    request.delete_by_path.assert_not_called()


@pytest.mark.parametrize(
    "overrides",
    [
        {"storage_type": "csv", "entries": []},
        {"storage_type": "kvstore", "csv_content": "id\n"},
        {"batch_size": 0},
        {"name": "../table"},
        {"permissions": {"sharing": "user"}},
        {"fields": [{"name": "label", "type": "string"}, {"name": "label", "type": "number"}]},
    ],
)
def test_invalid_settings_fail_before_mutation(action, overrides):
    params = {
        "storage_type": "kvstore",
        "name": "table",
        "batch_size": 2,
        "api_user": "nobody",
        **overrides,
    }
    with pytest.raises(AnsibleActionFail):
        action._validate(params, None)


@pytest.mark.parametrize("key_field", ["_key", "id"])
@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("check_mode", [False, True])
def test_unchanged_records_do_not_write(action, key_field, reverse, check_mode):
    from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest

    request = MagicMock()
    request.resource_path.side_effect = SplunkRequest.resource_path
    entry = {
        "name": "table",
        "acl": {"app": "search", "owner": "nobody"},
        "content": {
            "external_type": "kvstore",
            "collection": "table",
            "fields_list": "_key,id,values",
        },
    }
    request.get_resource.return_value = entry
    rows = [{"_key": key, "id": key.lower(), "values": [2, 1]} for key in ("A", "B")]
    request.get_collection_records.return_value = rows
    action._task.check_mode = check_mode
    params = {
        "name": "table",
        "api_app": "search",
        "api_user": "nobody",
        "state": "replaced",
        "batch_size": 2,
        "key_field": key_field,
        "entries": list(reversed(rows)) if reverse else rows,
    }
    result = action._execute(request, params, {"changed": False})
    assert not result["changed"]
    assert result["updated_count"] == 0
    assert result["deleted_count"] == 0
    request.create_update.assert_not_called()
    request.save_collection_records.assert_not_called()
    request.delete_by_path.assert_not_called()


@pytest.mark.parametrize("owner", ["admin", "nobody"])
def test_information_filters_and_pages_contents(owner):
    from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest

    action = InfoAction.__new__(InfoAction)
    request = MagicMock()
    request.resource_path.side_effect = SplunkRequest.resource_path
    request.get_resource_entries.return_value = [
        {
            "name": "table",
            "acl": {"app": "search", "owner": owner},
            "content": {"external_type": "kvstore", "collection": "table"},
        },
        {
            "name": "script",
            "acl": {"app": "search", "owner": owner},
            "content": {"external_cmd": "script.py"},
        },
    ]
    request.get_resource.return_value = {"content": {"field.enabled": "bool"}}
    request.get_collection_records.return_value = [{"_key": "A"}, {"_key": "B"}]
    params = {"include_data": True, "offset": 1, "limit": 1, "storage_type": "kvstore"}
    result = action._execute(request, params, {"changed": False})
    assert result["total_count"] == 1
    assert result["lookup_tables"][0]["entries"] == [{"_key": "B"}]
    assert result["lookup_tables"][0]["entry_count"] == 2
    assert result["lookup_tables"][0]["fields"] == [{"name": "enabled", "type": "boolean"}]
    assert result["lookup_tables"][0]["owner"] == owner
    request.get_resource.assert_called_once_with(
        "servicesNS/nobody/search/storage/collections/config/table"
    )
    request.get_collection_records.assert_called_once_with("servicesNS/nobody/search", "table")
    assert not result["changed"]
    request.create_update.assert_not_called()
    request.delete_by_path.assert_not_called()


def test_business_key_cannot_overwrite_another_native_record(action):
    params = {
        "storage_type": "kvstore",
        "state": "replaced",
        "key_field": "id",
        "entries": [{"id": "occupied"}],
    }
    with pytest.raises(AnsibleActionFail, match="conflicts"):
        action._input(params, [{"id": "other", "_key": "occupied"}])


def test_missing_lookup_projection_requires_an_update(action):
    params = {"storage_type": "kvstore", "entries": [{"_key": "A", "value": 1}]}
    assert action._projection_changed(params, {"lookup_fields": ["_key"]}, [])
    assert not action._projection_changed(params, {"lookup_fields": ["_key", "value"]}, [])


@pytest.mark.parametrize("fields_list", [None, "", "_key,value"])
def test_native_lookup_fields_accept_null(fields_list):
    request = MagicMock()
    entry = {"name": "table", "content": {"filename": "table.csv", "fields_list": fields_list}}

    table = describe(request, "base", entry)

    assert table["lookup_fields"] == (["_key", "value"] if fields_list else [])


def test_projection_accepts_native_null_fields(action):
    request = MagicMock()
    request.get_resource.return_value = {"content": {"fields_list": None}}

    projection = action._projection(request, "base", {"name": "table"}, [{"name": "value"}])

    assert projection == "_key,value"


def test_projection_updates_preserve_existing_lookup_settings(action):
    from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest

    request = MagicMock()
    request.resource_path.side_effect = SplunkRequest.resource_path
    request.get_resource.return_value = {
        "acl": {"app": "search"},
        "content": {"external_type": "kvstore", "collection": "table", "fields_list": "_key"},
    }
    params = {
        "name": "table",
        "api_app": "search",
        "storage_type": "kvstore",
        "entries": [{"_key": "A", "value": 1}],
    }
    current = {"collection": "table"}

    action._configuration(
        request,
        "servicesNS/nobody/search",
        params,
        current,
        {"changed": False, "completed_steps": []},
    )

    request.create_update.assert_called_once_with(
        "servicesNS/nobody/search/configs/conf-transforms/table",
        data={"fields_list": "_key,value"},
        json_payload=False,
        content_type="application/x-www-form-urlencoded",
    )


@pytest.mark.parametrize("storage", ["kvstore", "csv", "csv_without_key"])
def test_import_counts_include_new_and_modified_records(action, storage):
    if storage == "kvstore":
        params = {
            "storage_type": "kvstore",
            "entries": [
                {"_key": "A", "value": "new"},
                {"_key": "C", "value": "added"},
            ],
        }
        before = [{"_key": "A", "value": "old"}, {"_key": "B", "value": "stale"}]
    else:
        params = {"storage_type": "csv", "csv_content": "id,value\nA,new\nC,added\n"}
        if storage == "csv":
            params["key_field"] = "id"
        before = [{"id": "A", "value": "old"}, {"id": "B", "value": "stale"}]
    params["state"] = "replaced"
    _columns, desired, upserts, stale = action._input(params, before)
    current = {"backing_exists": True, "lookup_fields": ["_key", "value"]}
    result = {}

    action._plan_changes(params, current, before, desired, upserts, stale, result)

    assert result == {
        "changed": True,
        "updated_count": 2,
        "deleted_count": 1 if storage == "kvstore" else 0,
    }
