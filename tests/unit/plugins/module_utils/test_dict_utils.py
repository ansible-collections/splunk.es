# Copyright (c) 2026 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Test dictionary merging for shared CI validation."""

from copy import deepcopy

from ansible_collections.splunk.es.plugins.module_utils.dict_utils import dict_merge


def test_dict_merge_preserves_nested_inputs():
    """Merge nested values and remove duplicate entries without changing inputs."""
    base = {"settings": {"enabled": True}, "items": [{"name": "one"}]}
    other = {
        "settings": {"timeout": 30},
        "items": [{"name": "one"}, {"name": "two"}],
    }
    original_base = deepcopy(base)
    original_other = deepcopy(other)

    result = dict_merge(base, other)

    assert result == {
        "settings": {"enabled": True, "timeout": 30},
        "items": [{"name": "one"}, {"name": "two"}],
    }
    assert base == original_base
    assert other == original_other
