# Copyright 2026 Red Hat Inc.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Read dashboard views and translate Splunk XML to and from module definitions."""

import json

from fnmatch import fnmatchcase
from typing import Any, Optional
from urllib.parse import quote
from xml.dom import minidom
from xml.parsers.expat import ExpatError


def views_path(request, owner: str, app: str, name: Optional[str] = None) -> str:
    """Encode the owner, app, and optional dashboard ID as separate URL components."""

    base = "servicesNS/{}/{}".format(quote(owner, safe=""), quote(app, safe=""))

    return request.resource_path(base, "data/ui/views", name)


def _validate_identifiers(filters: dict) -> None:
    """Reject empty identifiers, namespace wildcards, and path separators."""

    for key in ("name", "app_context", "owner"):
        value = filters.get(key)
        if value is None:
            continue

        if not value.strip() or value in ("-", "*", ".", "..") or "/" in value or "\\" in value:
            raise ValueError(f"Use a specific {key} without path separators.")


def _matches_view(entry: dict, filters: dict, manage: bool) -> bool:
    """Check ownership before applying the optional query filters.

    Splunk can return a view that another app owns, even for an exact ID.
    Reject writes to these views and omit them from app-specific queries.
    """

    acl = entry["acl"]
    content = entry["content"]

    if filters.get("name") and entry["name"] != filters["name"]:
        return False

    if filters.get("app_context") and acl["app"] != filters["app_context"]:
        if manage:
            raise ValueError(
                f"Dashboard '{entry['name']}' belongs to app '{acl['app']}'. "
                f"The requested app is '{filters['app_context']}'."
            )
        return False

    if filters.get("owner") and acl["owner"] != filters["owner"]:
        return False

    if str(content.get("isDashboard")).lower() not in ("true", "1"):
        if manage:
            raise ValueError("The selected view is not a dashboard.")
        return False

    # A management task supplies the desired label. Only an information query filters by label.
    if manage:
        return True

    pattern = filters.get("name_pattern")
    if pattern is not None and not fnmatchcase(entry["name"], pattern):
        return False

    label = filters.get("label")

    return label is None or content.get("label") == label


def read_views(request, filters: dict, manage: bool = False) -> list[dict]:
    """Search all owners so that management tasks can detect duplicate dashboard IDs."""

    _validate_identifiers(filters)

    path = views_path(request, "-", filters.get("app_context") or "-", filters.get("name"))
    entries = request.get_resource_entries(path)

    return [entry for entry in entries if _matches_view(entry, filters, manage)]


def _parse_xml(xml: str) -> minidom.Element:
    """Parse the dashboard XML after checking for a document type declaration."""

    if "<!DOCTYPE" in xml:
        raise ValueError("Dashboard XML must not contain a document type declaration.")

    try:
        return minidom.parseString(xml).documentElement
    except ExpatError as error:
        raise ValueError(f"Invalid dashboard XML: {error}") from error


def _direct_child(root: minidom.Element, name: str) -> Optional[minidom.Element]:
    """Search direct children only. A panel can have its own label."""

    return next((node for node in root.childNodes if node.nodeName == name), None)


def _element_text(node: minidom.Element) -> str:
    """Combine text and CDATA sections in document order."""

    return "".join(
        part.data
        for part in node.childNodes
        if part.nodeType in (part.TEXT_NODE, part.CDATA_SECTION_NODE)
    )


def _set_element_text(root: minidom.Element, name: str, text: str, cdata: bool = False) -> None:
    """Replace one element's content and preserve its attributes and sibling elements."""

    document = root.ownerDocument
    element = _direct_child(root, name)

    if element is None:
        element = document.createElement(name)
        reference = root.firstChild if name == "label" else _direct_child(root, "definition")
        root.insertBefore(element, reference)

    while element.firstChild:
        element.removeChild(element.firstChild)

    if cdata:
        # Escape the closing delimiter in JSON so it cannot end the XML section early.
        element.appendChild(document.createCDATASection(text.replace("]]>", r"]]\u003e")))
    else:
        element.appendChild(document.createTextNode(text))


def _read_definition(xml: str) -> tuple[str, str]:
    """Extract Studio JSON and retain the original XML for SimpleXML and legacy views."""

    root = _parse_xml(xml)

    if root.tagName == "dashboard" and root.getAttribute("version") == "2":
        node = _direct_child(root, "definition")
        if node is None:
            raise ValueError("The Studio dashboard has no definition.")

        definition = _element_text(node)
        _studio_json(definition)
        return "dashboard_studio", definition

    if root.tagName in ("dashboard", "form"):
        return "simplexml", xml

    return "legacy", xml


def describe(entry: dict) -> dict:
    """Convert a Splunk view into the dashboard that both modules return.

    Splunk can return an empty string in a cleared role list. Remove that value
    and sort the remaining roles so that list order cannot trigger an update.
    """

    content = entry["content"]
    acl = entry["acl"]
    roles = acl.get("perms") or {}
    xml = content.get("eai:data")
    if not isinstance(xml, str) or not xml.strip():
        raise ValueError("Splunk did not return a dashboard definition.")

    kind, definition = _read_definition(xml)

    return {
        "name": entry["name"],
        "app_context": acl["app"],
        "owner": acl["owner"],
        "dashboard_type": kind,
        "label": content.get("label"),
        "definition": definition,
        "permissions": {
            "sharing": acl["sharing"],
            "read_roles": sorted(set(roles.get("read") or []) - {""}),
            "write_roles": sorted(set(roles.get("write") or []) - {""}),
        },
        "updated": entry.get("updated"),
        "disabled": str(content.get("disabled")).lower() in ("1", "true"),
    }


