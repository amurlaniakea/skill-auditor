# Mission — skill-auditor

## Why this exists

AI agent skill collections (Hermes, Claude Code, OpenCode, Codex, custom
agents) grow organically: people copy skills, an agent self-edits a skill,
a folder gets duplicated inside itself, a reference script is promised but
never shipped, a API key gets pasted "just for testing". The result is a
collection of 100–200+ skills where nobody knows what is broken.

skill-auditor is a standalone, dependency-light CLI that audits a skills
directory the way a security engineer would audit an untrusted codebase:
- structural integrity (YAML frontmatter, names, duplicates, nested dupes)
- dangling references (scripts/references/templates the SKILL.md cites but
  the skill folder does not contain)
- secret hygiene (hardcoded keys/tokens/passwords, with placeholder filtering)
- plain-language classification: for every skill, WHAT it does, its
  category, and its functional status, so a non-expert can read the report.

## Goal

One command:

    skill-auditor /path/to/skills --report md

produces a human-readable report that classifies every skill, flags every
real defect (not false positives), and explains in plain language what each
skill is for and whether it is healthy.

## Fix mode (opt-in, safe-only)

`--fix` is OFF by default. When enabled (`skill-auditor /path --fix`), it
applies ONLY provably-safe, reversible corrections and prints every change
as a diff before applying it:
- remove a nested duplicate skill folder (the inner copy, keeping the
  canonical outer one);
- fix a broken reference caused by an accent/typo when the correct target
  file exists in the same skill folder;
- create a minimal index stub for a missing reference whose real content
  lives in another skill in the same repo (cross-link redirect, no invented
  technical content).
It NEVER: edits secret values, rewrites skill prose, or deletes a skill that
is the sole copy. Fix is the human's decision, executed with full visibility.

## Non-goals

- Not a general skill editor. Outside `--fix` safe cases it reports only.
- Not agent-specific beyond sensible defaults. Hermes is the primary target
  (SKILL.md frontmatter), but any agent using `name`/`description` markdown
  frontmatter is auditable.
- Not a linter for the *content quality* of a skill's prose. It checks
  integrity and hygiene, not whether the advice in the skill is good.
