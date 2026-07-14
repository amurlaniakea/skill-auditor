"""report: render findings + classifications in terminal / md / json."""
from __future__ import annotations

import json

from .checks import Finding


def _line(rel, f: Finding) -> str:
    return f"[{f.kind}] {rel} -> {f.detail}"


def render_terminal(skills: list[dict], findings: list[Finding]) -> str:
    """skills: list of classify() dicts keyed by rel."""
    lines = [f"TOTAL SKILLS: {len(skills)}", "=" * 60]
    if findings:
        lines.append("### FINDINGS ###")
        for f in findings:
            lines.append(_line(f.skill, f))
    lines.append("### CLASSIFICATION ###")
    for s in skills:
        lines.append(f"{s['status']:7} {s['category']}/{s['name']}: {s['purpose']}")
    return "\n".join(lines)


def render_md(skills: list[dict], findings: list[Finding]) -> str:
    broken = [f for f in findings]
    out = ["# skill-auditor report", "", f"Total skills audited: **{len(skills)}**", ""]
    if broken:
        out.append("## Defects")
        out.append("")
        out.append("| Skill | Kind | Detail |")
        out.append("| --- | --- | --- |")
        for f in broken:
            out.append(f"| {f.skill} | {f.kind} | {f.detail} |")
        out.append("")
    out.append("## Skills")
    out.append("")
    for s in skills:
        out.append(f"### {s['category']}/{s['name']}")
        out.append(f"- **Status:** {s['status']}")
        out.append(f"- **Purpose:** {s['purpose']}")
        if s["reasons"]:
            out.append("- **Issues:**")
            for r in s["reasons"]:
                out.append(f"  - {r}")
        out.append("")
    return "\n".join(out)


def render_json(skills: list[dict], findings: list[Finding]) -> str:
    payload = {
        "total": len(skills),
        "findings": [
            {"kind": f.kind, "skill": f.skill, "detail": f.detail} for f in findings
        ],
        "skills": [
            {
                "rel": s["_rel"],
                "category": s["category"],
                "name": s["name"],
                "purpose": s["purpose"],
                "status": s["status"],
                "reasons": s["reasons"],
            }
            for s in skills
        ],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def render(skills: list[dict], findings: list[Finding], fmt: str) -> str:
    if fmt == "json":
        return render_json(skills, findings)
    if fmt == "md":
        return render_md(skills, findings)
    return render_terminal(skills, findings)
