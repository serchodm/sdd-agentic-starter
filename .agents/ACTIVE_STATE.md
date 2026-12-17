# SDD Starter — Active Session Pointer (Managed by @orchestrator)
- **Timestamp:** 2026-12-17 04:13 UTC
- **Active Work Item:** `REL-1.5.1`
- **Active Branch:** `release/v1.5.1`
- **Spec Folder Path:** `.agents/workflows/gate6-release.md`
- **Current Gate:** `RELEASE_STAGING`
- **Active Worktrees:** None
- **Recommended Model Tier:** Fast / Standard Execution
- **Last Completed Milestone:** **Prepared `REL-v1.5.1` (`Gate 6` Dossier & `CHANGELOG.md`)** on `release/v1.5.1` and synced `v1.5.1` badges/baselines in `README.md` and `docs/{en,es}/README.md` (`185/185` offline tests green).
- **Next Execution Target (`/gate6-release` — Steps 4 & 5):**
  1. **Human Sign-off (`RN-SDD-HUMAN-GATE-OWNERSHIP`):** Await explicit user confirmation / `[x] **Gate 6 Approved (Human Sign-off):**` in `specs/releases/REL-v1.5.1.md` (and update `Estado del Documento: Approved`).
  2. Commit sign-off on `release/v1.5.1`, run `./sdd release verify --version 1.5.1 --stage finish`, and run `./sdd git release-finish --version 1.5.1` to push `release/v1.5.1` and open the PR towards `main` (never direct push to `main`).
  3. Restore parked `RFC-012` / `FWK-022` drafts once returned to `develop`.
- **Mandatory Context Files (MAX 4 FILES):**
  1. `.agents/workflows/gate6-release.md`
  2. `specs/releases/REL-v1.5.1.md`
  3. `CHANGELOG.md`
  4. `.agents/ACTIVE_STATE.md`
