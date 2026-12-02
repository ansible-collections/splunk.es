# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


"""Test source management through the real request and argument helpers."""

import copy

from unittest.mock import MagicMock
from urllib.parse import parse_qs, unquote, urlsplit

import pytest

from ansible.errors import AnsibleActionFail
from ansible.playbook.task import Task
from ansible.template import Templar

from ansible_collections.splunk.es.plugins.action import splunk_threat_intelligence as management
from ansible_collections.splunk.es.plugins.action import (
    splunk_threat_intelligence_info as information,
)
from ansible_collections.splunk.es.plugins.module_utils.threat_intelligence import (
    REDACTED,
)


BASE = "/servicesNS/nobody/SA-ThreatIntelligence/data/inputs/threatlist"
SECRET = 'collection="company" taxii_password="unit-secret" earliest="-1y"'


@pytest.fixture
def source_api(monkeypatch):
    """Use an in-memory endpoint behind the httpapi connection."""
    records = {}
    calls = []

    def send(method, uri, payload=None):
        calls.append((method, uri, payload))
        path = urlsplit(uri).path
        name = unquote(path.rsplit("/", 1)[-1])
        if name.startswith("threatlist://"):
            name = name.split("://", 1)[1]
        if method == "GET":
            if path.endswith("/threatlist"):
                items = list(records.items())
            elif name in records:
                items = [(name, records[name])]
            else:
                return 404, "Could not find object"
            entries = [
                {
                    "name": "threatlist://" + key,
                    "content": {
                        "description": "",
                        "type": "threatlist",
                        "url": "https://intel.example.com/feed",
                        **copy.deepcopy(value),
                    },
                }
                for key, value in items
            ]
            total = len(entries)
            params = parse_qs(urlsplit(uri).query)
            offset = int(params.get("offset", [0])[0])
            count = int(params.get("count", [0])[0])
            end = offset + count if count else None
            entries = entries[offset:end]
            return 200, {"entry": entries, "paging": {"total": total}}
        if method == "POST":
            data = {
                key: value[0] for key, value in parse_qs(payload, keep_blank_values=True).items()
            }
            if "disabled" in data:
                return 400, 'Argument "disabled" is not supported by this handler.'
            if path.endswith(("/enable", "/disable")):
                name = unquote(path.rsplit("/", 2)[-2]).removeprefix("threatlist://")
                records[name]["disabled"] = "1" if path.endswith("/disable") else "0"
                return 200, {}
            if not path.endswith("/threatlist"):
                missing = [key for key in ("description", "type", "url") if key not in data]
                if missing:
                    return 400, "The following required arguments are missing: " + ", ".join(
                        missing,
                    )
            if path.endswith("/threatlist"):
                name = data.pop("name")
                records[name] = {"disabled": "0", "weight": "60", "interval": "43200"}
            records[name].update(data)
            return 201, {}
        if method == "DELETE":
            records.pop(name)
            return 200, {}
        raise AssertionError("Unexpected request method")

    connection = MagicMock()
    connection.send_request.side_effect = send
    for module in (management, information):
        monkeypatch.setattr(module, "Connection", lambda *args: connection)
    return records, calls, connection


def plugin(module, args, check_mode=False):
    """Build an action with the same Ansible objects as existing tests."""
    task = MagicMock(Task)
    task.args = copy.deepcopy(args)
    task.action = "splunk.es." + module.__name__.rsplit(".", 1)[-1]
    task.check_mode = check_mode
    task.async_val = False
    connection = MagicMock()
    action = module.ActionModule(
        task=task,
        connection=connection,
        play_context=MagicMock(),
        loader={},
        templar=Templar(loader={}),
        shared_loader_obj=None,
    )
    return action


def run(args, check_mode=False):
    """Run source management with real argument validation."""
    return plugin(management, args, check_mode).run(task_vars={})


def info(args=None, check_mode=False):
    """Run the source query action."""
    return plugin(information, args or {}, check_mode).run(task_vars={})


