# Spec — skill-auditor

Anchor of truth. Every feature below has an Acceptance Criterion (AC) that is
Pass/Fail and verified by raw tool output in the Verify phase.

## Functional Requirements (RF)

- **RF1 — Scan**: Given a root directory, find every `SKILL.md` (recursive).
- **RF2 — Structural check**: For each skill, validate YAML frontmatter is
  parseable; `name` present; `description` present and >= 15 chars (real text,
  not just `|` / `>-`).
- **RF3 — Duplicate detection**: Detect (a) two skills with the same `name`
  value, and (b) a skill folder nested inside a same-named folder
  (`X/X/SKILL.md`).
- **RF4 — Reference check**: For each `SKILL.md`, extract references to
  `scripts/`, `references/`, `templates/`, `assets/` and report those whose
  target file does not exist inside the skill folder. Ignore runtime paths
  (`/tmp/`, `/opt/`, `/mnt/`, container paths), placeholder tokens
  (`<var>`, `{var}`) and markdown-link artifacts.
- **RF5 — Secret scan**: Scan every file in each skill folder for hardcoded
  secrets (AWS/GH/OpenAI/Anthropic/Google/Slack/GitLab keys, private keys,
  `password=`/`api_key=`/`token=`/`secret=` assignments). Filter documentation
  placeholders so they are NOT reported as findings.
- **RF6 — Classification**: For each skill produce: category (derived from
  its top-level folder or `tags`), one-line plain-language purpose (from
  `description`), and a health status (OK / WARNING / BROKEN) with reasons.
- **RF7 — Reporting**: Emit a report in `terminal` (default), `md`, or `json`.
  The `md` report has one section per skill with classification + defect table.
- **RF8 — Fix (opt-in)**: `--fix` applies only the safe corrections defined in
  mission.md, printing a diff first, reversible, never touching secrets.

## Technical Requirements (TR)

- **TR1**: Python 3.11+, stdlib + `pyyaml`. Graceful fallback to regex
  frontmatter extractor if `pyyaml` missing (with a WARNING).
- **TR2**: Zero network access during audit. No external calls.
- **TR3**: Read-only by default. `--fix` requires explicit flag.
- **TR4**: CLI via `argparse`. Entry point `skill-auditor`.
- **TR5**: Deterministic output (sorted skills, stable ordering) for diffable
  CI runs.

## Acceptance Criteria

- **AC1 (scan)**: `skill-auditor tests/fixtures` finds exactly the N
  `SKILL.md` files present in the fixture tree (count asserted, N>=8 with a
  duplicate-name pair and a nested-duplicate folder).
- **AC2 (frontmatter)**: A fixture skill with broken YAML frontmatter is
  reported as `FRONTMATTER_YAML_ERROR`; a skill with `description: |`
  followed by real text is reported as having a valid (non-empty) description
  (regression test for the naive-parser bug).
- **AC3 (duplicates)**: Fixture with `name: dup` in two files + a nested
  `X/X/SKILL.md` → both `NAME_DUPLICADO` and `NESTED_DUPLICATE` are reported.
- **AC4 (references)**: A fixture skill citing `scripts/missing.py` (absent)
  and `scripts/present.py` (present) → exactly one `REF_ROTA` for the missing
  file; the present one is NOT reported. Runtime/`/tmp/` refs are ignored.
- **AC5 (secrets)**: A fixture SKILL.md containing `api_key="your-api-key"`
  and `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx` → ZERO secret findings
  (placeholders filtered). A fixture containing a REAL-looking
  `ghp_` + 36 hex (not in the placeholder allowlist) → ONE `SECRET` finding.
- **AC6 (classification)**: Each fixture skill yields a `category`,
  `purpose` (<= 120 chars derived from description), and `status` in
  {OK, WARNING, BROKEN}.
- **AC7 (report formats)**: `--report json` produces valid JSON parseable by
  `json.loads`; `--report md` contains one `## ` heading per skill.
- **AC8 (fix, safe-only)**: On a fixture with a nested duplicate, `--fix`
  removes ONLY the inner folder and leaves the outer intact; a diff is printed
  first; re-running audit shows zero nested duplicates. Fix never modifies a
  file containing a detected secret.
- **AC9 (no deps offline)**: Full `pytest` suite runs with no network and
  (where feasible) without `pyyaml` installed (fallback path exercised by a
  dedicated test).
- **AC10 (packaging)**: `python -m build` or `pip install -e .` succeeds;
  `skill-auditor --help` prints usage. License file is AGPL-3.0-or-later,
  year 2026, author "Pedro Sordo Martínez".

## Evidence rule
Every AC above is verified by raw stdout/stderr or file content in the Verify
phase. No narrative PASS claims without the literal output pasted.
