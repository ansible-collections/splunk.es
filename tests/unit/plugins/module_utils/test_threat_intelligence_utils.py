# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


"""Test source field normalization and redaction."""

from unittest.mock import MagicMock

import pytest

from ansible.errors import AnsibleActionFail

from ansible_collections.splunk.es.plugins.module_utils.threat_intelligence import (
    REDACTED,
    normalize_source,
    read_source,
    read_sources,
    redact_source,
    source_path,
)


@pytest.mark.parametrize(
    "value,expected",
    [("0", False), ("1", True), ("false", False), ("true", True), (False, False), (True, True)],
)
def test_boolean_values(value, expected):
    result = normalize_source({"name": "threatlist://company", "content": {"disabled": value}})
    assert result == {"name": "company", "disabled": expected}


@pytest.mark.parametrize(
    "value,expected",
    [(3600, "3600"), (3600.0, "3600"), ("3600.0", "3600"), ("0 */12 * * *", "0 */12 * * *")],
)
def test_interval_values(value, expected):
    assert (
        normalize_source({"name": "company", "content": {"interval": value}})["interval"]
        == expected
    )


def test_only_public_fields_are_returned():
    result = normalize_source(
        {
            "name": "company",
            "content": {
                "weight": "60",
                "eai:acl": {"owner": "nobody"},
                "password": "server-secret",
                "download_status": "downloaded",
            },
        },
    )
    assert result == {"name": "company", "weight": 60, "download_status": "downloaded"}


def test_redaction_does_not_modify_internal_comparison_values():
    source = {"name": "company", "post_args": "secret", "description": "secret"}
    result = redact_source(source)
    assert result["post_args"] == REDACTED
    assert result["description"] == REDACTED
    assert source["post_args"] == "secret"
    assert redact_source(None) is None


def test_source_name_is_one_url_segment():
    assert source_path("base", "threatlist://company") == "base/threatlist%3A%2F%2Fcompany"


def test_unset_optional_integer_is_omitted():
    result = normalize_source({"name": "company", "content": {"proxy_port": ""}})
    assert result == {"name": "company"}


@pytest.mark.parametrize(
    "url,secret",
    [
        ("https://user:url-secret@example.com/feed", "url-secret"),
        ("https://example.com/feed?api_key=query-secret", "query-secret"),
    ],
)
def test_url_credentials_are_redacted(url, secret):
    result = redact_source({"name": "company", "url": url})
    assert secret not in result["url"]
    assert "********" in result["url"]


@pytest.mark.parametrize(
    "url,encoded,decoded",
    [
        ("https://user:secret%2Bvalue@example.com/feed", "secret%2Bvalue", "secret+value"),
        ("https://example.com/feed?api_key=secret%2Bvalue", "secret%2Bvalue", "secret+value"),
        ("https://example.com/feed?api_key=secret%2bvalue", "secret%2bvalue", "secret+value"),
        ("https://example.com/feed?token=secret+value", "secret+value", "secret value"),
        ("https://example.com/feed?token=secret%20value", "secret%20value", "secret value"),
        (
            "https://example.com/feed?api%5Fkey=secret%26value%3Dpart&format=csv",
            "secret%26value%3Dpart",
            "secret&value=part",
        ),
    ],
)
def test_encoded_url_credentials_are_redacted(url, encoded, decoded):
    source = {"name": "company", "url": url, "description": "Decoded credential: " + decoded}
    result = redact_source(source)
    assert encoded not in str(result)
    assert decoded not in str(result)
    assert "********" in result["url"]
    assert "********" in result["description"]
    assert source["url"] == url
    assert source["description"] == "Decoded credential: " + decoded
    if "format=csv" in url:
        assert "format=csv" in result["url"]


@pytest.fixture
def source_request():
    request = MagicMock()

    def fail_json(msg):
        raise AnsibleActionFail(msg)

    request.module.fail_json.side_effect = fail_json
    return request


@pytest.mark.parametrize("paging", [None, [], "invalid", 1, False])
def test_invalid_paging_object_fails(source_request, paging):
    source_request.get_by_path.return_value = {"entry": [], "paging": paging}
    with pytest.raises(AnsibleActionFail, match="pagination"):
        read_sources(source_request, "base")


@pytest.mark.parametrize(
    "total",
    [None, True, False, -1, 0.0, 1.5, "-1", "+1", "1.5", "invalid", [], {}, "", " "],
)
def test_invalid_paging_total_fails(source_request, total):
    source_request.get_by_path.return_value = {"entry": [], "paging": {"total": total}}
    with pytest.raises(AnsibleActionFail, match="pagination total"):
        read_sources(source_request, "base")


@pytest.mark.parametrize("total", [0, 1, "0", "1", " 1 ", "01"])
def test_integer_paging_total_is_accepted(source_request, total):
    entries = [{"name": "company", "content": {}}] if int(total) else []
    source_request.get_by_path.return_value = {"entry": entries, "paging": {"total": total}}
    result = read_sources(source_request, "base")
    assert len(result) == int(total)


@pytest.mark.parametrize("response", [{"entry": []}, {"entry": [], "paging": {}}])
def test_omitted_paging_metadata_is_accepted(source_request, response):
    source_request.get_by_path.return_value = response
    assert read_sources(source_request, "base") == []


@pytest.mark.parametrize("name", ["company", "threatlist://company"])
@pytest.mark.parametrize("server_name", ["company", "threatlist://company"])
def test_read_one_source_preserves_server_name(source_request, name, server_name):
    source_request.get_by_path.return_value = {
        "entry": [{"name": server_name, "content": {"weight": "60"}}],
    }
    assert read_source(source_request, "base", name) == (
        server_name,
        {"name": "company", "weight": 60},
    )
    source_request.get_by_path.assert_called_once_with(source_path("base", name))


def test_missing_source_checks_collection_without_listing_all_sources(source_request):
    source_request.get_by_path.side_effect = [{}, {"entry": [], "paging": {"total": 0}}]
    assert read_source(source_request, "base", "company") == ("company", None)
    assert source_request.get_by_path.call_args_list[1].kwargs == {"query_params": {"count": 1}}


@pytest.mark.parametrize("probe", [{}, None, {"entry": {}}, {"entry": [], "paging": None}])
def test_missing_source_requires_valid_collection(source_request, probe):
    source_request.get_by_path.side_effect = [{}, probe]
    with pytest.raises(AnsibleActionFail):
        read_source(source_request, "base", "company")


@pytest.mark.parametrize(
    "response,message",
    [
        (None, "source list"),
        ({"entry": {}}, "source list"),
        ({"entry": [None]}, "source entry"),
        ({"entry": [{"name": "company", "content": {"weight": "bad"}}]}, "source field"),
        ({"entry": [{"name": "other", "content": {}}]}, "different source"),
        ({"entry": [{"name": "company", "content": {}}] * 2}, "Multiple sources"),
    ],
)
def test_read_one_source_rejects_invalid_responses(source_request, response, message):
    source_request.get_by_path.return_value = response
    with pytest.raises(AnsibleActionFail, match=message):
        read_source(source_request, "base", "company")