@pytest.mark.parametrize(
    "source_type,url,parser",
    [
        ("threatlist", "https://intel.example.com/feed.csv", "line"),
        ("threatlist", "https://intel.example.com/feed.stix", "stix"),
        ("threatlist", "https://intel.example.com/feed.json", "stix 2"),
        ("threatlist", "https://intel.example.com/feed.ioc", "ioc"),
        ("taxii", "https://intel.example.com/taxii", "stix_taxii"),
        ("taxii2", "https://intel.example.com/collections/test/", "auto"),
        ("threatlist", "file:///opt/splunk/company.csv", "line"),
        ("threatlist", "lookup://local_ip_intel", "line"),
        ("company_custom_type", "lookup://company_lookup", "auto"),
    ],
)
def test_create_and_repeat_each_source(source_api, source_type, url, parser):
    args = {"name": "company", "type": source_type, "url": url, "file_parser": parser}
    result = run(args)
    assert result["changed"] is True
    assert result["threat_intelligence"]["before"] is None
    assert result["threat_intelligence"]["after"]["url"] == url
    assert run(args)["changed"] is False
    assert len([call for call in source_api[1] if call[0] == "POST"]) == 1


@pytest.mark.parametrize(
    "key,value",
    [
        ("description", "A company feed"),
        ("url", "https://intel.example.com/updated.csv"),
        ("type", "company_type"),
        ("disabled", False),
        ("interval", "0 */12 * * *"),
        ("weight", 85),
        ("is_threatintel", True),
        ("sinkhole", False),
        ("max_age", "-7d"),
        ("file_parser", "stix 2"),
        ("post_args", SECRET),
        ("delim_regex", ","),
        ("extract_regex", r"^(\S+) (.*)$"),
        ("fields", "ip:$1,description:$2"),
        ("ignore_regex", "^#"),
        ("skip_header_lines", 0),
        ("encoding", "latin1"),
        ("retries", 0),
        ("retry_interval", 60),
        ("timeout", 30),
        ("max_size", 1048576),
        ("initial_delay", 0),
        ("user_agent", "Company/1.0"),
        ("site_user", "feed_user"),
        ("site_user_realm", "feed_realm"),
        ("proxy_server", "proxy.example.com"),
        ("proxy_port", 8080),
        ("proxy_user", "proxy_user"),
        ("proxy_user_realm", "proxy_realm"),
        ("host", "company_host"),
        ("index", "_internal"),
        ("source", "company_source"),
        ("sourcetype", "company_sourcetype"),
    ],
)
def test_each_source_option_updates_and_repeats(source_api, key, value):
    records, calls, _connection = source_api
    records["company"] = {
        "url": "https://intel.example.com/feed",
        "type": "threatlist",
        "description": "Keep this description",
    }
    before = copy.deepcopy(records["company"])
    result = run({"name": "company", key: value})
    assert result["changed"] is True
    post = next(call for call in calls if call[0] == "POST")
    payload = parse_qs(post[2], keep_blank_values=True)
    if key == "disabled":
        assert urlsplit(post[1]).path.endswith("/enable")
        assert payload == {}
    else:
        expected = ("1" if value else "0") if isinstance(value, bool) else str(value)
        expected_payload = {field: [before[field]] for field in ("description", "type", "url")}
        expected_payload[key] = [expected]
        assert payload == expected_payload
    assert run({"name": "company", key: value})["changed"] is False
    if key != "description":
        assert records["company"]["description"] == "Keep this description"


@pytest.mark.parametrize(
    "state,exists",
    [("present", False), ("present", True), ("absent", True), ("absent", False)],
)
def test_check_mode_never_writes(source_api, state, exists):
    records, calls, _connection = source_api
    if exists:
        records["company"] = {"url": "https://intel.example.com/old", "type": "threatlist"}
    before = copy.deepcopy(records)
    result = run(
        {
            "name": "company",
            "state": state,
            "url": "https://intel.example.com/new",
            "type": "threatlist",
        },
        True,
    )
    assert result["changed"] is (exists or state == "present")
    assert all(call[0] == "GET" for call in calls)
    assert records == before


def test_unchanged_check_mode(source_api):
    source_api[0]["company"] = {"weight": "60"}
    result = run({"name": "company", "weight": 60}, True)
    assert result["changed"] is False
    assert result["threat_intelligence"]["before"] == result["threat_intelligence"]["after"]


def test_delete_and_repeat(source_api):
    records, calls, _connection = source_api
    records["company"] = {"type": "threatlist"}
    result = run({"name": "company", "state": "absent"})
    assert result["changed"] is True
    assert result["threat_intelligence"]["after"] is None
    assert next(call[1] for call in calls if call[0] == "DELETE").startswith(
        BASE + "/threatlist%3A%2F%2Fcompany?",
    )
    assert run({"name": "company", "state": "absent"})["changed"] is False
    assert len([call for call in calls if call[0] == "DELETE"]) == 1


