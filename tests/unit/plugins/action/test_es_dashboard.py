# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Test dashboard actions with the collection request and argument helpers."""

import json

from unittest.mock import MagicMock
from urllib.parse import parse_qs, urlsplit

import pytest

from ansible.errors import AnsibleActionFail
from ansible.playbook.task import Task
from ansible.template import Templar

from ansible_collections.splunk.es.plugins.action import splunk_dashboard as manage
from ansible_collections.splunk.es.plugins.action import splunk_dashboard_info as info
from ansible_collections.splunk.es.plugins.module_utils.dashboard import describe


XML = '<dashboard version="1.1"><label>Test</label><row><query>a  b</query></row></dashboard>'
STUDIO = """<dashboard version="2" theme="dark"><label>Test</label>
<definition><![CDATA[{"layout": {}, "title": "Test"}]]></definition>
<meta type="hiddenElements"><![CDATA[{"hideEdit":true}]]></meta></dashboard>"""
MISSING = (404, "Could not find object")
SAVED = (200, {})


def view(
    xml=XML, app="search", owner="admin", sharing="user", roles=None, dashboard=True, label="Test"
):
    """Build one native view response."""

    return {
        "name": "example",
        "content": {"eai:data": xml, "label": label, "isDashboard": dashboard, "disabled": "0"},
        "acl": {"app": app, "owner": owner, "sharing": sharing, "perms": roles},
    }


def listing(*entries):
    """Return the status code and view entries for a successful GET request."""

    return 200, {"entry": list(entries)}


@pytest.fixture
def api(monkeypatch):
    """Use the same HTTPAPI connection for dashboard writes and queries."""

    connection = MagicMock()

    for module in (manage, info):
        monkeypatch.setattr(module, "Connection", lambda *args: connection)

    return connection.send_request


def run(module=manage, check=False, **args):
    """Run the action with Ansible argument validation and the requested check mode."""

    task = MagicMock(Task)
    task.action = "splunk.es." + module.__name__.rsplit(".", 1)[-1]
    task.args = args
    task.check_mode = check
    task.async_val = False

    action = module.ActionModule(
        task=task,
        connection=MagicMock(),
        play_context=MagicMock(remote_user="admin"),
        loader={},
        templar=Templar(loader={}),
        shared_loader_obj=None,
    )

    return action.run(task_vars={})


def payload(call):
    """Decode form fields and retain the empty values that clear role lists."""

    fields = parse_qs(call.kwargs["payload"], keep_blank_values=True)

    return {name: values[0] for name, values in fields.items()}


@pytest.mark.parametrize(
    "xml,definition",
    [
        (XML, XML.replace("><", ">\n  <")),
        (XML, XML.replace("a  b", "<![CDATA[a  b]]>")),
        (STUDIO, '{"title":"Test","layout":{}}'),
        (STUDIO, {"layout": {}, "title": "Test"}),
    ],
)
def test_formatting_does_not_trigger_writes(api, xml, definition):
    api.return_value = listing(view(xml))

    result = run(name="example", definition=definition)

    assert not result["changed"]
    assert result["dashboard"]["before"] == result["dashboard"]["after"]
    api.assert_called_once()


def test_preserve_query_whitespace_and_check_mode(api):
    api.return_value = listing(view())

    result = run(name="example", definition=XML.replace("a  b", "a b"), check=True)

    assert result["changed"]
    assert "a b" in result["dashboard"]["after"]["definition"]
    api.assert_called_once()


@pytest.mark.parametrize(
    "args,match",
    [
        ({}, "requires"),
        ({"definition": "<dashboard>"}, "Invalid dashboard XML"),
        ({"definition": "<view/>"}, "SimpleXML"),
        ({"definition": '<dashboard isDashboard="false"/>'}, "identify a dashboard"),
        ({"definition": XML, "label": " "}, "label"),
        ({"definition": {"layout": {}, "description": 1}}, "description"),
        ({"definition": {"layout": {}, "invalid": float("nan")}}, "Invalid Studio JSON"),
        (
            {"definition": XML, "permissions": {"sharing": "app", "read_roles": ["a,b"]}},
            "role names",
        ),
        ({"definition": "<!DOCTYPE form><form/>"}, "document type"),
        ({"definition": STUDIO}, "JSON"),
        ({"definition": "{"}, "Invalid Studio JSON"),
        ({"definition": []}, "layout"),
        ({"definition": XML, "dashboard_type": "dashboard_studio"}, "dashboard_type"),
        ({"definition": XML, "permissions": {"read_roles": ["admin"]}}, "sharing"),
        ({"definition": XML, "owner": "nobody"}, "individual"),
    ],
)
def test_reject_invalid_create_before_post(api, args, match):
    api.return_value = MISSING

    with pytest.raises(AnsibleActionFail, match=match):
        run(name="example", **args)

    api.assert_called_once()


@pytest.mark.parametrize("args", [{"app_context": "-"}, {"owner": "*"}, {"name": "../test"}])
def test_reject_invalid_identifiers(api, args):
    with pytest.raises(AnsibleActionFail, match="specific"):
        run(**{"name": "example", **args})

    api.assert_not_called()


def test_create_form_with_title_and_encoded_namespace(api):
    api.return_value = MISSING

    result = run(name="example", app_context="my app", definition="<form/>", check=True)

    assert result["dashboard"]["after"]["definition"] == "<form><label>example</label></form>"
    assert "my%20app" in api.call_args.args[1]
    api.assert_called_once()


