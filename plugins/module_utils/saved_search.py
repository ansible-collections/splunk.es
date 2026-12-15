# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Map saved search settings and read complete native resource listings."""

import copy
import fnmatch
import re

from urllib.parse import quote


ACTION_PREFIX = "action."
TRACK_FIELD = "alert.track"
INVALID_LISTING = "Splunk did not return a valid saved search listing."
INCOMPLETE_LISTING = "Splunk returned an incomplete saved search listing."


FIELDS = {
    "search": "search",
    "description": "description",
    "disabled": "disabled",
    "schedule.cron_schedule": "cron_schedule",
    "schedule.is_scheduled": "is_scheduled",
    "schedule.run_on_startup": "run_on_startup",
    "dispatch.earliest_time": "dispatch.earliest_time",
    "dispatch.latest_time": "dispatch.latest_time",
    "dispatch.time_format": "dispatch.time_format",
    "alert_condition.alert_type": "alert_type",
    "alert_condition.alert_threshold": "alert_threshold",
    "alert_condition.alert_comparator": "alert_comparator",
    "alert_condition.condition": "alert_condition",
    "track": TRACK_FIELD,
    "throttle.enabled": "alert.suppress",
    "throttle.period": "alert.suppress.period",
    "throttle.fields": "alert.suppress.fields",
}
ENUM_FIELDS = {"alert_condition.alert_type", "alert_condition.alert_comparator"}
DEFAULTS = {
    "description": "",
    "disabled": False,
    "schedule": {"cron_schedule": "", "is_scheduled": False, "run_on_startup": False},
    "dispatch": {"earliest_time": "", "latest_time": "", "time_format": "%FT%T.%Q%:z"},
    "alert_condition": {
        "alert_type": "always",
        "alert_threshold": "0",
        "alert_comparator": "greater_than",
        "condition": "",
    },
    "trigger_mode": "once",
    "throttle": {"enabled": False, "period": "", "fields": []},
}
BOOL_FIELDS = {
    "disabled",
    "schedule.is_scheduled",
    "schedule.run_on_startup",
    "track",
    "throttle.enabled",
}
ACTION_FIELDS = {
    "email": {
        "to": "to",
        "subject": "subject",
        "message": "message.alert",
        "report_message": "message.report",
        "include_results": "sendresults",
    },
    "webhook": {"url": "param.url"},
    "script": {"filename": "filename"},
}

ACTION_DEFAULTS = {
    "email": {
        "to": [],
        "subject": "Splunk Alert: $name$",
        "message": "The alert condition for '$name$' was triggered.",
        "report_message": "The scheduled report '$name$' has run.",
        "include_results": False,
    },
}


def clean(value):
    """Remove null schema values while retaining explicit empty and false values."""

    if isinstance(value, dict):
        return {key: clean(item) for key, item in value.items() if item is not None}

    if isinstance(value, list):
        return [clean(item) for item in value]

    return value


def merge(base, updates):
    """Return a recursive copy with the supplied settings applied."""

    result = copy.deepcopy(base)

    for key, value in updates.items():
        if isinstance(value, dict):
            result[key] = merge(result.get(key, {}), value)
        else:
            result[key] = copy.deepcopy(value)

    return result


def boolean(value):
    """Convert native boolean forms to a Python boolean."""

    return str(value).lower() in ("1", "true", "yes")


def field_value(config, field):
    """Read a dotted field path or return None when a parent is absent."""

    for part in field.split("."):
        if not isinstance(config, dict):
            return None

        config = config.get(part)

    return config


def scalar_value(value):
    """Encode scalar form values and preserve explicit boolean zero values."""

    if isinstance(value, bool):
        return "1" if value else "0"

    return str(value)


def form_value(value):
    """Encode native scalars and sorted recipient or suppression field lists."""

    if isinstance(value, list):
        return ",".join(sorted(value))

    return scalar_value(value)


