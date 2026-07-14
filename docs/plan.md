# Plan — skill-auditor

Implementation blueprint. Maps spec requirements to modules and the build
order. One feature/fix per commit.

## Architecture

```
skill-auditor/                 (repo root)
├── pyproject.toml             (# package-mode=false, entry point, ruff/pytest cfg)
├── LICENSE                    (AGPL-3.0-or-later, 2026, Pedro Sordo Martínez)
├── README.md                  (H1 name, badge, quick-start, license)
├── RESEARCH.md                (thesis, method, framework mapping)
├── src/skill_auditor/
│   ├── __init__.py            (version)
│   ├── cli.py                 (argparse: root, --report {terminal,md,json}, --fix)
│   ├── discover.py            (RF1: walk + find SKILL.md)
│   ├── frontmatter.py         (RF2/TR1: yaml (pyyaml) + regex fallback)
│   ├── checks.py              (RF3,RF4,RF5: dupes, refs, secrets)
│   ├── classify.py            (RF6: category/purpose/status)
│   ├── report.py              (RF7: terminal/md/json renderers)
│   └── fix.py                 (RF8: safe-only fixes, diff-first)
└── tests/
    ├── conftest.py            (fixture tree builder)
    ├── fixtures/              (committed skill trees)
    ├── test_discover.py
    ├── test_frontmatter.py
    ├── test_checks.py
    ├── test_classify.py
    ├── test_report.py
    └── test_fix.py
```

## Module responsibilities

- **discover.py**: `find_skills(root) -> list[Path]`. Sorted for determinism.
- **frontmatter.py**: `parse(path) -> (fm_dict|None, body, error|None)`.
  Try `yaml.safe_load`; on `ImportError` use regex extractor; on YAML error
  return the error string. Multiline `|`/`>-` preserved as real text.
- **checks.py**: pure functions returning `Finding(kind, skill_rel, detail)`.
  - `check_structure(fm, body)` -> FRONTMATTER_*, NAME_MISSING, DESC_EMPTY,
    DESC_SHORT.
  - `check_duplicates(all_fm)` -> NAME_DUPLICADO; scan paths for NESTED_DUPLICATE.
  - `check_refs(body, skill_dir)` -> REF_ROTA (with ignore prefixes/fragments).
  - `check_secrets(all_files_in_skill)` -> SECRET (with placeholder filter).
- **classify.py**: `classify(skill) -> {category, purpose, status, reasons}`.
  category from top folder or `tags`; purpose = first sentence of description
  (<=120 chars); status from findings (BROKEN if any FRONTMATTER/NAME/SECRET/
  NESTED; WARNING if REF_ROTA/DESC_SHORT; else OK).
- **report.py**: `render(findings, classifications, fmt)`. terminal=compact
  text; md=one `## ` per skill + defect table; json=`json.dumps` of structured
  dict.
- **fix.py**: `apply_fixes(findings, root, dry_run) -> list[diff]`. Only
  NESTED_DUPLICATE (remove inner), accent/typo REF_ROTA (patch link if target
  exists), missing-cross-ref (stub). Prints diff; aborts if a secret finding
  touches the same file.

## Build order (tasks.md expands these)

1. Scaffold repo: pyproject, LICENSE, package `__init__`, empty modules.
2. discover + frontmatter (+ AC1, AC2).
3. checks (structure, duplicates, refs, secrets) (+ AC3, AC4, AC5).
4. classify (+ AC6).
5. report terminal/md/json (+ AC7).
6. fix safe-only (+ AC8).
7. fixtures + full pytest suite + coverage (+ AC9).
8. README/RESEARCH, packaging check (+ AC10).
9. Verify all ACs with raw output; then GitHub push (~90%).
