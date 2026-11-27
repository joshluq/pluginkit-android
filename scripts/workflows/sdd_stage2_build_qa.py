"""
sdd_stage2_build_qa.py — Antigravity `run_workflow` Dynamic Pipeline for SDD Stage 2 (Dev -> QA + Remediation).

Executes Stage 2 implementation and independent QA verification with bounded remediation cycles (max 3),
enforcing `dev_to_qa_handoff.schema.json` and `qa_verdict_handoff.schema.json` via `finish`.

Invoke via `run_workflow`:
    run_workflow(
        ScriptPath="scripts/workflows/sdd_stage2_build_qa.py",
        Description="SDD Stage 2: Implementation, QA & Remediation Loop",
        Args={"change_id": "KILOMENOS-10", "profile": "android", "workspace": "inherit"}
    )
"""

import json
from pathlib import Path

ws_root = Path(WORKSPACES[0])
change_id = args.get("change_id", "FEAT-100")
profile = args.get("profile", "android").lower()
ws_mode = args.get("workspace", "inherit")
max_cycles = min(int(args.get("max_cycles", 3)), 3)

ROLE_AGENTS = {
    "android": ("senior-android-developer", "android-qa-engineer"),
    "backend": ("senior-backend-developer", "backend-qa-engineer"),
    "web": ("senior-web-developer", "web-qa-engineer"),
}
dev_type, qa_type = ROLE_AGENTS.get(profile, ROLE_AGENTS["android"])


def _load_schema(name: str) -> dict:
    for base in (ws_root / "core" / "schemas", ws_root / "schemas"):
        p = base / name
        if p.is_file():
            return json.loads(p.read_text(encoding="utf-8"))
    return {"type": "object"}


dev_schema = _load_schema("dev_to_qa_handoff.schema.json")
qa_schema = _load_schema("qa_verdict_handoff.schema.json")

remediation_context = ""
final_verdict = None

for cycle in range(max_cycles):
    phase(f"Cycle {cycle} — Senior Developer Implementation")
    dev_handoff = await agent(
        prompt=(
            f"Implement approved Stage 2 change '{change_id}' for platform '{profile}' (remediation_cycle={cycle}).\n"
            f"Read `openspec/changes/{change_id}/design.md` and `handoffs/architect_to_dev_{change_id}.json`.\n"
            f"{remediation_context}\n"
            f"1. Implement production code and unit/integration tests strictly matching the contract.\n"
            f"2. Verify 0 compilation/lint errors and 100% passing unit tests.\n"
            f"3. Write `handoffs/dev_to_qa_{change_id}.json` and return that exact JSON payload via `finish`."
        ),
        schema=dev_schema,
        role=f"Senior Developer (cycle {cycle})",
        type_name=dev_type,
        workspace=ws_mode,
        model="flash",
    )
    log(f"Dev handoff ready (cycle {cycle}): compilation_clean={dev_handoff.get('lint_and_sanity', {}).get('compilation_clean')}")

    phase(f"Cycle {cycle} — Independent QA Verification")
    qa_verdict = await agent(
        prompt=(
            f"Independently verify '{change_id}' for platform '{profile}' (remediation_cycle={cycle}).\n"
            f"Dev Handoff:\n{json.dumps(dev_handoff, indent=2)}\n\n"
            f"1. Verify 100% PRD `AC-xx` coverage and platform sanity checks without editing production code.\n"
            f"2. Write `docs/qa/QA-REPORT-{change_id}.md` and `handoffs/qa_verdict_{change_id}.json`.\n"
            f"3. Return the validated `qa_verdict` JSON object via `finish`."
        ),
        schema=qa_schema,
        role=f"QA Engineer (cycle {cycle})",
        type_name=qa_type,
        workspace=ws_mode,
        model="flash",
    )
    final_verdict = qa_verdict
    verdict_status = qa_verdict.get("verdict")
    log(f"QA verdict (cycle {cycle}): {verdict_status}")

    if verdict_status == "PASS":
        break

    issues = qa_verdict.get("issues", [])
    upstream_blockers = [
        i for i in issues
        if i.get("target_role_for_remediation") in ("Product Owner", "Software Architect")
    ]
    if upstream_blockers:
        log("Upstream PO/Architect defect detected; halting Dev-QA loop per Precedence Hierarchy.")
        break

    remediation_context = f"Remediate QA issues from cycle {cycle}:\n{json.dumps(issues, indent=2)}"

print(json.dumps(final_verdict or {"status": "ESCALATION_HALT"}, indent=2))
