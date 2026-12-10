# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Exercise saved search actions through real validation and HTTP form encoding."""

import copy

from unittest.mock import MagicMock
from urllib.parse import parse_qs, unquote, urlsplit

import pytest

from ansible.errors import AnsibleActionFail
from ansible.playbook.task import Task
from ansible.template import Templar

from ansible_collections.splunk.es.plugins.action import splunk_saved_search as main
from ansible_collections.splunk.es.plugins.action import splunk_saved_search_info as info
from ansible_collections.splunk.es.plugins.module_utils.saved_search import (
    DEFAULTS,
    flatten,
    normalize,
    resource_path,
    validate,
)


@pytest.fixture
def api(monkeypatch):
    """Provide a stateful native endpoint with small pages and request capture."""

    entries, calls = [], []

    def send(method, uri, payload=None, headers=None):
        """Apply native form writes and emulate canonical ACL owner changes."""

        calls.append((method, uri, payload, headers))
        parsed = urlsplit(uri)
        parts = [unquote(part) for part in parsed.path.strip("/").split("/")]
        query = parse_qs(parsed.query)
        if method == "GET":
            offset = int(query.get("offset", [0])[0])
            page_end = offset + 2
            return 200, {
                "entry": copy.deepcopy(entries[offset:page_end]),
                "paging": {"total": len(entries)},
            }

        data = {
            key: values[0]
            for key, values in parse_qs(payload or "", keep_blank_values=True).items()
        }
        assert (
            headers == {"Content-Type": "application/x-www-form-urlencoded"} or method == "DELETE"
        )
        owner, app = parts[1:3]
        name = parts[5] if len(parts) > 5 else data["name"]
        found = next(
            (
                entry
                for entry in entries
                if entry["name"] == name
                and (
                    (owner == "nobody" and entry["acl"]["sharing"] != "user")
                    or (entry["acl"]["owner"] == owner and entry["acl"]["sharing"] == "user")
                )
                and entry["acl"]["app"] == app
            ),
            None,
        )
        if method == "DELETE":
            entries.remove(found)
        elif parts[-1] == "acl":
            assert found is not None
            found["acl"].update(owner=data["owner"], sharing=data["sharing"])
            for key in ("read", "write"):
                if "perms." + key in data:
                    found["acl"]["perms"][key] = (
                        data["perms." + key].split(",") if data["perms." + key] else []
                    )
        else:
            if found is None:
                found = {
                    "name": name,
                    "content": flatten(DEFAULTS),
                    "acl": {
                        "owner": owner,
                        "app": app,
                        "sharing": "user",
                        "perms": {"read": [], "write": []},
                    },
                }
                entries.append(found)
            found["content"].update(data)
        return 200, {}

    connection = MagicMock()
    connection.send_request.side_effect = send
    for module in (main, info):
        monkeypatch.setattr(module, "Connection", lambda *args: connection)
    return entries, calls


def run(args, module=main, check=False, diff=False):
    """Run an action with the real argument validator and request helper."""

    task = MagicMock(Task)
    task.args = copy.deepcopy(args)
    task.action = "splunk.es." + module.__name__.rsplit(".", 1)[-1]
    task.check_mode, task.diff, task.async_val = check, diff, False
    action = module.ActionModule(
        task=task,
        connection=MagicMock(),
        play_context=MagicMock(),
        loader={},
        templar=Templar(loader={}),
        shared_loader_obj=None,
    )
    return action.run(task_vars={})


def create(**kwargs):
    """Return creation arguments with an explicit owner and harmless SPL."""

    return {
        "name": "report",
        "search": "| makeresults",
        "permissions": {"owner": "admin"},
        **kwargs,
    }


