# RFC-011: Sincronización Determinista de Flags de Aprobación y Estado en `sdd approve-gate` (`FWK-021`)

- **ID:** `RFC-011`
- **Estado:** `Implementado / Done` *(Autorización explícita PO: `2026-12-17T02:22:57+01:00` — "Si"; verificado con `185/185` tests offline y Santa Method `GATE_4` `NICE + NICE`)*
- **Rama base:** `develop`
- **Alcance origen:** Defecto de sincronización detectado en producción (proyecto derivado `PACO`) y verificado en `sdd-agentic-starter`: `./sdd work-item set <ID>` inicializa `.agents/active_work_item.json` en `PENDING_APPROVAL` con `gate_1..3_approved: false` y `approved_by_human: false`, pero `./sdd approve-gate` (`sdd_gate_seal.py --approve`) solo persistía `gate_seals` y `enforce_gate_seals`, dejando bloqueada la Ola 1 en `sdd_code_gate_guard.py` y `/pipeline-run`.

## 1. Motivación y Solución Propuesta (`FWK-021`)

1. **Propagación *fail-closed* de flags booleanos y transición a `IN_PROGRESS` (`RF-2101`):**
   - `seal_work_item_gates()` valida cada documento de `target_gates` con `_validate_approved_gate_doc(doc_path, g)` comprobando la firma humana `[x] Gate {g} Approved` fuera de comentarios/fences.
   - Para cada `g` validado en `target_gates`, debe actualizar `state[f"gate_{g}_approved"] = True` (y `state["gates"][str(g)] = True` si `state.get("gates")` es un diccionario).
   - Solo cuando la triada completa `(1, 2, 3)` esté aprobada y sellada (`"1"`, `"2"`, `"3"` en `new_seals` y `gate_1..3_approved is True`), debe activar `state["approved_by_human"] = True` y transicionar `status` de `PENDING_APPROVAL` / `IDLE` / vacío a `"IN_PROGRESS"` (incluyendo `state["git"]["status"]` si está en `PENDING_APPROVAL` / `IDLE`). Así las baselines brownfield `(1, 2)` (`Origin: brownfield-mined` sin `03-tasks.md`) y los sellados parciales permanecen *fail-closed* para edición de código.
2. **Atomicidad, Worktrees Aislados y Sincronía de `.agents/ACTIVE_STATE.md` (`RF-2102`):**
   - Persistir `.agents/active_work_item.json` bajo `acquire_file_lock` + `atomic_write_text` (`sdd_git_state.py`), propagar los mismos campos a `<common_root>/.agents/worktree_states/<wt_id>.json` cuando `repo_root` sea un Git worktree enlazado con estado registrado, y sincronizar `.agents/ACTIVE_STATE.md` (cuando exista) a `IN_PROGRESS` al completarse la triada `(1, 2, 3)`.
3. **Cobertura E2E sin pre-siembra manual en tests (`RF-2103`):**
   - Cubrir en `tests/test_sdd_l5_perfection.py` (`<= 500L`) el flujo CLI real `sdd work-item set` -> `sdd_code_gate_guard` (`deny`) -> `sdd approve-gate` -> `sdd_code_gate_guard` (`allow`) + sincronía de `ACTIVE_STATE.md`, así como la preservación *fail-closed* en sellados parciales / baselines brownfield `(1, 2)`.
