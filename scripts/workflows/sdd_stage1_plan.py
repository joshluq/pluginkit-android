"""
sdd_stage1_plan.py — Antigravity `run_workflow` Dynamic Pipeline for SDD Stage 1 (PO -> Architect).

Executes Stage 1 with least-privilege native subagents (`product-owner` -> `*-architect`),
enforcing Draft-07 handoff schemas directly via Antigravity's `finish` contract, and halts
cleanly at the Human-in-the-Loop (HITL) approval gate without touching production code.

Invoke via `run_workflow`:
    run_workflow(
        ScriptPath="scripts/workflows/sdd_stage1_plan.py",
        Description="SDD Stage 1: PO & Architecture Refinement",
        Args={"change_id": "KILOMENOS-10", "requirement": "Sync push tokens...", "profile": "android"}
    )
"""

import json
from pathlib import Path

ws_root = Path(WORKSPACES[0])
change_id = args.get("change_id", "FEAT-100")
requirement = args.get("requirement", "Refine ticket and author OpenSpec Stage 1 artifacts.")
profile = args.get("profile", "android").lower()

ARCHITECT_BY_PROFILE = {
    "android": "mobile-architect",
    "backend": "backend-architect",
    "web": "web-architect",
}
arch_type = ARCHITECT_BY_PROFILE.get(profile, "mobile-architect")


def _load_schema(name: str) -> dict:
    for base in (ws_root / "core" / "schemas", ws_root / "schemas"):
        p = base / name
        if p.is_file():
            return json.loads(p.read_text(encoding="utf-8"))
    return {"type": "object"}


po_schema = _load_schema("po_to_architect_handoff.schema.json")
arch_schema = _load_schema("architect_to_dev_handoff.schema.json")

phase("Stage 1A — Product Owner Specification")
log(f"Starting PO refinement for {change_id} (profile={profile})")

po_handoff = await agent(
    prompt=(
        f"Refine change '{change_id}' for platform '{profile}'.\n"
        f"Business Requirement:\n{requirement}\n\n"
        f"1. Create/update `openspec/changes/{change_id}/proposal.md`, `specs/delta_spec.md`, and `docs/prd/PRD-{change_id}.md`.\n"
        f"2. Write `handoffs/po_to_architect_{change_id}.json` and return that exact JSON payload via `finish`."
    ),
    schema=po_schema,
    role=f"Product Owner ({change_id})",
    type_name="product-owner",
    workspace="inherit",
    model="pro",
)
log(f"PO handoff validated for {change_id}: PRD={po_handoff.get('prd_path')}")

phase("Stage 1B — Platform Architecture & Contracts")
arch_handoff = await agent(
    prompt=(
        f"Design the {profile.upper()} architecture for '{change_id}'.\n"
        f"Validated PO Handoff:\n{json.dumps(po_handoff, indent=2)}\n\n"
        f"1. Author `docs/adr/ADR-{change_id}.md`, `docs/specs/COMP-SPEC-{change_id}.md`, and `openspec/changes/{change_id}/design.md`.\n"
        f"2. Do NOT create or edit production code files (Stage 1 Zero Code rule).\n"
        f"3. Write `handoffs/architect_to_dev_{change_id}.json` and return that exact JSON payload via `finish`."
    ),
    schema=arch_schema,
    role=f"Software Architect ({profile})",
    type_name=arch_type,
    workspace="inherit",
    model="pro",
)
log(f"Architecture handoff validated: COMP-SPEC={arch_handoff.get('component_spec_path')}")

print(
    json.dumps(
        {
            "status": "AWAITING_HITL_APPROVAL",
            "change_id": change_id,
            "profile": profile,
            "prd_path": po_handoff.get("prd_path"),
            "adr_path": arch_handoff.get("adr_path"),
            "component_spec_path": arch_handoff.get("component_spec_path"),
        },
        indent=2,
    )
)
