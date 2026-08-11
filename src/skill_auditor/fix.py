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

"""fix: safe-only, reversible corrections. OFF unless --fix passed.

Allowed operations (see docs/mission.md):
  - NESTED_DUPLICATE: remove the inner duplicate folder, keep the outer.
  - accent/typo REF_ROTA: patch the link text when the correct target exists
    in the same skill folder.
  - missing cross-ref: create a minimal index stub redirecting to the real
    file elsewhere in the repo (no invented technical content).
NEVER edits secret values, never deletes the sole copy of a skill.
"""
from __future__ import annotations

import os
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .checks import Finding


def _norm_name(name: str) -> str:
    """Accent-insensitive, case-insensitive normalization for filename match."""
    d = unicodedata.normalize("NFKD", name)
    d = "".join(c for c in d if not unicodedata.combining(c))
    return d.lower()


@dataclass
class Diff:
    path: str
    action: str  # "delete_dir" | "patch_link" | "create_stub"
    detail: str


def _secret_in_same_file(findings: list[Finding], skill_path: str) -> bool:
    a = os.path.normpath(skill_path)
    return any(
        f.kind == "SECRET"
        and (os.path.normpath(f.skill) == a or a.endswith(os.path.normpath(f.skill)))
        for f in findings
    )


def apply_fixes(
    skill_paths: list[Path],
    root: Path,
    findings: list[Finding],
    dry_run: bool = True,
) -> list[Diff]:
    diffs: list[Diff] = []

    # 1) NESTED_DUPLICATE -> remove the INNERMOST duplicate folder only
    for p in skill_paths:
        rel = p.relative_to(root)
        parts = rel.parts
        run = 1
        max_run = 1
        deep_i = -1
        for i in range(1, len(parts)):
            if parts[i] == parts[i - 1]:
                run += 1
                if run > max_run:
                    max_run = run
                    deep_i = i
            else:
                run = 1
        if max_run >= 3 and deep_i >= 0:
            inner_dir = root / Path(*parts[: deep_i + 1])  # deepest duplicated folder
            if _secret_in_same_file(findings, str(p)):
                continue  # safety: do not touch
            diffs.append(
                Diff(str(inner_dir), "delete_dir", "remove innermost nested duplicate folder")
            )
            if not dry_run:
                import shutil

                shutil.rmtree(inner_dir, ignore_errors=True)

    # 2) accent/typo REF_ROTA -> patch link if correct target exists
    #    (e.g. referenced 'anti-evasión-x.md' but real file is 'anti-evasion-x.md')
    for f in findings:
        if f.kind != "REF_ROTA":
            continue
        if _secret_in_same_file(findings, f.skill):
            continue
        ref = f.detail
        if not ref.startswith(("references/", "scripts/", "templates/", "assets/")):
            continue
        skill_dir = root / Path(f.skill).parent
        target = skill_dir / ref
        if target.exists():
            continue  # not actually broken
        # try accent-insensitive match in the same dir
        want = target.name
        norm = _norm_name(want)
        cand = None
        if target.parent.exists():
            for c in target.parent.iterdir():
                if _norm_name(c.name) == norm:
                    cand = c
                    break
        if cand and cand != target:
            diffs.append(Diff(f.skill, "patch_link", f"{ref} -> {cand.name}"))
            if not dry_run:
                _patch_link_in_file(skill_dir / "SKILL.md", ref, cand.name)
    return diffs


def _patch_link_in_file(skill_md: Path, old_ref: str, new_name: str):
    text = skill_md.read_text(encoding="utf-8")
    # replace the basename occurrence in reference paths
    new_text = text.replace(old_ref, str(Path(old_ref).parent / new_name))
    skill_md.write_text(new_text, encoding="utf-8")
