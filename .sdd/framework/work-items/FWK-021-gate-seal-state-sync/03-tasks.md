# Plan de Tareas (DAG): `FWK-021` Sincronización de Estado en `sdd approve-gate`

- **ID:** `FWK-021-gate-seal-state-sync`
- **RFC:** [`RFC-011`](../../rfcs/RFC-011-gate-seal-state-sync.md) (`Aceptado`)
- **Especificación Técnica:** [`02-tech-spec.md`](02-tech-spec.md)
- **Gate 3 Sign-off:** `[x] Gate 3 Approved (Authorized by PO on 2026-12-17T02:22:57+01:00 — "Si")`

## Grafo DAG

### Bloque A: Implementación en `sdd_gate_seal.py` [PARALLEL: BLOCK_A]

- [x] `T21.1` [`@back-engineer`] `[PARALLEL: BLOCK_A]`: Propagar flags `gate_{1..3}_approved`, `approved_by_human` y estado `IN_PROGRESS` (cuando se complete la triada `1..3`), persistencia atómica bajo `.state.lock`, réplica en `worktree_states/<wt_id>.json` (si aplica) y sincronización de `.agents/ACTIVE_STATE.md` en `seal_work_item_gates()` dentro de `scripts/sdd_gate_seal.py` (`<= 500L`).
  - *Archivos exactos*: `scripts/sdd_gate_seal.py`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1 (`RF-2101`, `RF-2102`, `RF-2103`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests.test_sdd_l5_perfection tests.test_sdd_drift tests.test_sdd_governance -q`

### Bloque B: Pruebas E2E y Auditoría Integral [SEQUENTIAL: AFTER BLOCK_A]

- [x] `T21.2` [`@qa-tester`] `[SEQUENTIAL: AFTER BLOCK_A]`: Añadir pruebas de regresión E2E `work-item set` -> `approve-gate` -> `sdd_code_gate_guard` y sellado parcial *fail-closed* en `tests/test_sdd_l5_perfection.py` (`<= 500L`), y ejecutar la suite completa de tests + `ci-verify`.
  - *Archivos exactos*: `tests/test_sdd_l5_perfection.py`
  - *Contrato de referencia*: `02-tech-spec.md` §1.2 (`CA-2101`, `CA-2102`)
  - *Comando de verificación DoD*: `uv run python -m unittest discover -s tests -q`

### Bloque C: Cierre Documental 0DD (`Gate 5`) [SEQUENTIAL: AFTER T21.2]

- [x] `T21.3` [`@documentator`] `[SEQUENTIAL: AFTER T21.2]`: Actualizar `docs/knowledge/SYSTEM_TOPOLOGY.md` y `docs/traceability/TRACEABILITY-MATRIX.md` con `FWK-021` / `RFC-011`, marcar `Done` en `.sdd/framework/BACKLOG.md` y `RFC-011`, resetear `.agents/active_work_item.json` / `.agents/ACTIVE_STATE.md` a `IDLE`, verificar `ci-verify` y pushear la rama `fix/fwk-021-gate-seal-state-sync`.
  - *Archivos exactos*: `docs/knowledge/SYSTEM_TOPOLOGY.md`, `docs/traceability/TRACEABILITY-MATRIX.md`, `.sdd/framework/BACKLOG.md`, `.sdd/framework/rfcs/RFC-011-gate-seal-state-sync.md`
  - *Contrato de referencia*: `01-spec.md` (`RF-2101`..`RF-2103`) y `RN-SDD-0DD`
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py ci-verify --mode framework --format text`

<!-- sdd:gate-seal gate=3 sha256=f5e751901a4a0131809839b571914bc4c6eccb01f02117cd1ad1dfedd5307f64 -->