def flatten(config):
    """Convert supported configuration fields to native form values."""

    result = {}

    for field, native in FIELDS.items():
        value = field_value(config, field)
        if value is None:
            continue

        if field in ENUM_FIELDS:
            value = value.replace("_", " ")

        result[native] = form_value(value)

    if "trigger_mode" in config:
        result["alert.digest_mode"] = "1" if config["trigger_mode"] == "once" else "0"

    return result


def action_name(action):
    """Return the native name of a built-in or custom action."""

    return action.get("name", "") if action["type"] == "custom" else action["type"]


def desired_actions(before, updates, replace):
    """Build the enabled action list with the supported replacement behavior.

    Args:
        before: The current enabled actions.
        updates: The supplied action settings.
        replace: Whether to reset built-in settings and disable omitted actions.

    Returns:
        Independent action configurations sorted by native name. Custom action
        parameters merge in both states because installed actions define defaults.
    """

    existing = {action_name(item): item for item in before}
    result = {} if replace else copy.deepcopy(existing)

    for action in updates:
        name = action_name(action)
        if not action.get("enabled", True):
            result.pop(name, None)
            continue

        base = (
            existing.get(name, {})
            if not replace or action["type"] == "custom"
            else ACTION_DEFAULTS.get(action["type"], {})
        )
        result[name] = merge(base, {**action, "enabled": True})

    return sorted(result.values(), key=action_name)


def action_payload(actions):
    """Map action settings to native fields without changing omitted parameters."""

    result = {}

    for action in actions:
        name = action_name(action)
        prefix = ACTION_PREFIX + name + "."
        result[ACTION_PREFIX + name] = scalar_value(action.get("enabled", True))

        for key, native in ACTION_FIELDS.get(action["type"], {}).items():
            if key in action:
                result[prefix + native] = form_value(action[key])

        result.update(
            {
                prefix + key: scalar_value(value)
                for key, value in action.get("parameters", {}).items()
            }
        )

    return result


def normalized_field(field, value):
    """Convert one native field to its public type and enum spelling."""

    if field in BOOL_FIELDS:
        return boolean(value)
    if field == "throttle.fields":
        return split_values(value)
    if field in ENUM_FIELDS:
        return str(value).replace(" ", "_")

    return str(value)


def normalize(entry):
    """Convert a native entry to the public configuration and ACL schema.

    Args:
        entry: A native saved search entry with content and ACL metadata.

    Returns:
        Supported fields with normalized booleans, sorted role lists, and enabled
        actions. Unknown native settings remain outside the public projection.
    """

    content = entry["content"]
    acl = entry.get("acl") or content.get("eai:acl") or {}
    result = copy.deepcopy(DEFAULTS)
    result.update(name=entry["name"], app_context=acl.get("app"))

    for field, native in FIELDS.items():
        if native not in content:
            continue

        value = normalized_field(field, content[native])
        group, _separator, key = field.partition(".")
        if key:
            result[group][key] = value
        else:
            result[group] = value

    result["trigger_mode"] = (
        "once" if boolean(content.get("alert.digest_mode", "1")) else "per_result"
    )
    perms = acl.get("perms") or {}
    result["permissions"] = {
        "owner": acl.get("owner"),
        "sharing": acl.get("sharing", "user"),
        "read_roles": split_values(perms.get("read", [])),
        "write_roles": split_values(perms.get("write", [])),
    }
    result["alert_actions"] = normalize_actions(content)
    result["next_scheduled_time"] = content.get("next_scheduled_time")
    return result


def split_values(value):
    """Return a sorted list from a native list or comma-separated string."""

    if value is None:
        return []

    items = value if isinstance(value, list) else str(value).split(",")
    return sorted(str(item).strip() for item in items if item is not None and str(item).strip())


def normalized_action_field(key, value):
    """Convert native recipient lists and result inclusion flags to public types."""

    if key == "include_results":
        return boolean(value)
    if key == "to":
        return split_values(value)

    return value


