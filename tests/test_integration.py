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

from skill_auditor.cli import _audit

SAMPLE = Path(__file__).parent / "fixtures" / "sample"


def test_integration_audit_sample():
    cls, findings = _audit(SAMPLE)
    kinds = {f.kind for f in findings}
    # AC1: found all 9
    assert len(cls) == 9
    # AC3: duplicates present
    assert "NAME_DUPLICADO" in kinds
    assert "NESTED_DUPLICATE" in kinds
    # AC4: missing ref reported, present not
    refs = [f.detail for f in findings if f.kind == "REF_ROTA"]
    assert any("scripts/missing.py" in r for r in refs)
    assert not any("scripts/present.py" in r for r in refs)
    # AC5: real secret reported, placeholder not
    assert any(f.kind == "SECRET" for f in findings)
    secret_skills = {f.skill for f in findings if f.kind == "SECRET"}
    assert any("secret_real" in s for s in secret_skills)
    assert not any("secret_placeholder" in s for s in secret_skills)
    # broken frontmatter detected
    assert "FRONTMATTER_ERROR" in kinds
    # classification statuses present
    statuses = {c["status"] for c in cls}
    assert "BROKEN" in statuses
