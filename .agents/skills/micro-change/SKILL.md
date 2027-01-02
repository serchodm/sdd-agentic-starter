---
name: micro-change
description: Executes the risk-based MICRO-XXX lane (<=3 files, <=80L diff, 1 SHA-256 Micro-Gate seal, DoD tests) outside critical zones. Do not use for bugs or >80L/critical changes.
---

# Skill: `micro-change` (`MICRO-XXX`)

1. **Riesgo:** Exigir `Gate S0`, `<= 3` archivos (0 globs), `<= 80L` diff y 0 zonas críticas (arnés/infra, DDL, `legacy-readonly`, `critical: true`, auth/crypto/billing/secrets; si no, `FEAT-XXX`/`CR-XXX`). Rama `change/MICRO-XXX`.
2. **Intake:** Registrar en `specs/BACKLOG.md`, crear `specs/micro/MICRO-XXX-<slug>.md` (`10-micro-change.template.md`) y `uv run python scripts/sdd_cli.py work-item set MICRO-XXX`.
3. **Micro-Gate:** Mostrar `§0` + `gate-digest`, parar por `[x] Micro-Gate Approved` humano y sellar: `uv run python scripts/sdd_cli.py approve-gate --embed-inline`.
4. **Build:** Editar solo `allowed_files` (`<= 80L`), correr `dod_command` y `uv run python scripts/sdd_cli.py ci-verify`.
5. **Cierre 0DD:** Actualizar `docs/traceability/TRACEABILITY-MATRIX.md` y `specs/BACKLOG.md` (`Done`), `IDLE` (`uv run python scripts/sdd_cli.py work-item clear`), commit y `git push origin change/MICRO-XXX` (no `main`).
