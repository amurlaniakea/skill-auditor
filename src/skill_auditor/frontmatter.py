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

"""frontmatter: parse a SKILL.md's YAML frontmatter + body.

Primary path uses pyyaml (correct multiline `|` / `>-` handling). If pyyaml
is unavailable, falls back to a conservative regex extractor and returns a
warning so the caller can note reduced validation.
"""
from __future__ import annotations

import re
from pathlib import Path

_FRONT_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)


def _regex_parse(text: str):
    """Fallback parser: returns (fm_dict, body, warning_or_None).

    Only understands simple `key: value` lines; multiline blocks become a
    single string under that key. Used only when pyyaml is missing.
    """
    m = _FRONT_RE.match(text)
    if not m:
        return None, text, "NO_FRONTMATTER (regex fallback)"
    raw, body = m.group(1), m.group(2)
    fm: dict = {}
    for line in raw.splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            fm[k.strip()] = v.strip()
    return fm, body, "USED_REGEX_FALLBACK (pyyaml missing; multiline not fully validated)"


def parse(path: str | Path):
    """Return (fm, body, error).

    fm: dict | None. body: str (content after frontmatter). error: None | str.
    error is None and fm is None only on hard structural failure.
    """
    text = Path(path).read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None, text, "NO_FRONTMATTER"
    m = _FRONT_RE.match(text)
    if not m:
        return None, text, "FRONTMATTER_NO_CLOSE"
    raw, body = m.group(1), m.group(2)
    try:
        import yaml  # type: ignore

        try:
            fm = yaml.safe_load(raw)
        except Exception as e:  # pragma: no cover - defensive
            return None, body, f"YAML_ERROR: {e}"
        if not isinstance(fm, dict):
            return None, body, "FRONTMATTER_NOT_A_MAP"
        return fm, body, None
    except ImportError:
        fm, body, warn = _regex_parse(text)
        return fm, body, warn
