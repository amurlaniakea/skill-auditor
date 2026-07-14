from pathlib import Path
from unittest import mock

import pytest

from skill_auditor import frontmatter as FM


def test_fallback_when_pyyaml_missing():
    # Force `import yaml` inside frontmatter.parse to raise ImportError
    with mock.patch.dict("sys.modules", {"yaml": None}):
        p = Path(__file__).parent / "fixtures" / "sample" / "cat1" / "good" / "SKILL.md"
        fm, body, err = FM.parse(p)
    assert isinstance(fm, dict)
    assert fm.get("name") == "good"
    assert err and "REGEX_FALLBACK" in err


def test_pyyaml_path_used_when_available():
    p = Path(__file__).parent / "fixtures" / "sample" / "cat1" / "good" / "SKILL.md"
    fm, body, err = FM.parse(p)
    assert err is None
    assert fm["description"].strip() == "A healthy skill that does useful work."