def test_lifecycle_and_empty_values(api):
    """Verify create, merge, replacement, deletion, and repeated execution."""

    args = create(
        description="initial", schedule={"is_scheduled": True, "cron_schedule": "*/5 * * * *"}
    )
    assert run(args)["changed"]
    assert not run(args)["changed"]
    args.update(description="", disabled=False, alert_condition={"alert_threshold": "0"})
    assert run(args)["changed"]
    assert not run(args)["changed"]
    assert run(create(state="replaced"))["changed"]
    assert not run(create(state="replaced"))["changed"]
    assert run({"name": "report", "state": "deleted"})["changed"]
    assert not run({"name": "report", "state": "deleted"})["changed"]


@pytest.mark.parametrize("state", ["merged", "replaced", "deleted"])
def test_check_mode_never_writes(api, state):
    """Verify check mode leaves stored configuration unchanged for each state."""

    run(create())
    stored = copy.deepcopy(api[0])
    api[1].clear()
    result = run(create(state=state, description="changed"), check=True, diff=True)
    assert result["changed"]
    assert result["diff"]["before"] is not None
    assert api[0] == stored
    assert all(call[0] == "GET" for call in api[1])


def test_actions_preservation_removal_and_redaction(api):
    """Verify action merging, secret masking, and replacement removal."""

    args = create(
        alert_actions=[
            {"type": "webhook", "url": "https://example.invalid/?token=secret"},
            {"type": "email", "to": ["nobody@example.invalid"], "include_results": False},
        ]
    )
    result = run(args, diff=True)
    assert "token=secret" not in str(result)
    assert not run(args)["changed"]
    assert run({"name": "report", "alert_actions": [{"type": "email", "subject": "changed"}]})[
        "changed"
    ]
    assert len(run({}, info)["saved_searches"][0]["alert_actions"]) == 2
    assert run({"name": "report", "alert_actions": [{"type": "email", "enabled": False}]})[
        "changed"
    ]
    assert run(create(state="replaced", alert_actions=[]))["changed"]
    assert run({}, info)["saved_searches"][0]["alert_actions"] == []


def test_custom_action_and_custom_condition(api):
    """Verify custom action parameters and a conditional SPL query survive writes."""

    args = create(
        alert_condition={"alert_type": "custom", "condition": "search count > 0"},
        alert_actions=[
            {
                "type": "custom",
                "name": "test_action",
                "parameters": {"param.token": "private-value"},
            }
        ],
    )
    assert "private-value" not in str(run(args))
    assert not run(args)["changed"]


def test_namespace_and_query_encoding(api):
    """Verify reserved characters survive path and form encoding."""

    args = create(
        name="report / ü?", app_context="my app", search='| makeresults | eval value="a+b&c=% ü"'
    )
    assert run(args)["changed"]
    assert api[0][0]["content"]["search"] == args["search"]
    run({"name": args["name"], "app_context": "my app", "state": "deleted"})
    assert any("%2F" in call[1] for call in api[1] if call[0] == "DELETE")
    assert resource_path("a/b", "app space", "x?y").endswith(
        "a%2Fb/app%20space/saved/searches/x%3Fy"
    )


def test_pagination_and_combined_filters(api):
    """Verify all pages are read and ACL filters do not use visible namespace matches."""

    for index in range(5):
        run(create(name="report-" + str(index)))
    assert len(run({}, info)["saved_searches"]) == 5
    assert (
        len(
            run({"owner": "admin", "app_context": "search", "name_pattern": "report-[12]"}, info)[
                "saved_searches"
            ]
        )
        == 2
    )
    assert run({"owner": "other"}, info)["saved_searches"] == []
    assert run({"name": "report-1", "name_pattern": "*"}, info)["failed"]


def test_owner_transfer_is_idempotent(api):
    """Verify an old owner selector can find the resource after ownership changes."""

    run(create())
    args = {
        "name": "report",
        "lookup_owner": "admin",
        "permissions": {
            "owner": "analyst",
            "sharing": "app",
            "read_roles": ["user"],
            "write_roles": [],
        },
    }
    assert run(args)["changed"]
    assert not run(args)["changed"]
    assert len(api[0]) == 1
    assert run({"owner": "analyst"}, info)["saved_searches"][0]["permissions"]["sharing"] == "app"


