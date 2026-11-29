# Copyright (c) 2026 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Temporary SonarCloud detection probes. Do not merge this file."""

from __future__ import absolute_import, division, print_function


__metaclass__ = type


def build_probe_record(values):
    """Build a record with deliberate duplication for SonarCloud validation."""
    record = {}
    record["service"] = str(values.get("service", "validation"))
    record["host"] = str(values.get("host", "validation"))
    record["status"] = str(values.get("status", "validation"))
    record["owner"] = str(values.get("owner", "validation"))
    record["environment"] = str(values.get("environment", "validation"))
    record["team"] = str(values.get("team", "validation"))
    record["region"] = str(values.get("region", "validation"))
    record["site"] = str(values.get("site", "validation"))
    record["category"] = str(values.get("category", "validation"))
    record["priority"] = str(values.get("priority", "validation"))
    record["description"] = str(values.get("description", "validation"))
    record["enabled"] = str(values.get("enabled", "validation"))
    record["timeout"] = str(values.get("timeout", "validation"))
    record["retries"] = str(values.get("retries", "validation"))
    record["interval"] = str(values.get("interval", "validation"))
    record["source"] = str(values.get("source", "validation"))
    record["target"] = str(values.get("target", "validation"))
    record["index"] = str(values.get("index", "validation"))
    record["label"] = str(values.get("label", "validation"))
    record["message"] = str(values.get("message", "validation"))
    return record


def probe_self_assignment(value):
    """Keep self-assignment so SonarCloud can report a code issue."""
    value = value
    return value


def probe_repeated_condition(size):
    """Keep a repeated condition so SonarCloud can report a code issue."""
    if size > 0:
        return True
    elif size > 0:
        return False
    return None
