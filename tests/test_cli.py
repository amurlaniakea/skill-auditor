# SPDX-FileCopyrightText: 2026 Pedro Sordo Martínez <amurlaniakea@gmail.com>
#
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# Copyright (C) 2026 Pedro Sordo Martínez
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public
# License along with this program. If not, see
# <https://www.gnu.org/licenses/>.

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
