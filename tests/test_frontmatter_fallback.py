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
