# Plan de Tareas (DAG): `FWK-031` Gate 1 Dual-Layer Clarity (`v1.6.1`)

- **ID del Expediente**: `FWK-031-gate1-dual-layer-clarity`
- **RFC Asociado**: [`RFC-017`](../../rfcs/RFC-017-gate1-dual-layer-clarity.md) (`Aceptado`)
- **Estado**: `Approved` *(Gate 3 aprobado por el Stakeholder Humano el `2026-12-21`)*
- **Orquestador Principal**: `@orchestrator`
- **Agentes Especialistas Asignados**: [`@architect`, `@back-engineer`, `@qa-tester`, `@documentator`]
- **Especificaciones de Referencia**:
  - Funcional (Qué): [`01-spec.md`](01-spec.md) (`Gate 1 Approved`)
  - Técnica (Cómo): [`02-tech-spec.md`](02-tech-spec.md) (`Gate 2 Approved — Pre-Gate 2 Santa NICE + NICE`)
- **Estrategia Operativa de Ejecución (Sesión B — `/swarm-continue` o `/continue`)**:
  - **Prerrequisito Pre-Gate 4 (`@orchestrator`, `FWK-021`)**: Tras recibir la firma humana explícita de **Gate 2** y **Gate 3**, `@orchestrator` marca `[x]` en `02-tech-spec.md`, `03-tasks.md` y `.sdd/framework/BACKLOG.md` (`Gates 2..3`), ejecuta `uv run python scripts/sdd_cli.py approve-gate --embed-inline` (sincronizando `gate_1..3_approved: true`, `approved_by_human: true`, `status: "IN_PROGRESS"` y `gate_seals` SHA-256 en `.agents/active_work_item.json`) y actualiza `.agents/ACTIVE_STATE.md` para relevo limpio a **Sesión B**.
  - **Oleada 1 (`Bloque A`, 2 workers paralelos con `Write-Set` disjunto)**: Plantillas `01`/`04` + `specs/SDD_FRAMEWORK.md` (`T-01`) en paralelo con agentes/reglas Core `.agents/` + `squad.lock.json` + ajuste `owner == "core"` en `scripts/sdd_sync.py` (`T-02`).
  - **Oleadas 2 y 3 (`Bloque B`, QA Gate 4)**: Suite unitaria 100 % offline `tests/test_sdd_gate1_clarity.py` (`<= 220L`) (`T-03`) seguida de verificación integral Capa 1 (`./sdd ci-verify --mode framework`), auditorías QA y `/santa-loop` `GATE_4` (`T-04`).
  - **Oleada 4 (`Bloque C`, Gate 5 `/gate5`)**: Actualización bilingüe 0DD (`docs/es/`, `docs/en/`), `docs/knowledge/`, `TRACEABILITY-MATRIX.md`, Santa `GATE_5`, cierre `Done` en `.sdd/framework/BACKLOG.md`, reseteo a `IDLE` y `git push origin feat/fwk-031-gate1-dual-layer-clarity` (`T-05`).

---

## 🗺️ Mapa Visual del Grafo DAG (3 Bloques · 4 Oleadas · 5 Tareas)

```mermaid
flowchart TD
    subgraph Block_A ["Bloque A: Plantillas, Reglas Core & Sync [PARALLEL]"]
        T01["T-01 (@architect): Plantillas 01/04 (§0 + En Sencillo) + SDD_FRAMEWORK.md"]
        T02["T-02 (@back-engineer): Agentes/Reglas Gate 1 + squad.lock.json + sdd_sync.py"]
    end

    subgraph Block_B ["Bloque B: Suite Offline & Verificación Gate 4 [SEQUENTIAL]"]
        T03["T-03 (@qa-tester): tests/test_sdd_gate1_clarity.py (<= 220L, 100% offline)"]
        T04["T-04 (@qa-tester): ci-verify (13 checks) + 4 QA Audits + Santa GATE_4"]
    end

    subgraph Block_C ["Bloque C: Living Docs 0DD & Cierre Gate 5 [SEQUENTIAL]"]
        T05["T-05 (@documentator): docs/{es,en,knowledge,traceability} + BACKLOG Done + push"]
    end

    T01 --> T03
    T02 --> T03
    T03 --> T04
    T04 --> T05
```

---

## 📋 Grafo DAG por Bloques de Ejecución (Write-Sets 100 % Disjuntos)

