<p align="right">
  <a href="../../en/00-governance/DOCUMENTATION-INDEX.md">🇬🇧 English (EN-GB)</a> | <strong>🇪🇸 Español (ES-ES)</strong>
</p>

# Índice de Documentación Funcional (`00-governance`)

## Información del Producto
- **Producto:** `sdd-agentic-starter` (Plantilla Agéntica bajo Spec-Driven Development)
- **Descripción breve:** Plantilla multi-stack gobernada por compuertas SDD (`Gate S0`, `Gate 0` a `Gate 6`), con catálogo inerte de arquetipos, especialistas universales y packs de tecnología activables de forma determinista y *fail-closed*, incluyendo gobernanza UI/UX offline (`capability-ui-design`), orquestación unificada DAG, motor CI-agnóstico (`sdd ci-verify`), *Release Readiness* en `Gate 6` (`sdd release`), adopción brownfield (`sdd adopt`) y detector de *Spec Drift* / *Strangler Fig* (`sdd drift`).
- **Versión / Baseline funcional vigente:** `v1.7.0` (`RFC-013` completado: `FWK-024` + `FWK-023`; `FWK-001`..`FWK-031`; `RFC-001` v2 a `RFC-017` — incluye Portfolio/Épicas `sdd portfolio`, Gobernanza Core `L4/L5` + Packs Enterprise, Sincronización de Flags en `sdd approve-gate`, Unificación *Skills-First* en Antigravity (`29` Core + `109` Pack = `138` skills totales, `0` `.agents/workflows/`), `/swarm-continue`, Poda Transaccional `sdd_sync_prune.py`, Claridad Dual-Layer en Gate 1, Decision Digest Anti-Fatiga `./sdd gate-digest` y Carril Ligero Basado en Riesgo `/micro-change` `MICRO-XXX`)
- **Estado global:** `Verified` (para `FWK-001`..`FWK-031` completados incluyendo `FWK-024` y `FWK-023`, `210/210` pruebas deterministas offline en verde en `21` suites, `57` archivos `.py <= 500L` `OVER_500=0`); aplicación de usuario pendiente de Gate S0
- **Responsable funcional:** `@documentator` (supervisado por `@orchestrator`)

---

## Cómo Utilizar Esta Documentación

1. Esta documentación sigue la norma modular de [`FUNCTIONAL_DOCUMENTATION_STANDARD.md`](../../standards/FUNCTIONAL_DOCUMENTATION_STANDARD.md): únicamente contiene los artefactos con contenido real confirmado; no se crean carpetas vacías (como `docs/design-system/` en el starter) ni plantillas sin respaldo.
2. Cada documento distingue explícitamente entre hechos **Confirmados** (respaldados por especificaciones aprobadas y verificados mediante pruebas) y alcance futuro **Excluido / Diferido** (features del proyecto tras Gate S0).
3. Toda la literatura funcional mantiene equivalencia **1:1** entre [`docs/es/`](../README.md) y [`docs/en/`](../../en/README.md).

---

## 1. Funcionalidad (`02-functional`)
- [**`MOD-001`: Materialización y Activación Fiables de Packs**](../02-functional/modules/MOD-001/pack-materialization.md) (`Verified` — cubre `FWK-001`: `RF-001`..`RF-010`, `RN-01`..`RN-05`, flujos operativos y criterios de aceptación BDD 1–7).
- [**`MOD-002`: Pack `capability-ui-design`, Gobernanza Visual y Quality Gates SDD**](../02-functional/modules/MOD-002/capability-ui-design.md) (`Verified` — cubre `FWK-002` y `FWK-003`: `RF-001`..`RF-012`, `RN-01`..`RN-07` de FWK-002; `RF-001`..`RF-010`, `RN-01`..`RN-05` de FWK-003, validador `sdd_tokens_validator.py`, flujos bi-nivel de Gate 4 y suite de 45 tests offline).
- [**`MOD-003`: Unificación de Terminología de Gates, Estados y Grafo DAG**](../02-functional/modules/MOD-003/gate-terminology-unification.md) (`Verified` — cubre `FWK-004`..`FWK-031` / `RFC-002`..`RFC-017`: canonización de `Gate S0` / `Gate 0..6` / `Micro-Gate`, `Block`, `Session Phase`, seguridad P0, `sdd:ownership-map` + `critical: true`, DAG `Write-Set`, sellado SHA-256, `sdd ci-verify`, `sdd release`, `sdd adopt`, `sdd drift` + `done_sha`, `sdd portfolio`, gobernanza `L4/L5`, unificación *Skills-First* `29` Core / `138` skills, `/swarm-continue`, poda transaccional `sdd_sync_prune.py`, claridad Dual-Layer en Gate 1, *Decision Digest* `sdd gate-digest` y carril ligero `/micro-change` `MICRO-XXX`).

