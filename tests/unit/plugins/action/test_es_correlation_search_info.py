# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Verify optional MITRE enrichment and preservation of saved configurations."""

import copy
import json

from unittest.mock import MagicMock, patch

import pytest

from ansible.errors import AnsibleActionFail

from ansible_collections.splunk.es.plugins.action.splunk_correlation_search_info import ActionModule


MODULE = "ansible_collections.splunk.es.plugins.action.splunk_correlation_search_info"
FIELD = "action.correlationsearch.annotations"


def entry(name, ids):
    return {"name": name, "content": {FIELD: json.dumps({"mitre_attack": ids})}}


@pytest.fixture
def run_info():
    def run(response, rows=(), error=None, **options):
        action = ActionModule.__new__(ActionModule)
        action._task = MagicMock(args=options, action="splunk_correlation_search_info")
        action._connection = MagicMock()
        action.api_object = "servicesNS/nobody/SplunkEnterpriseSecuritySuite/saved/searches"
        request = MagicMock()
        request.get_by_path.return_value = response
        request.run_search.return_value = list(rows)
        request.run_search.side_effect = error
        with patch("ansible.plugins.action.ActionBase.run", return_value={}), patch(
            MODULE + ".Connection"
        ), patch(MODULE + ".SplunkRequest", return_value=request):
            result = action.run()
        return result, request

    return run


def test_default_preserves_raw_response(run_info):
    response = {"entry": [entry("test", ["T1059"])]}
    result, request = run_info(response)
    assert result == {"changed": False, "correlation_searches": response}
    request.run_search.assert_not_called()


def test_batches_ids_and_normalizes_tactics(run_info):
    response = {
        "entry": [entry("first", ["T1059", "T1059.001", "T1059"]), entry("second", ["T1059"])]
    }
    original = copy.deepcopy(response)
    rows = [
        {
            "mitre_technique_id": "T1059",
            "technique_name": "Command and Scripting Interpreter",
            "tactics": ["persistence", "execution", "execution"],
        },
        {"mitre_technique_id": "T1059.001", "technique_name": "PowerShell", "tactics": "execution"},
    ]
    result, request = run_info(response, rows, enrich_annotations=True)
    assert response == original == result["correlation_searches"]
    assert not result["changed"]
    details = result["mitre_attack_details"]
    assert details["first"][1] == {
        "technique_id": "T1059.001",
        "technique_name": "PowerShell",
        "tactics": ["execution"],
    }
    assert details["first"][0]["tactics"] == ["execution", "persistence"]
    assert details["second"] == details["first"][:1]
    request.run_search.assert_called_once()
    assert request.run_search.call_args.args[1].count('"T1059"') == 1


@pytest.mark.parametrize(
    "response,expected",
    [
        ({}, {}),
        ({"entry": [{"name": "none", "content": {}}]}, {"none": []}),
        ({"entry": [entry("empty", [])]}, {"empty": []}),
    ],
)
def test_no_ids_skips_lookup(run_info, response, expected):
    result, request = run_info(response, enrich_annotations=True)
    assert result["mitre_attack_details"] == expected
    request.run_search.assert_not_called()


def test_unknown_ids_are_retained(run_info):
    result, unused_request = run_info(
        {"entry": [entry("test", ["T9999"])]}, enrich_annotations=True
    )
    assert result["mitre_attack_details"]["test"] == [
        {"technique_id": "T9999", "technique_name": None, "tactics": []}
    ]


@pytest.mark.parametrize(
    "error",
    [
        AnsibleActionFail("404 lookup not found"),
        AnsibleActionFail("permission denied"),
        TimeoutError("deadline"),
    ],
)
def test_lookup_failure_warns_without_losing_configuration(run_info, error):
    response = {"entry": [entry("test", ["T1059"])]}
    result, unused_request = run_info(response, error=error, enrich_annotations=True)
    assert result["correlation_searches"] == response
    assert not result["changed"]
    assert "mitre_attack_details" not in result
    assert "enrichment was omitted" in result["warnings"][0]


@pytest.mark.parametrize(
    "raw",
    [
        "invalid JSON",
        "[]",
        '{"mitre_attack": "T1059"}',
        '{"mitre_attack": ["bad`macro`"]}',
        r'{"mitre_attack": ["T\u0661\u0660\u0665\u0669"]}',
        r'{"mitre_attack": ["T1059.\u0660\u0660\u0661"]}',
    ],
)
def test_invalid_annotations_warn_without_searching(run_info, raw):
    response = {"entry": [{"name": "test", "content": {FIELD: raw}}]}
    result, request = run_info(response, enrich_annotations=True)
    assert result["correlation_searches"] == response
    assert "mitre_attack_details" not in result
    assert result["warnings"]
    request.run_search.assert_not_called()
