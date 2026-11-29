# Copyright (c) 2026 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Run the temporary probes without preventing SonarCloud analysis."""

from ansible_collections.splunk.es.plugins.module_utils import (
    sonar_probe_duplicate,
    sonar_probe_primary,
)


def test_duplicate_records_match():
    values = {"service": "validation", "host": "localhost"}
    original = values.copy()

    primary = sonar_probe_primary.build_probe_record(values)
    duplicate = sonar_probe_duplicate.build_probe_record(values)

    assert primary == duplicate
    assert primary["service"] == "validation"
    assert primary["host"] == "localhost"
    assert len(primary) == 20
    assert values == original


def test_issue_probes_execute():
    assert sonar_probe_primary.probe_self_assignment("validation") == "validation"
    assert sonar_probe_primary.probe_repeated_condition(1) is True
    assert sonar_probe_primary.probe_repeated_condition(0) is None