@pytest.mark.parametrize(
    "key",
    [
        "description",
        "post_args",
        "fields",
        "ignore_regex",
        "encoding",
        "site_user",
        "site_user_realm",
        "proxy_user",
        "proxy_user_realm",
    ],
)
def test_explicit_empty_string_clears_option(source_api, key):
    source_api[0]["company"] = {"type": "threatlist", "url": "lookup://test", key: "old_value"}
    result = run({"name": "company", key: ""})
    assert result["changed"] is True
    assert source_api[0]["company"][key] == ""
    assert run({"name": "company", key: ""})["changed"] is False


def test_clearing_an_unset_string_is_unchanged(source_api):
    source_api[0]["company"] = {"type": "threatlist"}
    assert run({"name": "company", "post_args": ""})["changed"] is False


def test_switch_parser_clears_old_delimiter(source_api):
    source_api[0]["company"] = {"delim_regex": ",", "type": "threatlist"}
    result = run({"name": "company", "delim_regex": "", "extract_regex": r"^(\S+) (.*)$"})
    assert result["changed"] is True
    assert result["threat_intelligence"]["after"]["delim_regex"] == ""


@pytest.mark.parametrize("check_mode", [False, True])
@pytest.mark.parametrize(
    "existing,desired",
    [
        ({"delim_regex": ","}, {"extract_regex": r"^(\S+) (.*)$"}),
        ({"extract_regex": r"^(\S+) (.*)$"}, {"delim_regex": ","}),
    ],
)
def test_parser_update_rejects_inherited_conflict(source_api, check_mode, existing, desired):
    source_api[0]["company"] = {"type": "threatlist", **existing}
    before = copy.deepcopy(source_api[0])

    with pytest.raises(AnsibleActionFail, match="only one"):
        run({"name": "company", **desired}, check_mode)

    assert source_api[0] == before
    assert all(call[0] == "GET" for call in source_api[1])


@pytest.mark.parametrize(
    "args,message",
    [
        ({"name": "bad/name"}, "source name"),
        ({"name": "threatlist://company"}, "source name"),
        ({"name": ""}, "source name"),
        ({"name": "company", "weight": 0}, "weight"),
        ({"name": "company", "weight": 101}, "weight"),
        ({"name": "company", "retries": -1}, "negative"),
        ({"name": "company", "proxy_port": 65536}, "proxy port"),
        ({"name": "company", "proxy_server": "https://proxy.example.com"}, "proxy server"),
        ({"name": "company", "delim_regex": ",", "extract_regex": ".*"}, "only one"),
        ({"name": "company", "api_app": "-"}, "specific"),
    ],
)
def test_invalid_source_options_fail(source_api, args, message):
    with pytest.raises(AnsibleActionFail, match=message):
        run(args)
    assert source_api[1] == []


@pytest.mark.parametrize(
    "args",
    [
        {},
        {"name": "company", "state": "gathered"},
        {"name": "company", "target_type": "indicator"},
        {"name": "company", "upload": {}},
    ],
)
def test_argument_validation(source_api, args):
    result = run(args)
    assert result["failed"] is True
    assert source_api[1] == []


def test_create_requires_url_and_type(source_api):
    with pytest.raises(AnsibleActionFail, match="requires url and type"):
        run({"name": "company", "weight": 70})
    assert all(call[0] == "GET" for call in source_api[1])


@pytest.mark.parametrize("check_mode", [False, True])
def test_results_redact_post_arguments(source_api, check_mode):
    source_api[0]["company"] = {
        "post_args": SECRET,
        "site_password": "old-password",
        "proxy_password": "proxy-password",
        "weight": "60",
    }
    result = run({"name": "company", "weight": 70}, check_mode)
    for value in result["threat_intelligence"].values():
        assert value["post_args"] == REDACTED
        assert value["site_password"] == REDACTED
        assert value["proxy_password"] == REDACTED
    assert "unit-secret" not in str(result)
    assert "old-password" not in str(result)


def test_api_errors_redact_supplied_post_arguments(source_api):
    source_api[2].send_request.side_effect = lambda *a, **kw: (403, SECRET)
    with pytest.raises(AnsibleActionFail) as error:
        run({"name": "company", "post_args": SECRET})
    assert "unit-secret" not in str(error.value)
    assert "403" in str(error.value)


