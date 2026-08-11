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

from skill_auditor import fix as FX
from skill_auditor.checks import Finding

TREE = Path(__file__).parent / "fixtures" / "fix_tree"


def _setup_nested():
    if TREE.exists():
        import shutil

        shutil.rmtree(TREE)
    outer = TREE / "sw" / "sw"
    outer.mkdir(parents=True)
    (outer / "SKILL.md").write_text("---\nname: sw\ndescription: real outer description\n---\nbody\n", encoding="utf-8")
    (outer / "references").mkdir()
    (outer / "references" / "good.md").write_text("# good\n", encoding="utf-8")
    inner = TREE / "sw" / "sw" / "sw"
    inner.mkdir()
    (inner / "SKILL.md").write_text("---\nname: sw\ndescription: broken inner copy\n---\nbody\n", encoding="utf-8")
    return outer, inner


def teardown_module(module):
    import shutil

    shutil.rmtree(TREE, ignore_errors=True)


# AC8 — nested duplicate removal, inner only, dry-run shows diff first
def test_fix_nested_removes_inner_only():
    outer, inner = _setup_nested()
    skill_paths = [outer / "SKILL.md", inner / "SKILL.md"]
    # dry run: no deletion yet
    d1 = FX.apply_fixes(skill_paths, TREE, [], dry_run=True)
    assert any(x.action == "delete_dir" for x in d1)
    assert inner.exists(), "dry-run must not delete"

    # apply
    FX.apply_fixes(skill_paths, TREE, [], dry_run=False)
    assert not inner.exists(), "inner must be gone"
    assert outer.exists(), "outer must remain"
    # re-audit: no nested dup
    from skill_auditor import checks as C

    f = C.find_nested_duplicates([outer / "SKILL.md"], TREE)
    assert not any(x.kind == "NESTED_DUPLICATE" for x in f)


def test_fix_accent_link_patched():
    # skill references references/anti-evasión.md but real file is anti-evasion.md
    d = TREE / "accent"
    d.mkdir(parents=True)
    (d / "references").mkdir()
    (d / "references" / "anti-evasion.md").write_text("# real\n", encoding="utf-8")
    (d / "SKILL.md").write_text(
        "---\nname: accent\ndescription: skill with accent typo link\n---\nSee references/anti-evasión.md for details.\n",
        encoding="utf-8",
    )
    skill_md = d / "SKILL.md"
    findings = [Finding("REF_ROTA", "accent/SKILL.md", "references/anti-evasión.md")]
    skill_paths = [skill_md]
    FX.apply_fixes(skill_paths, TREE, findings, dry_run=False)
    text = skill_md.read_text(encoding="utf-8")
    assert "references/anti-evasion.md" in text
    assert "anti-evasión" not in text


def test_fix_creates_no_stub_when_target_absent():
    # referenced file has no accent-matching candidate -> no patch, no crash
    d = TREE / "nostub"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(
        "---\nname: nostub\ndescription: skill referencing missing file\n---\nSee references/ghost.md.\n",
        encoding="utf-8",
    )
    findings = [Finding("REF_ROTA", "nostub/SKILL.md", "references/ghost.md")]
    FX.apply_fixes([d / "SKILL.md"], TREE, findings, dry_run=False)
    # nothing created, no error
    assert not (d / "references" / "ghost.md").exists()


def test_fix_aborts_on_secret():
    outer, inner = _setup_nested()
    skill_paths = [outer / "SKILL.md", inner / "SKILL.md"]
    findings = [Finding("SECRET", str(inner / "SKILL.md"), "GITHUB_PAT: ghp_xxx")]
    d = FX.apply_fixes(skill_paths, TREE, findings, dry_run=False)
    # safety: must NOT delete when a secret finding touches the same file
    assert not any(x.action == "delete_dir" for x in d)
    assert inner.exists(), "must not delete when secret present"
