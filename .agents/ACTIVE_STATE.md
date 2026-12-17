# SDD Starter — Active Session Pointer (Managed by @orchestrator)
- **Timestamp:** 2026-12-17 03:58 UTC
- **Active Work Item:** `IDLE` *(Gate 6 Release Readiness — Awaiting SemVer Decision)*
- **Active Branch:** `develop` *(synced with `origin/develop` post-merge of `fix/fwk-021-gate-seal-state-sync`)*
- **Spec Folder Path:** `.agents/workflows/gate6-release.md`
- **Current Gate:** `GATE_6_PREFLIGHT` *(Turn 1/15 — Awaiting Human SemVer Decision)*
- **Active Worktrees:** None
- **Recommended Model Tier:** Fast / Standard Execution
- **Last Completed Milestone:** **Merged `FWK-021` (`RFC-011`) into `develop`** (`503b365`, fast-forward + pre-push hook passed + pushed to `origin/develop`). `185/185` offline tests green, `Santa GATE_4` & `Santa GATE_5` (`NICE + NICE`).
- **Next Execution Target (`/gate6-release`):**
  1. Confirmar decisión SemVer con el usuario antes de `release-start`:
     - **Opción A (`v1.5.1` PATCH):** Publicar ahora `FWK-021` (apartando temporalmente los borradores locales no rastreados `RFC-012` y `FWK-022` para dejar el árbol limpio durante `release-start` / `release-finish`, preservando `v1.6.0` para `FWK-022`).
     - **Opción B (`v1.6.0` MINOR ahora):** Publicar `v1.6.0` directamente ahora (pasando `RFC-012` / `FWK-022` a `v1.7.0`).
     - **Opción C (Posponer Gate 6 a `FWK-022`):** Iniciar primero el ciclo SDD de `RFC-012` / `FWK-022` y publicar `v1.6.0` al completarlo.
  2. Ejecutar `.agents/workflows/gate6-release.md`: `./sdd git release-start --version <X.Y.Z>` -> `./sdd release prepare --version <X.Y.Z>` -> completar `specs/releases/REL-v<X.Y.Z>.md` + badges -> `./sdd ci-verify` -> solicitar sign-off humano `[x] Gate 6 Approved` -> `./sdd release verify --version <X.Y.Z> --stage finish` -> `./sdd git release-finish --version <X.Y.Z>` (abre PR hacia `main`; nunca push directo a `main`).
- **Mandatory Context Files (MAX 4 FILES):**
  1. `.agents/workflows/gate6-release.md`
  2. `CHANGELOG.md`
  3. `.sdd/framework/BACKLOG.md`
  4. `.agents/ACTIVE_STATE.md`