@pytest.mark.parametrize("status", [401, 403, 404, 500])
def test_info_api_errors_fail(source_api, status):
    source_api[2].send_request.side_effect = lambda *a, **kw: (status, "Endpoint failure")
    with pytest.raises(AnsibleActionFail, match=str(status)):
        info()


def test_missing_endpoint_does_not_mean_missing_source(source_api):
    source_api[2].send_request.side_effect = lambda *a, **kw: (404, "Object not found")
    with pytest.raises(AnsibleActionFail, match="source list"):
        run({"name": "company", "state": "absent"})


def test_backend_must_apply_requested_update(source_api):
    responses = [
        (
            200,
            {
                "entry": [
                    {
                        "name": "company",
                        "content": {
                            "description": "",
                            "type": "threatlist",
                            "url": "lookup://test",
                            "weight": "60",
                        },
                    },
                ],
            },
        ),
        (200, {}),
        (
            200,
            {
                "entry": [
                    {
                        "name": "company",
                        "content": {
                            "description": "",
                            "type": "threatlist",
                            "url": "lookup://test",
                            "weight": "60",
                        },
                    },
                ],
            },
        ),
    ]
    source_api[2].send_request.side_effect = responses
    with pytest.raises(AnsibleActionFail, match="did not apply"):
        run({"name": "company", "weight": 70})


def test_info_empty_list(source_api):
    assert info()["sources"] == []
    assert info({"name": "missing"})["sources"] == []


@pytest.mark.parametrize(
    "filters,names",
    [
        ({}, ["one", "two", "three"]),
        ({"name": "one"}, ["one"]),
        ({"type": "taxii"}, ["one", "two"]),
        ({"disabled": False}, ["one", "three"]),
        ({"disabled": True}, ["two"]),
        ({"type": "taxii", "disabled": False}, ["one"]),
        ({"type": "threatlist", "name": "one"}, []),
    ],
)
def test_info_filters(source_api, filters, names):
    source_api[0].update(
        {
            "one": {
                "type": "taxii",
                "disabled": "0",
                "post_args": SECRET,
                "download_status": "downloaded",
            },
            "two": {"type": "taxii", "disabled": "1"},
            "three": {"type": "threatlist", "disabled": False},
        },
    )
    result = info(filters, True)
    assert result["changed"] is False
    assert [source["name"] for source in result["sources"]] == names
    assert "unit-secret" not in str(result)
    assert all(call[0] == "GET" for call in source_api[1])


def test_custom_api_app_is_encoded(source_api):
    result = info({"api_app": "company/app"})
    assert result["sources"] == []
    assert source_api[1][0][1].startswith(
        "/servicesNS/nobody/company%2Fapp/data/inputs/threatlist?",
    )


@pytest.mark.parametrize("module", [management, information])
@pytest.mark.parametrize("argument", ["api_namespace", "api_user"])
def test_unsupported_scope_arguments_fail(source_api, module, argument):
    args = {argument: "custom"}
    if module is management:
        args["name"] = "company"
    result = plugin(module, args).run(task_vars={})
    assert result["failed"] is True
    assert argument in str(result["msg"])
    assert source_api[1] == []


def test_custom_app_source_lifecycle(source_api):
    args = {
        "name": "company",
        "type": "threatlist",
        "url": "lookup://local_ip_intel",
        "api_app": "DA-ESS-ThreatIntelligence",
    }
    assert run(args)["changed"] is True
    assert run(args)["changed"] is False
    assert run({**args, "weight": 80})["changed"] is True
    assert info({"api_app": args["api_app"]})["sources"][0]["weight"] == 80
    assert (
        run({"name": "company", "api_app": args["api_app"], "state": "absent"})["changed"] is True
    )
    assert source_api[0] == {}
    expected_base = "/servicesNS/nobody/DA-ESS-ThreatIntelligence/data/inputs/threatlist"
    assert all(urlsplit(call[1]).path.startswith(expected_base) for call in source_api[1])


def test_read_all_pages(source_api):
    source_api[2].send_request.side_effect = [
        (200, {"entry": [{"name": "one", "content": {}}], "paging": {"total": 2}}),
        (200, {"entry": [{"name": "two", "content": {}}], "paging": {"total": 2}}),
    ]
    result = info()
    assert [source["name"] for source in result["sources"]] == ["one", "two"]
    requests = source_api[2].send_request.call_args_list
    assert "offset=1" in requests[1].args[1]


