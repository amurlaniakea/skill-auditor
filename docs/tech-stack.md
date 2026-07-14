# Tech Stack — skill-auditor

## Language
- **Python 3.11+** (stdlib-only core). Chosen for zero-install auditability:
  an auditor must run on a fresh machine without `pip install`. The only
  third-party dep is `pyyaml` (ubiquitous; degrades gracefully — see below).

## Core dependencies
- `pyyaml` — parse SKILL.md frontmatter correctly (multiline `|` / `>-`
  blocks, which a naive regex parser misreads). If `pyyaml` is absent, the
  tool falls back to a conservative regex frontmatter extractor and emits a
  WARNING that multiline descriptions were not fully validated.

## Report formats
- **Terminal** (default): compact, color-free, grep-friendly.
- **Markdown** (`--report md`): a single `.md` report with one section per
  skill, plain-language classification, and a defect table.
- **JSON** (`--report json`): machine-readable findings for piping into
  other tooling / CI gates.

## Packaging
- `pyproject.toml` with `package-mode = false` (it is a tool/app, not a lib).
- Console entry point `skill-auditor = skill_auditor.cli:main`.
- No heavy deps (no typer/rich required) to keep the audit surface minimal
  and the install fast. `argparse` from stdlib is sufficient.

## Testing
- `pytest` (dev dependency only). Fast suite runs offline against a fixture
  skills tree under `tests/fixtures/`. No network. No external skills dir.
- Coverage measured with `pytest --cov` and reported with the REAL number
  (never fabricated).

## CI / Quality
- GitHub Actions: `lint (ruff) -> test (pytest) -> (optional) SonarCloud`.
- License: AGPL-3.0-or-later. Author: Pedro Sordo Martínez. Year: 2026.
