# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Manage one saved search through the collection HTTPAPI connection."""

from ansible.errors import AnsibleActionFail
from ansible.module_utils.common.parameters import remove_values
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase

from ansible_collections.splunk.es.plugins.module_utils.saved_search import (
    DEFAULTS,
    TRACK_FIELD,
    action_name,
    action_payload,
    canonical_path,
    clean,
    desired_actions,
    flatten,
    list_searches,
    merge,
    normalize,
    redact,
    resource_path,
    secrets,
    stored_tracking,
    validate,
    validate_actions,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import (
    FORM_CONTENT_TYPE,
    SplunkRequest,
    check_argspec,
)
from ansible_collections.splunk.es.plugins.modules.splunk_saved_search import DOCUMENTATION


class ActionModule(ActionBase):
    """Validate desired state and coordinate configuration and ACL requests."""

    def fail_json(self, msg):
        """Raise a masked failure and identify writes that already succeeded."""

        values = getattr(self, "_secrets", set()) | secrets(self._task.args)
        if getattr(self, "_written", False):
            msg = "A saved search write succeeded before this failure. " + str(msg)
        raise AnsibleActionFail(remove_values(str(msg), values))

    def _select(self, request, owner=None):
        """Select one exact resource and reject ambiguous owner matches.

        Args:
            request: The HTTPAPI request helper.
            owner: The current owner, or None to inspect all accessible owners.

        Returns:
            The normalized configuration, or None when no resource matches.

        Raises:
            AnsibleActionFail: More than one resource matches the selectors."""

        args = self._task.args
        entries = list_searches(
            request, {"name": args["name"], "app_context": args["app_context"], "owner": owner}
        )
        for entry in entries:
            self._secrets.update(secrets(normalize(entry)))
        if len(entries) > 1:
            self.fail_json(msg="Several owners have this saved search name. Supply lookup_owner.")
        return normalize(entries[0]) if entries else None

    @staticmethod
    def _desired(before, args):
        """Build the effective state without changing omitted merge settings.

        Args:
            before: The current configuration, or None for creation.
            args: The validated arguments with schema null values removed.

        Returns:
            An independent desired configuration. Replacement resets supported
            settings. Merge retains omitted settings and action parameters."""

        updates = {
            key: value
            for key, value in args.items()
            if key not in ("state", "lookup_owner", "alert_actions")
        }
        base = DEFAULTS if args["state"] == "replaced" else (before or DEFAULTS)
        desired = merge(base, updates)

        if before and "track" in before:
            desired.setdefault("track", before["track"])

        desired["permissions"] = merge(
            (before or {}).get("permissions", {}), args.get("permissions", {})
        )
        desired["alert_actions"] = desired_actions(
            (before or {}).get("alert_actions", []),
            args.get("alert_actions", []),
            replace=args["state"] == "replaced",
        )
        return desired

    def _payload(self, request, before, desired):
        """Return changed native settings and the complete enabled action set.

        Args:
            request: The HTTPAPI request helper for explicit tracking settings.
            before: The current normalized configuration, or None.
            desired: The effective configuration after state handling.

        Returns:
            Native form fields that require changes. Disabled actions receive
            explicit zero flags and leave the enabled action list."""

        previous = flatten(before or {})
        fields = flatten(desired)

        if "track" not in self._task.args:
            fields.pop(TRACK_FIELD, None)
        elif before:
            previous[TRACK_FIELD] = stored_tracking(request, before)

        payload = {key: value for key, value in fields.items() if previous.get(key) != value}

        old_actions = action_payload((before or {}).get("alert_actions", []))
        new_actions = action_payload(desired["alert_actions"])
        for action in (before or {}).get("alert_actions", []):
            new_actions.setdefault("action." + action_name(action), "0")
        payload.update(
            {key: value for key, value in new_actions.items() if old_actions.get(key) != value}
        )
        old_names = sorted(action_name(item) for item in (before or {}).get("alert_actions", []))
        new_names = sorted(action_name(item) for item in desired["alert_actions"])
        if old_names != new_names:
            payload["actions"] = ",".join(new_names)
        return payload

    @staticmethod
    def _acl_changes(before, desired):
        """Compare role lists as sets and retain supplied empty lists."""

        previous = (before or {}).get("permissions", {})
        return {
            key: value
            for key, value in desired.get("permissions", {}).items()
            if (sorted(value) if isinstance(value, list) else value)
            != (sorted(previous.get(key, [])) if isinstance(value, list) else previous.get(key))
        }

    def _post(self, request, path, payload):
        """Write form data and record successful writes for partial failure messages."""

        request.create_update(path, payload, content_type=FORM_CONTENT_TYPE)
        self._written = True

    def _apply_permissions(self, request, path, owner, desired):
        """Write the effective ACL and retain omitted permission fields.

        Args:
            request: The HTTPAPI request helper.
            path: The canonical resource path before the permission change.
            owner: The current owner, or the owner used for creation.
            desired: The desired configuration with effective permissions.
        """

        acl = desired["permissions"]
        data = {
            "owner": acl.get("owner", owner),
            "sharing": acl.get("sharing", "user"),
            "app": desired["app_context"],
        }
        for key, native in (("read_roles", "perms.read"), ("write_roles", "perms.write")):
            if key in acl:
                data[native] = ",".join(acl[key])
        self._post(request, path + "/acl", data)

    def _apply(self, request, before, desired, payload, acl_changes):
        """Apply configuration, then permissions, and read the canonical resource.

        Args:
            request: The HTTPAPI request helper.
            before: The current configuration, or None for creation.
            desired: The effective configuration to verify after writing.
            payload: The changed native configuration fields.
            acl_changes: The permission differences that require an ACL write.

        Returns:
            The configuration read from Splunk after all writes.

        Raises:
            AnsibleActionFail: A request or verification fails. Successful writes
                remain in Splunk and appear in the failure message."""

        owner = before["permissions"]["owner"] if before else desired["permissions"]["owner"]
        path = (
            canonical_path(before)
            if before
            else resource_path(owner, desired["app_context"], desired["name"])
        )
        if payload or before is None:
            target = path if before else resource_path(owner, desired["app_context"])
            self._post(request, target, payload if before else {"name": desired["name"], **payload})

        if acl_changes:
            self._apply_permissions(request, path, owner, desired)

        after = self._select(request, desired["permissions"].get("owner", owner))
        if (
            after is None
            or self._payload(request, after, desired)
            or self._acl_changes(after, desired)
        ):
            self.fail_json(msg="Splunk did not apply the requested saved search configuration.")
        return after

    def _delete(self, request, before):
        """Remove one existing resource and verify deletion outside check mode."""

        if before and not self._task.check_mode:
            request.delete_by_path(canonical_path(before))
            self._written = True
            if self._select(request, before["permissions"]["owner"]):
                self.fail_json(msg="Splunk did not delete the saved search.")

        return before, None, before is not None

    def _validate_required(self, before, args):
        """Require the query for creation or replacement and an owner for creation."""

        if (before is None or args["state"] == "replaced") and not args.get("search"):
            self.fail_json(msg="Creation and replacement require search.")
        if before is None and not args.get("permissions", {}).get("owner"):
            self.fail_json(msg="Creation requires permissions.owner.")

    def _manage(self, request, args):
        """Resolve the target and execute the requested state with check mode support.

        Args:
            request: The HTTPAPI request helper.
            args: The validated module arguments.

        Returns:
            The before configuration, after configuration, and change flag.
            Check mode returns a prediction and sends only GET requests."""

        owner = args.get("lookup_owner")
        before = self._select(request, owner)
        if args["state"] == "deleted":
            return self._delete(request, before)

        # A previous run may have transferred the search to the requested owner.
        desired_owner = args.get("permissions", {}).get("owner")
        if before is None and owner and desired_owner and owner != desired_owner:
            before = self._select(request, desired_owner)

        self._validate_required(before, args)

        error = validate_actions(args.get("alert_actions", []))
        if error:
            self.fail_json(msg=error)

        desired = self._desired(before, args)
        error = validate(desired, args)
        if error:
            self.fail_json(msg=error)

        payload = self._payload(request, before, desired)
        acl_changes = self._acl_changes(before, desired)
        changed = before is None or bool(payload or acl_changes)
        if changed and not self._task.check_mode:
            desired = self._apply(request, before, desired, payload, acl_changes)
        elif not changed:
            desired = before
        return before, desired, changed

    def run(self, tmp=None, task_vars=None):
        """Validate arguments and return masked before and after configurations."""

        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        self._secrets = secrets(self._task.args)
        self._written = False
        if not check_argspec(self, result, DOCUMENTATION, remove_empty=False):
            result["msg"] = remove_values(str(result.get("msg")), self._secrets)
            return result

        args = clean(self._task.args)
        self._task.args = args
        for key in ("name", "app_context", "lookup_owner"):
            if key in args and (not args[key] or args[key] in ("-", "*")):
                self.fail_json(msg="Use a specific nonempty " + key + ".")
        if "owner" in args.get("permissions", {}) and args["permissions"]["owner"] in (
            "",
            "-",
            "*",
        ):
            self.fail_json(msg="Use a specific nonempty permissions.owner.")

        request = SplunkRequest(self, Connection(self._connection.socket_path))
        before, after, changed = self._manage(request, args)
        result.update(
            changed=changed, saved_search={"before": redact(before), "after": redact(after)}
        )
        if self._task.diff:
            result["diff"] = {"before": redact(before), "after": redact(after)}
        return result