@pytest.mark.parametrize(
    "response",
    [
        {},
        {"entry": {}},
        {"entry": [None]},
        {"entry": [{"name": "one", "content": {"weight": "invalid"}}]},
        {"entry": [], "paging": {"total": 2}},
    ],
)
def test_invalid_api_responses_fail(source_api, response):
    source_api[2].send_request.side_effect = lambda *a, **kw: (200, response)
    with pytest.raises(AnsibleActionFail):
        info()


def test_duplicate_source_names_fail(source_api):
    source_api[2].send_request.side_effect = lambda *a, **kw: (
        200,
        {"entry": [{"name": "company", "content": {}}, {"name": "company", "content": {}}]},
    )
    with pytest.raises(AnsibleActionFail, match="Multiple"):
        run({"name": "company", "state": "absent"})


@pytest.mark.parametrize("check_mode", [False, True])
def test_unrelated_update_preserves_server_defaults(source_api, check_mode):
    source_api[0]["company"] = {
        "description": "Old description",
        "proxy_port": "0",
        "delim_regex": ",",
        "extract_regex": ".*",
    }
    result = run({"name": "company", "description": "New description"}, check_mode)
    assert result["changed"] is True
    assert result["threat_intelligence"]["after"]["proxy_port"] == 0


def test_api_errors_redact_individual_post_secrets(source_api):
    source_api[2].send_request.side_effect = lambda *a, **kw: (403, "Rejected unit-secret")
    with pytest.raises(AnsibleActionFail) as error:
        run({"name": "company", "post_args": SECRET})
    assert "unit-secret" not in str(error.value)


def test_update_errors_redact_stored_post_secrets(source_api):
    source_api[2].send_request.side_effect = [
        (
            200,
            {
                "entry": [
                    {
                        "name": "company",
                        "content": {
                            "description": "",
                            "type": "threatlist",
                            "url": "lookup://test",
                            "post_args": SECRET,
                        },
                    },
                ],
            },
        ),
        (403, "Rejected unit-secret"),
    ]
    with pytest.raises(AnsibleActionFail) as error:
        run({"name": "company", "weight": 80})
    assert "unit-secret" not in str(error.value)


@pytest.mark.parametrize("disabled", [None, False, True])
def test_missing_source_after_write_fails(source_api, disabled):
    source_api[2].send_request.side_effect = [
        (200, {"entry": []}),
        (201, {}),
        (200, {"entry": []}),
    ]
    args = {"name": "company", "url": "lookup://local_ip_intel", "type": "threatlist"}
    if disabled is not None:
        args["disabled"] = disabled
    with pytest.raises(AnsibleActionFail, match="after the configuration change"):
        run(args)
    assert [call.args[0] for call in source_api[2].send_request.call_args_list] == [
        "GET",
        "POST",
        "GET",
    ]


@pytest.mark.parametrize("interval", [3600, 3600.0, "3600.0"])
def test_numeric_interval_input_is_idempotent(source_api, interval):
    source_api[0]["company"] = {"interval": "3600"}
    assert run({"name": "company", "interval": interval})["changed"] is False


def test_info_retains_available_download_status(source_api):
    source_api[0]["company"] = {"download_status": "threat list downloaded"}
    assert info()["sources"][0]["download_status"] == "threat list downloaded"


@pytest.mark.parametrize("option", ["disabled", "is_threatintel", "sinkhole"])
@pytest.mark.parametrize("value", [False, True])
def test_boolean_updates(source_api, option, value):
    source_api[0]["company"] = {option: "0" if value else "1"}
    assert run({"name": "company", option: value})["changed"] is True
    assert run({"name": "company", option: value})["changed"] is False


def test_post_arguments_preserve_spaces_and_special_characters(source_api):
    arguments = 'collection="Company Feed" earliest="-1y" taxii_password="s p&c=r+e?t" cert_file="client.crt" key_file="client.key"'
    run(
        {
            "name": "company",
            "type": "taxii",
            "url": "https://example.com/taxii",
            "post_args": arguments,
        },
    )
    assert source_api[0]["company"]["post_args"] == arguments
    assert run({"name": "company", "post_args": arguments})["changed"] is False


