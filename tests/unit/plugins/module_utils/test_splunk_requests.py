# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Test native requests, complete reads, and temporary search job cleanup."""

import json

from unittest.mock import MagicMock, call
from urllib.parse import parse_qs

import pytest

from ansible.errors import AnsibleActionFail

from ansible_collections.splunk.es.plugins.module_utils import splunk as splunk_module
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest


@pytest.fixture
def splunk_request():
    """Use the real request methods with controlled HTTP responses."""
    module = MagicMock()

    def fail_json(msg):
        raise AnsibleActionFail(msg)

    module.fail_json.side_effect = fail_json
    request = SplunkRequest(module, MagicMock())
    request.post = MagicMock()
    request.get_by_path = MagicMock()
    request.delete_by_path = MagicMock()
    return request


def test_create_update_preserves_default_header_behavior(splunk_request):
    splunk_request.create_update("resource", {"enabled": "false"})
    splunk_request.post.assert_called_once_with(
        "/resource?output_mode=json", payload="enabled=false"
    )


@pytest.mark.parametrize("data", [{"_key": "A"}, [{"_key": "A"}], []])
def test_create_update_serializes_json_objects_and_batches(splunk_request, data):
    splunk_request.create_update(
        "resource", data, json_payload=True, content_type="application/json"
    )
    args, kwargs = splunk_request.post.call_args
    assert args == ("/resource?output_mode=json",)
    assert json.loads(kwargs["payload"]) == data
    assert kwargs["headers"] == {"Content-Type": "application/json"}


def test_create_update_preserves_form_mapping_and_query_options(splunk_request):
    splunk_request.keymap = {"label": "native_label"}
    splunk_request.not_rest_data_keys = ["ignored"]
    splunk_request.create_update(
        "resource",
        {"label": "server one", "ignored": "omit"},
        query_params={"count": 0, "unused": None},
        content_type="application/x-www-form-urlencoded",
    )
    args, kwargs = splunk_request.post.call_args
    assert args == ("/resource?output_mode=json&count=0",)
    assert parse_qs(kwargs["payload"]) == {"native_label": ["server one"]}
    assert kwargs["headers"] == {"Content-Type": "application/x-www-form-urlencoded"}


@pytest.mark.parametrize("response", [{}, {"entry": []}])
def test_missing_resource_returns_none(splunk_request, response):
    splunk_request.get_by_path.return_value = response
    assert splunk_request.get_resource("resource") is None


@pytest.mark.parametrize("response", [[], {"entry": {}}, {"content": {}}])
def test_resource_listing_rejects_invalid_responses(splunk_request, response):
    splunk_request.get_by_path.return_value = response
    with pytest.raises(AnsibleActionFail, match="valid resource listing"):
        splunk_request.get_resource_entries("resource")


def test_resource_listing_rejects_incomplete_results(splunk_request):
    splunk_request.get_by_path.return_value = {"entry": [{"name": "one"}], "paging": {"total": 2}}
    with pytest.raises(AnsibleActionFail, match="incomplete"):
        splunk_request.get_resource_entries("resource")


def test_single_resource_rejects_multiple_matches(splunk_request):
    splunk_request.get_by_path.return_value = {"entry": [{"name": "one"}, {"name": "two"}]}
    with pytest.raises(AnsibleActionFail, match="more than one"):
        splunk_request.get_resource("resource")


def test_search_polls_reads_complete_results_and_removes_job(splunk_request, monkeypatch):
    monkeypatch.setattr(splunk_module.time, "sleep", lambda seconds: None)
    splunk_request.post.return_value = {"sid": "job"}
    rows = [{"ip": "192.0.2.1"}]
    splunk_request.get_by_path.side_effect = [
        {"entry": [{"content": {"isDone": False}}]},
        {"entry": [{"content": {"isDone": True, "resultCount": "1"}}]},
        {"results": rows},
    ]
    assert splunk_request.run_search("base", "| inputlookup sample") == rows
    assert splunk_request.get_by_path.call_count == 3
    assert parse_qs(splunk_request.post.call_args.kwargs["payload"]) == {
        "search": ["| inputlookup sample"],
        "exec_mode": ["normal"],
    }
    splunk_request.delete_by_path.assert_called_once_with("base/search/jobs/job")


