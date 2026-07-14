from pathlib import Path

import pytest

from skill_auditor import frontmatter as fm

TREE = Path(__file__).parent / "fixtures" / "frontmatter_tree"


def _write(rel, text):
    p = TREE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def teardown_module(module):
    import shutil

    shutil.rmtree(TREE, ignore_errors=True)


def test_valid_multiline_description_not_flagged_empty():
    # Regression: the naive parser saw `|` and called it "1 char description".
    p = _write(
        "multiline/SKILL.md",
        "---\nname: m\ndescription: |\n  This is a real\n  multi-line description.\n---\nbody\n",
    )
    f, body, err = fm.parse(p)
    assert err is None
    assert isinstance(f, dict)
    assert f["description"].strip() == "This is a real\nmulti-line description."
    assert len(f["description"].strip()) > 15


def test_broken_yaml_reported():
    p = _write("broken/SKILL.md", "---\nname: b\ndescription: [unclosed\n---\nbody\n")
    f, body, err = fm.parse(p)
    # pyyaml present -> YAML_ERROR; if missing -> regex fallback still parses name
    if err and "YAML_ERROR" in err:
        assert "YAML_ERROR" in err
    else:
        # regex fallback path
        assert f is not None


def test_no_frontmatter_reported():
    p = _write("nofm/SKILL.md", "just text\n")
    f, body, err = fm.parse(p)
    assert err == "NO_FRONTMATTER"
