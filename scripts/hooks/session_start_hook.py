#!/usr/bin/env python3
"""
session_start_hook.py - Antigravity SessionStart lifecycle hook.
Runs lightweight ecosystem health verification on session startup and injects
a system warning only when critical violations (FAIL) are detected.
"""

import json
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def _read_stdin_json(timeout_sec: float = 0.5) -> dict:
    if sys.stdin is None or sys.stdin.isatty():
        return {}
    buf = []

    def _reader():
        try:
            buf.append(sys.stdin.read())
        except Exception:
            pass

    t = threading.Thread(target=_reader, daemon=True)
    t.start()
    t.join(timeout=timeout_sec)
    if buf and buf[0].strip():
        try:
            return json.loads(buf[0])
        except Exception:
            return {}
    return {}


def _resolve_target_root(input_data: dict) -> Path:
    cwd = input_data.get("cwd")
    if cwd and Path(cwd).is_dir():
        return Path(cwd).resolve()
    ws = input_data.get("workspacePaths") or []
    if ws and Path(ws[0]).is_dir():
        return Path(ws[0]).resolve()
    return ROOT


def main():
    try:
        input_data = _read_stdin_json()

        target_root = _resolve_target_root(input_data)

        candidates = [
            target_root / "skills" / "ecosystem-optimizer" / "scripts" / "ecosystem_audit.py",
            target_root / ".agents" / "skills" / "ecosystem-optimizer" / "scripts" / "ecosystem_audit.py",
            ROOT / "skills" / "ecosystem-optimizer" / "scripts" / "ecosystem_audit.py",
            ROOT / ".agents" / "skills" / "ecosystem-optimizer" / "scripts" / "ecosystem_audit.py",
        ]
        audit_script = next((c for c in candidates if c.is_file()), None)

        if audit_script is not None:
            if str(audit_script.parent) not in sys.path:
                sys.path.insert(0, str(audit_script.parent))
            from ecosystem_audit import run_full_ecosystem_audit

            report = run_full_ecosystem_audit(target_root, profile="auto", check_spokes=False)
            status = report.get("overall_status", "PASS")
            if status == "FAIL":
                reasons = []
                if report.get("budget", {}).get("overall_status") == "FAIL":
                    reasons.append("context/rule byte budget exceeded")
                if report.get("leakage", {}).get("status") == "FAIL":
                    n = report["leakage"].get("violations_count", 0)
                    reasons.append(f"{n} cross-platform leakage violation(s)")
                if report.get("schemas", {}).get("status") == "FAIL":
                    n = report["schemas"].get("failed", 0)
                    reasons.append(f"{n} invalid Draft-07 schema(s)")
                if report.get("pruning", {}).get("status") == "FAIL":
                    n = report["pruning"].get("contradictions_count", 0)
                    reasons.append(f"{n} rule contradiction(s)")
                detail = ", ".join(reasons) if reasons else "critical violation(s)"
                msg = (
                    f"[Ecosystem Health Gate] Startup audit reported FAIL ({detail}). "
                    "Run `python scripts/workflow.py audit` to inspect and remediate."
                )
                print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}))
                return

        print(json.dumps({}))
    except Exception:
        print(json.dumps({}))


if __name__ == "__main__":
    main()
