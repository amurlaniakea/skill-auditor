from skill_auditor import classify as CL
from skill_auditor.checks import Finding

# AC6
def test_classify_ok():
    c = CL.classify("cat/skill/SKILL.md", {"name": "skill", "description": "Does something useful."}, [])
    assert c["status"] == "OK"
    assert c["category"] == "cat"
    assert c["purpose"]
    assert len(c["purpose"]) <= 120


def test_classify_broken_on_secret():
    f = [Finding("SECRET", "cat/s/SKILL.md", "GITHUB_PAT: ghp_xxx")]
    c = CL.classify("cat/s/SKILL.md", {"name": "s", "description": "x" * 20}, f)
    assert c["status"] == "BROKEN"


def test_classify_warning_on_ref():
    f = [Finding("REF_ROTA", "cat/s/SKILL.md", "scripts/missing.py")]
    c = CL.classify("cat/s/SKILL.md", {"name": "s", "description": "x" * 20}, f)
    assert c["status"] == "WARNING"
