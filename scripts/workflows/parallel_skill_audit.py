"""
parallel_skill_audit.py — Antigravity `run_workflow` High-Fan-Out Skill & Rule Auditor.

Uses `parallel(...)` and the `flash_lite` tier to concurrently inspect all repository
`SKILL.md` files for trigger clarity, progressive disclosure, and platform isolation.

Invoke via `run_workflow`:
    run_workflow(
        ScriptPath="scripts/workflows/parallel_skill_audit.py",
        Description="Parallel flash_lite audit across all SKILL.md manifests"
    )
"""

import json
from pathlib import Path

ws_root = Path(WORKSPACES[0])
skills_root = ws_root / "skills"
if not skills_root.is_dir():
    skills_root = ws_root / ".agents" / "skills"

skill_files = sorted(
    str(p.relative_to(ws_root)).replace("\\", "/")
    for p in skills_root.glob("*/SKILL.md")
)

ITEM_SCHEMA = {
    "type": "object",
    "required": ["skill", "status", "line_count", "notes"],
    "properties": {
        "skill": {"type": "string"},
        "status": {"type": "string", "enum": ["PASS", "ADVISORY"]},
        "line_count": {"type": "integer"},
        "notes": {"type": "string"},
    },
}

phase(f"Parallel Audit ({len(skill_files)} skills)")
log(f"Fanning out {len(skill_files)} concurrent flash_lite auditors...")

results = await parallel(
    skill_files,
    lambda rel_path: agent(
        prompt=(
            f"Read `{rel_path}` and audit it against Antigravity progressive disclosure rules:\n"
            f"1. Valid single-line YAML `name` and `description` with clear triggers.\n"
            f"2. Concise body (<= 150 lines), offloading bulky schemas to `references/`.\n"
            f"3. Zero hardcoded machine-local `C:/Users/...` paths.\n"
            f"Return your structured verdict via `finish`."
        ),
        schema=ITEM_SCHEMA,
        role=f"Audit {Path(rel_path).parent.name}",
        type_name="research",
        workspace="inherit",
        model="flash_lite",
    ),
)

advisories = [r for r in results if r.get("status") != "PASS"]
log(f"Completed {len(results)} audits: {len(results) - len(advisories)} PASS, {len(advisories)} ADVISORY")
print(json.dumps({"audited": len(results), "advisories": advisories, "results": results}, indent=2))