@pytest.mark.parametrize("kind", ["ERROR", "FATAL"])
def test_search_result_errors_remove_job(splunk_request, kind):
    splunk_request.post.return_value = {"sid": "job"}
    splunk_request.get_by_path.side_effect = [
        {"entry": [{"content": {"isDone": True}}]},
        {"messages": [{"type": kind}], "results": []},
    ]
    with pytest.raises(AnsibleActionFail, match="search failed"):
        splunk_request.run_search("base", "| inputlookup sample")
    splunk_request.delete_by_path.assert_called_once_with("base/search/jobs/job")


def test_search_timeout_removes_job(splunk_request, monkeypatch):
    monkeypatch.setattr(splunk_module.time, "monotonic", MagicMock(side_effect=[0, 91]))
    splunk_request.post.return_value = {"sid": "job"}
    with pytest.raises(AnsibleActionFail, match="deadline"):
        splunk_request.run_search("base", "| inputlookup sample")
    splunk_request.get_by_path.assert_not_called()
    splunk_request.delete_by_path.assert_called_once_with("base/search/jobs/job")


def test_collection_read_uses_all_pages_in_key_order(splunk_request):
    first = [{"_key": str(index)} for index in range(1000)]
    last = [{"_key": "last"}]
    splunk_request.get_by_path.side_effect = [first, last]
    assert splunk_request.get_collection_records("base", "records") == first + last
    assert splunk_request.get_by_path.call_args_list == [
        call("base/storage/collections/data/records", {"limit": 1000, "skip": 0, "sort": "_key"}),
        call(
            "base/storage/collections/data/records", {"limit": 1000, "skip": 1000, "sort": "_key"}
        ),
    ]


def test_collection_read_rejects_invalid_response(splunk_request):
    splunk_request.get_by_path.return_value = {"error": "invalid"}
    with pytest.raises(AnsibleActionFail, match="invalid KV Store"):
        splunk_request.get_collection_records("base", "records")


def test_collection_save_batches_records_as_json(splunk_request):
    rows = [{"_key": key, "value": key} for key in ("A", "B", "C")]
    splunk_request.post.side_effect = [["A", "B"], ["C"]]
    splunk_request.save_collection_records("base", "records", rows, batch_size=2)
    writes = splunk_request.post.call_args_list
    assert len(writes) == 2
    assert [json.loads(write.kwargs["payload"]) for write in writes] == [rows[:2], rows[2:]]
    assert all(write.kwargs["headers"] == {"Content-Type": "application/json"} for write in writes)
    assert all(
        write.args == ("/base/storage/collections/data/records/batch_save?output_mode=json",)
        for write in writes
    )


def test_empty_collection_save_sends_no_requests(splunk_request):
    splunk_request.save_collection_records("base", "records", [], batch_size=2)
    splunk_request.post.assert_not_called()


def test_incomplete_batch_confirmation_stops_later_batches(splunk_request):
    splunk_request.post.return_value = ["A"]
    with pytest.raises(AnsibleActionFail, match="confirm every document"):
        splunk_request.save_collection_records(
            "base", "records", [{"_key": key} for key in ("A", "B", "C")], batch_size=2
        )
    assert splunk_request.post.call_count == 1


def test_resource_path_encodes_the_complete_name():
    assert (
        SplunkRequest.resource_path("base", "resource", "name/with space")
        == "base/resource/name%2Fwith%20space"
    )


def test_failed_search_is_not_accepted_and_job_is_removed(splunk_request):
    request = splunk_request
    request.post.return_value = {"sid": "failed_job"}
    request.get_by_path.return_value = {"entry": [{"content": {"isFailed": True}}]}
    with pytest.raises(AnsibleActionFail, match="failed"):
        request.run_search("base", "| inputlookup sample")
    request.delete_by_path.assert_called_once_with("base/search/jobs/failed_job")


