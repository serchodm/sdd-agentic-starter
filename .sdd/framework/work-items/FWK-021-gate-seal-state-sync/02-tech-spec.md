# Tech Spec: Sincronización de Flags de Aprobación y Estado en `sdd approve-gate` (`FWK-021`)

- **ID:** `FWK-021-gate-seal-state-sync`
- **Especificación Funcional:** [`01-spec.md`](01-spec.md)
- **Sub-Gate 2V:** `N/A` *(CLI / motor determinista Python sin interfaz gráfica)*
- **Gate 2 Sign-off:** `[x] Gate 2 Approved (Authorized by PO on 2026-12-17T02:22:57+01:00 — "Si")`

## 1. Arquitectura Modular (`<= 500` líneas por `.py`)

### 1.1. `scripts/sdd_gate_seal.py` (actual `358L`, objetivo `<= 415L`)
- **Reutilización (`search-first`):** Importar `GitRunner`, `acquire_file_lock`, `atomic_write_text`, `sanitize_worktree_id` y `sync_active_state_md` desde `scripts.sdd_git_state` (100% stdlib, cero dependencias circulares).
- **Endurecimiento de perímetro en `.agents/`:** Verificar que `repo_root / ".agents"` no sea symlink/junction antes de adquirir `.state.lock` o escribir `active_work_item.json`.
- **Actualización determinista de estado en `seal_work_item_gates(...)` (`RF-2101`, `RF-2103`):**
  1. Para cada `g` validado en `target_gates` tras `_validate_approved_gate_doc(doc_path, g)`:
     - `state[f"gate_{g}_approved"] = True`
     - Si `isinstance(state.get("gates"), dict)`: `state["gates"][str(g)] = True`.
  2. Evaluar `triad_complete = all(str(g) in new_seals and state.get(f"gate_{g}_approved") is True for g in (1, 2, 3))` (y, si existe `gates` dict, `all(state["gates"].get(str(g)) is True for g in (1, 2, 3))`).
  3. Si `triad_complete` es `True`:
     - `state["approved_by_human"] = True`
     - Si `state.get("status") in (None, "", "IDLE", "PENDING_APPROVAL")`: `state["status"] = "IN_PROGRESS"`.
     - Si `isinstance(state.get("git"), dict)` y `state["git"].get("status") in (None, "", "IDLE", "PENDING_APPROVAL")`: `state["git"]["status"] = "IN_PROGRESS"`.
- **Persistencia atómica, Worktree Registry y `ACTIVE_STATE.md` (`RF-2102`):**
  1. Escribir `state_file` bajo `with acquire_file_lock(agents_dir / ".state.lock"): atomic_write_text(state_file, json.dumps(state, indent=2, ensure_ascii=False) + "\n")`.
  2. Si `GitRunner.is_linked_worktree(repo_root)` es `True`, localizar `common_root = GitRunner.get_common_repo_root(repo_root)` y `wt_reg = common_root / ".agents" / "worktree_states" / f"{sanitize_worktree_id(repo_root.name)}.json"`; si `wt_reg` existe como fichero regular (no symlink/junction), propagar bajo lock en `wt_reg.parent / ".state.lock"` los campos actualizados (`gate_seals`, `enforce_gate_seals`, `gate_{g}_approved`, `approved_by_human`, `status` y `git.status`).
  3. Si `triad_complete` es `True` y `(agents_dir / "ACTIVE_STATE.md").exists()` (no symlink/junction), invocar `sync_active_state_md(active_id, branch_str, str(state.get("status") or "IN_PROGRESS"), wt_path=repo_root if is_wt else None, root_dir=common_root if is_wt else repo_root, spec_dir=rel_spec)` capturando `(OSError, ValueError, RuntimeError)` de Git sin abortar el sellado offline en directorios temporales sin `.git`.

### 1.2. `tests/test_sdd_l5_perfection.py` (actual `341L`, objetivo `<= 420L`)
- Añadir en `TestGateCryptographicSeal`:
  1. `test_work_item_set_then_approve_gate_unlocks_code_gate_guard_e2e`: ejecuta `sdd_cli.cmd_work_item(["set", "FEAT-001", "--repo-root", str(ws)])` -> comprueba `PENDING_APPROVAL`, booleanos `False` y `_run_code_gate_guard(ws, "src/app.py")["decision"] == "deny"` -> ejecuta `sdd_gate_seal.main(["--repo-root", str(ws), "--approve", "--embed-inline", "--verify"])` -> comprueba `status == "IN_PROGRESS"`, `gate_1..3_approved is True`, `approved_by_human is True`, `ACTIVE_STATE.md` con `` `IN_PROGRESS` `` y `_run_code_gate_guard(ws, "src/app.py")["decision"] == "allow"`.
  2. `test_partial_or_brownfield_seal_keeps_code_gate_locked`: verifica que `seal_work_item_gates(ws, gates=(1, 2))` tras `work-item set` activa solo `gate_1_approved` y `gate_2_approved`, manteniendo `gate_3_approved is False`, `approved_by_human is False`, `status == "PENDING_APPROVAL"` y decisión `"deny"` en `sdd_code_gate_guard`.

<!-- sdd:gate-seal gate=2 sha256=fafccf7897027c9faaaa44fdc0cd4235c1dd3d87f7fcaff5e445a0ef078178a8 -->
