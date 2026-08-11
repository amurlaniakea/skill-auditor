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

import json

from skill_auditor import report as R
from skill_auditor.checks import Finding


def _skills():
    return [
        {"_rel": "cat/a/SKILL.md", "category": "cat", "name": "a", "purpose": "Does A.", "status": "OK", "reasons": []},
        {"_rel": "cat/b/SKILL.md", "category": "cat", "name": "b", "purpose": "Does B.", "status": "WARNING",
         "reasons": ["REF_ROTA: scripts/missing.py"]},
    ]


def test_render_json_valid():
    txt = R.render(_skills(), [Finding("REF_ROTA", "cat/b/SKILL.md", "scripts/missing.py")], "json")
    data = json.loads(txt)
    assert data["total"] == 2
    assert any(f["kind"] == "REF_ROTA" for f in data["findings"])


def test_render_md_has_heading_per_skill():
    txt = R.render(_skills(), [], "md")
    assert txt.count("### ") == 2  # one per skill


def test_render_terminal_compact():
    txt = R.render(_skills(), [Finding("REF_ROTA", "cat/b/SKILL.md", "scripts/missing.py")], "terminal")
    assert "TOTAL SKILLS: 2" in txt
    assert "[REF_ROTA]" in txt
