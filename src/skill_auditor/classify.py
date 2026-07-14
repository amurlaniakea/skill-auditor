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
