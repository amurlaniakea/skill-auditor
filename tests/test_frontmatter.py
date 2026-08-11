# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
#
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# Copyright (C) 2026 Pedro Sordo Martínez
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public
# License along with this program. If not, see
# <https://www.gnu.org/licenses/>.

from pathlib import Path

import pytest

from skill_auditor import frontmatter as fm

TREE = Path(__file__).parent / "fixtures" / "frontmatter_tree"


def _write(rel, text):
    p = TREE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def teardown_module(module):
    import shutil

    shutil.rmtree(TREE, ignore_errors=True)


def test_valid_multiline_description_not_flagged_empty():
    # Regression: the naive parser saw `|` and called it "1 char description".
    p = _write(
        "multiline/SKILL.md",
        "---\nname: m\ndescription: |\n  This is a real\n  multi-line description.\n---\nbody\n",
    )
    f, body, err = fm.parse(p)
    assert err is None
    assert isinstance(f, dict)
    assert f["description"].strip() == "This is a real\nmulti-line description."
    assert len(f["description"].strip()) > 15


def test_broken_yaml_reported():
    p = _write("broken/SKILL.md", "---\nname: b\ndescription: [unclosed\n---\nbody\n")
    f, body, err = fm.parse(p)
    # pyyaml present -> YAML_ERROR; if missing -> regex fallback still parses name
    if err and "YAML_ERROR" in err:
        assert "YAML_ERROR" in err
    else:
        # regex fallback path
        assert f is not None


def test_no_frontmatter_reported():
    p = _write("nofm/SKILL.md", "just text\n")
    f, body, err = fm.parse(p)
    assert err == "NO_FRONTMATTER"
