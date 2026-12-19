---
name: bug-fast-track
description: Executes the fast-track SDD triad (01-bug-report, 02-fix-spec, 03-tasks) and Red-Fix-Green repair for bounded BUG-XXX defects. Do not use for new features or Done-feature evolutions (use sdd-change-gate).
---

# Skill: `bug-fast-track` (`BUG-XXX`)

## 1. Elegibilidad y Escalado (*Fail-Closed*)
Usar (`specs/bugs/BUG-XXX-<slug>/`) **solo** si: (1) desviación reproducible de comportamiento definido, (2) un dominio/módulo acotado sin alterar contratos cross-feature ni añadir capacidades, y (3) sin cambios arquitectónicos ni destructivos de esquema.
- Nueva capacidad -> `FEAT-XXX` (`specs/features/`).
- Cambio en feature `Done` (`RN-SDD-IMMUTABLE-DONE`) -> `CR-XXX` vía `sdd-change-gate`.
- Incidente crítico en producción -> Hotfix (`specs/SDD_FRAMEWORK.md` §8.5) registrando la tríada.

## 2. Invariantes
- **Gate S0 (`RN-SDD-GATE-S0-STACK-LOCK`):** `specs/STACK.md` con `[x] Gate S0 Approved` (o alias `Gate 00`).
- **SSOT único:** `BUG-XXX` y estado (`Candidate|Backlog|In Progress|In Review|Done|Blocked`) solo en `specs/BACKLOG.md`.
- **Tríada y sellos:** `01-bug-report.md`, `02-fix-spec.md`, `03-tasks.md` no vacíos (`sdd_healthcheck.py`), `[x] Gate 1/2/3 Approved` humanos + `uv run python scripts/sdd_cli.py approve-gate` (`sdd_code_gate_guard.py`).
- **Portabilidad:** `uv run python` y `pathlib`, sin `shell=True` (`sdd-execution-guardrails`).

## 3. Pasos (Gate 0 -> Gate 5)
1. **Triage (`Gate 0`+`1`):** Asignar `BUG-XXX` y severidad `S1`–`S4` en `specs/BACKLOG.md`. Leer solo `domains/<dom>/{overview,decisions}.md` y la fila de `docs/knowledge/SYSTEM_TOPOLOGY.md`. Crear tríada desde `specs/templates/05-bug-fast-track.template.md`; completar `01-bug-report.md` (repro, observado vs. esperado, `Affected Domains`/`Affected Specs`/`Unchanged Behavior`) y pedir **Gate 1**.
2. **RCA y Plan (`Gate 2`+`3`):** `02-fix-spec.md` (causa raíz archivo/símbolo, rutas Ownership Map, fix mínimo, datos/seguridad, `Sub-Gate 2V`, plan **Red -> Fix -> Green**). `03-tasks.md`: `T1` (test **Red**), `T2` (fix **Green**, `<= 500L`), `T3` (regresión/arquitectura) con `- *Comando de verificación DoD*: <comando>`. Pedir **Gate 2/3** humanos (`S2..S4` revisables en bloque con autorización por checkbox) y ejecutar `uv run python scripts/sdd_cli.py approve-gate`.
3. **Test-First y Guardias (`Gate 4`):** Pasar `BACKLOG.md` a `In Progress` + `uv run python scripts/sdd_cli.py work-item set BUG-XXX`. Ejecutar `T1` (**Red**) -> `T2` (**Green**, cero silencios, `sdd-silent-failure-audit`) -> `T3`, test de `specs/STACK.md §2.5`, `uv run python .agents/scripts/sdd_healthcheck.py` y `uv run python .agents/scripts/verify_architecture_boundaries.py`.
4. **0DD Ligero (`Gate 5`):** Pasar a `In Review` y cerrar con `@documentator` / `gate5`: fila en `docs/traceability/TRACEABILITY-MATRIX.md`, actualizar `domains/<dom>/{overview,decisions}.md` solo ante nuevo invariante/`LC-##`/`DOM-*.D-##`, marcar tríada y `BACKLOG.md` `Done` con RCA; push en `fix/BUG-XXX-<slug>` (`fix(BUG-XXX): ...`), nunca `main`.