def normalize_action(content, name):
    """Read one enabled action and preserve installed custom action metadata."""

    kind = name if name in ACTION_FIELDS else "custom"
    action = {"type": kind, "enabled": True}
    prefix = ACTION_PREFIX + name + "."
    if kind == "custom":
        action.update(
            name=name,
            parameters={
                key.removeprefix(prefix): value
                for key, value in content.items()
                if key.startswith(prefix)
            },
        )
        return action

    for key, native in ACTION_FIELDS[kind].items():
        if prefix + native in content:
            action[key] = normalized_action_field(key, content[prefix + native])

    return action


def normalize_actions(content):
    """Read enabled actions and their supported configuration fields."""

    names = set(split_values(content.get("actions", "")))
    names.update(
        key.removeprefix(ACTION_PREFIX)
        for key, value in content.items()
        if key.startswith(ACTION_PREFIX) and key.count(".") == 1 and boolean(value)
    )
    return [normalize_action(content, name) for name in sorted(names)]


def resource_path(owner, app, name=None, endpoint="saved/searches"):
    """Encode namespace components and an optional resource name as path segments."""

    path = "servicesNS/{}/{}/{}".format(quote(owner, safe=""), quote(app, safe=""), endpoint)
    return path if name is None else path + "/" + quote(name, safe="")


def canonical_path(config, endpoint="saved/searches"):
    """Build the REST path from the resource sharing scope.

    Shared searches use the nobody namespace even when a named user owns them.
    User paths can create private overrides for existing shared searches.

    Args:
        config: The existing normalized saved search configuration.
        endpoint: The REST endpoint for the search or its configuration.

    Returns:
        The path of the existing private or shared resource.
    """

    acl = config["permissions"]
    owner = "nobody" if acl["sharing"] in ("app", "global") else acl["owner"]
    return resource_path(owner, config["app_context"], config["name"], endpoint)


def stored_tracking(request, config):
    """Read the configured tracking mode for an explicit tracking change.

    The saved search endpoint can return false for both auto and disabled
    tracking. Read only the tracking field from the same configuration stanza.
    """

    path = canonical_path(config, "configs/conf-savedsearches")
    response = request.get_by_path(path, {"f": TRACK_FIELD})
    entries, total = listing_page(request, response, 0)

    if len(entries) != 1 or total != 1:
        request.module.fail_json(msg="Splunk did not return one saved search configuration.")

    value = str(entries[0]["content"].get(TRACK_FIELD)).lower()
    if value == "auto":
        return value

    if value not in ("0", "1", "true", "false"):
        request.module.fail_json(msg="Splunk did not return the saved search tracking setting.")

    return scalar_value(boolean(value))


def listing_page(request, response, offset):
    """Check page structure and the reported total before reading search entries."""

    page = response.get("entry") if isinstance(response, dict) else None
    if not isinstance(page, list) or any(
        not isinstance(entry, dict) or not isinstance(entry.get("content"), dict) for entry in page
    ):
        request.module.fail_json(msg=INVALID_LISTING)

    try:
        total = int(response.get("paging", {}).get("total", offset + len(page)))
    except (AttributeError, TypeError, ValueError):
        request.module.fail_json(msg=INVALID_LISTING)

    if not page and offset < total:
        request.module.fail_json(msg=INCOMPLETE_LISTING)

    return page, total


def list_searches(request, filters):
    """Read all pages and apply exact ACL filters and shell name patterns.

    Args:
        request: The collection request helper.
        filters: Optional exact name, app, owner, and shell pattern filters.

    Returns:
        Native entries that satisfy every supplied filter.

    Raises:
        AnsibleActionFail: Splunk returns an incomplete or malformed page.
    """

    entries = []
    offset = 0

    while True:
        params = {"count": 100, "offset": offset}
        for field, native in (("name", "name"), ("app_context", "eai:acl.app")):
            if filters.get(field):
                value = filters[field].replace("\\", "\\\\").replace('"', '\\"')
                params["search"] = native + '="' + value + '"'
                break

        response = request.get_by_path(
            resource_path("-", filters.get("app_context") or "-"), params
        )
        page, total = listing_page(request, response, offset)
        for entry in page:
            name = entry.get("name")
            if not isinstance(name, str) or not name.strip():
                request.module.fail_json(msg=INVALID_LISTING)
            entries.append(entry)

        if len(entries) >= total:
            break

        offset += len(page)

    return [entry for entry in entries if matches(normalize(entry), filters)]


