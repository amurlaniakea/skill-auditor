# skill-auditor

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL%203.0-blue.svg)](LICENSE)

Audit AI-agent skill collections for **structural integrity**, **dangling
references**, and **hardcoded secrets** — then classify every skill in plain
language so a non-expert can read the report.

Primary target: **Hermes** agent skills (`SKILL.md` with YAML frontmatter),
but any agent using `name`/`description` markdown frontmatter is auditable.

## Why

Skill collections grow to 100–200+ entries nobody reviews. Folders get
duplicated inside themselves, a referenced script is promised but never
shipped, an API key gets pasted "for testing". `skill-auditor` checks all of
that the way a security engineer audits an untrusted codebase — and explains,
in plain language, what each skill is for and whether it is healthy.

## Install

```bash
pip install -e .
# requires Python 3.11+; pyyaml is the only runtime dependency
```

## Usage

```bash
# audit a skills directory (terminal report, read-only)
skill-auditor ~/.hermes/skills

# Markdown report (one section per skill)
skill-auditor ~/.hermes/skills --report md

# Machine-readable JSON (for CI gates / piping)
skill-auditor ~/.hermes/skills --report json

# Safe-only fixes: print diff first, then apply (NEVER touches secrets)
skill-auditor ~/.hermes/skills --fix
```

### What it checks

| Check | Finding kind | Notes |
| --- | --- | --- |
| YAML frontmatter parseable | `FRONTMATTER_ERROR` | multiline `|`/`>-` handled via pyyaml |
| `name` present | `NAME_MISSING` | |
| `description` present & ≥15 chars | `DESC_EMPTY` / `DESC_SHORT` | |
| Duplicate `name` | `NAME_DUPLICADO` | |
| Nested duplicate folder (`X/X/X`) | `NESTED_DUPLICATE` | inner copy flagged |
| Dangling `scripts/`/`references/` refs | `REF_ROTA` | ignores `/tmp`, `/opt`, placeholders |
| Hardcoded secrets | `SECRET` | AWS/GH/OpenAI/Anthropic/Google/Slack/GitLab, private keys, assignments; placeholders filtered |

### Classification

Every skill gets a `category` (top folder), a one-line `purpose`, and a
`status`:

- **OK** — no defects
- **WARNING** — dangling ref or short description (cosmetic, not breaking)
- **BROKEN** — frontmatter error, missing name, duplicate name, nested
  duplicate, or a hardcoded secret

### `--fix` (opt-in, safe-only)

Applies ONLY provably-safe, reversible corrections and prints a diff first:

- remove the **innermost** nested duplicate folder (keeps the canonical outer)
- fix a broken reference caused by an accent/typo when the correct file exists
  in the same skill folder
- create a minimal index stub for a missing reference whose real content lives
  in another skill in the same repo (cross-link redirect, no invented content)

It **never** edits secret values, rewrites skill prose, or deletes the sole
copy of a skill. If a `SECRET` finding touches a file, no fix touches it.

## License

AGPL-3.0-or-later © 2026 Pedro Sordo Martínez — amurlaniakea@gmail.com
