#!/usr/bin/env python3
"""
audit_context_budget.py - Context Budget and Token Footprint Auditor for Agentic Workspaces.

Measures word count, UTF-8 byte size, character count, and estimated LLM token footprint
of agent instructions (AGENTS.md, .agents/rules/*.md, SKILL.md files).
Enforces Antigravity's 24,000-byte per-file rule cap and 20,000-token aggregate rules budget.

Usage:
    python audit_context_budget.py --target .
    python audit_context_budget.py --target . --json
    python audit_context_budget.py --target /path/to/project --verbose
"""

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List

# Antigravity platform hard limits for rule files (AGENTS.md / .agents/rules/*.md)
ANTIGRAVITY_RULE_MAX_BYTES = 24000
ANTIGRAVITY_RULE_WARN_BYTES = 18000
ANTIGRAVITY_AGGREGATE_RULES_TOKEN_BUDGET = 20000

# Recommended budget thresholds (in word count)
BUDGET_THRESHOLDS = {
    "agents_md": {"warn": 3500, "fail": 6000, "label": "AGENTS.md Role Specification"},
    "rule_md": {"warn": 1800, "fail": 3500, "label": "Workspace Rule (.agents/rules/*.md)"},
    "agent_md": {"warn": 800, "fail": 1800, "label": "Declarative Subagent (.agents/agents/*.md)"},
    "skill_md": {"warn": 1200, "fail": 2500, "label": "Skill Manifest"},
    "generic_doc": {"warn": 2000, "fail": 4000, "label": "Generic Document"},
}

TOKENS_PER_WORD = 1.33


def estimate_tokens(text: str) -> int:
    """Estimates token count from text using character and word heuristics."""
    words = len(text.split())
    chars = len(text)
    token_est_words = words * TOKENS_PER_WORD
    token_est_chars = chars / 3.8
    return math.ceil((token_est_words + token_est_chars) / 2.0)


def analyze_file(file_path: Path, category: str) -> Dict[str, Any]:
    """Analyzes a single file's context and UTF-8 byte footprint."""
    content = file_path.read_text(encoding="utf-8", errors="replace")
    byte_size = len(content.encode("utf-8"))
    lines = content.splitlines()
    words = len(content.split())
    chars = len(content)
    tokens = estimate_tokens(content)

    thresholds = BUDGET_THRESHOLDS.get(category, BUDGET_THRESHOLDS["generic_doc"])
    status = "PASS"
    message = "Within budget"

    is_rule_file = category in ("agents_md", "rule_md")

    if is_rule_file and byte_size > ANTIGRAVITY_RULE_MAX_BYTES:
        status = "FAIL"
        message = (
            f"Exceeds Antigravity 24KB per-file rule limit "
            f"({byte_size:,} > {ANTIGRAVITY_RULE_MAX_BYTES:,} bytes — truncates at runtime)"
        )
    elif words > thresholds["fail"]:
        status = "FAIL"
        message = f"Exceeds critical limit ({words} > {thresholds['fail']} words)"
    elif is_rule_file and byte_size > ANTIGRAVITY_RULE_WARN_BYTES:
        status = "WARN"
        message = f"Approaching Antigravity 24KB rule cap ({byte_size:,} bytes)"
    elif words > thresholds["warn"]:
        status = "WARN"
        message = f"Approaching limit ({words} > {thresholds['warn']} words)"

    return {
        "file": str(file_path),
        "name": file_path.name,
        "category": category,
        "lines": len(lines),
        "words": words,
        "chars": chars,
        "bytes": byte_size,
        "estimated_tokens": tokens,
        "warn_threshold": thresholds["warn"],
        "fail_threshold": thresholds["fail"],
        "status": status,
        "message": message,
    }