def test_studio_title_and_wrapper_metadata(api):
    updated = view(STUDIO.replace("Test", "New"), label="New")
    api.side_effect = [listing(view(STUDIO)), SAVED, listing(updated)]

    result = run(name="example", label="New")

    assert result["changed"]

    call = api.call_args_list[1]
    assert urlsplit(call.args[1]).path == "/servicesNS/admin/search/data/ui/views/example"

    xml = payload(call)["eai:data"]
    assert 'theme="dark"' in xml
    assert '<meta type="hiddenElements"><![CDATA[{"hideEdit":true}]]></meta>' in xml
    assert json.loads(describe(view(xml))["definition"])["title"] == "New"


def test_studio_create_and_read_special_characters(api):
    data = {"title": "Test", "layout": {}, "description": "A & B ]]> C"}
    stored = STUDIO.replace('"layout": {}', '"layout": {}, "description": "A & B ]]\\u003e C"')
    api.side_effect = [MISSING, SAVED, listing(view(stored))]

    result = run(name="example", definition=data)

    assert not result.get("failed")

    call = api.call_args_list[1]
    assert call.kwargs["headers"]["Content-Type"] == "application/x-www-form-urlencoded"
    assert payload(call)["name"] == "example"

    xml = payload(call)["eai:data"]
    assert '<dashboard version="2">' in xml
    assert "<![CDATA[" in xml
    assert json.loads(describe(view(xml))["definition"]) == data


@pytest.mark.parametrize(
    "entries,message",
    [
        ([view(app="other")], "another app"),
        ([view(dashboard=False)], "not a dashboard"),
        ([view("<view/>")], "read-only"),
        ([view(), view(owner="second")], "owner"),
    ],
)
def test_protect_unrelated_views(api, entries, message):
    api.return_value = listing(*entries)

    with pytest.raises(AnsibleActionFail, match=message):
        run(name="example", state="absent")

    api.assert_called_once()


def test_info_filters_and_legacy_views(api):
    api.return_value = listing(
        view("<view/>"), view(owner="other"), view(app="other"), view(dashboard=False)
    )

    result = run(
        info, check=True, app_context="search", owner="admin", name_pattern="ex*", label="Test"
    )

    assert not result["changed"]
    assert len(result["dashboards"]) == 1

    dashboard = result["dashboards"][0]
    assert dashboard["dashboard_type"] == "legacy"
    assert dashboard["definition"] == "<view/>"
    assert not dashboard["disabled"]

    assert run(info, name_pattern="EX*")["dashboards"] == []
    assert run(info, label="Different")["dashboards"] == []


def test_info_rejects_conflicting_filters(api):
    result = run(info, name="example", name_pattern="ex*")

    assert result["failed"]
    api.assert_not_called()


def test_owner_selection_and_shared_deletion(api):
    other = view(owner="second")
    api.side_effect = [listing(view(sharing="app"), other), SAVED, listing(other)]

    result = run(name="example", owner="admin", state="absent")

    assert result["dashboard"]["after"] is None

    call = api.call_args_list[1]
    assert call.args[0] == "DELETE"
    assert urlsplit(call.args[1]).path == "/servicesNS/nobody/search/data/ui/views/example"


def test_roles_are_sets_and_explicit_empty_lists_clear(api):
    initial = view(sharing="app", roles={"read": ["user", "admin"], "write": ["admin"]})
    final = view(sharing="app", roles={"read": ["user", "admin"], "write": [""]})
    api.side_effect = [listing(initial), listing(initial), SAVED, listing(final)]

    unchanged = run(name="example", permissions={"read_roles": ["admin", "user", "user"]})
    assert not unchanged["changed"]

    result = run(name="example", permissions={"write_roles": []})

    assert result["dashboard"]["after"]["permissions"]["write_roles"] == []

    call = api.call_args_list[2]
    assert urlsplit(call.args[1]).path.endswith("/example/acl")
    assert payload(call) == {
        "owner": "admin",
        "sharing": "app",
        "perms.read": "admin,user",
        "perms.write": "",
    }


def test_report_partial_permission_failure(api):
    api.side_effect = [MISSING, SAVED, (403, "Access denied")]

    result = run(name="example", definition=XML, permissions={"sharing": "app"})

    assert result["failed"]
    assert result["changed"]
    assert "Access denied" in result["msg"]
    assert "saved the dashboard" in result["msg"]
    assert api.call_count == 3


def test_reject_wrong_type_on_existing_dashboard(api):
    api.return_value = listing(view())

    with pytest.raises(AnsibleActionFail, match="different dashboard_type"):
        run(name="example", dashboard_type="dashboard_studio")

    with pytest.raises(AnsibleActionFail, match="existing dashboard type"):
        run(name="example", definition={"layout": {}})

    assert all(call.args[0] == "GET" for call in api.call_args_list)


def test_json_booleans_differ_from_numbers(api):
    api.return_value = listing(view(STUDIO.replace('"layout": {}', '"layout": {"enabled": true}')))

    result = run(name="example", definition={"layout": {"enabled": 1}}, check=True)

    assert result["changed"]


def test_failed_read_is_not_an_absent_dashboard(api):
    api.return_value = (403, "Access denied")

    with pytest.raises(AnsibleActionFail, match="Access denied"):
        run(info, name="example")

    with pytest.raises(AnsibleActionFail, match="Access denied"):
        run(name="example", definition=XML)

    assert all(call.args[0] == "GET" for call in api.call_args_list)


def test_detect_unapplied_settings_after_write(api):
    api.side_effect = [listing(view()), SAVED, listing(view())]

    result = run(name="example", label="New")

    assert result["failed"]
    assert result["changed"]
    assert "did not retain" in result["msg"]


def test_reject_invalid_studio_response(api):
    api.return_value = listing(view('<dashboard version="2"/>'))

    with pytest.raises(AnsibleActionFail, match="no definition"):
        run(info, name="example")
