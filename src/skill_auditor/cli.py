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

"""cli: skill-auditor command-line entry point."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from . import checks as C
from . import classify as CL
from . import discover as D
from . import fix as FX
from . import frontmatter as FM
from . import report as R


def _audit(root: Path) -> tuple[list[dict], list[C.Finding]]:
    skill_paths = D.find_skills(root)
    findings: list[C.Finding] = []
    metas: list[tuple[str, str | None]] = []
    classifications: list[dict] = []

    for p in skill_paths:
        rel = str(p.relative_to(root))
        fm, body, err = FM.parse(p)
        findings.extend(C.check_structure(rel, fm, body))
        name = fm.get("name") if isinstance(fm, dict) else None
        metas.append((rel, name))
        # references: scan body for refs inside this skill folder
        findings.extend(C.check_refs(rel, body, p.parent))
        # secrets: scan every file in the skill folder
        texts = []
        if p.parent.exists():
            for fp in p.parent.rglob("*"):
                if fp.is_file():
                    try:
                        texts.append(fp.read_text(encoding="utf-8", errors="ignore"))
                    except Exception:
                        pass
        findings.extend(C.check_secrets(rel, texts))

    findings.extend(C.check_duplicates(metas))
    findings.extend(C.find_nested_duplicates(skill_paths, root))

    # classify per skill (group findings by rel)
    by_rel: dict[str, list[C.Finding]] = {}
    for f in findings:
        by_rel.setdefault(f.skill, []).append(f)
    for p in skill_paths:
        rel = str(p.relative_to(root))
        fm, _, _ = FM.parse(p)
        cls = CL.classify(rel, fm, by_rel.get(rel, []))
        cls["_rel"] = rel
        classifications.append(cls)

    return classifications, findings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="skill-auditor",
        description="Audit AI-agent skill collections for integrity, dangling refs, and secrets.",
    )
    ap.add_argument("root", help="Path to the skills directory (e.g. ~/.hermes/skills)")
    ap.add_argument("--report", choices=["terminal", "md", "json"], default="terminal")
    ap.add_argument("--fix", action="store_true", help="Apply safe-only fixes (prints diff first)")
    ap.add_argument("--version", action="version", version=f"skill-auditor {__version__}")
    args = ap.parse_args(argv)

    root = Path(args.root).expanduser()
    if not root.exists():
        print(f"ERROR: path does not exist: {root}", file=sys.stderr)
        return 2

    classifications, findings = _audit(root)

    if args.fix:
        skill_paths = D.find_skills(root)
        diffs = FX.apply_fixes(skill_paths, root, findings, dry_run=False)
        print(f"--fix applied {len(diffs)} safe change(s):")
        for d in diffs:
            print(f"  {d.action}: {d.path} ({d.detail})")
        # re-audit after fix
        classifications, findings = _audit(root)

    print(R.render(classifications, findings, args.report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
