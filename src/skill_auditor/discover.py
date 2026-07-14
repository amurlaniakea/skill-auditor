"""discover: find every SKILL.md under a root, deterministically sorted."""
from __future__ import annotations

import os
from pathlib import Path


def find_skills(root: str | os.PathLike) -> list[Path]:
    """Return a sorted list of SKILL.md paths under root (recursive)."""
    root = Path(root)
    out: list[Path] = []
    for dirpath, _dirnames, filenames in os.walk(root):
        if "SKILL.md" in filenames:
            out.append(Path(dirpath) / "SKILL.md")
    return sorted(out)