def test_incomplete_search_results_are_rejected(splunk_request):
    request = splunk_request
    request.post.return_value = {"sid": "truncated"}
    request.get_by_path.side_effect = [
        {"entry": [{"content": {"isDone": True, "resultCount": "1001"}}]},
        {"results": [{"ip": "192.0.2.1"}]},
    ]
    with pytest.raises(AnsibleActionFail, match="incomplete"):
        request.run_search("base", "| inputlookup sample")
    request.delete_by_path.assert_called_once_with("base/search/jobs/truncated")


@pytest.mark.parametrize("failed", [False, True])
def test_csv_publication_quotes_names_and_removes_staging_objects(splunk_request, failed):
    splunk_request.create_update = MagicMock()
    splunk_request.save_collection_records = MagicMock()
    splunk_request.run_search = MagicMock()
    if failed:
        splunk_request.run_search.side_effect = AnsibleActionFail("publication failed")
        with pytest.raises(AnsibleActionFail, match="publication failed"):
            splunk_request.save_csv_records("base", "reference-data.csv", [], ['a"b'], 500)
    else:
        splunk_request.save_csv_records("base", "reference-data.csv", [], ['a"b'], 500)
    assert splunk_request.delete_by_path.call_count == 2
    search = splunk_request.run_search.call_args.args[1]
    assert json.dumps('a"b') in search
    assert search.endswith(json.dumps("reference-data.csv"))


@pytest.mark.parametrize(
    "columns,excluded",
    [
        (["id", "value"], ["_key", "_user", "_raw", "_time"]),
        (["_key", "_time", "id"], ["_user", "_raw"]),
        (["_key", "_user", "_raw", "_time"], []),
    ],
)
def test_csv_publication_uses_streaming_field_selection(splunk_request, columns, excluded):
    splunk_request.create_update = MagicMock()
    splunk_request.save_collection_records = MagicMock()
    splunk_request.run_search = MagicMock()
    rows = [{"_key": "A", "id": "A", "value": "keep"}]

    splunk_request.save_csv_records("base", "reference.csv", rows, columns, 500)

    splunk_request.save_collection_records.assert_called_once()
    assert splunk_request.save_collection_records.call_args.args[2] == rows
    search = splunk_request.run_search.call_args.args[1]
    commands = [command.strip() for command in search.split("|") if command.strip()]
    assert commands[1] == "fields " + " ".join(json.dumps(column) for column in columns)
    if excluded:
        assert commands[2] == "fields - " + " ".join(excluded)
    else:
        assert len(commands) == 3
    assert all(not command.startswith("table ") for command in commands)
    assert commands[-1].startswith("outputlookup append=false ")


@pytest.mark.parametrize(
    "version, expected", [("7.3.2", (7, 3, 2)), ("8.3", (8, 3)), ("8.10.1", (8, 10, 1))]
)
def test_get_es_version(splunk_request, version, expected):
    splunk_request.get_by_path.return_value = {
        "entry": [{"content": {"version": version}}],
        "generator": {"version": "10.4.1"},
    }
    assert splunk_request.get_es_version() == expected
    splunk_request.get_by_path.assert_called_once_with(
        "services/apps/local/SplunkEnterpriseSecuritySuite", {"count": 0}
    )


@pytest.mark.parametrize("entry", [[], [{}], [{"content": {}}]])
def test_missing_es_version(splunk_request, entry):
    splunk_request.get_by_path.return_value = {"entry": entry}
    with pytest.raises(AnsibleActionFail, match="Enterprise Security version"):
        splunk_request.get_es_version()


@pytest.mark.parametrize("version", [None, 8, "8", "8.x", "", "8.3.bad", "8.\u0663"])
def test_invalid_es_version(splunk_request, version):
    splunk_request.get_by_path.return_value = {"entry": [{"content": {"version": version}}]}
    with pytest.raises(AnsibleActionFail, match="Enterprise Security version"):
        splunk_request.get_es_version()
