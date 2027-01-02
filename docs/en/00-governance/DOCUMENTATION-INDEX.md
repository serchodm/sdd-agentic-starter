<p align="right">
  <strong>🇬🇧 English (EN-GB)</strong> | <a href="../../es/00-governance/DOCUMENTATION-INDEX.md">🇪🇸 Español (ES-ES)</a>
</p>

# Functional Documentation Index (`00-governance`)

## Product Information
- **Product:** `sdd-agentic-starter` (Agentic Starter Template under Spec-Driven Development)
- **Brief description:** Multi-stack template governed by SDD quality gates (`Gate S0`, `Gate 0` to `Gate 6`), featuring an inert catalogue of archetypes, universal specialists, and technology packs activated deterministically and *fail-closed*, including offline UI/UX governance (`capability-ui-design`), unified DAG orchestration, CI-agnostic verification (`sdd ci-verify`), `Gate 6` release readiness (`sdd release`), brownfield adoption (`sdd adopt`), and *Spec Drift* / *Strangler Fig* detection (`sdd drift`).
- **Current version / functional baseline:** `v1.7.0` (`RFC-013` complete: `FWK-024` + `FWK-023`; `FWK-001`..`FWK-031`; `RFC-001` v2 through `RFC-017` — includes Portfolio/Epics `sdd portfolio`, `L4/L5` Core Governance + Enterprise Packs, `sdd approve-gate` Flag Synchronisation, *Skills-First* Unification in Antigravity (`29` Core + `109` Pack = `138` total skills, `0` `.agents/workflows/`), `/swarm-continue`, Transactional Pruning `sdd_sync_prune.py`, Gate 1 Dual-Layer Clarity, Anti-Fatigue Decision Digest `./sdd gate-digest`, and Risk-Based Lightweight Micro-Change Lane `/micro-change` `MICRO-XXX`)
- **Global status:** `Verified` (for completed items `FWK-001`..`FWK-031` including `FWK-024` and `FWK-023`, `210/210` deterministic offline tests passing across `21` suites, `57` `.py` files `<= 500L` `OVER_500=0`); user application pending Gate S0
- **Functional owner:** `@documentator` (supervised by `@orchestrator`)

---

## How to Use This Documentation

1. This documentation follows the modular standard in [`FUNCTIONAL_DOCUMENTATION_STANDARD.md`](../../standards/FUNCTIONAL_DOCUMENTATION_STANDARD.md): it contains exclusively artefacts with confirmed real content; no empty folders or unbacked templates are created.
2. Each document explicitly distinguishes between **Confirmed** facts (supported by approved specifications and verified by tests) and future **Excluded / Deferred** scope (project features after Gate S0).
3. All functional literature maintains strict **1:1** parity between [`docs/es/`](../../es/README.md) and [`docs/en/`](../README.md).

---

## 1. Functionality (`02-functional`)
- [**`MOD-001`: Reliable Pack Materialisation and Activation**](../02-functional/modules/MOD-001/pack-materialization.md) (`Verified` — covers `FWK-001`: `RF-001`..`RF-010`, `RN-01`..`RN-05`, operational flows, and BDD acceptance criteria 1–7).
- [**`MOD-002`: `capability-ui-design` Pack, Visual Governance, and SDD Quality Gates**](../02-functional/modules/MOD-002/capability-ui-design.md) (`Verified` — covers `FWK-002` and `FWK-003`: `RF-001`..`RF-012`, `RN-01`..`RN-07` of FWK-002; `RF-001`..`RF-010`, `RN-01`..`RN-05` of FWK-003, `sdd_tokens_validator.py` validator, Gate 4 bi-level flows, and 45 offline tests).
- [**`MOD-003`: Gate Terminology, Status, and DAG Graph Unification**](../02-functional/modules/MOD-003/gate-terminology-unification.md) (`Verified` — covers `FWK-004`..`FWK-031` / `RFC-002`..`RFC-017`: canonisation of `Gate S0` / `Gate 0..6` / `Micro-Gate`, `Block`, `Session Phase`, P0 security, `sdd:ownership-map` + `critical: true`, DAG `Write-Set`, SHA-256 gate sealing, `sdd ci-verify`, `sdd release`, `sdd adopt`, `sdd drift` + `done_sha`, `sdd portfolio`, `L4/L5` governance, *Skills-First* unification `29` Core / `138` skills, `/swarm-continue`, transactional `sdd_sync_prune.py`, Gate 1 Dual-Layer Clarity, Decision Digest `sdd gate-digest`, and lightweight `/micro-change` `MICRO-XXX` lane).

## 2. Traceability and Technical Knowledge (`06-traceability` / `knowledge`)
- [**Bidirectional Traceability Matrix (0DD)**](../../traceability/TRACEABILITY-MATRIX.md)
- [**Architecture Decision Records (`ADRS.md`)**](../../knowledge/ADRS.md) *(includes `ADR-001` through `ADR-019`)*
- [**System Topology (`SYSTEM_TOPOLOGY.md`)**](../../knowledge/SYSTEM_TOPOLOGY.md)
- [**Data Models (`DATA_MODELS.md`)**](../../knowledge/DATA_MODELS.md)
- [**Interface and CLI Catalogue (`API_CATALOG.md`)**](../../knowledge/API_CATALOG.md)

---

## Status and Risks

| Aspect | Current Situation (Confirmed) |
| :--- | :--- |
| **Approved and verified artefacts** | `MOD-001` (`FWK-001`, `FWK-006`, `FWK-009`), `MOD-002` (`FWK-002` and `FWK-003`), and `MOD-003` (`FWK-004`..`FWK-031` completed including `FWK-024` and `FWK-023`: `210` deterministic offline tests passing across `21` modules in `tests/`, `57` `.py` files `<= 500L` `OVER_500=0`). |
| **Open decisions** | None across completed `v1.7.0` work items (`RFC-013` 100% implemented and closed with `FWK-024` and `FWK-023`). |
| **Mitigated risks in this baseline** | Accidental activation via prose (`FWK-001`), always-on pollution (`ADR-002`), ECC `design-system` collision / `npx` execution (`ADR-003`), Windows SHA-256 CRLF corruption and visual drift (`ADR-004`), `Gate 00` vs `Gate 0` collision (`ADR-005`), P0 fail-open vectors (`ADR-006`), context bloat (`ADR-007`), multi-worktree races (`ADR-008`), post-approval mutation of Gates 1..3 (`ADR-009`), `HOTFIX`/`SPIKE` gaps and direct `main` merge (`ADR-010`), CI lock-in (`ADR-011`), unverified releases (`ADR-012`), destructive brownfield scaffolding (`ADR-013`), undetected Spec Drift (`ADR-014`), epic DAG cycles (`ADR-015`), legacy workflow collisions / unsafe pruning in `sdd sync` (`ADR-016` / `FWK-022`), Gate 1 cognitive friction / rubber-stamping + `CORE_AGENT_FILES` v1.x sync (`ADR-017` / `FWK-031`), multi-gate review fatigue / sealing with open `AMB-###`, unapproved `SCR-###` visual gates, DAG errors, or `legacy-readonly` writes (`ADR-018` / `FWK-024`), and micro-evolution ceremony friction / critical-zone shortcuts, `> 80L` scope creep, split-comment spoofing, or post-`Done` drift (`ADR-019` / `FWK-023`). |
| **Next steps (outside this baseline)** | Gate S0 of user project in `specs/STACK.md` (via `sdd-bootstrap` or `./sdd adopt`). |