def matches(config, filters):
    """Apply exact name, app, and owner filters plus a case-sensitive shell pattern."""

    for key in ("name", "app_context", "owner"):
        actual = config["permissions"]["owner"] if key == "owner" else config[key]
        if filters.get(key) is not None and actual != filters[key]:
            return False

    return fnmatch.fnmatchcase(config["name"], filters.get("name_pattern") or "*")


def validate_action(action):
    """Check the fields and parameters of one action from the task."""

    name = action_name(action)
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        return "Use a unique valid name for each alert action."
    if action["type"] == "custom" and name in ACTION_FIELDS:
        return "Use the built-in type for email, webhook, and script actions."

    allowed = {"type", "enabled", *ACTION_FIELDS.get(action["type"], {})}
    if action["type"] == "custom":
        allowed.update(("name", "parameters"))
    if set(action) - allowed:
        return "The action contains fields for a different action type."
    if any(
        not isinstance(value, (str, int, float, bool))
        for value in action.get("parameters", {}).values()
    ):
        return "Custom action parameters must contain scalar values."

    return ""


def validate_throttle(config):
    """Require a period and identity fields for enabled per-result suppression."""

    throttle = config.get("throttle", {})
    if not throttle.get("enabled"):
        return ""
    if not throttle.get("period"):
        return "Alert suppression requires throttle.period."
    if config.get("trigger_mode") == "per_result" and not throttle.get("fields"):
        return "Per-result suppression requires throttle.fields."

    return ""


def validate_actions(actions):
    """Reject invalid task input before the merge can hide duplicate actions."""

    seen = set()

    for action in actions:
        error = validate_action(action)
        if error:
            return error

        name = action_name(action)
        if name in seen:
            return "Use a unique valid name for each alert action."

        seen.add(name)

    return ""


def validate(config, updates):
    """Check dependent settings after the merge and skip untouched actions."""

    schedule = config.get("schedule", {})
    if "schedule" in updates and schedule.get("is_scheduled"):
        if not (schedule.get("cron_schedule") or "").strip():
            return "Scheduled searches require schedule.cron_schedule."

    condition = config.get("alert_condition", {})
    if condition.get("alert_type") == "custom" and not condition.get("condition"):
        return "A custom alert type requires alert_condition.condition."

    supplied = {action_name(action) for action in updates.get("alert_actions", [])}
    required_fields = {"email": "to", "webhook": "url", "script": "filename"}

    for action in config.get("alert_actions", []):
        name = action_name(action)
        required = required_fields.get(name)
        if name in supplied and required and not action.get(required):
            return "The {} action requires {}.".format(name, required)

    return validate_throttle(config)


def redact(config):
    """Mask webhook URLs and custom action parameters in public results."""

    result = copy.deepcopy(config)
    if not result:
        return result

    for action in result.get("alert_actions", []):
        if "url" in action:
            action["url"] = "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER"
        if "parameters" in action:
            action["parameters"] = dict.fromkeys(
                action["parameters"], "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER"
            )

    return result


def sensitive_scalars(value):
    """Collect scalar strings from nested unvalidated sensitive values."""

    if isinstance(value, dict):
        value = list(value.values())
    if not isinstance(value, list):
        return {str(value)} if value is not None and str(value) else set()

    result = set()
    for item in value:
        result.update(sensitive_scalars(item))

    return result


def secrets(config):
    """Collect known sensitive values before argument validation without raising."""

    actions = config.get("alert_actions") if isinstance(config, dict) else None
    if isinstance(actions, dict):
        actions = [actions]
    if not isinstance(actions, list):
        return set()

    result = set()
    for action in actions:
        if not isinstance(action, dict):
            continue

        result.update(sensitive_scalars(action.get("url")))
        result.update(sensitive_scalars(action.get("parameters", {})))

    return result
