from pathlib import Path

from skill_auditor.cli import _audit

SAMPLE = Path(__file__).parent / "fixtures" / "sample"


def test_integration_audit_sample():
    cls, findings = _audit(SAMPLE)
    kinds = {f.kind for f in findings}
    # AC1: found all 9
    assert len(cls) == 9
    # AC3: duplicates present
    assert "NAME_DUPLICADO" in kinds
    assert "NESTED_DUPLICATE" in kinds
    # AC4: missing ref reported, present not
    refs = [f.detail for f in findings if f.kind == "REF_ROTA"]
    assert any("scripts/missing.py" in r for r in refs)
    assert not any("scripts/present.py" in r for r in refs)
    # AC5: real secret reported, placeholder not
    assert any(f.kind == "SECRET" for f in findings)
    secret_skills = {f.skill for f in findings if f.kind == "SECRET"}
    assert any("secret_real" in s for s in secret_skills)
    assert not any("secret_placeholder" in s for s in secret_skills)
    # broken frontmatter detected
    assert "FRONTMATTER_ERROR" in kinds
    # classification statuses present
    statuses = {c["status"] for c in cls}
    assert "BROKEN" in statuses
