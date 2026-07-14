from pathlib import Path

from skill_auditor import checks as C

TREE = Path(__file__).parent / "fixtures" / "checks_tree"


def _mk_skill(rel_dir, name, description, body_extra=""):
    d = TREE / rel_dir
    d.mkdir(parents=True, exist_ok=True)
    text = f"---\nname: {name}\ndescription: {description}\n---\nbody {body_extra}\n"
    (d / "SKILL.md").write_text(text, encoding="utf-8")
    return d / "SKILL.md", d


def teardown_module(module):
    import shutil

    shutil.rmtree(TREE, ignore_errors=True)


# AC3 — duplicates
def test_name_duplicado():
    p1, _ = _mk_skill("cat/dup_a", "dup", "a real description here")
    p2, _ = _mk_skill("cat/dup_b", "dup", "another real description here")
    metas = [(str(p1), "dup"), (str(p2), "dup")]
    f = C.check_duplicates(metas)
    assert any(x.kind == "NAME_DUPLICADO" for x in f)


def test_nested_duplicate():
    # outer canonical
    _mk_skill("sw/sw", "sw", "real description outer")
    # inner broken copy
    inner, _ = _mk_skill("sw/sw/sw", "sw", "real description inner")
    paths = [inner]
    root = TREE
    f = C.find_nested_duplicates(paths, root)
    assert any(x.kind == "NESTED_DUPLICATE" for x in f)


# AC4 — references
def test_ref_rota_vs_present():
    d = TREE / "cat/refskill"
    d.mkdir(parents=True, exist_ok=True)
    (d / "scripts").mkdir(exist_ok=True)
    (d / "scripts" / "present.py").write_text("# present\n", encoding="utf-8")
    body = "Use scripts/present.py and scripts/missing.py. Also /tmp/scratch.py and scripts/<x>.py."
    (d / "SKILL.md").write_text(
        "---\nname: refskill\ndescription: real description here\n---\n" + body + "\n",
        encoding="utf-8",
    )
    f = C.check_refs("cat/refskill/SKILL.md", body, d)
    refs = [x.detail for x in f if x.kind == "REF_ROTA"]
    assert "scripts/missing.py" in refs
    assert "scripts/present.py" not in refs
    assert all("/tmp/" not in r for r in refs)
    assert all("<x>" not in r for r in refs)


# AC5 — secrets
def test_placeholder_secret_not_reported():
    body = 'api_key="your-api-key"\nghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n'
    f = C.check_secrets("sec/SKILL.md", [body])
    assert not any(x.kind == "SECRET" for x in f)


def test_real_secret_reported():
    # 36 hex chars after ghp_
    real = "ghp_" + "a" * 36
    body = f"token = {real}\n"
    f = C.check_secrets("sec/SKILL.md", [body])
    assert any(x.kind == "SECRET" and "GITHUB_PAT" in x.detail for x in f)


def test_structure_desc_short():
    f = C.check_structure("x/SKILL.md", {"name": "x", "description": "short"}, "b")
    assert any(x.kind == "DESC_SHORT" for x in f)
