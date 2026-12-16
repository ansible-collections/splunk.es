# Copyright (c) 2022 Red Hat
#
# This file is part of Ansible
#
# Ansible is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Ansible is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Ansible.  If not, see <http://www.gnu.org/licenses/>.
#

builtin_import = "builtins.__import__"

import json
import tempfile

from copy import deepcopy
from unittest.mock import MagicMock, patch

import pytest

from ansible.errors import AnsibleActionFail
from ansible.playbook.task import Task
from ansible.template import Templar

from ansible_collections.splunk.es.plugins.action.splunk_adaptive_response_notable_events import (
    ActionModule,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest


RESPONSE_PAYLOAD = [
    {
        "entry": [
            {
                "content": {
                    "action.notable.param.default_owner": "",
                    "action.notable.param.default_status": "0",
                    "action.notable.param.drilldown_name": "test_drill_name",
                    "action.notable.param.drilldown_search": "test_drill",
                    "action.notable.param.drilldown_earliest_offset": "$info_min_time$",
                    "action.notable.param.drilldown_latest_offset": "$info_max_time$",
                    "action.notable.param.extract_artifacts": '{"asset": ["src", "dest", "dvc", "orig_host"],"identity": '
                    '["src_user", "user", "src_user_id", "src_user_role", "user_id", "user_role", "vendor_account"]}',
                    "action.notable.param.investigation_profiles": '{"profile://test profile 1":{}, "profile://test profile 2":{}, '
                    '"profile://test profile 3":{}}',
                    "action.notable.param.next_steps": '{"version": 1, "data": "[[action|makestreams]][[action|nbtstat]][[action|nslookup]]"}',
                    "action.notable.param.recommended_actions": "email,logevent,makestreams,nbtstat",
                    "action.notable.param.rule_description": "test notable event",
                    "action.notable.param.rule_title": "ansible_test_notable",
                    "action.notable.param.security_domain": "threat",
                    "action.notable.param.severity": "high",
                    "search": '| tstats summariesonly=true values("Authentication.tag") as "tag",dc("Authentication.user") as "user_count",dc("Authent'
                    'ication.dest") as "dest_count",count from datamodel="Authentication"."Authentication" where nodename="Authentication.Fai'
                    'led_Authentication" by "Authentication.app","Authentication.src" | rename "Authentication.app" as "app","Authenticatio'
                    'n.src" as "src" | where "count">=6',
                    "actions": "notable",
                },
                "name": "Ansible Test",
            },
        ],
    },
    {
        "entry": [
            {
                "content": {
                    "action.notable.param.default_owner": "",
                    "action.notable.param.default_status": "",
                    "action.notable.param.drilldown_name": "test_drill_name",
                    "action.notable.param.drilldown_search": "test_drill",
                    "action.notable.param.drilldown_earliest_offset": "$info_min_time$",
                    "action.notable.param.drilldown_latest_offset": "$info_max_time$",
                    "action.notable.param.extract_artifacts": '{"asset": ["src", "dest"],"identity": ["src_user", "user", "src_user_id"]}',
                    "action.notable.param.investigation_profiles": '{"profile://test profile 1":{}, "profile://test profile 2":{}, '
                    '"profile://test profile 3":{}}',
                    "action.notable.param.next_steps": '{"version": 1, "data": "[[action|makestreams]]"}',
                    "action.notable.param.recommended_actions": "email,logevent",
                    "action.notable.param.rule_description": "test notable event",
                    "action.notable.param.rule_title": "ansible_test_notable",
                    "action.notable.param.security_domain": "threat",
                    "action.notable.param.severity": "high",
                    "search": '| tstats summariesonly=true values("Authentication.tag") as "tag",dc("Authentication.user") as "user_count",dc("Authent'
                    'ication.dest") as "dest_count",count from datamodel="Authentication"."Authentication" where nodename="Authentication.Fai'
                    'led_Authentication" by "Authentication.app","Authentication.src" | rename "Authentication.app" as "app","Authenticatio'
                    'n.src" as "src" | where "count">=6',
                    "actions": "notable",
                },
                "name": "Ansible Test",
            },
        ],
    },
]

REQUEST_PAYLOAD = [
    {
        "correlation_search_name": "Ansible Test",
        "default_status": "unassigned",
        "description": "test notable event",
        "drilldown_earliest_offset": "$info_min_time$",
        "drilldown_latest_offset": "$info_max_time$",
        "drilldown_name": "test_drill_name",
        "drilldown_search": "test_drill",
        "extract_artifacts": {
            "asset": ["src", "dest", "dvc", "orig_host"],
            "identity": [
                "src_user",
                "user",
                "src_user_id",
                "src_user_role",
                "user_id",
                "user_role",
                "vendor_account",
            ],
        },
        "investigation_profiles": [
            "test profile 1",
            "test profile 2",
            "test profile 3",
        ],
        "next_steps": ["makestreams", "nbtstat", "nslookup"],
        "name": "ansible_test_notable",
        "recommended_actions": ["email", "logevent", "makestreams", "nbtstat"],
        "security_domain": "threat",
        "severity": "high",
    },
    {
        "correlation_search_name": "Ansible Test",
        "description": "test notable event",
        "drilldown_earliest_offset": "$info_min_time$",
        "drilldown_latest_offset": "$info_max_time$",
        "extract_artifacts": {
            "asset": ["src", "dest"],
            "identity": ["src_user", "user", "src_user_id"],
        },
        "next_steps": ["makestreams"],
        "name": "ansible_test_notable",
        "recommended_actions": ["email", "logevent"],
        "security_domain": "threat",
        "severity": "high",
    },
]


class TestSplunkEsAdaptiveResponseNotableEvents:
    @pytest.fixture(autouse=True)
    def es_version(self, monkeypatch):
        version = MagicMock(return_value=(7, 3, 0))
        monkeypatch.setattr(SplunkRequest, "get_es_version", version)
        return version

    def setup_method(self):
        task = MagicMock(Task)
        # Ansible > 2.13 looks for check_mode in task
        task.check_mode = False
        play_context = MagicMock()
        # Ansible <= 2.13 looks for check_mode in play_context
        play_context.check_mode = False
        connection = patch(
            "ansible_collections.splunk.es.plugins.module_utils.splunk.Connection",
        )
        connection._socket_path = tempfile.NamedTemporaryFile().name
        fake_loader = {}
        templar = Templar(loader=fake_loader)
        self._plugin = ActionModule(
            task=task,
            connection=connection,
            play_context=play_context,
            loader=fake_loader,
            templar=templar,
            shared_loader_obj=None,
        )
        self._plugin._task.action = "adaptive_response_notable_events"
        self._plugin._task.async_val = False
        self._task_vars = {}
        self.metadata = {
            "search": '| tstats summariesonly=true values("Authentication.tag") as "tag",dc("Authentication.user") as "user_count",dc("Authent'
            'ication.dest") as "dest_count",count from datamodel="Authentication"."Authentication" where nodename="Authentication.Fai'
            'led_Authentication" by "Authentication.app","Authentication.src" | rename "Authentication.app" as "app","Authenticatio'
            'n.src" as "src" | where "count">=6',
            "actions": "notable",
        }

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_merged_idempotent(
        self,
        conn,
        monkeypatch,
    ):
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()

        def create_update(self, rest_path, data=None):
            return deepcopy(RESPONSE_PAYLOAD[0])

        def get_by_path(self, path):
            return deepcopy(RESPONSE_PAYLOAD[0])

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)
        monkeypatch.setattr(SplunkRequest, "get_by_path", get_by_path)

        self._plugin._task.args = {
            "state": "merged",
            "config": [REQUEST_PAYLOAD[0]],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        # recheck with module
        assert (
            result["adaptive_response_notable_events"]["before"][0]["correlation_search_name"]
            == "Ansible Test"
        )

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_merged_01(
        self,
        connection,
        monkeypatch,
    ):
        metadata = {
            "search": '| tstats summariesonly=true values("Authentication.tag") as "tag",dc("Authentication.user") as "user_count",dc("Authent'
            'ication.dest") as "dest_count",count from datamodel="Authentication"."Authentication" where nodename="Authentication.Fai'
            'led_Authentication" by "Authentication.app","Authentication.src" | rename "Authentication.app" as "app","Authenticatio'
            'n.src" as "src" | where "count">=6',
            "actions": "",
        }
        self._plugin.api_response = RESPONSE_PAYLOAD[0]
        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = {}, metadata

        def create_update(self, rest_path, data=None):
            return deepcopy(RESPONSE_PAYLOAD[0])

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)

        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        self._plugin._task.args = {
            "state": "merged",
            "config": [REQUEST_PAYLOAD[0]],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert result["changed"] is True

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_merged_02(
        self,
        connection,
        monkeypatch,
    ):
        self._plugin.api_response = RESPONSE_PAYLOAD[0]
        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = (
            RESPONSE_PAYLOAD[0],
            self.metadata,
        )

        def create_update(self, rest_path, data=None):
            return deepcopy(RESPONSE_PAYLOAD[1])

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)

        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        self._plugin._task.args = {
            "state": "merged",
            "config": [REQUEST_PAYLOAD[1]],
        }
        result = self._plugin.run(task_vars=self._task_vars)

        assert result["changed"] is True

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_replaced_01(
        self,
        conn,
        monkeypatch,
    ):
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = (
            RESPONSE_PAYLOAD[0],
            self.metadata,
        )

        def create_update(self, rest_path, data=None):
            return deepcopy(RESPONSE_PAYLOAD[0])

        def get_by_path(self, path):
            return deepcopy(RESPONSE_PAYLOAD[0])

        def delete_by_path(self, path):
            return {}

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)
        monkeypatch.setattr(SplunkRequest, "get_by_path", get_by_path)
        monkeypatch.setattr(SplunkRequest, "delete_by_path", delete_by_path)

        self._plugin._task.args = {
            "state": "replaced",
            "config": [REQUEST_PAYLOAD[1]],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert result["changed"] is True

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_replaced_02(
        self,
        conn,
        monkeypatch,
    ):
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = (
            RESPONSE_PAYLOAD[0],
            self.metadata,
        )

        def create_update(self, rest_path, data=None):
            return deepcopy(RESPONSE_PAYLOAD[0])

        def get_by_path(self, path):
            return deepcopy(RESPONSE_PAYLOAD[0])

        def delete_by_path(self, path):
            return {}

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)
        monkeypatch.setattr(SplunkRequest, "get_by_path", get_by_path)
        monkeypatch.setattr(SplunkRequest, "delete_by_path", delete_by_path)

        self._plugin._task.args = {
            "state": "replaced",
            "config": [REQUEST_PAYLOAD[1]],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert result["changed"] is True

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_replaced_idempotent(
        self,
        conn,
        monkeypatch,
    ):
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()

        def create_update(self, rest_path, data=None):
            return deepcopy(RESPONSE_PAYLOAD[0])

        def get_by_path(self, path):
            return deepcopy(RESPONSE_PAYLOAD[0])

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)
        monkeypatch.setattr(SplunkRequest, "get_by_path", get_by_path)

        self._plugin._task.args = {
            "state": "replaced",
            "config": [REQUEST_PAYLOAD[0]],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert (
            result["adaptive_response_notable_events"]["before"][0]["correlation_search_name"]
            == "Ansible Test"
        )

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_deleted(
        self,
        conn,
        monkeypatch,
    ):
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()

        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = (
            RESPONSE_PAYLOAD[0],
            self.metadata,
        )

        def create_update(self, rest_path, data=None):
            return deepcopy(RESPONSE_PAYLOAD[0])

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)

        self._plugin._task.args = {
            "state": "deleted",
            "config": [
                {
                    "correlation_search_name": "Ansible Test",
                },
            ],
        }
        result = self._plugin.run(task_vars=self._task_vars)

        assert result["changed"] is True

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_deleted_idempotent(
        self,
        connection,
    ):
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = {}, {}

        self._plugin._task.args = {
            "state": "deleted",
            "config": [
                {
                    "correlation_search_name": "Ansible Test",
                },
            ],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert result["changed"] is False

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_gathered(
        self,
        conn,
        monkeypatch,
    ):
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = (
            RESPONSE_PAYLOAD[0],
            self.metadata,
        )

        self._plugin._task.args = {
            "state": "gathered",
            "config": [
                {
                    "correlation_search_name": "Ansible Test",
                },
            ],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert result["changed"] is False

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_merged_check_mode(
        self,
        connection,
        monkeypatch,
    ):
        """Test that merged state in check mode does not make API calls."""
        self._plugin._task.check_mode = True
        metadata = {
            "search": '| tstats summariesonly=true values("Authentication.tag") as "tag",dc("Authentication.user") as "user_count",dc("Authent'
            'ication.dest") as "dest_count",count from datamodel="Authentication"."Authentication" where nodename="Authentication.Fai'
            'led_Authentication" by "Authentication.app","Authentication.src" | rename "Authentication.app" as "app","Authenticatio'
            'n.src" as "src" | where "count">=6',
            "actions": "",
        }
        self._plugin.api_response = RESPONSE_PAYLOAD[0]
        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = {}, metadata

        create_update_called = []

        def create_update(self, rest_path, data=None):
            create_update_called.append(True)
            return deepcopy(RESPONSE_PAYLOAD[0])

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)

        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        self._plugin._task.args = {
            "state": "merged",
            "config": [REQUEST_PAYLOAD[0]],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert result["changed"] is True
        assert len(create_update_called) == 0, "create_update should not be called in check mode"

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_merged_check_mode_existing(
        self,
        connection,
        monkeypatch,
    ):
        """Test that merged state with existing config in check mode does not make API calls."""
        self._plugin._task.check_mode = True
        self._plugin.api_response = RESPONSE_PAYLOAD[0]
        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = (
            RESPONSE_PAYLOAD[0],
            self.metadata,
        )

        create_update_called = []

        def create_update(self, rest_path, data=None):
            create_update_called.append(True)
            return deepcopy(RESPONSE_PAYLOAD[1])

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)

        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        self._plugin._task.args = {
            "state": "merged",
            "config": [REQUEST_PAYLOAD[1]],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert result["changed"] is True
        assert len(create_update_called) == 0, "create_update should not be called in check mode"

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_replaced_check_mode(
        self,
        conn,
        monkeypatch,
    ):
        """Test that replaced state in check mode does not make API calls."""
        self._plugin._task.check_mode = True
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = (
            RESPONSE_PAYLOAD[0],
            self.metadata,
        )

        create_update_called = []

        def create_update(self, rest_path, data=None):
            create_update_called.append(True)
            return deepcopy(RESPONSE_PAYLOAD[0])

        def get_by_path(self, path):
            return deepcopy(RESPONSE_PAYLOAD[0])

        def delete_by_path(self, path):
            return {}

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)
        monkeypatch.setattr(SplunkRequest, "get_by_path", get_by_path)
        monkeypatch.setattr(SplunkRequest, "delete_by_path", delete_by_path)

        self._plugin._task.args = {
            "state": "replaced",
            "config": [REQUEST_PAYLOAD[1]],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert result["changed"] is True
        assert len(create_update_called) == 0, "create_update should not be called in check mode"

    @patch("ansible.module_utils.connection.Connection.__rpc__")
    def test_es_adaptive_response_notable_events_deleted_check_mode(
        self,
        conn,
        monkeypatch,
    ):
        """Test that deleted state in check mode does not make API calls."""
        self._plugin._task.check_mode = True
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()

        self._plugin.search_for_resource_name = MagicMock()
        self._plugin.search_for_resource_name.return_value = (
            RESPONSE_PAYLOAD[0],
            self.metadata,
        )

        create_update_called = []

        def create_update(self, rest_path, data=None):
            create_update_called.append(True)
            return deepcopy(RESPONSE_PAYLOAD[0])

        monkeypatch.setattr(SplunkRequest, "create_update", create_update)

        self._plugin._task.args = {
            "state": "deleted",
            "config": [
                {
                    "correlation_search_name": "Ansible Test",
                },
            ],
        }
        result = self._plugin.run(task_vars=self._task_vars)
        assert result["changed"] is True
        assert len(create_update_called) == 0, "create_update should not be called in check mode"

    @pytest.fixture
    def saved_search(self, monkeypatch):
        """Simulate form updates and independent reads of a saved search."""
        entry = deepcopy(RESPONSE_PAYLOAD[0]["entry"][0])
        writes = []

        def read(request, path):
            return {"entry": [deepcopy(entry)]}

        def write(request, path, data):
            writes.append(data)
            entry["content"].update(data)
            return read(request, path)

        monkeypatch.setattr(SplunkRequest, "get_by_path", read)
        monkeypatch.setattr(SplunkRequest, "create_update", write)
        self._plugin._connection.socket_path = tempfile.NamedTemporaryFile().name
        self._plugin._connection._shell = MagicMock()
        return entry["content"], writes

    def _run(self, state, config, check=False):
        self._plugin._task.check_mode = check
        items = config if isinstance(config, list) else [config]
        self._plugin._task.args = {"state": state, "config": deepcopy(items)}
        with patch("ansible.module_utils.connection.Connection.__rpc__"):
            return self._plugin.run(task_vars=self._task_vars)

    @pytest.mark.parametrize("version", [(7, 3), (8, 0), (8, 2, 9), (8, 3, 0), (8, 4), (8, 10)])
    def test_drilldown_format(self, saved_search, es_version, version):
        writes = saved_search[1]
        es_version.return_value = version
        config = dict(
            REQUEST_PAYLOAD[0],
            drilldown_search='| makeresults | eval x="a & b"',
            drilldown_earliest_offset="-2h",
            drilldown_latest_offset="+1m",
        )
        result = self._run("merged", config)
        es_version.assert_called_once_with()
        assert result["adaptive_response_notable_events"]["after"] == [config]
        payload = writes[0]
        key = "action.notable.param.drilldown_searches"
        if version < (8, 3):
            assert key not in payload
            for field in ("name", "search", "earliest_offset", "latest_offset"):
                assert (
                    payload["action.notable.param.drilldown_" + field]
                    == config["drilldown_" + field]
                )
        else:
            assert json.loads(payload[key]) == [
                {
                    "name": "test_drill_name",
                    "search": config["drilldown_search"],
                    "earliest_offset": "-2h",
                    "latest_offset": "+1m",
                }
            ]
            assert payload["action.notable.param.drilldown_search"] == ""
        assert not self._run("merged", config)["changed"]
        assert self._run("gathered", config)["adaptive_response_notable_events"]["gathered"] == [
            config
        ]
        assert len(writes) == 1

    @pytest.mark.parametrize("state", ["merged", "replaced"])
    def test_migrate_matching_legacy_search(self, saved_search, es_version, state):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        content["actions"] = "notable, risk"
        config = REQUEST_PAYLOAD[0]
        assert self._run(state, config, check=True)["changed"]
        assert not writes
        assert self._run(state, config)["changed"]
        assert (
            json.loads(content["action.notable.param.drilldown_searches"])[0]["name"]
            == "test_drill_name"
        )
        assert content["actions"] == "notable, risk"
        assert not self._run(state, config)["changed"]

    def test_merge_preserves_offsets_and_unrelated_settings(self, saved_search, es_version):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        config = dict(REQUEST_PAYLOAD[0], drilldown_earliest_offset="-2h")
        self._run("merged", config)
        partial = {"correlation_search_name": "Ansible Test", "description": "updated"}
        assert self._run("merged", partial)["changed"]
        assert "action.notable.param.drilldown_searches" not in writes[-1]
        self._run("merged", dict(partial, drilldown_search="updated search"))
        item = json.loads(content["action.notable.param.drilldown_searches"])[0]
        assert item["earliest_offset"] == "-2h"
        assert item["search"] == "updated search"

    @pytest.mark.parametrize("state", ["deleted", "replaced"])
    def test_remove_modern_search(self, saved_search, es_version, state):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        self._run("merged", REQUEST_PAYLOAD[0])
        assert self._run(state, REQUEST_PAYLOAD[1])["changed"]
        assert not content["action.notable.param.drilldown_searches"]
        assert not self._run(state, REQUEST_PAYLOAD[1])["changed"]

    @pytest.mark.parametrize("raw", ["{", "{}", "[{}]", "[{}, {}]"])
    def test_protect_unsupported_drilldowns(self, saved_search, es_version, raw):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        content["action.notable.param.drilldown_searches"] = raw
        with pytest.raises(AnsibleActionFail, match="drill-down"):
            self._run("replaced", REQUEST_PAYLOAD[0])
        assert not writes

    def test_version_error_prevents_write(self, saved_search, es_version):
        writes = saved_search[1]
        es_version.side_effect = AnsibleActionFail("Version lookup failed")
        with pytest.raises(AnsibleActionFail, match="Version lookup failed"):
            self._run("merged", REQUEST_PAYLOAD[0])
        assert not writes

    def test_no_search_for_default_offsets(self, saved_search, es_version):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        content["actions"] = ""
        content["action.notable.param.drilldown_name"] = ""
        content["action.notable.param.drilldown_search"] = ""
        assert self._run("merged", REQUEST_PAYLOAD[1])["changed"]
        assert "action.notable.param.drilldown_searches" not in writes[0]

    def test_reject_incomplete_replacement_before_delete(self, saved_search, es_version):
        es_version.return_value = (8, 3)
        config = dict(REQUEST_PAYLOAD[1], drilldown_name="No search")
        with pytest.raises(AnsibleActionFail, match="both a name and a search"):
            self._run("replaced", config)
        assert not saved_search[1]

    def test_modern_search_takes_precedence(self, saved_search, es_version):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        content["action.notable.param.drilldown_searches"] = json.dumps(
            [{"name": "Current", "search": "| makeresults"}]
        )
        result = self._run("gathered", REQUEST_PAYLOAD[0])
        item = result["adaptive_response_notable_events"]["gathered"][0]
        assert item["drilldown_name"] == "Current"
        assert item["drilldown_search"] == "| makeresults"
        assert not writes

    @pytest.mark.parametrize("state", ["merged", "replaced", "gathered", "deleted"])
    def test_no_version_permission_needed_without_drilldown(self, saved_search, es_version, state):
        content, writes = saved_search
        es_version.side_effect = AnsibleActionFail("Access denied")
        content["action.notable.param.drilldown_name"] = ""
        content["action.notable.param.drilldown_search"] = ""
        content["action.notable.param.drilldown_searches"] = "[]"
        result = self._run(state, REQUEST_PAYLOAD[1])
        es_version.assert_not_called()
        assert result["changed"] == (state != "gathered")
        assert all("action.notable.param.drilldown_searches" not in data for data in writes)

    @pytest.mark.parametrize("version", [(7, 3, 2), (8, 0), (8, 2, 9)])
    @pytest.mark.parametrize("state", ["merged", "replaced", "deleted", "gathered"])
    def test_legacy_states_ignore_modern_field(self, saved_search, es_version, version, state):
        content, writes = saved_search
        es_version.return_value = version
        # Earlier releases can expose this field alongside the legacy settings.
        key = "action.notable.param.drilldown_searches"
        content[key] = '[{"name":"Other","search":"other search"}]'
        config = dict(REQUEST_PAYLOAD[0], drilldown_search="new search")
        check = self._run(state, config, check=True)
        assert not writes
        result = self._run(state, config)
        assert result["changed"] == check["changed"] == (state != "gathered")
        data = result["adaptive_response_notable_events"]
        if state == "gathered":
            assert data["gathered"] == [REQUEST_PAYLOAD[0]]
            assert not writes
            return
        assert data["before"] == [REQUEST_PAYLOAD[0]]
        assert all(key not in payload for payload in writes)
        assert len(writes) == 1
        if state == "deleted":
            assert writes[0]["action.notable.param.drilldown_name"] == ""
            assert writes[0]["action.notable.param.drilldown_search"] == ""
        if state != "deleted":
            assert data["after"] == [config]
            assert writes[0]["action.notable.param.drilldown_name"] == config["drilldown_name"]
            assert writes[0]["action.notable.param.drilldown_search"] == "new search"
        assert not self._run(state, config)["changed"]

    def test_legacy_partial_search_is_accepted(self, saved_search, es_version):
        content, writes = saved_search
        es_version.return_value = (7, 3)
        content["actions"] = ""
        config = dict(REQUEST_PAYLOAD[1], drilldown_search="legacy search")
        assert self._run("merged", config)["changed"]
        assert writes[0]["action.notable.param.drilldown_search"] == "legacy search"
        assert "action.notable.param.drilldown_name" not in writes[0]
        assert "action.notable.param.drilldown_searches" not in writes[0]

    @pytest.mark.parametrize("version", [(7, 3), (8, 2), (8, 3)])
    def test_merge_only_drilldown_preserves_nondefault_settings(
        self, saved_search, es_version, version
    ):
        content, writes = saved_search
        es_version.return_value = version
        prefix = "action.notable.param."
        original = {
            prefix + "severity": "low",
            prefix + "security_domain": "access",
            prefix + "extract_artifacts": '{"asset":["src"]}',
            prefix + "investigation_profiles": '{"profile://Special":{}}',
        }
        content.update(original)
        config = {
            "correlation_search_name": "Ansible Test",
            "drilldown_name": "test_drill_name" if version >= (8, 3) else "Changed",
            "drilldown_search": "test_drill",
        }
        check = self._run("merged", config, check=True)
        assert check["changed"]
        assert not writes
        result = self._run("merged", config)
        assert result["changed"]
        after = result["adaptive_response_notable_events"]["after"]
        assert after == check["adaptive_response_notable_events"]["after"]
        assert after[0]["severity"] == "low"
        assert after[0]["security_domain"] == "access"
        assert original.keys().isdisjoint(writes[0])
        assert all(content[key] == value for key, value in original.items())
        assert not self._run("merged", config)["changed"]
        assert len(writes) == 1
        assert self._run("merged", dict(config, severity="high", security_domain="threat"))[
            "changed"
        ]
        assert content[prefix + "severity"] == "high"
        assert content[prefix + "security_domain"] == "threat"

    @pytest.mark.parametrize("state", ["merged", "replaced"])
    @pytest.mark.parametrize("offset", ["drilldown_earliest_offset", "drilldown_latest_offset"])
    @pytest.mark.parametrize("actions", ["", "notable"])
    def test_custom_offset_requires_modern_search(
        self, saved_search, es_version, state, offset, actions
    ):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        content["actions"] = actions
        content["action.notable.param.drilldown_name"] = ""
        content["action.notable.param.drilldown_search"] = ""
        config = {"correlation_search_name": "Ansible Test", offset: "-2h"}
        for check in (True, False):
            with pytest.raises(AnsibleActionFail, match="offsets require"):
                self._run(state, config, check=check)
        assert not writes

    @pytest.mark.parametrize("reverse", [True, False])
    def test_offset_validation_independent_of_order(
        self, saved_search, es_version, monkeypatch, reverse
    ):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        content["action.notable.param.drilldown_searches"] = '[{"name":"Current","search":"test"}]'
        empty = {"search": "| makeresults", "actions": "notable"}

        def read(request, path):
            name = path.rsplit("/", 1)[-1]
            data = empty if name == "Empty" else content
            return {"entry": [{"name": name, "content": deepcopy(data)}]}

        monkeypatch.setattr(SplunkRequest, "get_by_path", read)
        configs = [
            {"correlation_search_name": "Other"},
            {"correlation_search_name": "Empty", "drilldown_earliest_offset": "-2h"},
        ]
        with pytest.raises(AnsibleActionFail, match="offsets require"):
            self._run("merged", configs[::-1] if reverse else configs)
        es_version.assert_called_once_with()
        assert not writes

    def test_legacy_offset_without_search(self, saved_search, es_version):
        content, writes = saved_search
        es_version.return_value = (8, 2)
        content["action.notable.param.drilldown_name"] = ""
        content["action.notable.param.drilldown_search"] = ""
        config = {"correlation_search_name": "Ansible Test", "drilldown_earliest_offset": "-2h"}
        assert self._run("merged", config)["changed"]
        assert writes[0]["action.notable.param.drilldown_earliest_offset"] == "-2h"
        assert not self._run("merged", config)["changed"]

    @pytest.mark.parametrize("stale_offset", ["", "-12h"])
    def test_modern_search_without_offsets(self, saved_search, es_version, stale_offset):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        key = "action.notable.param.drilldown_searches"
        item = {"name": "Current", "search": "| makeresults"}
        content[key] = json.dumps([item])
        content["action.notable.param.drilldown_earliest_offset"] = stale_offset
        content["action.notable.param.drilldown_latest_offset"] = ""
        config = {"correlation_search_name": "Ansible Test", "description": "Updated"}
        gathered = self._run("gathered", config)["adaptive_response_notable_events"]["gathered"][0]
        assert "drilldown_earliest_offset" not in gathered
        assert "drilldown_latest_offset" not in gathered
        assert self._run("merged", config)["changed"]
        assert key not in writes[0]
        assert not self._run("merged", config, check=True)["changed"]
        assert not self._run("merged", config)["changed"]
        config["drilldown_name"] = "Renamed"
        assert self._run("merged", config)["changed"]
        assert json.loads(content[key]) == [dict(item, name="Renamed")]
        assert not self._run("merged", config)["changed"]
        assert len(writes) == 2

    @pytest.mark.parametrize("version", [(7, 3), (8, 2), (8, 3)])
    @pytest.mark.parametrize("actions", ["risk,notable", " notable , risk ", "risk,other_notable"])
    def test_preserve_other_actions(self, saved_search, es_version, version, actions):
        content, writes = saved_search
        es_version.return_value = version
        content["actions"] = actions
        others = [name.strip() for name in actions.split(",") if name.strip() != "notable"]
        config = dict(REQUEST_PAYLOAD[0], description="Changed")
        assert self._run("merged", config)["changed"]
        assert content["actions"].split(", ").count("notable") == 1
        assert [name for name in content["actions"].split(", ") if name != "notable"] == others
        assert not self._run("merged", config)["changed"]
        assert self._run("deleted", config)["changed"]
        assert writes[-1]["actions"].split(", ") == others
        assert not self._run("deleted", config)["changed"]

    @pytest.mark.parametrize("actions", ["risk", "risk, notable"])
    def test_multiple_searches_allow_gather_and_unrelated_merge(
        self, saved_search, es_version, actions
    ):
        content, writes = saved_search
        content["actions"] = actions
        es_version.return_value = (8, 3)
        key = "action.notable.param.drilldown_searches"
        raw = '[{"name":"A","search":"one"}, {"name":"B","search":"two"}]'
        content[key] = raw
        config = {"correlation_search_name": "Ansible Test", "severity": "low"}
        result = self._run("gathered", config)
        assert not result["changed"]
        assert "multiple drill-down searches" in result["warnings"][0]
        item = result["adaptive_response_notable_events"]["gathered"][0]
        assert item["severity"] == "high"
        assert not any(field.startswith("drilldown_") for field in item)
        check = self._run("merged", config, check=True)
        assert check["changed"]
        assert not writes
        assert self._run("merged", config) == check
        assert content["actions"] == "risk, notable"
        assert content[key] == raw
        assert content["action.notable.param.severity"] == "low"
        assert not any("drilldown" in field for field in writes[0])
        assert not self._run("merged", config)["changed"]
        assert len(writes) == 1

    @pytest.mark.parametrize("state", ["merged", "replaced", "deleted"])
    @pytest.mark.parametrize("actions", ["risk", "risk, notable"])
    def test_multiple_searches_block_destructive_changes(
        self, saved_search, es_version, state, actions
    ):
        content, writes = saved_search
        content["actions"] = actions
        es_version.return_value = (8, 3)
        content["action.notable.param.drilldown_searches"] = (
            '[{"name":"A","search":"one"},{"name":"B","search":"two"}]'
        )
        config = {"correlation_search_name": "Ansible Test"}
        if state == "merged":
            config["drilldown_name"] = "Changed"
        for check in (True, False):
            with pytest.raises(AnsibleActionFail, match="multiple drill-down searches"):
                self._run(state, config, check=check)
        assert not writes

    @pytest.mark.parametrize("field", ["name", "search", "earliest_offset", "latest_offset"])
    @pytest.mark.parametrize("value", [123, ["invalid"], {"x": "y"}, None, False])
    def test_invalid_stored_drilldown_field_types(self, saved_search, es_version, field, value):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        valid = {"name": "A", "search": "one"}
        invalid = {"name": "B", "search": "two", field: value}
        for searches in ([invalid], [valid, invalid]):
            content["action.notable.param.drilldown_searches"] = json.dumps(searches)
            for state in ("gathered", "merged", "deleted"):
                with pytest.raises(AnsibleActionFail, match=f"'{field}' must be a string"):
                    self._run(state, REQUEST_PAYLOAD[0])
        assert not writes

    @pytest.mark.parametrize("state", ["merged", "replaced"])
    @pytest.mark.parametrize("field", ["drilldown_name", "drilldown_search", "both"])
    @pytest.mark.parametrize("blank", ["", " \t\n "])
    def test_reject_blank_drilldown_before_write(
        self, saved_search, es_version, state, field, blank
    ):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        original = deepcopy(content)
        config = {
            "correlation_search_name": "Ansible Test",
            "drilldown_name": "Example",
            "drilldown_search": "| makeresults",
        }
        for key in ("drilldown_name", "drilldown_search"):
            if field in (key, "both"):
                config[key] = blank
        for check in (True, False):
            with pytest.raises(AnsibleActionFail, match="both a name and a search"):
                self._run(state, config, check=check)
            assert not writes
            assert content == original

    @pytest.mark.parametrize("state", ["merged", "replaced", "deleted"])
    def test_validate_all_entries_before_writing(
        self, saved_search, es_version, monkeypatch, state
    ):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        other = {"search": "| makeresults", "actions": "notable"}
        if state == "deleted":
            other["action.notable.param.drilldown_searches"] = (
                '[{"name":"A","search":"one"},{"name":"B","search":"two"}]'
            )

        def read(request, path):
            name = path.rsplit("/", 1)[-1]
            data = other if name == "Other" else content
            return {"entry": [{"name": name, "content": deepcopy(data)}]}

        monkeypatch.setattr(SplunkRequest, "get_by_path", read)
        configs = [
            {"correlation_search_name": "First", "severity": "low"},
            {"correlation_search_name": "Other", "drilldown_name": "Missing search"},
        ]
        for check in (True, False):
            with pytest.raises(AnsibleActionFail, match="multiple drill-down|both a name"):
                self._run(state, configs, check=check)
            assert not writes

    @pytest.mark.parametrize("offsets", [{"earliest_offset": "-2h", "latest_offset": "+5m"}, {}])
    def test_merge_predicts_retained_disabled_action_settings(
        self, saved_search, es_version, offsets
    ):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        content["actions"] = "risk"
        key = "action.notable.param.drilldown_searches"
        stored = {"name": "Old", "search": "| makeresults", **offsets}
        content[key] = json.dumps([stored])
        content["action.notable.param.default_owner"] = "analyst"
        config = {"correlation_search_name": "Ansible Test", "severity": "low"}

        check = self._run("merged", config, check=True)
        assert check["changed"]
        assert not writes
        result = self._run("merged", config)
        assert check == result
        after = result["adaptive_response_notable_events"]["after"][0]
        assert after["severity"] == "low"
        assert after["default_owner"] == "analyst"
        assert {k: v for k, v in after.items() if k.startswith("drilldown_")} == {
            f"drilldown_{k}": v for k, v in stored.items()
        }
        assert content["actions"] == "risk, notable"
        assert not any("drilldown" in field for field in writes[0])
        assert not self._run("merged", config)["changed"]
        assert len(writes) == 1

    def test_merge_same_search_in_one_task(self, saved_search, es_version):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        content["actions"] = "risk"
        name = {"correlation_search_name": "Ansible Test"}
        search = "  | makeresults\n  | eval example=1  "
        configs = [
            dict(name, drilldown_name="First", drilldown_search=search),
            dict(name, drilldown_name="Second"),
        ]
        check = self._run("merged", configs, check=True)
        assert not writes
        result = self._run("merged", configs)
        assert result["changed"]
        assert check["changed"]
        for run in (check, result):
            after = run["adaptive_response_notable_events"]["after"]
            assert [item["drilldown_name"] for item in after] == ["First", "Second"]
            assert all(item["drilldown_search"] == search for item in after)
        assert len(writes) == 2
        assert content["actions"] == "risk, notable"

    @pytest.mark.parametrize("actions", ["risk", "risk, notable"])
    @pytest.mark.parametrize("modern", [True, False])
    def test_replace_clears_stale_search(self, saved_search, es_version, actions, modern):
        content, writes = saved_search
        es_version.return_value = (8, 3)
        content["actions"] = actions
        key = "action.notable.param.drilldown_searches"
        if modern:
            content[key] = '[{"name":"Old","search":"old"}]'
        config = {"correlation_search_name": "Ansible Test"}
        check = self._run("replaced", config, check=True)
        assert check["changed"]
        assert not writes
        result = self._run("replaced", config)
        assert result["changed"]
        assert len(writes) == 1
        assert result == check
        after = result["adaptive_response_notable_events"]["after"][0]
        assert "drilldown_name" not in after
        assert "drilldown_search" not in after
        assert after["drilldown_earliest_offset"] == "$info_min_time$"
        assert after["drilldown_latest_offset"] == "$info_max_time$"
        assert content["actions"] == "risk, notable"
        assert not content.get(key)
        assert not content["action.notable.param.drilldown_name"]
        assert not content["action.notable.param.drilldown_search"]
        writes.clear()
        assert not self._run("replaced", config, check=True)["changed"]
        assert not self._run("replaced", config)["changed"]
        assert not writes

    @pytest.mark.parametrize("version", [(7, 3), (8, 2), (8, 3)])
    @pytest.mark.parametrize("artifacts", [None, {"asset": ["src"]}])
    @pytest.mark.parametrize("actions", ["risk", "risk, notable"])
    def test_replace_artifacts_is_idempotent(
        self, saved_search, es_version, version, artifacts, actions
    ):
        content, writes = saved_search
        content["actions"] = actions
        es_version.return_value = version
        config = {
            "correlation_search_name": "Ansible Test",
            "drilldown_name": "New",
            "drilldown_search": "| makeresults",
        }
        if artifacts:
            config["extract_artifacts"] = artifacts
        check = self._run("replaced", config, check=True)
        assert check["changed"]
        assert not writes
        assert self._run("replaced", config) == check
        assert len(writes) == 1
        assert json.loads(content["action.notable.param.extract_artifacts"]) == (artifacts or {})
        writes.clear()
        assert not self._run("replaced", config, check=True)["changed"]
        assert not self._run("replaced", config)["changed"]
        assert not writes

    @pytest.mark.parametrize("version", [(7, 3), (8, 2), (8, 3)])
    @pytest.mark.parametrize("order", [("First", "Other"), ("Other", "First"), ("Other",)])
    def test_replace_is_independent_of_search_order(
        self, saved_search, monkeypatch, es_version, version, order
    ):
        es_version.return_value = version
        prefix = "action.notable.param."
        searches = {
            "First": {"search": "| makeresults", "actions": "notable"},
            "Other": {
                "search": "| makeresults",
                "actions": "risk",
                prefix + "default_owner": "old",
            },
        }
        if version >= (8, 3):
            searches["First"][prefix + "drilldown_searches"] = '[{"name":"Old","search":"old"}]'
        else:
            searches["First"][prefix + "drilldown_name"] = "Old"
            searches["First"][prefix + "drilldown_search"] = "old"

        reads = []
        writes = []

        def response(name):
            return {"entry": [{"name": name, "content": deepcopy(searches[name])}]}

        def read(request, path):
            name = path.rsplit("/", 1)[-1]
            reads.append(name)
            return response(name)

        def write(request, path, data):
            name = path.rsplit("/", 1)[-1]
            writes.append(name)
            searches[name].update(data)
            return response(name)

        monkeypatch.setattr(SplunkRequest, "get_by_path", read)
        monkeypatch.setattr(SplunkRequest, "create_update", write)
        config = [{"correlation_search_name": name} for name in order]
        check = self._run("replaced", config, check=True)
        assert check["changed"]
        assert not writes
        reads.clear()
        es_version.reset_mock()
        result = self._run("replaced", config)
        assert not searches["Other"][prefix + "default_owner"]
        assert searches["Other"]["actions"] == "risk, notable"
        assert result == check
        assert reads == writes == list(order)
        assert es_version.call_count == int("First" in order)
        for name in order:
            assert not searches[name].get(prefix + "drilldown_searches")
            assert not searches[name][prefix + "drilldown_name"]
            assert not searches[name][prefix + "drilldown_search"]
            if version < (8, 3) or "First" not in order:
                assert prefix + "drilldown_searches" not in searches[name]

        writes.clear()
        assert not self._run("replaced", config, check=True)["changed"]
        assert not self._run("replaced", config)["changed"]
        assert not writes
