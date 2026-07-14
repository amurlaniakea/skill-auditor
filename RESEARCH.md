# RESEARCH — skill-auditor

## Thesis (the problem)

AI-agent skill directories are untrusted, organically-grown codebases. Across
Hermes, Claude Code, OpenCode, Codex and custom agents, a skill collection is
the executable prompt surface of the agent: it is loaded, runs shell commands,
and (in security skills) is trusted with credential-handling guidance. Yet
these collections are rarely audited. In a real 200-skill Hermes collection we
found, by direct filesystem audit:

- a **nested duplicate folder** (`software-development/software-development/
  software-development/`) that caused an active `name` collision at runtime and
  carried a double-escaping bug;
- a **broken reference** caused by an accent typo (`anti-evasión` vs
  `anti-evasion`);
- a **missing reference** (`sonarcloud-analysis-method-diagnosis.md`) with no
  destination anywhere in the repo;
- several skills citing scripts/`references` that were never shipped.

Secret hygiene was, on that collection, clean (only documentation placeholders).
But "clean because we looked once" is not a process. `skill-auditor` makes the
process repeatable.

## Method

1. **Discovery** — recursive walk for `SKILL.md` (deterministic, sorted).
2. **Frontmatter** — `pyyaml.safe_load` with a conservative regex fallback when
   pyyaml is absent. Multiline `|` / `>-` blocks are preserved as real text
   (a naive regex parser misreads them as 1-char descriptions — this was the
   exact false-positive class in an earlier ad-hoc audit script, and is the
   regression test `test_frontmatter.py::test_valid_multiline_description_not_flagged_empty`).
3. **Duplicate detection** — `name` value collisions across the collection, and
   folder self-nesting `X/X/.../X` with run-length ≥ 3 (only the innermost is
   the removable copy).
4. **Reference resolution** — extract `scripts/` `references/` `templates/`
   `assets/` mentions and check file existence inside the skill folder.
   Runtime paths (`/tmp/`, `/opt/`, `/mnt/`), container paths, and placeholder
   tokens (`<var>`, `{var}`) are ignored to avoid false positives.
5. **Secret scan** — regex over every file in the skill folder for cloud/LLM
   keys, private keys, and `password=`/`api_key=`/`token=`/`secret=` assignments.
   A placeholder allowlist filters documentation samples so they are NOT
   reported as findings.
6. **Classification** — category (top folder), one-line purpose (first sentence
   of `description`, ≤120 chars), and health status derived from findings.
7. **Reporting** — terminal (default), Markdown (one section per skill + defect
   table), JSON (machine-readable for CI gates).
8. **Fix (opt-in)** — safe-only, diff-first, secret-safe.

## Framework mapping

- **OWASP Top 10 for LLM Applications** — *LLM06 (Sensitive Information
  Disclosure)*: the secret scan directly targets hardcoded credentials in the
  agent's prompt surface. *LLM08 (Excessive Agency)*: dangling references and
  broken skills degrade the reliability of tool invocation.
- **NIST SP 800-218 (SSDF)** — *PW (Protect)**: secret hygiene; *RV (Review)**:
  structural review of the prompt/code surface.
- **Zero-Trust / Supply-chain** — a skill collection is a software supply chain
  for the agent; auditing it is the equivalent of `npm audit` for dependencies.

## Honesty notes

- This tool checks **integrity and hygiene**, not whether the *advice* inside a
  skill is correct. A skill can be structurally perfect and still give bad
  guidance.
- The secret scanner uses pattern matching, not a secrets engine; it will miss
  novel encodings and may flag an unusual-but-legitimate token. The placeholder
  allowlist is intentionally conservative to minimize false positives.
- All acceptance criteria (AC1–AC10) are verified by the pytest suite with raw
  output; coverage is measured (`pytest --cov`), not asserted from memory.
