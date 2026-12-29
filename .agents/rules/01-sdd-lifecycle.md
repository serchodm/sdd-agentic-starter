# Regla 01: Ciclo de Vida SDD y Gestión del Cambio

## 1. Puertas de Calidad Canónicas (Gate S0, Gate 0–5)
| Puerta | Ámbito | Sign-off / Criterio | Aprobador |
| :--- | :--- | :--- | :--- |
| **Gate S0** | Proyecto | `[x] Gate S0 Approved` / `stack_approved: true` (legacy: `Gate 00`) | Humano |
| **Gate 0** | Work Item | ID único en `specs/BACKLOG.md` + carpeta spec | Tech Lead / Humano |
| **Gate 1** | Work Item | `[x] Gate 1 Approved (Human Sign-off)` (`§0` sencillo + EARS/`En Sencillo` + Given-When-Then) | Humano |
| **Gate 2** | Work Item | `[x] Gate 2 Approved (Human Sign-off)` (Arquitectura y contratos) | Humano |
| ***Sub-Gate 2V*** | Work Item | `[x] Gate 2 Visual Sign-off (Human)` (pantallas `SCR-###` o `N/A`) | Humano |
| **Gate 3** | Work Item | `[x] Gate 3 Approved (Human Sign-off)` (DAG `Block` + DoD) | Humano |
| **Gate 4** | Work Item | Tests + auditorías QA + CI verde | @qa-tester / CI |
| **Gate 5** | Work Item | `docs/es/`, `docs/en/`, `docs/knowledge/`, `TRACEABILITY-MATRIX.md`, `git push` | @documentator |

> **Gate 1 en Chat:** `01-spec.md` incluye `## 0. Resumen Ejecutivo y Funcional` y columna `En Sencillo`; al pedir `Gate 1 Approved`, mostrar `🎯 Objetivo en una frase`, `📋 Qué se va a hacer, punto por punto`, `🛡️ Qué NO se toca` y enlace a `01-spec.md`.
> **Decision Digest (Gates 1–3):** Usar `./sdd gate-digest` para auditar `§0`/`En Sencillo`, contratos, *write-set* y riesgos antes o después de firmar; `./sdd approve-gate` muestra el digest y bloquea *fail-closed* ante cualquier `BLOCKER`.

## 2. Inmutabilidad (`RN-SDD-IMMUTABLE-DONE`) y `RN-SDD-1-TO-1-CR`
- Carpetas `specs/features/FEAT-XXX-*/` en estado `Done` son **SOLO LECTURA**.
- Todo cambio posterior requiere **1 Change Request por Feature afectada**: `specs/changes/CR-XXX-<nombre>/`.
