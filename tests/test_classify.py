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

from skill_auditor import classify as CL
from skill_auditor.checks import Finding

# AC6
def test_classify_ok():
    c = CL.classify("cat/skill/SKILL.md", {"name": "skill", "description": "Does something useful."}, [])
    assert c["status"] == "OK"
    assert c["category"] == "cat"
    assert c["purpose"]
    assert len(c["purpose"]) <= 120


def test_classify_broken_on_secret():
    f = [Finding("SECRET", "cat/s/SKILL.md", "GITHUB_PAT: ghp_xxx")]
    c = CL.classify("cat/s/SKILL.md", {"name": "s", "description": "x" * 20}, f)
    assert c["status"] == "BROKEN"


def test_classify_warning_on_ref():
    f = [Finding("REF_ROTA", "cat/s/SKILL.md", "scripts/missing.py")]
    c = CL.classify("cat/s/SKILL.md", {"name": "s", "description": "x" * 20}, f)
    assert c["status"] == "WARNING"
