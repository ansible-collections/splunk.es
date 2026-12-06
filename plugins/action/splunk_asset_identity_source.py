# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""Manage one asset or identity source registration."""

from typing import Any, Optional

from ansible.errors import AnsibleActionFail
from ansible.module_utils.connection import Connection
from ansible.plugins.action import ActionBase
from ansible.utils.display import Display

from ansible_collections.splunk.es.plugins.module_utils.asset_identity import (
    AssetIdentityError,
    action_context,
    base_path,
    fail,
    identifier,
    validate_options,
)
from ansible_collections.splunk.es.plugins.module_utils.asset_identity_source import (
    RESOURCE,
    read_sources,
    validate_backing,
)
from ansible_collections.splunk.es.plugins.module_utils.splunk import SplunkRequest, check_argspec

from ansible_collections.splunk.es.plugins.modules.splunk_asset_identity_source import DOCUMENTATION

display = Display()


class ActionModule(ActionBase):
    """Manage one asset or identity source registration."""

    def fail_json(self, msg: str) -> None:
        """Raise a domain error for a failed REST request.

        Args:
            msg: The failure message from the request helper.
        """

        fail(msg)

    def run(
        self,
        tmp: Optional[str] = None,
        task_vars: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Run the action and preserve supplied arguments for task retries.

        Args:
            tmp: The temporary directory supplied by Ansible.
            task_vars: The variables available to the task.

        Returns:
            The action result, including validation or resource state.

        Raises:
            AnsibleActionFail: A resource operation raised a domain error.
        """

        with action_context(self._task, AnsibleActionFail):
            return self._execute(tmp, task_vars)

    def _execute(
        self,
        tmp: Optional[str],
        task_vars: Optional[dict[str, Any]],
    ) -> dict[str, Any]:
        """Validate task options and manage one asset or identity source registration.

        Args:
            tmp: The temporary directory supplied by Ansible.
            task_vars: The variables available to the task.

        Returns:
            The combined Ansible result and source operation result.
        """

        self._supports_check_mode = True
        result = super().run(tmp, task_vars)
        result["changed"] = False

        if not check_argspec(
            self,
            result,
            DOCUMENTATION,
            remove_empty=False,
        ):
            return result

        params = self._task.args
        validate_options(params)
        self._validate_source_options(params)

        display.vvv(
            "splunk_asset_identity_source: "
            f"lookup_type={params['lookup_type']}, name={params['name']}, "
            f"state={params['state']}, check_mode={self._task.check_mode}"
        )

        connection = Connection(self._connection.socket_path)
        request = SplunkRequest(
            action_module=self,
            connection=connection,
        )

        source_result = self._manage_source(
            request=request,
            base=base_path(params),
            params=params,
            check_mode=self._task.check_mode,
        )
        result.update(source_result)

        display.vvv(
            "splunk_asset_identity_source: "
            f"changed={result['changed']}, failed={result.get('failed', False)}"
        )

        return result

    def _validate_source_options(self, params: dict[str, Any]) -> None:
        """Reject ambiguous backing object configuration before native operations."""

        if params.get("rank_before") and params.get("rank_after"):
            fail("Use rank_before or rank_after, not both.")

        if params.get("field_exclusions") is not None:
            params["field_exclusions"] = sorted(set(params["field_exclusions"]))

    def _configure_source(
        self, request: Any, base: str, params: dict[str, Any], before: Optional[dict[str, Any]]
    ) -> None:
        """Create or update source registration and its enabled state.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            params: The validated source options and operation progress.
            before: The existing source settings, or None for source creation.
        """

        name = params["name"]
        lookup = params.get("lookup") or (before["lookup"] if before else params["lookup"])
        if not request.get_resource(request.resource_path(base, "data/transforms/lookups", lookup)):
            fail("The lookup definition must exist before source registration.")

        data = self._source_payload(params, before or {}, lookup)
        self._adapt_source_flags(request, base, data)
        endpoint = request.resource_path(base, RESOURCE, name) if before else base + "/" + RESOURCE
        if not before:
            data["name"] = name

        request.create_update(
            endpoint,
            data=data,
            json_payload=False,
            content_type="application/x-www-form-urlencoded",
        )

        enabled = self._supplied(params, "enabled", before["enabled"] if before else False)

        request.create_update(
            request.resource_path(base, RESOURCE, name) + ("/enable" if enabled else "/disable"),
            data={},
            json_payload=False,
            content_type="application/x-www-form-urlencoded",
        )

    def _source_operation(
        self, request: Any, base: str, params: dict[str, Any], check_mode: bool
    ) -> dict[str, Any]:
        """Apply source state and relative precedence without replacing unrelated settings."""

        identifier(params["name"])
        existing = request.get_resource(request.resource_path(base, RESOURCE, params["name"]))
        if existing and existing["content"]["target"] != params["lookup_type"]:
            fail("The source name is already registered for another entity type.")

        sources = read_sources(request, base, params["lookup_type"])
        before = next((item for item in sources if item["name"] == params["name"]), None)
        if params["state"] == "absent":
            if before and (not check_mode):
                params["_mutation_attempted"] = True

                request.delete_by_path(request.resource_path(base, RESOURCE, params["name"]))
                params["_completed_steps"].append("source_removed")

            return {"changed": before is not None, "before": before, "after": None}

        return self._ensure_present(request, base, params, before, sources, check_mode)

    def _ensure_present(
        self,
        request: Any,
        base: str,
        params: dict[str, Any],
        before: Optional[dict[str, Any]],
        sources: list[dict[str, Any]],
        check_mode: bool,
    ) -> dict[str, Any]:
        """Plan source settings and relative precedence before writes.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            params: The validated source options and operation progress.
            before: The existing source settings, or None for source creation.
            sources: All sources of the selected entity type in precedence order.
            check_mode: Whether to predict the change without writing.

        Returns:
            The previous and resulting source settings and change status.
        """

        self._validate_creation(request, base, params, before)

        desired = self._source_changes(params)
        changed = self._source_changed(before, desired)
        self._validate_existing_source(before, params)

        order = [item["name"] for item in sources]
        if params["name"] not in order:
            order.append(params["name"])

        desired_order = self._relative_order(
            order, params["name"], params.get("rank_before"), params.get("rank_after")
        )
        changed = changed or order != desired_order
        if check_mode:
            return {"changed": changed, "before": before, "after": {**(before or {}), **desired}}

        self._write_source_changes(request, base, params, before, changed, order, desired_order)
        after = next(
            (
                item
                for item in read_sources(request, base, params["lookup_type"])
                if item["name"] == params["name"]
            )
        )

        return {"changed": changed, "before": before, "after": after}

    def _supplied(self, params: dict[str, Any], key: str, default: Any) -> Any:
        """Distinguish an omitted option from an explicit clearing value."""

        return default if params.get(key) is None else params[key]

    def _source_payload(
        self, params: dict[str, Any], before: dict[str, Any], lookup: str
    ) -> dict[str, Any]:
        """Build required registration fields and supplied optional settings."""

        data = {
            "category": self._supplied(params, "category", before.get("category", params["name"])),
            "description": self._supplied(params, "description", before.get("description", "")),
            "target": params["lookup_type"],
            "url": "lookup://" + lookup,
        }
        if params.get("field_exclusions") is not None:
            data["denylist_fields"] = ",".join(params["field_exclusions"])

        if params.get("exclude_from_replication") is not None:
            data["denylist"] = str(params["exclude_from_replication"]).lower()

        return data

    def _apply_order(
        self, request: Any, base: str, entity: str, before: list[str], after: list[str]
    ) -> None:
        """Apply a revised source order without changing unrelated settings.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            entity: The asset or identity entity type.
            before: The complete source order before planning.
            after: The complete desired source order.
        """

        if before == after:
            return

        sources = {item["name"]: item for item in read_sources(request, base, entity)}

        for rank, name in enumerate(after, 1):
            current = sources[name]
            if current["rank"] == rank:
                continue

            data = self._source_payload(
                {"name": name, "lookup_type": entity}, current, current["lookup"]
            )
            data["rank"] = rank

            request.create_update(
                request.resource_path(base, RESOURCE, name),
                data=data,
                json_payload=False,
                content_type="application/x-www-form-urlencoded",
            )

    def _source_changes(self, params: dict[str, Any]) -> dict[str, Any]:
        """Return only supplied public source configuration values."""

        options = (
            "lookup",
            "description",
            "category",
            "enabled",
            "field_exclusions",
            "exclude_from_replication",
        )

        return {key: params[key] for key in options if params.get(key) is not None}

    def _source_changed(self, before: Optional[dict[str, Any]], desired: dict[str, Any]) -> bool:
        """Compare supplied values without replacing omitted configuration."""

        if before is None:
            return True

        return any((before.get(key) != value for key, value in desired.items()))

    def _validate_existing_source(
        self, before: Optional[dict[str, Any]], params: dict[str, Any]
    ) -> None:
        """Prevent implicit replacement of a source's backing resource."""

        if before is None:
            return

        for key in ("lookup",):
            if params.get(key) not in (None, before.get(key)):
                fail("Changing a source backing resource requires a new source.")

    def _validate_creation(
        self, request: Any, base: str, params: dict[str, Any], before: Optional[dict[str, Any]]
    ) -> None:
        """Validate new managed or attached resources even during check mode."""

        if before is not None:
            return

        if params.get("lookup"):
            definition = request.get_resource(
                request.resource_path(base, "data/transforms/lookups", params["lookup"])
            )
            if definition is None:
                fail("The attached lookup definition does not exist.")

            validate_backing({"lookup": params["lookup"], **definition["content"]})
        else:
            fail(
                "Creating a source requires lookup. Create the table with splunk_lookup_table first."
            )

    def _adapt_source_flags(self, request: Any, base: str, data: dict[str, Any]) -> None:
        """Select documented source flag aliases from the installed modular input schema."""

        if not {"denylist", "denylist_fields"} & set(data):
            return

        schema = request.get_resource(base + "/data/modular-inputs/identity_manager")
        if not schema:
            fail("The identity_manager modular input schema is unavailable.")

        arguments = schema["content"]["endpoint"]["args"]

        for current, legacy in (("denylist", "blacklist"), ("denylist_fields", "blacklist_fields")):
            if current not in data:
                continue

            if current in arguments:
                continue

            if legacy not in arguments:
                fail("The installed identity_manager does not support the requested source flag.")

            data[legacy] = data.pop(current)

    def _manage_source(
        self, request: Any, base: str, params: dict[str, Any], check_mode: bool
    ) -> dict[str, Any]:
        """Apply source state and report completed configuration steps.

        Retain created resources for inspection after an interrupted write.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            params: The validated source options, updated with operation progress.
            check_mode: Whether to predict the change without writing.

        Returns:
            The source result with completed steps and any observed or uncertain failure state.
        """

        params["_completed_steps"] = []

        try:
            result = self._source_operation(request, base, params, check_mode)
        except AssetIdentityError as error:
            if not params.get("_mutation_attempted"):
                raise

            result = {"failed": True, "changed": True, "msg": str(error), "may_have_changed": True}

            try:
                result["remaining_sources"] = [
                    item
                    for item in read_sources(request, base, params["lookup_type"])
                    if item["name"] == params["name"]
                ]
            except AssetIdentityError:
                result["outcome"] = "unknown"

        result["completed_steps"] = params["_completed_steps"]

        return result

    def _write_source_changes(
        self,
        request: Any,
        base: str,
        params: dict[str, Any],
        before: Optional[dict[str, Any]],
        changed: bool,
        order: list[str],
        desired_order: list[str],
    ) -> None:
        """Apply planned source changes and record completed configuration steps.

        Args:
            request: The Splunk request helper.
            base: The concrete servicesNS namespace.
            params: The validated source options and operation progress.
            before: The existing source settings, or None for source creation.
            changed: Whether the planned source operation requires a change.
            order: The complete source order before planning.
            desired_order: The complete desired source order.
        """

        if changed:
            params["_mutation_attempted"] = True
            self._configure_source(request, base, params, before)
            params["_completed_steps"].append("source_configured")

        self._apply_order(request, base, params["lookup_type"], order, desired_order)

        if order != desired_order:
            params["_completed_steps"].append("precedence_updated")

    def _relative_order(
        self, order: list[str], name: str, before: Optional[str] = None, after: Optional[str] = None
    ) -> list[str]:
        """Move one source only when its requested precedence relation is unmet.

        Keep a satisfied relation without requiring adjacent sources.

        Args:
            order: The complete source order for one entity type.
            name: The source to position.
            before: An optional source that must follow the managed source.
            after: An optional source that must precede the managed source.

        Returns:
            The existing or revised source order.
        """

        if before is not None and after is not None:
            fail("Use rank_before or rank_after, not both.")

        anchor = before or after
        if not anchor:
            return order

        if anchor == name or anchor not in order:
            fail("The precedence reference must identify another source of the same lookup type.")

        difference = order.index(name) - order.index(anchor)
        if (difference < 0) == bool(before):
            return order

        result = [item for item in order if item != name]
        result.insert(result.index(anchor) + bool(after), name)

        return result