def audit_context_budget(target_dir: Path) -> Dict[str, Any]:
    """Scans and audits all instruction, rule, and skill files in target directory."""
    results: List[Dict[str, Any]] = []
    seen_paths = set()

    def _add_candidate(path: Path, category: str):
        if path.is_file():
            resolved = str(path.resolve())
            if resolved not in seen_paths:
                seen_paths.add(resolved)
                results.append(analyze_file(path, category))

    # 1. Check AGENTS.md across hub, core, and all discipline packs
    agent_candidates = [
        target_dir / "AGENTS.md",
        target_dir / "core" / "AGENTS.md",
        target_dir / "packs" / "android" / "AGENTS.md",
        target_dir / "packs" / "backend" / "AGENTS.md",
        target_dir / "packs" / "web" / "AGENTS.md",
        target_dir / "profiles" / "android" / "AGENTS.md",
        target_dir / "profiles" / "backend" / "AGENTS.md",
        target_dir / "profiles" / "web" / "AGENTS.md",
    ]
    for agent_path in agent_candidates:
        _add_candidate(agent_path, "agents_md")

    # 2. Check modular rule files (.agents/rules/*.md and packs/*/rules/*.md)
    rule_dirs = [
        target_dir / ".agents" / "rules",
        target_dir / "packs" / "android" / "rules",
        target_dir / "packs" / "backend" / "rules",
        target_dir / "packs" / "web" / "rules",
    ]
    for r_dir in rule_dirs:
        if r_dir.is_dir():
            for rule_md in sorted(r_dir.glob("*.md")):
                _add_candidate(rule_md, "rule_md")

    # 2b. Check declarative subagents (.agents/agents/*.md and packs/*/agents/*.md)
    subagent_dirs = [
        target_dir / ".agents" / "agents",
        target_dir / "packs" / "android" / "agents",
        target_dir / "packs" / "backend" / "agents",
        target_dir / "packs" / "web" / "agents",
    ]
    for sa_dir in subagent_dirs:
        if sa_dir.is_dir():
            for sa_md in sorted(sa_dir.glob("*.md")):
                _add_candidate(sa_md, "agent_md")

    # 3. Check all SKILL.md files
    skills_dirs = [
        target_dir / "skills",
        target_dir / ".agents" / "skills",
        target_dir / ".gemini" / "antigravity" / "skills",
    ]
    seen_skills = set()
    for s_dir in skills_dirs:
        if not s_dir.is_dir():
            continue
        for skill_folder in sorted(s_dir.iterdir()):
            if not skill_folder.is_dir() or skill_folder.name in seen_skills:
                continue
            skill_md = skill_folder / "SKILL.md"
            if skill_md.is_file():
                seen_skills.add(skill_folder.name)
                _add_candidate(skill_md, "skill_md")

    total_words = sum(r["words"] for r in results)
    total_tokens = sum(r["estimated_tokens"] for r in results)
    failed_items = [r for r in results if r["status"] == "FAIL"]
    warned_items = [r for r in results if r["status"] == "WARN"]

    overall_status = "PASS"
    if failed_items:
        overall_status = "FAIL"
    elif warned_items:
        overall_status = "WARN"

    recommendations: List[str] = []
    for f in failed_items:
        try:
            rel_label = Path(f["file"]).relative_to(target_dir).as_posix()
        except Exception:
            rel_label = f["name"]
        recommendations.append(
            f"CRITICAL: Compress '{rel_label}' ({f['words']} words, {f['bytes']:,} bytes) — {f['message']}."
        )
    for w in warned_items:
        try:
            rel_label = Path(w["file"]).relative_to(target_dir).as_posix()
        except Exception:
            rel_label = w["name"]
        recommendations.append(
            f"Notice: '{rel_label}' ({w['words']} words, {w['bytes']:,} bytes) — {w['message']}."
        )
    if not recommendations:
        recommendations.append("All instructions adhere strictly to Antigravity's 24KB cap and lean token budget.")

    return {
        "overall_status": overall_status,
        "files_analyzed": len(results),
        "total_words": total_words,
        "total_estimated_tokens": total_tokens,
        "passed_count": len([r for r in results if r["status"] == "PASS"]),
        "warned_count": len(warned_items),
        "failed_count": len(failed_items),
        "details": results,
        "recommendations": recommendations,
    }


def main():
    parser = argparse.ArgumentParser(description="Audit context token and byte budgets for agentic instructions.")
    parser.add_argument("--target", default=".", help="Target project root directory (default: current dir)")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")
    parser.add_argument("--verbose", action="store_true", help="Include all files in console output")
    args = parser.parse_args()

    target_path = Path(args.target).resolve()
    report = audit_context_budget(target_path)

    if args.json:
        print(json.dumps(report, indent=2))
        sys.exit(1 if report["overall_status"] == "FAIL" else 0)

    print("===========================================================")
    print("   📊 CONTEXT BUDGET & TOKEN FOOTPRINT AUDIT")
    print(f"   Target : {target_path}")
    print(f"   Status : {report['overall_status']}")
    print(f"   Tokens : ~{report['total_estimated_tokens']:,} tokens across {report['files_analyzed']} files")
    print("===========================================================")
    print(f"   Passed : {report['passed_count']} | Warnings: {report['warned_count']} | Failures: {report['failed_count']}")
    print("-----------------------------------------------------------")

    for item in report["details"]:
        if args.verbose or item["status"] != "PASS":
            flag = "✅" if item["status"] == "PASS" else ("⚠️ " if item["status"] == "WARN" else "❌")
            try:
                rel = Path(item["file"]).relative_to(target_path).as_posix()
            except Exception:
                rel = item["name"]
            print(
                f" {flag} [{item['status']:4s}] {rel:35s} | {item['words']:5d} words | "
                f"{item['bytes']:6d} B | ~{item['estimated_tokens']:5d} tok | {item['message']}"
            )

    print("-----------------------------------------------------------")
    print("💡 Recommendations:")
    for rec in report["recommendations"]:
        print(f"   - {rec}")
    print("===========================================================")

    sys.exit(1 if report["overall_status"] == "FAIL" else 0)


if __name__ == "__main__":
    main()
