#
# Copyright 2022 Red Hat Inc.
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


from __future__ import absolute_import, division, print_function


__metaclass__ = type
"""
The module file for adaptive_response_notable_events
"""

import json

from urllib.parse import quote

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils import dict_utils as utils
from ansible_collections.splunk.es.plugins.module_utils.splunk import (
    SplunkRequest,
    check_argspec,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk_utils import (
    map_obj_to_params,
    map_params_to_obj,
    set_defaults,
)
from ansible_collections.splunk.es.plugins.modules.splunk_adaptive_response_notable_events import (
    DOCUMENTATION,
)


LEGACY_DRILLDOWN_NAME = "action.notable.param.drilldown_name"
LEGACY_DRILLDOWN_SEARCH = "action.notable.param.drilldown_search"
DRILLDOWN_SEARCHES = "action.notable.param.drilldown_searches"
DRILLDOWN_FIELDS = ("name", "search", "earliest_offset", "latest_offset")
DRILLDOWN_OPTIONS = tuple(f"drilldown_{field}" for field in DRILLDOWN_FIELDS)
DEFAULT_OFFSETS = {
    "drilldown_earliest_offset": "$info_min_time$",
    "drilldown_latest_offset": "$info_max_time$",
}


def _custom_offsets(config):
    return any(config.get(key, default) != default for key, default in DEFAULT_OFFSETS.items())


def _omit_offsets(config):
    for key in DEFAULT_OFFSETS:
        config.pop(key, None)


def _validate_drilldown(name, search):
    if not name.strip() or not search.strip():
        raise AnsibleActionFail("A drill-down requires both a name and a search.")


def _action_names(metadata):
    return [name.strip() for name in metadata["actions"].split(",") if name.strip()]


class ActionModule(ActionBase):
    """action module"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._result = None
        self._modern_drilldowns = None
        self.api_object = "servicesNS/nobody/SplunkEnterpriseSecuritySuite/saved/searches"
        self.module_name = "adaptive_response_notable_events"
        self.key_transform = {
            "action.notable.param.default_owner": "default_owner",
            "action.notable.param.default_status": "default_status",
            LEGACY_DRILLDOWN_NAME: "drilldown_name",
            LEGACY_DRILLDOWN_SEARCH: "drilldown_search",
            "action.notable.param.drilldown_earliest_offset": "drilldown_earliest_offset",
            "action.notable.param.drilldown_latest_offset": "drilldown_latest_offset",
            "action.notable.param.extract_artifacts": "extract_artifacts",
            "action.notable.param.investigation_profiles": "investigation_profiles",
            "action.notable.param.next_steps": "next_steps",
            "action.notable.param.recommended_actions": "recommended_actions",
            "action.notable.param.rule_description": "description",
            "action.notable.param.rule_title": "name",
            "action.notable.param.security_domain": "security_domain",
            "action.notable.param.severity": "severity",
            "name": "correlation_search_name",
        }

    def fail_json(self, msg):
        """Replace the AnsibleModule fail_json here
        :param msg: The message for the failure
        :type msg: str
        """
        msg = msg.replace("(basic.py)", self._task.action)
        raise AnsibleActionFail(msg)

    @staticmethod
    def create_metadata(metadata, mode="add"):
        """Change only the notable action and keep the order of the other actions."""
        actions = _action_names(metadata)
        if mode == "delete":
            actions = [name for name in actions if name != "notable"]
        elif "notable" not in actions:
            actions.append("notable")
        return {
            "search": metadata["search"],
            "actions": ", ".join(actions),
            "action.notable": "0" if mode == "delete" else "1",
        }

    @staticmethod
    def _read_drilldowns(raw):
        """Validate all stored searches before interpreting the single-search options."""
        if raw is None or raw == "":
            return []
        try:
            searches = json.loads(raw)
        except (TypeError, ValueError) as exc:
            raise AnsibleActionFail("Splunk returned invalid drill-down JSON.") from exc
        if not isinstance(searches, list):
            raise AnsibleActionFail("Splunk did not return a list of drill-down searches.")
        for item in searches:
            if not isinstance(item, dict):
                raise AnsibleActionFail("Each stored drill-down must be an object.")
            for field in DRILLDOWN_FIELDS:
                if field in item and not isinstance(item[field], str):
                    raise AnsibleActionFail(
                        f"The stored drill-down field '{field}' must be a string."
                    )
            _validate_drilldown(item.get("name", ""), item.get("search", ""))
        return searches

    @staticmethod
    def _write_drilldown(payload):
        """Send one JSON search without adding omitted offsets."""
        item = {}
        for field in DRILLDOWN_FIELDS:
            key = f"action.notable.param.drilldown_{field}"
            if key in payload:
                item[field] = payload.pop(key)
        if item.get("search"):
            payload[DRILLDOWN_SEARCHES] = json.dumps([item])
            for key in DRILLDOWN_OPTIONS:
                payload[f"action.notable.param.{key}"] = ""

    @staticmethod
    def _check_multiple(metadata, name):
        if metadata.get("multiple_drilldowns"):
            raise AnsibleActionFail(
                f"Cannot overwrite multiple drill-down searches on '{name}' with this module."
            )

    def _prepare_drilldown(self, have, want, metadata, merging, original):
        """Combine partial changes into one search and detect legacy migration."""
        # Validation adds default offsets even when the playbook omits the drill-down.
        if self._task.args["state"] == "merged" and not any(
            original.get(key) is not None for key in DRILLDOWN_OPTIONS
        ):
            _omit_offsets(want)
            return False
        self._check_multiple(metadata, want["correlation_search_name"])
        if merging:
            set_defaults(want, {key: have[key] for key in DRILLDOWN_OPTIONS if key in have})

        if "drilldown_name" not in want and "drilldown_search" not in want:
            if _custom_offsets(want):
                raise AnsibleActionFail("Custom drill-down offsets require a drill-down search.")
            # A merge without a search sends no offsets, even when it enables the action.
            if self._task.args["state"] == "merged":
                _omit_offsets(want)
            return False

        _validate_drilldown(want.get("drilldown_name", ""), want.get("drilldown_search", ""))
        if merging and not have.get("drilldown_search"):
            set_defaults(want, DEFAULT_OFFSETS)
        return metadata.get("legacy_drilldown", False)

    def _map_drilldowns(self, raw, res, metadata):
        """Use the legacy fields only when Splunk has no modern search."""
        searches = self._read_drilldowns(raw)
        if not searches:
            if res.get("drilldown_name") or res.get("drilldown_search"):
                metadata["legacy_drilldown"] = True
            return

        for key in DRILLDOWN_OPTIONS:
            res.pop(key, None)
        if len(searches) > 1:
            metadata["multiple_drilldowns"] = True
            return

        item = searches[0]
        res.update({f"drilldown_{key}": item[key] for key in DRILLDOWN_FIELDS if key in item})

    def map_params_to_object(self, config):
        res = {"correlation_search_name": config["name"]}
        res.update(map_params_to_obj(config["content"], self.key_transform))
        metadata = {}
        if self._modern_drilldowns:
            self._map_drilldowns(config["content"].get(DRILLDOWN_SEARCHES), res, metadata)

        if "extract_artifacts" in res:
            res["extract_artifacts"] = json.loads(res["extract_artifacts"])

        if "investigation_profiles" in res:
            if res["investigation_profiles"] == "{}":
                res.pop("investigation_profiles")
            else:
                res["investigation_profiles"] = json.loads(
                    res["investigation_profiles"],
                )
                investigation_profiles = []
                for keys in res["investigation_profiles"].keys():
                    investigation_profiles.append(keys.split("profile://")[1])
                res["investigation_profiles"] = investigation_profiles

        if "recommended_actions" in res:
            res["recommended_actions"] = res["recommended_actions"].split(",")

        if "next_steps" in res:
            next_steps = json.loads(res["next_steps"])["data"]

            next_steps = next_steps.split("]][[")
            # trimming trailing characters
            next_steps[0] = next_steps[0].strip("[")
            next_steps[-1] = next_steps[-1].strip("]")

            res["next_steps"] = []
            for element in next_steps:
                res["next_steps"].append(element.split("|")[1])

        if "default_status" in res:
            mapping = {
                "0": "unassigned",
                "1": "new",
                "2": "in progress",
                "3": "pending",
                "4": "resolved",
                "5": "closed",
            }
            res["default_status"] = mapping[res["default_status"]]

        # need to store correlation search details for populating future request payloads
        metadata["search"] = config["content"]["search"]
        metadata["actions"] = config["content"]["actions"]

        return res, metadata

    def map_objects_to_params(self, metadata, want_conf):
        res = {}

        res.update(map_obj_to_params(want_conf, self.key_transform))
        res.update(self.create_metadata(metadata))
        if self._modern_drilldowns:
            self._write_drilldown(res)

        if "action.notable.param.extract_artifacts" in res:
            res["action.notable.param.extract_artifacts"] = json.dumps(
                res["action.notable.param.extract_artifacts"],
            )

        if "action.notable.param.recommended_actions" in res:
            res["action.notable.param.recommended_actions"] = ",".join(
                res["action.notable.param.recommended_actions"],
            )

        if "action.notable.param.investigation_profiles" in res:
            investigation_profiles = {}
            for element in res["action.notable.param.investigation_profiles"]:
                investigation_profiles["profile://" + element] = {}
            res["action.notable.param.investigation_profiles"] = json.dumps(
                investigation_profiles,
            )

        if "action.notable.param.next_steps" in res:
            next_steps = "".join(
                f"[[action|{next_step}]]" for next_step in res["action.notable.param.next_steps"]
            )

            # NOTE: version:1 appears to be hard coded when you create this via the splunk web UI
            next_steps_dict = {"version": 1, "data": next_steps}
            res["action.notable.param.next_steps"] = json.dumps(
                next_steps_dict,
            )

        if "action.notable.param.default_status" in res:
            mapping = {
                "unassigned": "0",
                "new": "1",
                "in progress": "2",
                "pending": "3",
                "resolved": "4",
                "closed": "5",
            }
            res["action.notable.param.default_status"] = mapping[
                res["action.notable.param.default_status"]
            ]

        # need to remove 'name', otherwise the API call will try to modify the correlation search
        res.pop("name")

        return res

    def search_for_resource_name(self, conn_request, correlation_search_name):
        query_dict = conn_request.get_by_path(
            f"{self.api_object}/{quote(correlation_search_name)}",
        )

        if not query_dict:
            raise AnsibleActionFail(
                f"Correlation Search '{correlation_search_name}' doesn't exist",
            )

        entry = query_dict["entry"][0]
        content = entry["content"]
        # Default time offsets alone do not indicate a configured drill-down.
        if self._modern_drilldowns is None and (
            content.get(DRILLDOWN_SEARCHES) not in (None, "", "[]")
            or content.get(LEGACY_DRILLDOWN_NAME)
            or content.get(LEGACY_DRILLDOWN_SEARCH)
        ):
            self._modern_drilldowns = conn_request.get_es_version() >= (8, 3)
        return self.map_params_to_object(entry)

    def _reset_params(self):
        """Clear the notable settings on the saved search."""
        payload = {
            "action.notable.param.default_owner": "",
            "action.notable.param.default_status": "",
            LEGACY_DRILLDOWN_NAME: "",
            LEGACY_DRILLDOWN_SEARCH: "",
            **{f"action.notable.param.{key}": value for key, value in DEFAULT_OFFSETS.items()},
            "action.notable.param.extract_artifacts": "{}",
            "action.notable.param.investigation_profiles": "{}",
            "action.notable.param.next_steps": "",
            "action.notable.param.recommended_actions": "",
            "action.notable.param.rule_description": "",
            "action.notable.param.rule_title": "",
            "action.notable.param.security_domain": "",
            "action.notable.param.severity": "",
        }
        if self._modern_drilldowns:
            payload[DRILLDOWN_SEARCHES] = ""
        return payload

    def delete_module_api_config(self, conn_request, config):
        before = []
        pending = {}
        for want in config:
            name = want["correlation_search_name"]
            if name in pending:
                continue
            have, metadata = self.search_for_resource_name(conn_request, name)
            self._check_multiple(metadata, name)
            have = utils.remove_empties(have)
            if have and have != {"correlation_search_name": name, **DEFAULT_OFFSETS}:
                before.append(have)
                pending[name] = {
                    **self._reset_params(),
                    **self.create_metadata(metadata, mode="delete"),
                }

        if not self._task.check_mode:
            for name, payload in pending.items():
                conn_request.create_update(f"{self.api_object}/{quote(name)}", data=payload)

        return {"before": before, "after": [] if pending else None}, bool(pending)

    @staticmethod
    def _merge_options(have, want, original):
        """Ignore defaults that argument validation added for omitted options."""
        supplied = utils.remove_empties(original)
        want = {key: value for key, value in want.items() if key in supplied}
        if "extract_artifacts" in want:
            want["extract_artifacts"] = {
                **have.get("extract_artifacts", {}),
                **want["extract_artifacts"],
            }
        return want

    @staticmethod
    def _different(have, want, replacing):
        if not replacing:
            return bool(utils.dict_diff(have, want))
        # Splunk returns an empty object after it clears the artifact settings.
        current = utils.remove_empties(have)
        return bool(utils.dict_diff(current, want) or utils.dict_diff(want, current))

    def _plan_update(self, have, metadata, validated, original, *, exists, replacing):
        """Predict the result and prepare the request for one saved search."""
        merging = exists and not replacing
        want = utils.remove_empties(validated)
        if merging:
            want = self._merge_options(have, want, original)

        migrate = False
        if self._modern_drilldowns:
            # Argument validation drops empty strings. An explicit blank is invalid.
            for key in ("drilldown_name", "drilldown_search"):
                if original.get(key) == "":
                    want[key] = ""
            migrate = self._prepare_drilldown(have, want, metadata, merging, original)

        if exists and not migrate and not self._different(have, want, replacing):
            return have, metadata, None

        payload = self.map_objects_to_params(metadata, want.copy())
        predicted = want if replacing else {**have, **want}
        if replacing:
            predicted.setdefault("extract_artifacts", {})
        next_metadata = {**metadata, "actions": payload["actions"]}
        if migrate or replacing:
            next_metadata.pop("legacy_drilldown", None)
        return predicted, next_metadata, payload

    def configure_module_api(self, conn_request, config, original_config):
        before = []
        after = []
        pending = []
        planned = {}
        replacing = self._task.args["state"] == "replaced"

        for validated, original in zip(config, original_config):
            name = validated["correlation_search_name"]
            # Repeated entries for a search depend on the previous entry in this task.
            if name in planned:
                have, metadata = planned[name]
            else:
                have, metadata = self.search_for_resource_name(conn_request, name)
            exists = "notable" in _action_names(metadata)
            if exists:
                before.append(have)

            predicted, next_metadata, payload = self._plan_update(
                have, metadata, validated, original, exists=exists, replacing=replacing
            )
            if payload is not None:
                planned[name] = (predicted, next_metadata)
                pending.append((len(after), name, payload))
            after.append(predicted)

        # Validate every configuration before changing any saved search.
        if not self._task.check_mode:
            # A later search can determine the drill-down format for the whole task.
            reset = self._reset_params() if replacing else {}
            for index, name, payload in pending:
                url = f"{self.api_object}/{quote(name)}"
                response = conn_request.create_update(url, data={**reset, **payload})
                after[index] = self.map_params_to_object(response["entry"][0])[0]

        return {"before": before, "after": after if pending else None}, bool(pending)

    def _gather_config(self, conn_request, config):
        gathered = []
        for item in config:
            name = item["correlation_search_name"]
            current, metadata = self.search_for_resource_name(conn_request, name)
            if metadata.get("multiple_drilldowns"):
                self._result.setdefault("warnings", []).append(
                    f"'{name}' has multiple drill-down searches. The module omitted the drill-down fields."
                )
            gathered.append(current)
        return gathered

    def run(self, tmp=None, task_vars=None):
        self._supports_check_mode = True
        self._result = super().run(tmp, task_vars)

        original_config = self._task.args.get("config")
        if not check_argspec(self, self._result, DOCUMENTATION):
            return self._result

        self._result[self.module_name] = {}

        config = self._task.args.get("config")

        conn = Connection(self._connection.socket_path)

        conn_request = SplunkRequest(
            action_module=self,
            connection=conn,
            not_rest_data_keys=["state"],
        )

        self._modern_drilldowns = None
        state = self._task.args["state"]
        if state == "deleted":
            result, changed = self.delete_module_api_config(conn_request, config)
        elif state in ("merged", "replaced"):
            if config and any(
                raw.get("drilldown_name") is not None
                or raw.get("drilldown_search") is not None
                or _custom_offsets(item)
                for raw, item in zip(original_config, config)
            ):
                self._modern_drilldowns = conn_request.get_es_version() >= (8, 3)
            result, changed = self.configure_module_api(conn_request, config, original_config)
        else:
            if config:
                self._result["changed"] = False
                self._result[self.module_name]["gathered"] = self._gather_config(
                    conn_request, config
                )
            return self._result

        if result["after"] is None:
            result.pop("after")
        self._result[self.module_name] = result
        self._result["changed"] = changed
        return self._result
