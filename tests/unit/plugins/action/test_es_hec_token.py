# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Verify HEC actions through real argument validation and request encoding."""

import copy

from unittest.mock import MagicMock
from urllib.parse import parse_qs, unquote, urlsplit

import pytest

from ansible.errors import AnsibleActionFail
from ansible.playbook.task import Task
from ansible.template import Templar

from ansible_collections.splunk.es.plugins.action import splunk_hec_token as management
from ansible_collections.splunk.es.plugins.action import splunk_hec_token_info as information
from ansible_collections.splunk.es.plugins.module_utils.hec import REDACTED


BASE = "/servicesNS/nobody/splunk_httpinput/data/inputs/http"
SECRET = "00000000-1111-2222-3333-444444444444"


@pytest.fixture
def api(monkeypatch):
    """Simulate native responses below the shared request helper."""
    records = {}
    calls = []
    connection = MagicMock()

    def send(method, uri, payload=None, headers=None):
        calls.append((method, uri, payload, headers))
        parts = urlsplit(uri)
        path = parts.path
        name = unquote(path.rsplit("/", 1)[-1])

        if method == "GET":
            if path == BASE:
                items = [("http", {"disabled": "0"})] + list(records.items())
            elif name in records:
                items = [(name, records[name])]
            else:
                return 404, {"messages": [{"text": "missing"}]}

            entries = [
                {"name": key if key == "http" else "http://" + key, "content": copy.deepcopy(value)}
                for key, value in items
            ]
            total = len(entries)
            query = parse_qs(parts.query)
            offset = int(query.get("offset", [0])[0])
            count = int(query.get("count", [100])[0])
            return 200, {"entry": entries[offset : offset + count], "paging": {"total": total}}

        if method == "POST":
            data = {
                key: value[0]
                for key, value in parse_qs(payload or "", keep_blank_values=True).items()
            }

            if path.endswith(("/enable", "/disable")):
                name = unquote(path.rsplit("/", 2)[-2])
                records[name]["disabled"] = "1" if path.endswith("/disable") else "0"
                return 200, {}

            if "indexes" in data and "index" not in data:
                return 400, {
                    "messages": [{"text": "The indexes should be specified together with index."}]
                }

            if path == BASE:
                name = data.pop("name")
                records[name] = {
                    "token": SECRET,
                    "disabled": "1",
                    "useACK": "0",
                    "indexes": "",
                    "index": "main",
                    "description": "",
                }

            records[name].update(data)
            return 201, {
                "entry": [{"name": "http://" + name, "content": copy.deepcopy(records[name])}]
            }

        if method == "DELETE":
            records.pop(name)
            return 200, {}

        raise AssertionError("Unexpected request")

    connection.send_request.side_effect = send

    for module in (management, information):
        monkeypatch.setattr(module, "Connection", lambda *args: connection)

    return records, calls, connection


def build_action(args=None, info=False, check=False):
    """Build an action using the Ansible objects used by existing tests."""
    module = information if info else management
    task = MagicMock(Task)
    task.args = copy.deepcopy(args or {})
    task.action = "splunk.es." + module.__name__.rsplit(".", 1)[-1]
    task.check_mode = check
    task.async_val = False
    return module.ActionModule(
        task=task,
        connection=MagicMock(),
        play_context=MagicMock(),
        loader={},
        templar=Templar(loader={}),
        shared_loader_obj=None,
    )


def run(args=None, info=False, check=False):
    """Run the action with the supplied task arguments."""
    return build_action(args, info, check).run(task_vars={})


