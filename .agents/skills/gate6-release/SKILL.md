---
name: gate6-release
description: Executes the PR-first Gate 6 release readiness workflow (release-start, REL-vX.Y.Z.md, deterministic CHANGELOG, human Gate 6 sign-off, and release-finish PR to main).
---

# `/gate6-release` — Release Readiness (`Gate 6`)

PR-first (`RN-SDD-BRANCH-SYNC`) fail-closed flow to release `vX.Y.Z` (`sdd` == `uv run python scripts/sdd_cli.py`):

1. **Start Branch:** `uv run python scripts/sdd_cli.py git release-start --version X.Y.Z` (checks SemVer, absent tag, 0 open items, `ci-verify`; creates `release/vX.Y.Z`).
2. **Prepare Dossier & Changelog:** `uv run python scripts/sdd_cli.py release prepare --version X.Y.Z` generates `specs/releases/REL-vX.Y.Z.md` (unchecked `[ ] Gate 6 Approved`) and updates `CHANGELOG.md`.
3. **Complete & Verify:** Fill risks, migrations, and rollback in `REL-vX.Y.Z.md` (remove all `<...>` placeholders), sync `vX.Y.Z` in `README.md` and `docs/{en,es}/README.md`, commit, and run `uv run python scripts/sdd_cli.py ci-verify`.
4. **Mandatory Human Stop (`RN-SDD-HUMAN-GATE-OWNERSHIP`):** Stop and request human sign-off `[x] **Gate 6 Approved (Human Sign-off):**` in `specs/releases/REL-vX.Y.Z.md`. Never auto-approve.
5. **Finish PR to `main`:** Run `uv run python scripts/sdd_cli.py release verify --version X.Y.Z --stage finish`; `uv run python scripts/sdd_cli.py git release-finish --version X.Y.Z` (opens PR `release/vX.Y.Z -> main`; never push to `main`; merge triggers `.github/workflows/release.yml` tag, GitHub Release, and `develop` back-merge).