def _render_simplexml(source: str, label: Optional[str], fallback_label: str) -> tuple[dict, str]:
    """Keep the original SimpleXML text unless the dashboard needs a different title."""

    root = _parse_xml(source)

    if root.tagName not in ("dashboard", "form") or root.getAttribute("version") == "2":
        raise ValueError("Supply a SimpleXML dashboard or form, or use JSON for Studio.")

    if root.getAttribute("isDashboard").lower() in ("false", "0"):
        raise ValueError("The definition must identify a dashboard.")

    label_node = _direct_child(root, "label")
    embedded_label = _element_text(label_node) if label_node else None
    title = label or embedded_label or fallback_label

    if title != embedded_label:
        _set_element_text(root, "label", title)
        source = root.toxml()

    fields = {"dashboard_type": "simplexml", "label": title, "definition": source}

    return fields, source


def _reject_json_constant(value: str) -> None:
    """Reject NaN and infinities that the Python JSON decoder accepts by default."""

    raise ValueError(f"JSON does not permit {value}.")


def _studio_json(source: Any) -> dict:
    """Validate Studio JSON and copy the object before changing its title."""

    if isinstance(source, str):
        try:
            source = json.loads(source, parse_constant=_reject_json_constant)
        except ValueError as error:
            raise ValueError(f"Invalid Studio JSON: {error}") from error

    if not isinstance(source, dict) or not isinstance(source.get("layout"), dict):
        raise ValueError("A Studio definition must be a JSON object with a layout dictionary.")

    for key in ("title", "description"):
        if key in source and not isinstance(source[key], str):
            raise ValueError(f"The Studio {key} must be a string.")

    return dict(source)


def _render_studio(
    source: Any, label: Optional[str], fallback_label: str, xml: Optional[str]
) -> tuple[dict, str]:
    """Set the same title in the Studio JSON and the Splunk XML document.

    Splunk stores the theme and visibility settings outside the JSON definition.
    Update the existing XML document to preserve those settings.
    """

    data = _studio_json(source)
    title = label or data.get("title") or fallback_label
    data["title"] = title

    try:
        definition = json.dumps(data, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ValueError(f"Invalid Studio JSON: {error}") from error

    root = _parse_xml(xml or '<dashboard version="2"/>')
    _set_element_text(root, "label", title)

    if "description" in data or not xml:
        _set_element_text(root, "description", data.get("description") or "")

    _set_element_text(root, "definition", definition, cdata=True)
    fields = {"dashboard_type": "dashboard_studio", "label": title, "definition": definition}

    return fields, root.toxml()


def render_definition(params: dict, before: Optional[dict], xml: Optional[str]) -> tuple[dict, str]:
    """Return the fields for comparison and the XML for the Splunk API.

    Reuse the stored definition for a title change. An explicit label overrides
    the title in the source. If both are absent, use the current title or the ID.
    """

    source = params.get("definition")
    if source is None and before:
        source = before["definition"]

    if source is None:
        raise ValueError("Creation requires a dashboard definition.")

    label = params.get("label")
    if label is not None and not label.strip():
        raise ValueError("The dashboard label must not be empty.")

    fallback_label = (before or {}).get("label") or params["name"]

    if isinstance(source, str) and source.lstrip().startswith("<"):
        fields, rendered_xml = _render_simplexml(source, label, fallback_label)
    else:
        fields, rendered_xml = _render_studio(source, label, fallback_label, xml)

    kind = fields["dashboard_type"]
    if params.get("dashboard_type") and params["dashboard_type"] != kind:
        raise ValueError("The definition does not match dashboard_type.")

    if before and kind != before["dashboard_type"]:
        raise ValueError("The definition cannot change the existing dashboard type.")

    return fields, rendered_xml


def _xml_key(node: minidom.Element) -> tuple:
    """Ignore XML indentation and attribute order. Preserve panel order and query text."""

    children = []

    for child in node.childNodes:
        if child.nodeType == child.ELEMENT_NODE:
            children.append(_xml_key(child))
        elif child.nodeType in (child.TEXT_NODE, child.CDATA_SECTION_NODE):
            if child.data.strip() or len(node.childNodes) == 1:
                children.append(child.data)

    return node.tagName, sorted(node.attributes.items()), children


def _json_key(definition: str) -> str:
    """Sort object keys and preserve the distinction between JSON booleans and numbers."""

    return json.dumps(json.loads(definition), sort_keys=True)


def content_changed(current: Optional[dict], desired: dict) -> bool:
    """Compare the title and definition independently of permissions and timestamps."""

    if current is None:
        return True

    if (
        current["label"] != desired["label"]
        or current["dashboard_type"] != desired["dashboard_type"]
    ):
        return True

    stored = current["definition"]
    requested = desired["definition"]

    if stored == requested:
        return False

    if desired["dashboard_type"] == "dashboard_studio":
        return _json_key(stored) != _json_key(requested)

    return _xml_key(_parse_xml(stored)) != _xml_key(_parse_xml(requested))
