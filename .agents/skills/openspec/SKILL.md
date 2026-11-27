---
name: openspec
description: Manages living specifications, delta changes, and SDD lifecycles according to the OpenSpec standard. Automates propose, validate, and archive workflows across Android, Backend, and Web multi-agent architectures.
---

# OpenSpec - Living Specifications & Delta Lifecycle

This skill integrates the **OpenSpec** (`openspec.dev`) standard into the **Agentic Ecosystem**. It bridges the gap between high-level human requirements and deterministic multi-agent execution, organizing all specifications into **Living Specs** (`openspec/specs/`) and manageable **Delta Changes** (`openspec/changes/<change_id>/`).

---

## 1. The OpenSpec 3-Phase Lifecycle

```
    1. PROPOSE (/opsx propose <change_id>)
       └─ Scaffolds openspec/changes/<change_id>/
          ├─ proposal.md       (Business intent, user problem, scope)
          ├─ design.md         (4-Layer Compose, MVI state, ADR)
          ├─ tasks.md          (Actionable checklist for PO, Arch, Dev, QA)
          └─ specs/            (Delta specifications: + Added, ~ Modified)
               ↓
    2. APPLY (/opsx apply <change_id> or /new-feature)
       └─ Multi-agent execution: PO -> Architect -> Staff Dev -> QA Engineer.
       └─ Governed by SDD JSON Schemas and guarded by scripts/verify_ecosystem.py.
               ↓
    3. ARCHIVE (/opsx archive <change_id>)
       └─ Quality Gate asserts 100% tests passed and all tasks checked.
       └─ Delta specs merge into permanent living specs in openspec/specs/.
       └─ Directory moves to openspec/archive/<change_id>/ for historical audit.
```

---

## 2. Available Commands & Tooling

The skill is backed by the CLI tool `scripts/openspec_cli.py`:

### 2.1 Propose a New Change:
```bash
python scripts/openspec_cli.py propose FEAT-002 --title "Export Mileage Report to PDF"
```

### 2.2 Validate Change Artifacts & Checklist:
```bash
python scripts/openspec_cli.py validate FEAT-002
```

### 2.3 Archive Completed & Verified Feature:
```bash
python scripts/openspec_cli.py archive FEAT-002
```

### 2.4 List Active Changes & Living Specs:
```bash
python scripts/openspec_cli.py list
```

---

## 3. How OpenSpec Cooperates with Our Specialized Roles

| OpenSpec Phase | Responsible Role | Key Artifacts & Actions |
| :--- | :--- | :--- |
| **Phase 1: Propose** | **Product Owner** (`/po-digital-experience-fintech`) | Creates `proposal.md` and delta specs with Given/When/Then acceptance criteria (`AC-xx`) and business rules (`BR-xx`). |
| **Phase 1: Architecture** | **Platform Software Architect** (`AGENTS.md`) | Authors `design.md` detailing MVI contracts (Android), Hono/SQL RLS schemas (Backend), or Astro SSG layouts (Web). |
| **Phase 2: Apply** | **Senior Developer** (Platform Pack Skills) | Implements production code and unit/integration tests according to approved contracts; ticks items in `tasks.md`. |
| **Phase 2: Quality Gate** | **QA Engineer** (Platform Quality & Testing Skills) | Verifies 100% `AC-xx` traceability, runs platform sanity checks, and asserts 0 defects. |
| **Phase 3: Archive** | **Workflow Orchestrator** (`workflow.py verify`) | Validates quality gates, merges delta specs into `openspec/specs/`, and archives the change. |
