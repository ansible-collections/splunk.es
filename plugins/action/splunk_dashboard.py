# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Manage dashboard definitions and permissions through the Splunk HTTPAPI connection."""

from typing import Optional

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.dashboard import (
    content_changed,
    describe,
    read_views,
    render_definition,
    views_path,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import (
    FORM_CONTENT_TYPE,
    SplunkRequest,
    check_argspec,
)
from ansible_collections.splunk.es.plugins.modules.splunk_dashboard import DOCUMENTATION


class ActionModule(ActionBase):
    """Manage one dashboard in its owning app."""

    _supports_check_mode = True

    def fail_json(self, msg):
        """Report a Splunk request failure to Ansible."""

        raise AnsibleActionFail(msg)

    def run(self, tmp=None, task_vars=None):
        """Validate the task and preserve empty lists that clear role permissions."""

        result = super().run(tmp, task_vars)
        result["changed"] = False

        if not check_argspec(self, result, DOCUMENTATION, remove_empty=False):
            return result

        request = SplunkRequest(self, Connection(self._connection.socket_path))

        try:
            result.update(self._manage(request, self._task.args))
        except ValueError as error:
            raise AnsibleActionFail(str(error)) from error

        return result

    def _manage(self, request: SplunkRequest, params: dict) -> dict:
        """Compare the requested settings with Splunk before sending any writes.

        Check mode uses the same comparison. If only permissions change, leave
        the dashboard definition and its revision history intact.
        """

        before, xml = self._select(request, params)

        if params["state"] == "absent":
            return self._delete(request, params, before)

        desired, xml = self._desired(params, before, xml)
        write_content = content_changed(before, desired)

        if before:
            write_acl = desired["permissions"] != before["permissions"]
        else:
            # Splunk creates private dashboards by default.
            write_acl = desired["permissions"]["sharing"] != "user"

        changed = write_content or write_acl

        if not changed or self._task.check_mode:
            after = desired if changed else before
            return {"changed": changed, "dashboard": {"before": before, "after": after}}

        if write_content:
            self._write_definition(request, before, desired, xml)

        if write_acl:
            try:
                self._write_permissions(request, before, desired)
            except AnsibleActionFail as error:
                if not write_content:
                    raise

                return {
                    "failed": True,
                    "changed": True,
                    "msg": f"Splunk saved the dashboard but could not update permissions. {error}",
                }

        return self._verify_update(request, params, before, desired)

    @staticmethod
    def _select(request: SplunkRequest, params: dict) -> tuple[Optional[dict], Optional[str]]:
        """Return one editable dashboard and its original XML, or (None, None) if absent.

        The original XML contains Studio settings that the public JSON definition omits.
        """

        matches = read_views(request, params, manage=True)

        if not matches:
            return None, None

        if len(matches) > 1:
            raise ValueError("Several dashboards match this ID. Supply the owner.")

        entry = matches[0]
        current = describe(entry)

        if current["dashboard_type"] == "legacy":
            raise ValueError("Legacy dashboards are read-only.")

        return current, entry["content"]["eai:data"]

    def _desired(
        self, params: dict, before: Optional[dict], xml: Optional[str]
    ) -> tuple[dict, str]:
        """Apply supplied settings to a copy of the dashboard for comparison and check mode."""

        if before:
            desired = dict(before)
        else:
            desired = {
                "name": params["name"],
                "app_context": params["app_context"],
                "owner": params.get("owner") or self._play_context.remote_user,
            }

        if not before or params.get("definition") is not None or params.get("label") is not None:
            fields, xml = render_definition(params, before, xml)
            desired.update(fields)
        elif params.get("dashboard_type") and params["dashboard_type"] != before["dashboard_type"]:
            raise ValueError("The selected dashboard has a different dashboard_type.")

        desired["permissions"] = self._permissions(params, before)

        if desired["permissions"]["sharing"] == "user" and desired["owner"] == "nobody":
            raise ValueError("Private dashboards require an individual owner.")

        return desired, xml

    @staticmethod
    def _permissions(params: dict, before: Optional[dict]) -> dict:
        """Preserve omitted roles and clear explicit empty lists.

        Private dashboards have no role grants. A change to private sharing
        removes the grants that belonged to the shared dashboard.
        """

        supplied = params.get("permissions") or {}
        current = before["permissions"] if before else {}
        sharing = supplied.get("sharing") or current.get("sharing", "user")

        if sharing == "user":
            if supplied.get("read_roles") or supplied.get("write_roles"):
                raise ValueError("Role permissions require app or global sharing.")

            return {"sharing": sharing, "read_roles": [], "write_roles": []}

        permissions = {"sharing": sharing}

        for key in ("read_roles", "write_roles"):
            roles = supplied.get(key)

            if roles is None:
                permissions[key] = current.get(key, [])
                continue

            if any(not role.strip() or "," in role for role in roles):
                raise ValueError("Supply nonempty role names without commas.")

            permissions[key] = sorted(set(roles))

        return permissions

    @staticmethod
    def _path(request: SplunkRequest, dashboard: dict) -> str:
        """Use the current sharing scope to address an existing dashboard.

        Splunk uses the nobody namespace for shared views. A write under a user
        can create a private copy of the shared view.
        """

        private = dashboard["permissions"]["sharing"] == "user"
        owner = dashboard["owner"] if private else "nobody"

        return views_path(request, owner, dashboard["app_context"], dashboard["name"])

    def _delete(self, request: SplunkRequest, params: dict, before: Optional[dict]) -> dict:
        """Delete an existing dashboard and confirm that the same lookup finds no match."""

        if before and not self._task.check_mode:
            request.delete_by_path(self._path(request, before))

            try:
                remaining, _xml = self._select(request, params)
                if remaining:
                    raise ValueError("Splunk did not delete the dashboard.")
            except (AnsibleActionFail, ValueError) as error:
                return {"failed": True, "changed": True, "msg": str(error)}

        return {"changed": bool(before), "dashboard": {"before": before, "after": None}}

    def _write_definition(
        self, request: SplunkRequest, before: Optional[dict], desired: dict, xml: str
    ) -> None:
        """Send the dashboard ID only when creating a view. Updates use the existing URL."""

        data = {"eai:data": xml}

        if before:
            path = self._path(request, before)
        else:
            path = views_path(request, desired["owner"], desired["app_context"])
            data["name"] = desired["name"]

        request.create_update(path, data=data, content_type=FORM_CONTENT_TYPE)

    def _write_permissions(
        self, request: SplunkRequest, before: Optional[dict], desired: dict
    ) -> None:
        """Update the access control list after Splunk saves the definition.

        Splunk clears omitted role lists. Send both lists for shared dashboards
        even when the task changes only one list.
        """

        if before:
            path = self._path(request, before)
        else:
            path = views_path(request, desired["owner"], desired["app_context"], desired["name"])

        permissions = desired["permissions"]
        data = {"sharing": permissions["sharing"], "owner": desired["owner"]}

        if permissions["sharing"] != "user":
            data["perms.read"] = ",".join(permissions["read_roles"])
            data["perms.write"] = ",".join(permissions["write_roles"])

        request.create_update(path + "/acl", data=data, content_type=FORM_CONTENT_TYPE)

    def _verify_update(
        self, request: SplunkRequest, params: dict, before: Optional[dict], desired: dict
    ) -> dict:
        """Read the saved dashboard again. Report the completed write if verification fails."""

        try:
            after, _xml = self._select(request, params)

            if (
                not after
                or content_changed(after, desired)
                or after["permissions"] != desired["permissions"]
            ):
                raise ValueError("Splunk did not retain the requested dashboard settings.")
        except (AnsibleActionFail, ValueError) as error:
            return {"failed": True, "changed": True, "msg": str(error)}

        return {"changed": True, "dashboard": {"before": before, "after": after}}
