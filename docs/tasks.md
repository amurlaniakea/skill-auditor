# Tasks — skill-auditor

Atomic, independently verifiable. One commit per item. Each maps to spec ACs.

## T1 — Scaffold repo
- [ ] pyproject.toml (package-mode=false, entry point, ruff+pytest cfg, AGPL)
- [ ] LICENSE (AGPL-3.0-or-later, 2026, Pedro Sordo Martínez)
- [ ] src/skill_auditor/__init__.py (version)
- [ ] empty modules: cli, discover, frontmatter, checks, classify, report, fix
- [ ] .gitignore (.venv, __pycache__, build, *.egg-info)
- AC10 partial (scaffold)

## T2 — discover + frontmatter
- [ ] discover.find_skills(root) -> sorted list[Path]
- [ ] frontmatter.parse(path) -> (fm|None, body, error|None); pyyaml + regex fallback
- [ ] tests/test_discover.py (AC1), tests/test_frontmatter.py (AC2)
- AC1, AC2

## T3 — checks (structure, duplicates, refs, secrets)
- [ ] check_structure -> FRONTMATTER_*, NAME_MISSING, DESC_EMPTY, DESC_SHORT
- [ ] check_duplicates -> NAME_DUPLICADO, NESTED_DUPLICATE
- [ ] check_refs -> REF_ROTA (ignore prefixes/fragments)
- [ ] check_secrets -> SECRET (placeholder filter)
- [ ] tests/test_checks.py (AC3, AC4, AC5)
- AC3, AC4, AC5

## T4 — classify
- [ ] classify(skill) -> {category, purpose<=120, status, reasons}
- [ ] status rules: BROKEN (FRONTMATTER/NAME/SECRET/NESTED), WARNING (REF/DESC_SHORT), OK
- [ ] tests/test_classify.py (AC6)
- AC6

## T5 — report
- [ ] render(findings, classifications, 'terminal'|'md'|'json')
- [ ] terminal compact; md one `## ` per skill + defect table; json valid dict
- [ ] tests/test_report.py (AC7)
- AC7

## T6 — fix (safe-only)
- [ ] apply_fixes(findings, root, dry_run) -> diffs
- [ ] NESTED_DUPLICATE remove inner; accent REF_ROTA patch; missing cross-ref stub
- [ ] abort if secret finding touches same file
- [ ] tests/test_fix.py (AC8)
- AC8

## T7 — fixtures + full suite + coverage
- [ ] tests/fixtures/ tree: >=8 skills, dup-name pair, nested dup, broken YAML,
      missing+present script, real+placeholder secret
- [ ] pytest runs offline; coverage measured (AC9)
- AC9

## T8 — docs + packaging
- [ ] README.md (H1, badge, quick-start, license), RESEARCH.md
- [ ] `pip install -e .` + `skill-auditor --help` (AC10)
- AC10

## T9 — Verify + GitHub
- [ ] Run all ACs, paste raw output
- [ ] git init isolation, commit, gh repo create --source . --push (at ~90%)
