# SDD Starter — Active Session Pointer (Managed by @orchestrator)
- **Timestamp:** 2026-12-17 08:16 UTC
- **Active Work Item:** `IDLE` *(Gate 6 `REL-v1.5.1` Approved; PR `release/v1.5.1` -> `main` ready for merge)*
- **Active Branch:** `release/v1.5.1`
- **Spec Folder Path:** `specs/releases/REL-v1.5.1.md`
- **Current Gate:** `Gate 6 APPROVED (REL-v1.5.1 — PR to main)`
- **Active Worktrees:** None *(borradores locales `RFC-012` / `FWK-022` preservados en `git stash@{0}` + backup en `scratch/`)*
- **Recommended Model Tier:** `IDLE` — ready for next backlog item on clean session from `develop` post-merge.
- **Last Completed Milestone:** **Release `v1.5.1` (`REL-v1.5.1`, `FWK-021` / `RFC-011`) Gate 6 Approved**: expediente `specs/releases/REL-v1.5.1.md` firmado por PO, `CHANGELOG.md` determinista actualizado, `release verify --version 1.5.1 --stage finish [PASS]` (`185/185` tests offline) y PR de release abierta hacia `main`.
- **Next Execution Target:** Merge humano de la PR `release/v1.5.1` -> `main` (dispara `.github/workflows/release.yml` para crear tag `v1.5.1`, GitHub Release *Latest* y back-merge a `develop`). Tras el back-merge en `develop`, restaurar `git stash pop` de `RFC-012` / `FWK-022` en una sesión limpia.
- **Mandatory Context Files (MAX 4 FILES):**
  1. `specs/releases/REL-v1.5.1.md`
  2. `CHANGELOG.md`
  3. `.sdd/framework/BACKLOG.md`
  4. `.agents/ACTIVE_STATE.md`
