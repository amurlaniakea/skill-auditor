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

"""classify: plain-language classification + health status for a skill."""
from __future__ import annotations

from pathlib import Path

from .checks import Finding

BROKEN_KINDS = {"FRONTMATTER_ERROR", "NAME_MISSING", "NAME_DUPLICADO", "SECRET", "NESTED_DUPLICATE"}
WARNING_KINDS = {"DESC_SHORT", "DESC_EMPTY", "REF_ROTA"}


def _category(rel: str) -> str:
    parts = Path(rel).parts
    # rel like "cat/skill/SKILL.md"; category is the top folder
    return parts[0] if parts else "unknown"


def _purpose(description: str) -> str:
    d = description.strip() if isinstance(description, str) else ""
    # first sentence
    first = d.split(". ")[0].split("\n")[0].strip()
    if len(first) > 120:
        first = first[:117] + "..."
    return first or "(sin descripción)"


def classify(rel: str, fm, findings: list[Finding]) -> dict:
    kinds = {f.kind for f in findings}
    if kinds & BROKEN_KINDS:
        status = "BROKEN"
    elif kinds & WARNING_KINDS:
        status = "WARNING"
    else:
        status = "OK"
    desc = fm.get("description", "") if isinstance(fm, dict) else ""
    return {
        "category": _category(rel),
        "name": fm.get("name", "") if isinstance(fm, dict) else "",
        "purpose": _purpose(desc),
        "status": status,
        "reasons": [f"{f.kind}: {f.detail}" for f in findings],
    }