def test_lifecycle_and_secret_protection(api):
    """Create, query, partially update, and remove one token."""
    args = {
        "name": "application",
        "index": "main",
        "allowed_indexes": ["main", "security"],
        "sourcetype": "_json",
        "host": "app-host",
        "use_ack": True,
        "disabled": False,
    }
    created = run(args)
    assert created["changed"]
    assert created["hec_token"]["before"] is None
    assert created["hec_token"]["after"]["token"] == REDACTED
    assert SECRET not in str(created)
    assert not run(args)["changed"]
    assert not run({**args, "allowed_indexes": ["security", "main", "main"]})["changed"]
    assert api[0]["application"]["useACK"] == "1"
    assert all(
        call[3] == {"Content-Type": "application/x-www-form-urlencoded"}
        for call in api[1]
        if call[0] == "POST"
    )
    updated = run({"name": "application", "description": "updated"})
    assert updated["changed"]
    assert updated["hec_token"]["after"]["index"] == "main"
    assert updated["hec_token"]["after"]["host"] == "app-host"
    assert api[0]["application"]["token"] == SECRET
    assert run({"name": "application", "state": "absent"})["changed"]
    assert not run({"name": "application", "state": "absent"})["changed"]
    assert run({"name": "application"}, info=True)["tokens"] == []


@pytest.mark.parametrize("check_state", ["create", "update", "delete"])
def test_check_mode_never_writes(api, check_state):
    if check_state != "create":
        run({"name": "test", "description": "old"})

    before = copy.deepcopy(api[0])
    api[1].clear()
    args = {"name": "test", "description": "new"}

    if check_state == "delete":
        args["state"] = "absent"

    assert run(args, check=True)["changed"]
    assert before == api[0]
    assert all(call[0] == "GET" for call in api[1])


@pytest.mark.parametrize(
    "field,value",
    [
        ("description", ""),
        ("source", ""),
        ("allowed_indexes", []),
        ("use_ack", False),
        ("disabled", False),
    ],
)
def test_explicit_empty_and_false_values(api, field, value):
    run(
        {
            "name": "test",
            "description": "old",
            "index": "main",
            "source": "old",
            "allowed_indexes": ["main"],
            "use_ack": True,
            "disabled": True,
        }
    )
    result = run({"name": "test", field: value})
    assert result["changed"]
    assert result["hec_token"]["after"][field] == value
    assert not run({"name": "test", field: value})["changed"]


def test_info_filters_pagination_and_secret_opt_in(api):
    for number in reversed(range(105)):
        api[0]["token-%s" % number] = {"token": SECRET, "disabled": "1"}

    result = run(info=True, check=True)
    assert [item["name"] for item in result["tokens"]] == sorted(api[0])
    assert not result["changed"]
    assert SECRET not in str(result)
    assert run({"disabled": False}, info=True)["tokens"] == []
    action = build_action({"name": "token-1", "include_token": True}, info=True)
    exposed = action.run(task_vars={})
    assert action._task.no_log is True
    assert action._play_context.no_log is True
    assert exposed["tokens"][0]["token"] == SECRET
    assert exposed["_ansible_no_log"] is True


@pytest.mark.parametrize(
    "name",
    ["", "http", "HTTP", "enable", "disable", "connections", "_reload", "http://test", ".", ".."],
)
def test_reserved_names_rejected_without_requests(api, name):
    with pytest.raises(AnsibleActionFail):
        run({"name": name})

    assert not api[1]


@pytest.mark.parametrize(
    "name", ["team events", "team&service", "team/service", "team%value", "team+name"]
)
def test_encoded_names(api, name):
    assert run({"name": name})["changed"]
    assert run({"name": name}, info=True)["tokens"][0]["name"] == name
    assert not run({"name": name})["changed"]
    assert run({"name": name, "state": "absent"})["changed"]


@pytest.mark.parametrize("code", [400, 401, 403, 409, 500])
@pytest.mark.parametrize("information_query", [False, True])
def test_errors_do_not_expose_response_secrets(api, code, information_query):
    api[2].send_request.side_effect = lambda *a, **kw: (code, {"token": SECRET})

    with pytest.raises(AnsibleActionFail) as error:
        run({"name": "test"}, info=information_query)

    assert str(code) in str(error.value)
    assert SECRET not in str(error.value)


def test_missing_endpoint_is_not_missing_token(api):
    api[2].send_request.side_effect = lambda *a, **kw: (404, {})

    with pytest.raises(AnsibleActionFail):
        run({"name": "test", "state": "absent"})


