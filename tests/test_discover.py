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

from skill_auditor.discover import find_skills

TREE = Path(__file__).parent / "fixtures" / "discover_tree"


def setup_module(module):
    if TREE.exists():
        import shutil

        shutil.rmtree(TREE)
    (TREE / "cat1" / "skill_a").mkdir(parents=True)
    (TREE / "cat1" / "skill_b").mkdir(parents=True)
    (TREE / "cat2" / "skill_c" / "sub").mkdir(parents=True)
    for p in [
        TREE / "cat1" / "skill_a" / "SKILL.md",
        TREE / "cat1" / "skill_b" / "SKILL.md",
        TREE / "cat2" / "skill_c" / "SKILL.md",
        TREE / "cat2" / "skill_c" / "sub" / "SKILL.md",
    ]:
        p.write_text("---\nname: x\ndescription: y\n---\nbody\n", encoding="utf-8")


def teardown_module(module):
    import shutil

    shutil.rmtree(TREE, ignore_errors=True)


def test_find_skills_count_and_sorted():
    found = find_skills(TREE)
    assert len(found) == 4
    # deterministic: sorted by path
    assert found == sorted(found)
    # all are SKILL.md
    assert all(p.name == "SKILL.md" for p in found)
