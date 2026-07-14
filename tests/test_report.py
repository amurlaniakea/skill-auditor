import json

from skill_auditor import report as R
from skill_auditor.checks import Finding


def _skills():
    return [
        {"_rel": "cat/a/SKILL.md", "category": "cat", "name": "a", "purpose": "Does A.", "status": "OK", "reasons": []},
        {"_rel": "cat/b/SKILL.md", "category": "cat", "name": "b", "purpose": "Does B.", "status": "WARNING",
         "reasons": ["REF_ROTA: scripts/missing.py"]},
    ]


def test_render_json_valid():
    txt = R.render(_skills(), [Finding("REF_ROTA", "cat/b/SKILL.md", "scripts/missing.py")], "json")
    data = json.loads(txt)
    assert data["total"] == 2
    assert any(f["kind"] == "REF_ROTA" for f in data["findings"])


def test_render_md_has_heading_per_skill():
    txt = R.render(_skills(), [], "md")
    assert txt.count("### ") == 2  # one per skill


def test_render_terminal_compact():
    txt = R.render(_skills(), [Finding("REF_ROTA", "cat/b/SKILL.md", "scripts/missing.py")], "terminal")
    assert "TOTAL SKILLS: 2" in txt
    assert "[REF_ROTA]" in txt
