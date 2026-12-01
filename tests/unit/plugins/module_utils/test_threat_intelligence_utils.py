# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


"""Test source field normalization and redaction."""

import pytest

from ansible_collections.splunk.es.plugins.module_utils.threat_intelligence import (
    REDACTED,
    normalize_source,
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