def test_duplicate_names_require_owner(api):
    """Verify ambiguous resources cannot be changed without an owner selector."""

    run(create())
    duplicate = copy.deepcopy(api[0][0])
    duplicate["acl"]["owner"] = "analyst"
    api[0].append(duplicate)
    with pytest.raises(AnsibleActionFail, match="Several owners"):
        run({"name": "report", "description": "change"})
    assert run({"name": "report", "lookup_owner": "admin", "description": "change"})["changed"]


@pytest.mark.parametrize("args", [{"state": "gathered"}, {"unknown": True}])
def test_invalid_arguments_do_not_connect(api, args):
    """Verify schema failures occur before any request."""

    assert run({"name": "report", **args})["failed"]
    assert not api[1]


@pytest.mark.parametrize(
    "args",
    [
        {"name": "report"},
        create(app_context="*"),
        create(alert_condition={"alert_type": "custom"}),
        create(alert_actions=[{"type": "webhook"}]),
        create(alert_actions=[{"type": "email", "to": ["a"]}, {"type": "email", "to": ["b"]}]),
    ],
)
def test_invalid_configuration_does_not_write(api, args):
    """Verify invalid effective configurations fail before any write."""

    with pytest.raises(AnsibleActionFail):
        run(args)
    assert all(call[0] == "GET" for call in api[1])


def test_native_boolean_and_role_normalization():
    """Verify API boolean strings and role order produce stable public values."""

    config = normalize(
        {
            "name": "x",
            "content": {"disabled": "0", "is_scheduled": "true"},
            "acl": {"app": "search", "perms": {"read": "b,a"}},
        }
    )
    assert config["disabled"] is False
    assert config["schedule"]["is_scheduled"] is True
    assert config["permissions"]["read_roles"] == ["a", "b"]
    assert validate({"throttle": {"enabled": True}})


def test_acl_failure_reports_partial_write_and_masks_secret(api, monkeypatch):
    """Verify a failed ACL write reports the completed configuration write."""

    original = main.SplunkRequest.create_update

    def fail_acl(request, path, data, **kwargs):
        """Reject ACL writes after allowing the configuration write."""

        if path.endswith("/acl"):
            request.module.fail_json(msg="Rejected https://example.invalid/secret")
        return original(request, path, data, **kwargs)

    monkeypatch.setattr(main.SplunkRequest, "create_update", fail_acl)
    with pytest.raises(AnsibleActionFail, match="write succeeded") as error:
        run(create(alert_actions=[{"type": "webhook", "url": "https://example.invalid/secret"}]))
    assert "https://example.invalid/secret" not in str(error.value)
    assert len(api[0]) == 1


def test_replacement_preserves_unknown_fields_and_resets_email(api):
    """Verify replacement resets supported email settings and retains unknown fields."""

    run(
        create(
            alert_actions=[
                {"type": "email", "to": ["a"], "subject": "custom", "include_results": True}
            ]
        )
    )
    api[0][0]["content"]["custom.unmanaged"] = "retain"
    args = create(state="replaced", alert_actions=[{"type": "email", "to": ["a"]}])
    assert run(args)["changed"]
    assert not run(args)["changed"]
    assert api[0][0]["content"]["custom.unmanaged"] == "retain"
    email = run({}, info)["saved_searches"][0]["alert_actions"][0]
    assert not email["include_results"]
    assert email["subject"] == "Splunk Alert: $name$"


def test_incomplete_page_fails(api, monkeypatch):
    """Verify incomplete listings cannot produce a successful empty result."""

    monkeypatch.setattr(
        main.SplunkRequest,
        "get_by_path",
        lambda *args, **kwargs: {"entry": [], "paging": {"total": 1}},
    )
    with pytest.raises(AnsibleActionFail):
        run({}, info)


def test_list_order_does_not_cause_repeated_updates(api):
    """Verify recipient and suppression field order does not cause drift."""

    args = create(
        alert_actions=[{"type": "email", "to": ["z@example.invalid", "a@example.invalid"]}],
        throttle={"fields": ["z", "a"]},
    )
    assert run(args)["changed"]
    assert not run(args)["changed"]


