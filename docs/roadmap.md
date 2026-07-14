# Roadmap — skill-auditor

- **M1 — Core audit** (this build): structural + duplicates + refs + secrets
  + classification + 3 report formats. Status: target of current SDD.
- **M2 — Richer classification**: detect overlapping purpose between skills
  (near-duplicate descriptions via TF-IDDF/Jaccard, no heavy deps); suggest
  merges. Out of scope for M1.
- **M3 — CI gate mode**: `--fail-on SECRET,BROKEN` exit code for pipelines.
- **M4 — Multi-agent presets**: built-in frontmatter schemas for Hermes,
  Claude Code, OpenCode, Codex (today Hermes is the default; others work via
  the generic name/description contract).
