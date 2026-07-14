from pathlib import Path

import pytest

from skill_auditor.discover import find_skills

TREE = Path(__file__).parent / "fixtures" / "discover_tree"


def setup_module(module):
    if TREE.exists():
        import shutil

        shutil.rmtree(TREE)
    (TREE / "cat1" / "skill_a").mkdir(parents=True)
    (TREE / "cat1" / "skill_b").mkdir(parents=True)
    (TREE / "cat2" / "skill_c" / "sub").mkdir(parents=True)
    for p in [
        TREE / "cat1" / "skill_a" / "SKILL.md",
        TREE / "cat1" / "skill_b" / "SKILL.md",
        TREE / "cat2" / "skill_c" / "SKILL.md",
        TREE / "cat2" / "skill_c" / "sub" / "SKILL.md",
    ]:
        p.write_text("---\nname: x\ndescription: y\n---\nbody\n", encoding="utf-8")


def teardown_module(module):
    import shutil

    shutil.rmtree(TREE, ignore_errors=True)


def test_find_skills_count_and_sorted():
    found = find_skills(TREE)
    assert len(found) == 4
    # deterministic: sorted by path
    assert found == sorted(found)
    # all are SKILL.md
    assert all(p.name == "SKILL.md" for p in found)
