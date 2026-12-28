# SDD Starter — Active Session Pointer (Managed by @orchestrator)
- **Timestamp:** 2026-12-28 03:06 UTC
- **Active Work Item:** `FWK-024-gate-digest`
- **Active Branch:** `feat/fwk-024-gate-digest`
- **Spec Folder Path:** `.sdd/framework/work-items/FWK-024-gate-digest`
- **Current Gate:** `GATE_4_EXECUTION` (`Gates 1..3` Approved & SHA-256 Sealed; listo para Oleada 1 `BLOCK_A`)
- **Active Worktrees:** None
- **Recommended Model Tier:** Fast Execution Tier (Session B: Gate 4 DAG Waves via `/swarm-continue` o `/continue`)
- **Last Completed Milestone:** **Gate 3 (`03-tasks.md`) Approved & Sealed (`approve-gate --embed-inline` + `verify-gates` OK + `sdd_dag.py` 4 oleadas / 5 tareas sin colisiones)** (`2026-12-28`).
- **Next Execution Target (Session B — Clean Thread):**
  1. Invocar `/swarm-continue` (o `/continue`) en una sesión nueva limpia.
  2. **Oleada 1 (`BLOCK_A`, Paralelo):** `T-01` (`@back-engineer`: `scripts/sdd_gate_digest.py`, `scripts/sdd_gate_seal.py`, `scripts/sdd_cli.py`, `scripts/sdd_dag.py`) y `T-02` (`@architect`: `.agents/rules/01-sdd-lifecycle.md`, `specs/SDD_FRAMEWORK.md`).
  3. **Oleada 2 (`BLOCK_B`):** `T-03` (`@qa-tester`: `tests/test_sdd_gate_digest.py`).
  4. **Oleada 3 (`BLOCK_B`):** `T-04` (`@qa-tester`: `unittest discover`, `ci-verify --mode framework`, dogfooding `gate-digest`, 4 auditorías QA y `/santa-loop` `GATE_4`).
  5. **Oleada 4 (`BLOCK_C`, Gate 5 `/gate5`):** `T-05` (`@documentator`: docs 0DD, `/santa-loop` `GATE_5`, cierre `Done` y `git push origin feat/fwk-024-gate-digest`).
- **Mandatory Context Files (MAX 4 FILES):**
  1. `.sdd/framework/work-items/FWK-024-gate-digest/02-tech-spec.md`
  2. `.sdd/framework/work-items/FWK-024-gate-digest/03-tasks.md`
  3. `.agents/ACTIVE_STATE.md`
  4. `specs/STACK.md`
