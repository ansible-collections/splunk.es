# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Verify transport status codes and native payload headers."""

import io
from urllib.error import HTTPError
from unittest.mock import MagicMock

import pytest
from ansible.errors import AnsibleConnectionFailure
from ansible_collections.splunk.es.plugins.httpapi.splunk import HttpApi


def test_form_content_type_reaches_the_connection():
    connection = MagicMock()
    connection.send.return_value = (MagicMock(getcode=lambda: 200), io.StringIO("{}"))
    api = HttpApi(connection)
    assert api.send_request(
        "POST",
        "/resource",
        "name=example",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    ) == (200, {})
    assert (
        connection.send.call_args.kwargs["headers"]["Content-Type"]
        == "application/x-www-form-urlencoded"
    )


def test_non_json_permission_error_retains_its_status():
    connection = MagicMock()
    connection.send.side_effect = HTTPError(
        "https://example.invalid", 403, "Forbidden", {}, io.BytesIO(b"Denied")
    )
    assert HttpApi(connection).send_request("GET", "/resource") == (403, "Denied")


def test_connection_failure_is_not_reported_as_missing_resource():
    connection = MagicMock()
    connection.send.side_effect = AnsibleConnectionFailure("The connection was reset.")
    api = HttpApi(connection)
    with pytest.raises(AnsibleConnectionFailure):
        api.send_request("GET", "/resource")
