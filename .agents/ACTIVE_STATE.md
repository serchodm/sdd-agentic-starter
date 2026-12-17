# SDD Starter — Active Session Pointer (Managed by @orchestrator)
- **Timestamp:** 2026-12-17 02:58 UTC
- **Active Work Item:** `IDLE` *(Pending Gate 6 Release Handoff in clean session)*
- **Active Branch:** `fix/fwk-021-gate-seal-state-sync` *(pushed at `origin/fix/fwk-021-gate-seal-state-sync`, ready to merge into `develop`)*
- **Spec Folder Path:** `.agents/workflows/gate6-release.md`
- **Current Gate:** `HANDOFF_TO_GATE_6` *(Red Semaphore Turn 15/15 + `RN-SDD-SESSION-LIFECYCLE` post-Gate 5)*
- **Active Worktrees:** None
- **Recommended Model Tier:** Fast / Standard Execution in a **new clean session** (`/continue` or `/gate6-release`)
- **Last Completed Milestone:** **Gate 5 Completed (`FWK-021` / `RFC-011`)**: sincronización determinista de `gate_1..3_approved`, `approved_by_human` e `IN_PROGRESS` en `./sdd approve-gate` (`scripts/sdd_gate_seal.py`), `185/185` tests offline (`OVER_500=0`), `Santa GATE_4` (`NICE + NICE`) y `Santa GATE_5` (`NICE + NICE`).
- **Next Execution Target (Clean Session — `/gate6-release`):**
  1. Integrar `fix/fwk-021-gate-seal-state-sync` en `develop` (PR o fast-forward merge en `develop` + `git push origin develop`).
  2. Decidir versión SemVer con el usuario antes de `release-start`:
     - **Opción A (`v1.5.1` PATCH):** Si se publica ahora solo `FWK-021` (dejando libre `v1.6.0`, que ya está reservada en el borrador local no rastreado `RFC-012` / `FWK-022`; apartar/stash temporalmente `RFC-012` y `FWK-022` para que el árbol esté limpio durante `release-start` / `release-finish`).
     - **Opción B (`v1.6.0` MINOR):** Si se publica `v1.6.0` directamente ahora (y `RFC-012` pasa a `v1.7.0`) o tras completar primero `FWK-022`.
  3. Ejecutar `.agents/workflows/gate6-release.md`: `./sdd git release-start --version <X.Y.Z>` -> `./sdd release prepare --version <X.Y.Z>` -> completar `specs/releases/REL-v<X.Y.Z>.md` + badges -> `./sdd ci-verify` -> solicitar sign-off humano `[x] Gate 6 Approved` -> `./sdd release verify --version <X.Y.Z> --stage finish` -> `./sdd git release-finish --version <X.Y.Z>` (abre PR hacia `main`; nunca push directo a `main`).
- **Mandatory Context Files (MAX 4 FILES):**
  1. `.agents/workflows/gate6-release.md`
  2. `CHANGELOG.md`
  3. `.sdd/framework/BACKLOG.md`
  4. `.agents/ACTIVE_STATE.md`
