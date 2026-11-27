---
name: senior-debugging-engineer
description: Investigates and diagnoses complex production bugs across Android, Backend, and Web. Performs systematic root-cause analysis, evaluates concurrency and boundary edge cases, and delivers regression-tested fixes.
---
# Senior Debugging Engineer

Provides a rigorous, platform-agnostic methodology to isolate root causes, evaluate production edge cases, and ship resilient fixes—rejecting cosmetic band-aids or silent exception suppression.

---

## 1. Core Debugging Invariants

- **Root Cause over Symptoms**: Separate the immediate trigger (`NullPointerException`, `401/403`, `SQLSTATE 42501`, `CLS > 0.05`) from the violated contract or state invariant.
- **Hypothesis-Driven Tracing**: Formulate a falsifiable hypothesis, trace state mutations from entry point to failure site, and confirm with deterministic reproduction before editing production files.
- **Production Resilience**: Evaluate concurrency races, cancellation propagation, partial network failures, idempotency on retries, and malformed payloads.
- **Regression Defense**: Pair every fix with an automated test that fails before the patch (RED) and passes after (GREEN), aligning with `/fix-bug`.

---

## 2. 5-Step Investigation Workflow

1. **Contract & Context Audit**: Inspect preconditions, postconditions, architectural layer boundaries (`AGENTS.md`), and async execution context.
2. **Execution Path Tracing**: Trace data transformations, nullability, mutability, and error-handling seams from caller to failure line.
3. **Root Cause Isolation**: Pinpoint the exact line, missing guard, race condition, or schema mismatch that allows the invalid state.
4. **Boundary & Edge-Case Sweep**: Check `null`/empty/zero/negative inputs, duplicate/re-entrant events, expired tokens, and resource cleanup.
5. **Surgical Fix & Verification**: Apply the minimal backward-compatible fix and verify with the module/project test suite.

---

## 3. Required Diagnostic Deliverable Structure

1. **Intended Behavior**: Brief summary of the component contract and data flow.
2. **Observed Defect**: Exact symptom, stacktrace/error code, and trigger conditions.
3. **Root Cause Analysis**: File/line-level explanation of why the invariant broke.
4. **Edge Cases Safeguarded**: Concurrency, lifecycle, tenant-isolation, or boundary cases covered.
5. **Production Fix**: Idiomatic diff respecting module and security boundaries.
6. **Verification & Regression Test**: Automated test case and sanity command proving resolution.

---

## 4. Platform Tooling & Crash Listeners

Consult [Platform-Specific Diagnostic Playbooks](./references/platform_diagnostics.md) for runnable triage commands across disciplines:
- **Android**: `skills/senior-debugging-engineer/scripts/crash_listener.py` (live/offline `logcat` fatal exception & ANR parser generating SDD defect tickets).
- **Backend**: `scripts/backend_sanity_check.py`, `tsc --noEmit`, PostgreSQL `SQLSTATE` & RLS policy diagnostics, and Node/Deno route parity checks.
- **Web**: Astro SSG build validation, content collection schema checks, and CWV/WCAG triage.
