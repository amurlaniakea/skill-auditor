import subprocess
import sys
from pathlib import Path

import pytest

from skill_auditor.cli import main

SAMPLE = Path(__file__).parent / "fixtures" / "sample"


def test_cli_terminal_runs():
    rc = main([str(SAMPLE)])
    assert rc == 0


def test_cli_json_valid_and_counts():
    import io
    import contextlib

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = main([str(SAMPLE), "--report", "json"])
    assert rc == 0
    import json

    data = json.loads(buf.getvalue())
    assert data["total"] == 9


def test_cli_md_has_headings():
    import io
    import contextlib

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = main([str(SAMPLE), "--report", "md"])
    assert rc == 0
    assert "## Skills" in buf.getvalue()


def test_cli_missing_path_returns_2():
    rc = main(["/path/that/does/not/exist"])
    assert rc == 2


def test_cli_fix_removes_nested(tmp_path):
    # build a nested dup under tmp
    outer = tmp_path / "sw" / "sw"
    outer.mkdir(parents=True)
    (outer / "SKILL.md").write_text("---\nname: sw\ndescription: real outer skill\n---\nbody\n", encoding="utf-8")
    inner = tmp_path / "sw" / "sw" / "sw"
    inner.mkdir()
    (inner / "SKILL.md").write_text("---\nname: sw\ndescription: broken inner\n---\nbody\n", encoding="utf-8")
    rc = main([str(tmp_path), "--fix"])
    assert rc == 0
    assert not inner.exists()
    assert outer.exists()
