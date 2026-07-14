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