def test_script_action_configuration(api):
    """Verify script filenames are mapped without executing a script."""

    args = create(alert_actions=[{"type": "script", "filename": "installed_test.py"}])
    assert run(args)["changed"]
    assert not run(args)["changed"]
    assert api[0][0]["content"]["action.script.filename"] == "installed_test.py"


def test_private_search_with_null_permissions():
    """Treat native null permissions as empty explicit role lists."""

    config = normalize(
        {
            "name": "private",
            "content": {},
            "acl": {"app": "search", "owner": "admin", "perms": None},
        }
    )
    assert config["permissions"]["read_roles"] == []
    assert config["permissions"]["write_roles"] == []


def test_native_name_filter_is_escaped_and_client_filters_remain(api):
    """Use a quoted server filter while retaining exact client validation."""

    run(create(name='report "quoted"'))
    query = parse_qs(urlsplit(api[1][0][1]).query)
    assert query["search"] == ['name="report \\"quoted\\""']


def test_native_empty_role_strings_are_empty_permissions():
    """Normalize the native empty-string list used after clearing ACL roles."""

    config = normalize(
        {
            "name": "shared",
            "content": {},
            "acl": {
                "app": "search",
                "owner": "admin",
                "sharing": "app",
                "perms": {"read": ["admin"], "write": [""]},
            },
        }
    )
    assert config["permissions"]["read_roles"] == ["admin"]
    assert config["permissions"]["write_roles"] == []


def test_shared_search_uses_canonical_namespace_for_writes(api):
    """Update and delete the shared resource without creating a private copy."""

    run(create(permissions={"owner": "admin", "sharing": "app"}))
    api[1].clear()
    args = {"name": "report", "search": "| makeresults count=2", "state": "replaced"}
    assert run(args)["changed"]
    assert not run(args)["changed"]
    assert len(api[0]) == 1
    assert all("/servicesNS/nobody/" in call[1] for call in api[1] if call[0] == "POST")
    assert run({"name": "report", "state": "deleted"})["changed"]
    assert not api[0]


@pytest.mark.parametrize("alert_type", ["number_of_events", "number_of_hosts", "number_of_sources"])
@pytest.mark.parametrize(
    "comparator",
    [
        "greater_than",
        "less_than",
        "equal_to",
        "drops_by",
        "rises_by",
        "drops_by_perc",
        "rises_by_perc",
    ],
)
def test_alert_choices_use_underscores_and_native_spaces(api, alert_type, comparator):
    """Map public enum values in both directions and retain idempotency."""

    condition = {
        "alert_type": alert_type,
        "alert_comparator": comparator,
        "alert_threshold": "90%" if comparator.endswith("_perc") else "1",
    }
    args = create(alert_condition=condition)
    result = run(args, diff=True)
    assert result["saved_search"]["after"]["alert_condition"]["alert_type"] == alert_type
    assert result["diff"]["after"]["alert_condition"]["alert_comparator"] == comparator
    assert api[0][0]["content"]["alert_type"] == alert_type.replace("_", " ")
    assert api[0][0]["content"]["alert_comparator"] == comparator.replace("_", " ")
    assert not run(args)["changed"]
    actual = run({}, info)["saved_searches"][0]["alert_condition"]
    assert all(actual[key] == value for key, value in condition.items())


@pytest.mark.parametrize(
    "field,value",
    [
        ("alert_type", "number of events"),
        ("alert_type", "number of hosts"),
        ("alert_type", "number of sources"),
        ("alert_comparator", "greater than"),
        ("alert_comparator", "less than"),
        ("alert_comparator", "equal to"),
        ("alert_comparator", "drops by"),
        ("alert_comparator", "rises by"),
        ("alert_comparator", "drops by perc"),
        ("alert_comparator", "rises by perc"),
    ],
)
def test_spaced_alert_choices_are_rejected_before_requests(api, field, value):
    """Reject native spellings at the public module boundary."""

    assert run(create(alert_condition={field: value}))["failed"]
    assert not api[1]


