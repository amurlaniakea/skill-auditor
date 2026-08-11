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

"""checks: structural, duplicate, reference, and secret findings.

Every check is a pure function returning Finding objects. No I/O beyond what
is handed in (skill_dir for reference existence). Secrets scan takes the file
texts so it can cover SKILL.md + scripts + references.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# --- Reference scanning -----------------------------------------------------
REF_PATTERNS = [
    re.compile(r"(?:scripts?|references?|templates?|assets?)(?:/[A-Za-z0-9_\-]+)+\.[A-Za-z0-9]+"),
    re.compile(r"`(/[^\s`]+\.(?:py|sh|js|ts|bash|yaml|yml|json|md))`"),
]
IGNORABLE_REF_PREFIXES = ("/tmp/", "/opt/tools/", "/mnt/", "/v0/", "/Users", "/home/sil/analizador")
IGNORABLE_REF_FRAGMENTS = ("<", "{", "$", "PLACEHOLDER", "your_", "xxxx", "xxx")

# --- Secret scanning --------------------------------------------------------
SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS_ACCESS_KEY_ID"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "OPENAI_SK"),
    (re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}"), "ANTHROPIC_SK"),
    (re.compile(r"ghp_[A-Za-z0-9]{36}"), "GITHUB_PAT"),
    (re.compile(r"gho_[A-Za-z0-9]{36}"), "GITHUB_OAUTH"),
    (re.compile(r"ghr_[A-Za-z0-9]{36}"), "GITHUB_REFRESH"),
    (re.compile(r"github_pat_[A-Za-z0-9_]{40,}"), "GITHUB_FINE_GRAINED"),
    (re.compile(r"AIza[0-9A-Za-z_-]{35}"), "GOOGLE_API"),
    (re.compile(r"ya29\.[0-9A-Za-z_-]+"), "GOOGLE_OAUTH"),
    (re.compile(r"xox[baprs]-[0-9A-Za-z-]+"), "SLACK_TOKEN"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"), "PRIVATE_KEY"),
    (re.compile(r"glpat-[0-9A-Za-z_-]{20}"), "GITLAB_PAT"),
    (re.compile(r'(?i)password\s*[:=]\s*["\']?[^\s"\']{6,}["\']?'), "PASSWORD_ASSIGN"),
    (re.compile(r'(?i)api[_-]?key\s*[:=]\s*["\']?[A-Za-z0-9_\-]{12,}["\']?'), "API_KEY_ASSIGN"),
    (re.compile(r'(?i)secret\s*[:=]\s*["\']?[A-Za-z0-9_\-]{12,}["\']?'), "SECRET_ASSIGN"),
    (re.compile(r'(?i)token\s*[:=]\s*["\']?[A-Za-z0-9_\-]{16,}["\']?'), "TOKEN_ASSIGN"),
    (re.compile(r'(?i)bearer\s+[A-Za-z0-9_\-\.]{20,}'), "BEARER_TOKEN"),
    (re.compile(r'(?i)client[_-]?secret\s*[:=]\s*["\']?[A-Za-z0-9_\-]{12,}["\']?'),
     "CLIENT_SECRET"),
]
SECRET_FALSE_POSITIVE = re.compile(
    r"xxx|xxxx|xxxxxx|your_|here|\.\.\.|XX|PLACEHOLDER|example|sample|demo|"
    r"tj\.\.\.|N3Yi|generate-a-strong|hashed|mypassword|comfyui-|pat_your|ntn_your|"
    r"cli/releases/latest|your-api-key|<paste|password=hashed123",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Finding:
    kind: str
    skill: str  # relative path of the SKILL.md
    detail: str


# --- Structural -------------------------------------------------------------
def check_structure(rel: str, fm, body: str) -> list[Finding]:
    out: list[Finding] = []
    if fm is None:
        out.append(Finding("FRONTMATTER_ERROR", rel, "frontmatter no parseable"))
        return out
    if not isinstance(fm, dict):
        out.append(Finding("FRONTMATTER_ERROR", rel, "frontmatter no es mapa"))
        return out
    if not fm.get("name"):
        out.append(Finding("NAME_MISSING", rel, "sin campo name"))
    d = fm.get("description", "")
    d = d.strip() if isinstance(d, str) else ""
    if not d:
        out.append(Finding("DESC_EMPTY", rel, "description vacia"))
    elif len(d) < 15:
        out.append(Finding("DESC_SHORT", rel, f"{len(d)} chars: {d!r}"))
    return out


# --- Duplicates -------------------------------------------------------------
def check_duplicates(all_metas: list[tuple[str, str | None]]) -> list[Finding]:
    """all_metas: list of (rel_path, name). Reports NAME_DUPLICADO."""
    out: list[Finding] = []
    by_name: dict[str, list[str]] = {}
    for rel, name in all_metas:
        if name:
            by_name.setdefault(name, []).append(rel)
    for name, paths in by_name.items():
        if len(paths) > 1:
            out.append(Finding("NAME_DUPLICADO", f"NAME:{name}", " | ".join(paths)))
    return out


def find_nested_duplicates(skill_paths: list[Path], root: Path) -> list[Finding]:
    """A skill nested >=3 levels deep as X/X/.../X/SKILL.md is a nested dup.

    Only the DEEPEST duplicated folder (the extra copy) is flagged for
    removal; the canonical outer folder (X/X) is kept.
    """
    out: list[Finding] = []
    for p in skill_paths:
        rel = p.relative_to(root)
        parts = rel.parts  # e.g. ('sw','sw','sw','SKILL.md')
        # find consecutive runs of identical names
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
            out.append(
                Finding("NESTED_DUPLICATE", str(rel), "carpeta anidada duplicada (>=3 niveles)")
            )
    return out


# --- References -------------------------------------------------------------
def _is_ignorable(ref: str) -> bool:
    if any(ref.startswith(p) for p in IGNORABLE_REF_PREFIXES):
        return True
    if any(frag in ref for frag in IGNORABLE_REF_FRAGMENTS):
        return True
    return False


def check_refs(rel: str, body: str, skill_dir: Path) -> list[Finding]:
    out: list[Finding] = []
    for pat in REF_PATTERNS:
        for m in pat.finditer(body):
            ref = m.group(0).strip("`")
            if _is_ignorable(ref):
                continue
            ref_clean = ref.split("](")[-1] if "](" in ref else ref
            if ref_clean.startswith("/"):
                target = Path(ref_clean)
            else:
                target = (skill_dir / ref_clean).resolve()
            exists = target.exists() if not ref_clean.startswith("/") else Path(ref_clean).exists()
            if not exists:
                out.append(Finding("REF_ROTA", rel, ref_clean))
    return out


# --- Secrets ----------------------------------------------------------------
def check_secrets(rel: str, texts: list[str]) -> list[Finding]:
    out: list[Finding] = []
    seen = set()
    for text in texts:
        for pat, label in SECRET_PATTERNS:
            for m in pat.finditer(text):
                snip = m.group(0)
                if SECRET_FALSE_POSITIVE.search(snip):
                    continue
                key = (label, snip[:60])
                if key in seen:
                    continue
                seen.add(key)
                out.append(Finding("SECRET", rel, f"{label}: {snip[:60]}"))
    return out