### 🔹 Bloque A: Plantillas Dual-Layer Gate 1, Contratos Core `.agents/` y Sincronía `sdd_sync` [PARALLEL: BLOCK_A]

- [x] `T-01` [`@architect`] `[PARALLEL: BLOCK_A]`: Incorporar el bloque inicial obligatorio `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)` (`### 🎯 Objetivo en una frase`, `### 📋 Qué se va a hacer, punto por punto (explicado sencillo)`, `### 🛡️ Qué NO se toca / Límites claros`) antes de `## 1.` y la columna obligatoria `En Sencillo (Qué significa en la práctica)` inmediatamente adyacente a `Cláusula EARS (Sintaxis Formal Canónica)` en `specs/templates/01-functional-spec.template.md` (`§4`) y `specs/templates/04-change-request-spec.template.md` (`### 4.1. Requisitos Delta bajo Protocolo EARS`, preservando `## 1.`..`## 5.`), y formalizar el estándar de **Doble Capa en Gate 1** + protocolo de presentación en pantalla en `specs/SDD_FRAMEWORK.md` (`§4 Gate 1` y `§7.3`).
  - *Zona Ownership Map*: `gate1-templates-and-framework-std`
  - *Write-Set*: `specs/templates/01-functional-spec.template.md`, `specs/templates/04-change-request-spec.template.md`, `specs/SDD_FRAMEWORK.md`
  - *Contrato de referencia*: `02-tech-spec.md` §1.2, §2.1, §2.2, §4 (`RF-3101`, `RF-3102`, `RF-3104`, `RN-3101`, `RN-3104`, `CA-3101`, `CA-3102`, `CA-3104`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_terminology_unification.py -v`

- [x] `T-02` [`@back-engineer`] `[PARALLEL: BLOCK_A]`: Incorporar de forma quirúrgica (`2–4` líneas por archivo, `<= +1,350 B` netos totales en `.agents/`) los contratos uniformes de doble capa en `01-spec.md` (`Resumen Ejecutivo y Funcional` + columna `En Sencillo`) y de presentación obligatoria en pantalla del chat al solicitar `[x] Gate 1 Approved (Human Sign-off)` (`Objetivo en una frase`, `punto por punto`, `Qué NO se toca`, enlace a `01-spec.md`) en `.agents/agents/functional-analyst.md`, `.agents/agents/orchestrator.md` (conservando todos los tokens de Sub-Gate 2V), `.agents/rules/01-sdd-lifecycle.md` y `.agents/rules/03-ears-requirements.md`; actualizar `scripts/sdd_sync.py` y `scripts/sdd_sync_prune.py` (`<= 500L`) con exención acotada `CORE_AGENT_FILES` (`owner == "core"`), procedencia histórica `LEGACY_CORE_AGENT_LF_HASHES` (`26` digests) y refresco transaccional de `squad.lock.json` (`build_refreshed_core_lock_bytes`); y ejecutar `uv run python scripts/sdd_agent_generator.py --materialize` para refrescar `.agents/squad.lock.json`.
  - *Zona Ownership Map*: `core-agents-rules-and-sync`
  - *Write-Set*: `.agents/agents/functional-analyst.md`, `.agents/agents/orchestrator.md`, `.agents/rules/01-sdd-lifecycle.md`, `.agents/rules/03-ears-requirements.md`, `.agents/squad.lock.json`, `scripts/sdd_sync.py`, `scripts/sdd_sync_prune.py`
  - *Contrato de referencia*: `02-tech-spec.md` §0, §1.1, §1.2, §3.1, §3.2 (`RF-3103`, `RF-3106`, `RN-3102`, `RN-3103`, `CA-3103`, `CA-3105`, `CA-3106`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_agent_generator.py --verify`

---

### 🔹 Bloque B: Suite Offline de Gobernanza Dual-Layer y Verificación Holística Gate 4 [SEQUENTIAL: Requiere BLOCK_A]

- [x] `T-03` [`@qa-tester`] `[SEQUENTIAL: Requiere BLOCK_A]`: Crear la suite de pruebas unitarias 100 % offline `tests/test_sdd_gate1_clarity.py` (`<= 240L`, stdlib-only, `OVER_500=0`) cubriendo los escenarios `CA-3101`..`CA-3106`: orden y preservación de secciones en plantillas `01` y `04`, adyacencia `Cláusula EARS` -> `En Sencillo` y filas pobladas, directrices uniformes de doble capa y presentación en chat en los `5` ficheros normativos, sincronización E2E `sdd_sync.pull_from_template` hacia consumidor Git local `v1.6.0` (flujo nominal `0` conflictos + refresco `squad.lock.json` + `check_spec_triads` + `check_done_features_git_clean` sobre `FEAT-001` `Done`, más frontera *fail-closed* `SyncConflictError` ante edición manual), predicado canónico de presupuesto `< 100,000 B` (`< 25k` tokens) de `.agents/`, integridad `verify_squad` y tope `<= 500L` en todos los `.py`.
  - *Zona Ownership Map*: `gate1-clarity-offline-tests`
  - *Write-Set*: `tests/test_sdd_gate1_clarity.py`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §1.2, §5.1, §5.2 (`RF-3105`, `RF-3106`, `CA-3101`..`CA-3106`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_gate1_clarity.py -v`

- [x] `T-04` [`@qa-tester`] `[SEQUENTIAL: Requiere T-03]`: Ejecutar en modo de solo lectura la verificación determinista completa de Capa 1 (`uv run python -m unittest discover -s tests -v` y `uv run python scripts/sdd_cli.py ci-verify --mode framework` con los `13` checks en `PASS`), las 4 auditorías QA (`sdd-spec-compliance-audit`, `sdd-silent-failure-audit`, `sdd-test-quality-audit`, `sdd-security-audit`) y `/santa-loop` en frontera `GATE_4` si se activan sus triggers (`>= 2` bloques DAG / `>= 8` ficheros tocados -> veredicto unánime `NICE + NICE`).
  - *Zona Ownership Map*: `gate1-clarity-offline-tests`
  - *Write-Set*: `N/A`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §5.1, §5.2 (`RF-3105`, `RF-3106`, `CA-3106`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py ci-verify --mode framework`

---

### 🔹 Bloque C: Documentación Viva Bilingüe (0DD) y Cierre Gate 5 [SEQUENTIAL: Requiere BLOCK_B]

- [x] `T-05` [`@documentator`] `[SEQUENTIAL: Requiere BLOCK_B]`: Actualizar con paridad semántica bilingüe (0DD) la documentación funcional viva en `docs/es/` y `docs/en/` (además de `README.md` si cita la estructura de Gate 1), el catálogo técnico en `docs/knowledge/` (`SYSTEM_TOPOLOGY.md` y `ADRS.md` añadiendo ADR de *Gate 1 Dual-Layer Clarity* sin mutar ADRs históricos) y `docs/traceability/TRACEABILITY-MATRIX.md` para `FWK-031`; ejecutar `/santa-loop` en frontera `GATE_5` (`NICE + NICE`), marcar `FWK-031` como `Done` (`Gates 1..5 [x]`) en `.sdd/framework/BACKLOG.md`, resetear `.agents/ACTIVE_STATE.md` y `.agents/active_work_item.json` a `IDLE`, verificar `ci-verify --mode framework` y realizar commit semántico + `git push origin feat/fwk-031-gate1-dual-layer-clarity` (`RN-SDD-BRANCH-SYNC`).
  - *Zona Ownership Map*: `living-docs-0dd`
  - *Write-Set*: `README.md`, `docs/es/**`, `docs/en/**`, `docs/knowledge/**`, `docs/traceability/TRACEABILITY-MATRIX.md`, `.sdd/framework/BACKLOG.md`, `.sdd/framework/rfcs/RFC-017-gate1-dual-layer-clarity.md`, `.agents/ACTIVE_STATE.md`, `.agents/active_work_item.json`
  - *Contrato de referencia*: `02-tech-spec.md` §1.2, §4 (`RF-3104`, `RF-3106`, `RN-SDD-0DD`, `RN-SDD-BRANCH-SYNC`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py ci-verify --mode framework`

---

## 🚦 Aprobación Formal Gate 3 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA tienen prohibido marcar esta casilla por su cuenta):
- [x] **Gate 3 Approved (Human Sign-off):** El grafo de dependencias DAG, los `Write-Sets` disjuntos por bloque y los comandos deterministas de verificación DoD están autorizados para iniciar Gate 4 *(Autorizado por el Stakeholder Humano el `2026-12-21` — "Aprobados")*.

<!-- sdd:gate-seal gate=3 sha256=0aee11cc20e9ba40ad33e9543bb74060b8ee0e828e8c11549f28c73cc75dd238 -->