@pytest.mark.parametrize(
    "response",
    [
        {},
        {"entry": {}},
        {"entry": [None]},
        {"entry": [{"name": "http://test", "content": []}]},
        {"entry": [{"name": "http://test", "content": {"indexes": [123]}}]},
        {"entry": [{"name": "http://test", "content": {"token": 123}}]},
        {"entry": [{"name": "http://test", "content": {"disabled": "invalid"}}]},
    ],
)
def test_malformed_responses_fail_closed(api, response):
    api[2].send_request.side_effect = lambda *a, **kw: (200, response)

    with pytest.raises(AnsibleActionFail):
        run({"name": "test"})


def test_transport_failures_hide_secrets(api):
    api[2].send_request.side_effect = ValueError(SECRET)

    with pytest.raises(AnsibleActionFail) as error:
        run(info=True)

    assert SECRET not in str(error.value)


def test_unapplied_update_is_detected(api):
    run({"name": "test", "description": "old"})
    original = api[2].send_request.side_effect
    api[2].send_request.side_effect = lambda method, *a, **kw: (
        (200, {}) if method == "POST" else original(method, *a, **kw)
    )

    with pytest.raises(AnsibleActionFail, match="did not apply"):
        run({"name": "test", "description": "new"})


@pytest.mark.parametrize(
    "args",
    [
        {"name": "test", "state": "gathered"},
        {"name": "test", "use_ack": "invalid"},
    ],
)
def test_argument_validation(api, args):
    assert run(args)["failed"]
    assert not api[1]


@pytest.mark.parametrize(
    "response",
    [
        {"entry": [], "paging": {"total": 5}},
        {"entry": [], "paging": {"total": -1}},
        {"entry": [], "paging": {"total": "invalid"}},
    ],
)
def test_incomplete_pagination_fails(api, response):
    api[2].send_request.side_effect = lambda *a, **kw: (200, response)

    with pytest.raises(AnsibleActionFail):
        run(info=True)


def test_unexpected_secret_change_is_detected(api):
    run({"name": "test"})
    original = api[2].send_request.side_effect

    def send(method, *args, **kwargs):
        response = original(method, *args, **kwargs)

        if method == "POST":
            api[0]["test"]["token"] = "unexpected-secret"

        return response

    api[2].send_request.side_effect = send

    with pytest.raises(AnsibleActionFail, match="changed the HEC token value"):
        run({"name": "test", "description": "updated"})


def test_unapplied_delete_is_detected(api):
    run({"name": "test"})
    original = api[2].send_request.side_effect
    api[2].send_request.side_effect = lambda method, *a, **kw: (
        (200, {}) if method == "DELETE" else original(method, *a, **kw)
    )

    with pytest.raises(AnsibleActionFail, match="did not delete"):
        run({"name": "test", "state": "absent"})


@pytest.mark.parametrize("indexes", [[], ["main", "security"]])
def test_allowed_index_update_preserves_default_index(api, indexes):
    run({"name": "test", "index": "main", "allowed_indexes": ["main"]})
    api[1].clear()
    result = run({"name": "test", "allowed_indexes": indexes})
    assert result["changed"]
    assert result["hec_token"]["after"]["index"] == "main"
    writes = [parse_qs(call[2], keep_blank_values=True) for call in api[1] if call[0] == "POST"]
    assert writes[0]["index"] == ["main"]
    assert writes[0]["indexes"] == [",".join(sorted(indexes))]
    assert not run({"name": "test", "allowed_indexes": indexes})["changed"]


@pytest.mark.parametrize("check", [False, True])
def test_creation_with_allowed_indexes_requires_default_index(api, check):
    with pytest.raises(AnsibleActionFail, match="requires index"):
        run({"name": "test", "allowed_indexes": ["main"]}, check=check)

    assert all(call[0] == "GET" for call in api[1])


