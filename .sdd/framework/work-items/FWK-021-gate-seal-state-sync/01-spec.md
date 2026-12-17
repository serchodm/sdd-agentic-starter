# Spec Funcional: Sincronización de Flags de Aprobación y Estado en `sdd approve-gate` (`FWK-021`)

- **ID:** `FWK-021-gate-seal-state-sync`
- **RFC:** [`RFC-011`](../../rfcs/RFC-011-gate-seal-state-sync.md) (`Aceptado`)
- **Gate 1 Sign-off:** `[x] Gate 1 Approved (Authorized by PO on 2026-12-17T02:22:57+01:00 — "Si")`

## Requisitos Funcionales (EARS)

- `RF-2101` (**Propagación por Gate y Transición `IN_PROGRESS` de Triada Completa**): CUANDO `seal_work_item_gates()` en `scripts/sdd_gate_seal.py` valide y selle cada `g` de `target_gates` mediante `_validate_approved_gate_doc(doc_path, g)`, el sistema SDD deberá establecer `state[f"gate_{g}_approved"] = True` (y `state["gates"][str(g)] = True` si `state.get("gates")` es un objeto JSON), y ÚNICAMENTE cuando los tres Gates `(1, 2, 3)` estén aprobados y sellados en `gate_seals`, deberá establecer `state["approved_by_human"] = True` y transicionar `state["status"]` (y `state["git"]["status"]` si existe) desde `None | "" | "IDLE" | "PENDING_APPROVAL"` a `"IN_PROGRESS"`.
- `RF-2102` (**Persistencia Atómica y Sincronización de `ACTIVE_STATE.md` / Worktrees**): CUANDO `seal_work_item_gates()` persista `.agents/active_work_item.json`, el sistema SDD deberá escribirlo de forma atómica bajo `acquire_file_lock(.agents/.state.lock)` y `atomic_write_text` (rechazando symlinks/junctions en `.agents/`), replicar los campos de sellado y aprobación en `<common_root>/.agents/worktree_states/<wt_id>.json` si `repo_root` es un Git worktree enlazado con estado registrado, y sincronizar `.agents/ACTIVE_STATE.md` (cuando dicho archivo exista) al pasar la triada completa a `"IN_PROGRESS"`.
- `RF-2103` (**Invariante *Fail-Closed* en Sellado Parcial o Baseline Brownfield `(1, 2)`**): SI `seal_work_item_gates()` sella un subconjunto parcial de Gates (por ejemplo `gates=(1, 2)` o una baseline `Origin: brownfield-mined` sin `03-tasks.md`), ENTONCES el sistema SDD deberá mantener `gate_3_approved` sin autoaprobar (`False` si no estaba aprobado), abstenerse de activar `approved_by_human = True` o `status = "IN_PROGRESS"`, y garantizar que `.agents/scripts/sdd_code_gate_guard.py` continúe denegando escrituras en rutas protegidas.

## Criterios de Aceptación BDD (`Given-When-Then`)

```gherkin
Escenario CA-2101: Desbloqueo E2E desde 'sdd work-item set' hasta 'sdd approve-gate'
  DADO un work item con '01-*', '02-*' y '03-tasks.md' firmados con '[x] Gate 1..3 Approved' activado mediante 'sdd work-item set' en estado 'PENDING_APPROVAL'
  CUANDO se verifica 'sdd_code_gate_guard' antes de sellar y después se ejecuta 'sdd approve-gate'
  ENTONCES antes de sellar el guard devuelve 'deny', y tras 'sdd approve-gate' '.agents/active_work_item.json' refleja 'status: "IN_PROGRESS"', 'gate_1..3_approved: true', 'approved_by_human: true', '.agents/ACTIVE_STATE.md' pasa a 'IN_PROGRESS', y el guard devuelve 'allow'

Escenario CA-2102: Sellado parcial y baseline brownfield '(1, 2)' permanecen fail-closed para código
  DADO un work item con solo Gates 1 y 2 sellados (baseline 'Origin: brownfield-mined' sin '03-tasks.md' o invocación parcial 'gates=(1, 2)')
  CUANDO concluye 'seal_work_item_gates()'
  ENTONCES 'gate_1_approved' y 'gate_2_approved' pasan a 'true', pero 'gate_3_approved' y 'approved_by_human' permanecen en 'false', 'status' no pasa a 'IN_PROGRESS', y 'sdd_code_gate_guard' deniega ediciones en 'src/'
```

<!-- sdd:gate-seal gate=1 sha256=7a30c1b69fc5f3e6746879146ea10aa1452d0ff1e9f0b570dc6bc9adc8694e61 -->