## 2. Trazabilidad y Conocimiento Técnico (`06-traceability` / `knowledge`)
- [**Matriz de Trazabilidad Bidireccional (0DD)**](../../traceability/TRACEABILITY-MATRIX.md)
- [**Registro de Decisiones de Arquitectura (`ADRS.md`)**](../../knowledge/ADRS.md) *(incluye `ADR-001` a `ADR-019`)*
- [**Topología del Sistema (`SYSTEM_TOPOLOGY.md`)**](../../knowledge/SYSTEM_TOPOLOGY.md)
- [**Modelos de Datos (`DATA_MODELS.md`)**](../../knowledge/DATA_MODELS.md)
- [**Catálogo de Interfaces y CLI (`API_CATALOG.md`)**](../../knowledge/API_CATALOG.md)

---

## Estado y Riesgos

| Aspecto | Situación Actual (Confirmada) |
| :--- | :--- |
| **Artefactos aprobados y verificados** | `MOD-001` (`FWK-001`, `FWK-006`, `FWK-009`), `MOD-002` (`FWK-002` y `FWK-003`) y `MOD-003` (`FWK-004`..`FWK-031` completados incluyendo `FWK-024` y `FWK-023`: `210` pruebas deterministas offline en verde en `21` módulos de `tests/`, `57` archivos `.py <= 500L` `OVER_500=0`). |
| **Decisiones abiertas** | Ninguna en los work items completados de `v1.7.0` (`RFC-013` 100 % implementado y cerrado con `FWK-024` y `FWK-023`). |
| **Riesgos mitigados en esta baseline** | Activación accidental por prosa (`FWK-001`), contaminación *always-on* (`ADR-002`), colisión ECC `design-system` / ejecución `npx` (`ADR-003`), corrupción SHA-256 en Windows y deriva visual (`ADR-004`), colisión `Gate 00` vs `Gate 0` (`ADR-005`), vectores *fail-open* P0 (`ADR-006`), inflación de contexto (`ADR-007`), carreras multi-worktree (`ADR-008`), mutación post-aprobación de Gates 1..3 (`ADR-009`), brechas `HOTFIX`/`SPIKE` y `main` directo (`ADR-010`), acoplamiento CI (`ADR-011`), releases no verificados (`ADR-012`), scaffolding brownfield destructivo (`ADR-013`), deriva *Spec Drift* (`ADR-014`), ciclos DAG entre épicas (`ADR-015`), colisiones de workflows legacy / borrado inseguro en `sdd sync` (`ADR-016` / `FWK-022`), fricción cognitiva / *rubber-stamping* en Gate 1 + sync `CORE_AGENT_FILES` v1.x (`ADR-017` / `FWK-031`), fatiga de revisión multi-gate / sellado con `AMB-###` abiertas, `SCR-###` sin sign-off visual, errores DAG o escritura en `legacy-readonly` (`ADR-018` / `FWK-024`), y fricción ceremonial en micro-ajustes evolutivos / atajos sobre zonas críticas, *scope creep* `> 80L`, spoofing de comentarios partidos o drift post-`Done` (`ADR-019` / `FWK-023`). |
| **Próximos pasos (fuera de esta baseline)** | Gate S0 del proyecto usuario en `specs/STACK.md` (vía `sdd-bootstrap` o `./sdd adopt`). |