@pytest.mark.parametrize(
    "settings,message",
    [
        ({}, "did not apply"),
        ({"disabled": False}, "did not return"),
    ],
)
def test_token_disappears_after_update(api, settings, message):
    """Report a task failure when a token disappears before either readback."""
    run({"name": "test", "description": "old"})
    original = api[2].send_request.side_effect

    def send(method, *args, **kwargs):
        response = original(method, *args, **kwargs)

        if method == "POST":
            api[0].pop("test")

        return response

    api[2].send_request.side_effect = send

    with pytest.raises(AnsibleActionFail, match=message):
        run({"name": "test", "description": "updated", **settings})


@pytest.mark.parametrize("info", [False, True])
def test_supplied_secret_is_rejected_without_disclosure(api, info):
    """Reject caller-supplied tokens before contacting Splunk."""
    result = run({"name": "test", "token": SECRET}, info=info)
    assert result["failed"]
    assert SECRET not in str(result)
    api[2].send_request.assert_not_called()


@pytest.mark.parametrize("field", ["api_namespace", "api_user", "api_app"])
@pytest.mark.parametrize("value", ["", "-", "*"])
@pytest.mark.parametrize("info", [False, True])
def test_invalid_api_context(api, field, value, info):
    """Reject empty or wildcard API path segments before any request."""
    with pytest.raises(AnsibleActionFail, match="specific nonempty API"):
        run({"name": "test", field: value}, info=info)

    api[2].send_request.assert_not_called()


@pytest.mark.parametrize("info", [False, True])
def test_custom_api_context(api, info):
    """Encode each API context component as a single path segment."""
    api[0]["test"] = {"token": SECRET}
    args = {"name": "test", "api_namespace": "customNS", "api_user": "team A", "api_app": "a/b"}
    assert not run(args, info=info)["changed"]
    assert urlsplit(api[1][0][1]).path == "/customNS/team%20A/a%2Fb/data/inputs/http/test"


@pytest.mark.parametrize("info", [False, True])
@pytest.mark.parametrize(
    "names,message",
    [
        (["http://other"], "different HEC token"),
        (["http"], "different HEC token"),
        (["http://test", "http://other"], "multiple HEC tokens"),
    ],
)
def test_unexpected_named_response(api, info, names, message):
    """Reject ambiguous or unrelated entries without exposing secrets or writing."""
    entries = [{"name": name, "content": {"token": SECRET}} for name in names]
    api[2].send_request.side_effect = [(200, {"entry": entries})]

    with pytest.raises(AnsibleActionFail, match=message) as error:
        run({"name": "test"}, info=info)

    assert SECRET not in str(error.value)
    assert [call.args[0] for call in api[2].send_request.call_args_list] == ["GET"]


@pytest.mark.parametrize("include_token", [False, True])
def test_filtered_tokens_have_stable_order(api, include_token):
    """Keep the same case-sensitive order with and without secret retrieval."""
    for name in ("zulu", "skip", "Alpha", "Zulu", "alpha"):
        api[0][name] = {"token": SECRET, "disabled": name != "skip"}

    result = run({"disabled": True, "include_token": include_token}, info=True)
    assert [item["name"] for item in result["tokens"]] == ["Alpha", "Zulu", "alpha", "zulu"]
    expected_token = SECRET if include_token else REDACTED
    assert all(item["token"] == expected_token for item in result["tokens"])


@pytest.mark.parametrize("check", [False, True])
def test_allowed_indexes_without_current_index(api, check):
    """Require a default index only when an update changes the allowed indexes."""
    api[0]["test"] = {"indexes": ["main"], "token": SECRET}
    args = {"name": "test", "allowed_indexes": ["main"]}
    assert not run(args, check=check)["changed"]

    with pytest.raises(AnsibleActionFail, match="default index required"):
        run({**args, "allowed_indexes": ["other"]}, check=check)

    assert all(call[0] == "GET" for call in api[1])
    result = run({**args, "index": "other", "allowed_indexes": ["other"]}, check=check)
    assert result["changed"]
    assert result["hec_token"]["after"]["index"] == "other"