@pytest.mark.parametrize("state", ["merged", "replaced"])
def test_custom_false_and_zero_are_stored_on_create_and_update(api, state):
    """Inspect native fields so a false change flag cannot conceal omitted writes."""

    args = create(
        state=state,
        alert_actions=[
            {
                "type": "custom",
                "name": "test_action",
                "parameters": {"param.enabled": False, "param.limit": 0},
            }
        ],
    )
    assert run(args)["changed"]
    content = api[0][0]["content"]
    assert content["action.test_action.param.enabled"] == "0"
    assert content["action.test_action.param.limit"] == "0"
    assert not run(args)["changed"]
    args["alert_actions"][0]["parameters"].update(
        {"param.other_enabled": False, "param.other_limit": 0}
    )
    assert run(args)["changed"]
    assert content["action.test_action.param.other_enabled"] == "0"
    assert content["action.test_action.param.other_limit"] == "0"
    assert not run(args)["changed"]


def test_replacement_preserves_omitted_custom_parameters_in_prediction_and_storage(api):
    """Keep installed action parameters under the documented merge-only contract."""

    run(
        create(
            alert_actions=[
                {
                    "type": "custom",
                    "name": "test_action",
                    "parameters": {"param.keep": "first", "param.omitted": "second"},
                }
            ]
        )
    )
    args = create(
        state="replaced",
        alert_actions=[
            {"type": "custom", "name": "test_action", "parameters": {"param.keep": "updated"}}
        ],
    )
    predicted = run(args, check=True)["saved_search"]["after"]
    assert "param.omitted" in predicted["alert_actions"][0]["parameters"]
    assert run(args)["changed"]
    content = api[0][0]["content"]
    assert content["action.test_action.param.keep"] == "updated"
    assert content["action.test_action.param.omitted"] == "second"
    assert not run(args)["changed"]
    args["alert_actions"][0]["parameters"]["param.omitted"] = ""
    assert run(args)["changed"]
    assert content["action.test_action.param.omitted"] == ""
    assert not run(args)["changed"]


@pytest.mark.parametrize("actions", [None, "not-a-list", [None], ["not-a-dict"], [1]])
def test_unvalidated_actions_return_controlled_results(api, actions):
    """Handle malformed action input without exceptions during secret collection."""

    result = run(create(alert_actions=actions))
    assert isinstance(result, dict)
    if actions is None:
        assert not result.get("failed")
    else:
        assert result["failed"]
        assert not api[1]


def test_null_acl_uses_content_metadata_or_empty_permissions():
    """Handle a null top-level ACL without an uncontrolled parsing failure."""

    metadata = {"app": "search", "owner": "admin", "perms": None}
    config = normalize({"name": "private", "acl": None, "content": {"eai:acl": metadata}})
    assert config["app_context"] == "search"
    assert config["permissions"]["owner"] == "admin"
    config = normalize({"name": "private", "acl": None, "content": {"eai:acl": None}})
    assert config["permissions"]["read_roles"] == []


def test_disabled_actions_reject_fields_for_other_action_types(api):
    """Reject ignored cross-type settings even when the action is disabled."""

    with pytest.raises(AnsibleActionFail, match="different action type"):
        run(create(alert_actions=[{"type": "email", "enabled": False, "url": "private-url"}]))
    assert all(call[0] == "GET" for call in api[1])


def test_nested_invalid_sensitive_parameters_do_not_leak(api):
    """Collect nested unvalidated secrets before rejecting nonscalar parameters."""

    with pytest.raises(AnsibleActionFail, match="scalar values") as error:
        run(
            create(
                alert_actions=[
                    {
                        "type": "custom",
                        "name": "test_action",
                        "parameters": {"param.token": ["private-token"]},
                    }
                ]
            )
        )
    assert "private-token" not in str(error.value)
    assert all(call[0] == "GET" for call in api[1])