@pytest.mark.parametrize("disabled", [False, True])
@pytest.mark.parametrize("check_mode", [False, True])
def test_create_with_disabled_state(source_api, disabled, check_mode):
    args = {
        "name": "company",
        "type": "threatlist",
        "url": "https://intel.example.com/feed.csv",
        "disabled": disabled,
    }
    result = run(args, check_mode)
    assert result["changed"] is True
    assert result["threat_intelligence"]["after"]["disabled"] is disabled
    posts = [call for call in source_api[1] if call[0] == "POST"]
    if check_mode:
        assert posts == []
        assert source_api[0] == {}
        return

    assert "disabled" not in parse_qs(posts[0][2])
    controls = [call for call in posts if urlsplit(call[1]).path.endswith(("/enable", "/disable"))]
    assert len(controls) == int(disabled)
    if disabled:
        assert urlsplit(controls[0][1]).path == BASE + "/threatlist%3A%2F%2Fcompany/disable"
        assert controls[0][2] is None
    assert run(args)["changed"] is False
    assert len([call for call in source_api[1] if call[0] == "POST"]) == len(posts)


@pytest.mark.parametrize("disabled", [False, True])
@pytest.mark.parametrize("check_mode", [False, True])
def test_update_disabled_uses_source_action(source_api, disabled, check_mode):
    source_api[0]["company"] = {"type": "threatlist", "disabled": "0" if disabled else "1"}
    result = run({"name": "company", "disabled": disabled}, check_mode)
    assert result["changed"] is True
    assert result["threat_intelligence"]["before"]["disabled"] is not disabled
    assert result["threat_intelligence"]["after"]["disabled"] is disabled
    posts = [call for call in source_api[1] if call[0] == "POST"]
    if check_mode:
        assert posts == []
        return

    action = "disable" if disabled else "enable"
    assert len(posts) == 1
    assert urlsplit(posts[0][1]).path == BASE + "/threatlist%3A%2F%2Fcompany/" + action
    assert posts[0][2] is None
    assert run({"name": "company", "disabled": disabled})["changed"] is False
    assert len([call for call in source_api[1] if call[0] == "POST"]) == 1


def test_configuration_and_disabled_use_separate_requests(source_api):
    source_api[0]["company"] = {"type": "threatlist", "disabled": "0", "weight": "60"}
    result = run({"name": "company", "weight": 75, "disabled": True})
    assert result["threat_intelligence"]["after"]["weight"] == 75
    assert result["threat_intelligence"]["after"]["disabled"] is True
    posts = [call for call in source_api[1] if call[0] == "POST"]
    assert len(posts) == 2
    assert parse_qs(posts[0][2], keep_blank_values=True) == {
        "description": [""],
        "type": ["threatlist"],
        "url": ["https://intel.example.com/feed"],
        "weight": ["75"],
    }
    assert urlsplit(posts[1][1]).path.endswith("/disable")
    assert posts[1][2] is None


def test_update_preserves_disabled_when_omitted(source_api):
    source_api[0]["company"] = {"type": "threatlist", "disabled": "1", "weight": "60"}
    result = run({"name": "company", "weight": 75})
    assert result["threat_intelligence"]["after"]["disabled"] is True
    posts = [call for call in source_api[1] if call[0] == "POST"]
    assert len(posts) == 1
    assert parse_qs(posts[0][2], keep_blank_values=True) == {
        "description": [""],
        "type": ["threatlist"],
        "url": ["https://intel.example.com/feed"],
        "weight": ["75"],
    }


@pytest.mark.parametrize("status", [200, 403])
def test_disabled_action_failure_is_reported(source_api, status):
    source_api[0]["company"] = {"type": "threatlist", "disabled": "0"}
    send = source_api[2].send_request.side_effect

    def reject_disable(method, uri, payload=None):
        if method == "POST" and urlsplit(uri).path.endswith("/disable"):
            return status, {}
        return send(method, uri, payload)

    source_api[2].send_request.side_effect = reject_disable
    message = "did not apply" if status == 200 else "403"
    with pytest.raises(AnsibleActionFail, match=message):
        run({"name": "company", "disabled": True})


@pytest.mark.parametrize("source_type", ["threatlist", "taxii", "taxii2", "company_custom_type"])
def test_partial_update_preserves_required_edit_fields(source_api, source_type):
    source_api[0]["company"] = {
        "description": "Keep this description",
        "type": source_type,
        "url": "https://intel.example.com/company",
        "weight": "60",
        "disabled": "1",
        "post_args": SECRET,
        "download_status": "downloaded",
    }
    result = run({"name": "company", "weight": 75})
    assert result["changed"] is True
    posts = [call for call in source_api[1] if call[0] == "POST"]
    assert len(posts) == 1
    assert parse_qs(posts[0][2]) == {
        "description": ["Keep this description"],
        "type": [source_type],
        "url": ["https://intel.example.com/company"],
        "weight": ["75"],
    }
    assert result["threat_intelligence"]["after"]["disabled"] is True
    assert source_api[0]["company"]["post_args"] == SECRET
    assert run({"name": "company", "weight": 75})["changed"] is False
    assert len([call for call in source_api[1] if call[0] == "POST"]) == 1


@pytest.mark.parametrize(
    "desired",
    [
        {"description": ""},
        {"type": "taxii2"},
        {"url": "https://intel.example.com/new"},
        {
            "description": "New description",
            "type": "taxii2",
            "url": "https://intel.example.com/new",
        },
    ],
)
def test_required_edit_fields_use_requested_values(source_api, desired):
    source_api[0]["company"] = {
        "description": "Old description",
        "type": "threatlist",
        "url": "https://intel.example.com/old",
    }
    expected = {**source_api[0]["company"], **desired}
    result = run({"name": "company", **desired})
    assert result["changed"] is True
    payload = next(call[2] for call in source_api[1] if call[0] == "POST")
    assert parse_qs(payload, keep_blank_values=True) == {
        key: [value] for key, value in expected.items()
    }


@pytest.mark.parametrize("module", [management, information])
@pytest.mark.parametrize("check_mode", [False, True])
@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/feed?api_key=secret%2Bvalue&format=csv",
        "https://user:secret%2Bvalue@example.com/feed?format=csv",
    ],
)
def test_results_redact_encoded_url_credentials(source_api, module, check_mode, url):
    source_api[0]["company"] = {"url": url, "description": "Decoded credential: secret+value"}
    result = plugin(module, {"name": "company"}, check_mode).run(task_vars={})
    assert "secret%2Bvalue" not in str(result)
    assert "secret+value" not in str(result)
    assert "format=csv" in str(result)
    assert result["changed"] is False
    assert source_api[0]["company"]["url"] == url


@pytest.mark.parametrize("stored", [False, True])
@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/feed?api_key=secret%2Bvalue",
        "https://user:secret%2Bvalue@example.com/feed",
    ],
)
def test_api_errors_redact_encoded_and_decoded_url_credentials(source_api, stored, url):
    responses = [(403, "Rejected encoded secret%2Bvalue and decoded secret+value")]
    args = {"name": "company", "url": url}
    if stored:
        responses.insert(
            0,
            (
                200,
                {
                    "entry": [
                        {
                            "name": "company",
                            "content": {"description": "", "type": "threatlist", "url": url},
                        },
                    ],
                },
            ),
        )
        args = {"name": "company", "weight": 80}
    source_api[2].send_request.side_effect = responses
    with pytest.raises(AnsibleActionFail) as error:
        run(args)
    assert "secret%2Bvalue" not in str(error.value)
    assert "secret+value" not in str(error.value)
    assert "403" in str(error.value)


@pytest.mark.parametrize("disabled", [None, True])
def test_existing_source_updates_use_only_named_reads(source_api, disabled):
    source_api[0].update(
        {
            "company": {"weight": "60", "disabled": "0"},
            "unrelated": {"weight": "25"},
        },
    )
    args = {"name": "company", "weight": 80}
    if disabled is not None:
        args["disabled"] = disabled
    assert run(args)["changed"] is True
    reads = [call for call in source_api[1] if call[0] == "GET"]
    assert len(reads) == (2 if disabled is None else 3)
    assert all(urlsplit(call[1]).path == BASE + "/company" for call in reads)
    assert source_api[0]["unrelated"] == {"weight": "25"}


def test_source_not_found_does_not_hide_unavailable_app(source_api):
    source_api[2].send_request.side_effect = [
        (404, "Object not found"),
        (404, "Application does not exist"),
    ]
    with pytest.raises(AnsibleActionFail, match="404"):
        run({"name": "company", "state": "absent"})


def test_mismatched_source_name_prevents_writes(source_api):
    source_api[2].send_request.return_value = (
        200,
        {"entry": [{"name": "other", "content": {"weight": "60"}}]},
    )
    source_api[2].send_request.side_effect = None
    with pytest.raises(AnsibleActionFail, match="different source"):
        run({"name": "company", "weight": 80})
    assert source_api[2].send_request.call_count == 1
