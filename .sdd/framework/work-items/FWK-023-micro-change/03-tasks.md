# Plan de Tareas (DAG): `FWK-023` Carril Ligero Basado en Riesgo (`/micro-change`, `MICRO-XXX`) (`v1.7.0`)

- **ID del Expediente**: `FWK-023-micro-change`
- **RFC Asociado**: [`RFC-013`](../../rfcs/RFC-013-frictionless-adoption-and-gate-digest.md) (`Aceptado`)
- **Estado**: `Approved` *(Gate 3 aprobado explícitamente por el Stakeholder Humano el `2027-01-02`)*
- **Orquestador Principal**: `@orchestrator`
- **Agentes Especialistas Asignados**: [`@back-engineer`, `@architect`, `@qa-tester`, `@documentator`]
- **Especificaciones de Referencia**:
  - Funcional (Qué): [`01-spec.md`](01-spec.md) (`Gate 1 Approved`)
  - Técnica (Cómo): [`02-tech-spec.md`](02-tech-spec.md) (`Gate 2 Approved`, `Sub-Gate 2V: N/A`)
- **Estrategia Operativa de Ejecución (Sesión B Limpia — `/swarm-continue` o `/continue`)**:
  - **Cierre de Sesión A y Sellado Pre-Gate 4 (`@orchestrator`, `FWK-021` & `FWK-024`)**: Tras recibir la firma humana explícita de **Gate 2** y **Gate 3**, `@orchestrator` registra `[x] Gate 2 Approved` y `[x] Gate 3 Approved` en los documentos y en `.sdd/framework/BACKLOG.md`, ejecuta `uv run python scripts/sdd_cli.py approve-gate --embed-inline` (emitiendo el *Decision Digest* con `0` bloqueadores, persistiendo los sellos SHA-256 de Gates 1..3 y transicionando `.agents/active_work_item.json` a `IN_PROGRESS` con `approved_by_human: true`), hace commit de la tríada sellada en `feat/fwk-023-micro-change` y deja `.agents/ACTIVE_STATE.md` listo para abrir una **Sesión B limpia** invocando `/swarm-continue` o `/continue`.
  - **Oleada 1 (`Bloque A`, 2 workers paralelos con `Write-Set` 100 % disjunto)**: Motor `scripts/sdd_micro_change.py` + integraciones delgadas en los 11 scripts de gobernanza/CLI/hooks/drift/CI/release (`T-01`, `@back-engineer`) en paralelo con la plantilla `specs/templates/10-micro-change.template.md`, la skill `.agents/skills/micro-change/SKILL.md` (`<= 25L`, `<= 1,200 B`), `specs/SDD_FRAMEWORK.md` y `specs/BACKLOG.md` (`T-02`, `@architect`).
  - **Oleadas 2 y 3 (`Bloque B`, QA Gate 4)**: Suite 100 % offline `tests/test_sdd_micro_change.py` (`<= 475L`) + actualización de inventario `29` Core Skills en `tests/test_sdd_governance.py` (`T-03`, `@qa-tester`), seguida de verificación Capa 1 (`./sdd ci-verify --mode framework`), las 4 auditorías QA y `/santa-loop` en frontera `GATE_4` (`T-04`, `@qa-tester`).
  - **Oleada 4 (`Bloque C`, Gate 5 `/gate5`)**: Documentación viva bilingüe 0DD (`README.md`, `docs/es/`, `docs/en/`, `docs/knowledge/`, `TRACEABILITY-MATRIX.md`), `/santa-loop` en frontera `GATE_5`, cierre `Done` de `FWK-023` y `RFC-013` (`Implementado / Done`) en `.sdd/framework/BACKLOG.md`, reseteo a `IDLE` y `git push origin feat/fwk-023-micro-change` dejando lista la publicación de `v1.7.0` (`T-05`, `@documentator`).

---

## 🗺️ Mapa Visual del Grafo DAG (3 Bloques · 4 Oleadas · 5 Tareas)

```mermaid
flowchart TD
    subgraph Block_A ["Bloque A: Motor Micro-Change, Guards/CLI/CI & Plantilla/Skill [PARALLEL]"]
        T01["T-01 (@back-engineer): sdd_micro_change.py + 11 integraciones CLI/Seal/Digest/Drift/Guards/CI/Release"]
        T02["T-02 (@architect): 10-micro-change.template.md + micro-change/SKILL.md + SDD_FRAMEWORK.md + specs/BACKLOG.md"]
    end

    subgraph Block_B ["Bloque B: Suite Offline & Certificación Gate 4 [SEQUENTIAL]"]
        T03["T-03 (@qa-tester): tests/test_sdd_micro_change.py + test_sdd_governance.py (29 Core Skills)"]
        T04["T-04 (@qa-tester): ci-verify + 4 QA Audits + Santa GATE_4"]
    end

    subgraph Block_C ["Bloque C: Living Docs 0DD & Cierre RFC-013 / Gate 5 [SEQUENTIAL]"]
        T05["T-05 (@documentator): README + docs/{es,en,knowledge,traceability} + FWK-023/RFC-013 Done + push"]
    end

    T01 --> T03
    T02 --> T03
    T03 --> T04
    T04 --> T05
```

---

## 📋 Grafo DAG por Bloques de Ejecución (Write-Sets 100 % Disjuntos)

### 🔹 Bloque A: Motor Determinista `sdd_micro_change.py`, Guardias *Fail-Closed*, Plantilla y Skill `/micro-change` [PARALLEL: BLOCK_A]

- [x] `T-01` [`@back-engineer`] `[PARALLEL: BLOCK_A]`: Implementar `scripts/sdd_micro_change.py` (`<= 485L`, stdlib Python 3.12+ offline, `TYPE_CHECKING` + carga perezosa `_load_*` sin ciclos de importación) con los contratos tipados (`MicroChangeSpec`, `MicroFileDiffStat`, `MicroDiffAudit`, `MicroDriftState`, `MicroChangeError`) y las 15 funciones públicas (`is_micro_work_item_id`, `load_active_micro_state`, `is_micro_done_in_backlog(..., fail_if_missing=...)`, `resolve_micro_spec_file`, `is_micro_gate_signed_off`, `parse_micro_change_spec` con extracción `§0` directa y anti-placeholder, `classify_forbidden_micro_target` con frontera letra-dígito y `Dockerfile*`/`*.dockerfile`/`Containerfile*`/`*compose*.y*ml`/`pyproject.toml`/`schema.prisma`, `compute_prospective_file_text`, `audit_micro_diff_budget` con árbol Git obligatorio y resolución GitFlow rama-trabajo vs rama-base + `SequenceMatcher` `replace -> (j2-j1, i2-i1)`, `build_micro_gate_digest` `target_gates=(1, 2, 3)`, `validate_micro_spec_tool_edit`, `validate_active_micro_repo_edit`, `check_micro_health` bidireccional `specs/micro/ <-> BACKLOG.md`, `run_micro_ci_check` y `collect_micro_drift_state` acotado por `done_sha`); añadir `critical: bool = False` en `scripts/sdd_ownership.py` (`<= 498L`); e integrar de forma delgada (`OVER_500 == 0`) en `scripts/sdd_cli.py` (incluyendo `./sdd work-item clear` y `set IDLE`), `scripts/sdd_gate_seal.py` (`must_enforce=True` y bloqueo `Done`), `scripts/sdd_gate_digest.py`, `scripts/sdd_drift.py` (baselines `FEAT-*` y `MICRO-*` `Done`), `.agents/scripts/sdd_code_gate_guard.py` (Paso 1 `load_active_micro_state` antes del Paso 2 `specs/micro/**`), `.agents/scripts/sdd_immutable_feature_guard.py`, `.agents/scripts/sdd_healthcheck.py`, `scripts/sdd_ci.py` (incluyendo fallback `check_healthcheck`), `scripts/sdd_git_state.py` y `scripts/sdd_release.py`.
  - *Zona Ownership Map*: `micro-engine-and-governance-guards`
  - *Archivos exactos*: `scripts/sdd_micro_change.py`, `scripts/sdd_ownership.py`, `scripts/sdd_cli.py`, `scripts/sdd_gate_seal.py`, `scripts/sdd_gate_digest.py`, `scripts/sdd_drift.py`, `scripts/sdd_ci.py`, `scripts/sdd_git_state.py`, `scripts/sdd_release.py`, `.agents/scripts/sdd_code_gate_guard.py`, `.agents/scripts/sdd_immutable_feature_guard.py`, `.agents/scripts/sdd_healthcheck.py`
  - *Contrato de referencia*: `02-tech-spec.md` §0, §1.1, §1.2, §2.1, §2.2, §3.1, §3.2, §4.2 (`RF-2301`..`RF-2308`, `RN-2301`..`RN-2306`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_gate_digest.py tests/test_sdd_l5_perfection.py tests/test_sdd_drift.py tests/test_sdd_ci.py tests/test_sdd_release.py -v`

- [x] `T-02` [`@architect`] `[PARALLEL: BLOCK_A]`: Crear la plantilla `specs/templates/10-micro-change.template.md` (`0 B` en `.agents/`, con `§0` sencillo, `1..3` requisitos EARS + `En Sencillo`, `>= 1` escenario BDD, bloque `yaml sdd:micro-change` para `allowed_files` y `dod_command`, y casilla `- [ ] **Micro-Gate Approved (Human Sign-off)**`); crear la Core Agent Skill `.agents/skills/micro-change/SKILL.md` (`<= 25L`, `<= 1,200 B`, frontmatter `name: micro-change` y `description < 220c`, incluyendo `./sdd work-item clear` en el cierre a `IDLE`); documentar el carril `/micro-change` (`MICRO-XXX`) y sus guardarraíles basados en riesgo en `specs/SDD_FRAMEWORK.md`; e incorporar la tabla vacía `## ⚡ Historial de Micro-Changes (MICRO)` en `specs/BACKLOG.md`.
  - *Zona Ownership Map*: `micro-template-skill-and-normative`
  - *Archivos exactos*: `specs/templates/10-micro-change.template.md`, `.agents/skills/micro-change/SKILL.md`, `specs/SDD_FRAMEWORK.md`, `specs/BACKLOG.md`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §1.2, §4.1 (`RF-2301`, `RF-2308`, `RN-2306`, `CTX-AGENTS-23`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_gate1_clarity.py -v`

---

### 🔹 Bloque B: Suite Offline de Micro-Change y Certificación Holística Gate 4 [SEQUENTIAL: Requiere BLOCK_A]

- [x] `T-03` [`@qa-tester`] `[SEQUENTIAL: Requiere BLOCK_A]`: Crear la suite unitaria e integración CLI/Hooks 100 % offline `tests/test_sdd_micro_change.py` (`<= 480L`, stdlib-only, `OVER_500 == 0`) cubriendo los 6 escenarios de `02-tech-spec.md §6.1` (`CA-2301`..`CA-2306`: flujo completo GitFlow con `develop` adelantado a `main` y `work-item clear` a `IDLE`; bloqueo de zonas críticas, `critical: true`, `legacy-readonly`, DDL, comodines, `MICRO-002.md` cruzado, `BACKLOG.md` ausente y `SENSITIVE_MICRO_TOKENS` con dígitos sin falso positivo en `author_bio.py`; presupuesto prospectivo y Git `<= 3` archivos / `<= 80L` con exención de metadatos SDD; anti-autoaprobación, bloqueo post-firma, anti-spoofing e inmutabilidad `Done`; integración con `sdd_git`, `sdd_healthcheck` bidireccional, `sdd_drift` acotado por `done_sha` y `sdd_release` / `CHANGELOG.md`; y SLAs `< 600 ms`, `< 100,000 B` en `.agents/`, `OVER_500 == 0` y sincronización `sdd_sync.pull_from_template`); y actualizar `tests/test_sdd_governance.py` (`<= 498L`) de `28` a `29` Core Agent Skills verificando el contrato de `micro-change/SKILL.md`.
  - *Zona Ownership Map*: `micro-offline-tests`
  - *Archivos exactos*: `tests/test_sdd_micro_change.py`, `tests/test_sdd_governance.py`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §1.2, §6.1, §6.2 (`RF-2301`..`RF-2308`, `CA-2301`..`CA-2306`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_micro_change.py tests/test_sdd_governance.py -v`

- [ ] `T-04` [`@qa-tester`] `[SEQUENTIAL: Requiere T-03]`: Ejecutar en modo solo lectura la suite determinista completa (`uv run python -m unittest discover -s tests -v`), `uv run python scripts/sdd_cli.py ci-verify --mode framework` (todos los checks en `PASS`), dogfooding `uv run python scripts/sdd_cli.py gate-digest --work-item FWK-023 --require-clean --format text`, las 4 auditorías QA (`sdd-spec-compliance-audit`, `sdd-silent-failure-audit`, `sdd-test-quality-audit`, `sdd-security-audit`) y `/santa-loop` en frontera `GATE_4` (`>= 2` bloques DAG -> veredicto unánime `NICE + NICE`).
  - *Zona Ownership Map*: `micro-offline-tests`
  - *Archivos exactos*: `N/A`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §6.1, §6.2 (`RF-2308`, `CA-2306`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py ci-verify --mode framework`

---

### 🔹 Bloque C: Documentación Viva Bilingüe (0DD), Cierre de `RFC-013` y Gate 5 [SEQUENTIAL: Requiere BLOCK_B]

- [ ] `T-05` [`@documentator`] `[SEQUENTIAL: Requiere BLOCK_B]`: Actualizar con paridad semántica bilingüe (0DD) `README.md` (`29` Core Skills / `138` skills totales y `/micro-change`), `docs/es/` y `docs/en/` (documentando `FWK-023` `/micro-change` y `MICRO-XXX`), la base de conocimiento `docs/knowledge/` (`SYSTEM_TOPOLOGY.md`, `API_CATALOG.md`, `DATA_MODELS.md` si aplica y `ADRS.md` añadiendo `ADR-019` para `FWK-023` sin mutar ADRs previos) y `docs/traceability/TRACEABILITY-MATRIX.md`; ejecutar `/santa-loop` en frontera `GATE_5` (`NICE + NICE`), marcar `FWK-023` como `Done` (`Gates 1..5 [x]`) y `RFC-013` como `Implementado / Done` en `.sdd/framework/BACKLOG.md`, resetear `.agents/ACTIVE_STATE.md` y `.agents/active_work_item.json` a `IDLE`, verificar `ci-verify --mode framework` y ejecutar commit semántico + `git push origin feat/fwk-023-micro-change` (`RN-SDD-BRANCH-SYNC`).
  - *Zona Ownership Map*: `living-docs-0dd`
  - *Archivos exactos*: `README.md`, `docs/es/**`, `docs/en/**`, `docs/knowledge/**`, `docs/traceability/TRACEABILITY-MATRIX.md`, `.sdd/framework/BACKLOG.md`, `.agents/ACTIVE_STATE.md`, `.agents/active_work_item.json`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §1.2, §4.1 (`RF-2308`, `RN-SDD-0DD`, `RN-SDD-BRANCH-SYNC`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py ci-verify --mode framework`

---

## 🚦 Aprobación Formal Gate 3 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA tienen prohibido marcar esta casilla por su cuenta):
- [x] **Gate 3 Approved (Human Sign-off):** El grafo de dependencias DAG (`3` bloques, `4` oleadas, `5` tareas), los `Write-Sets` 100 % disjuntos alineados con el `sdd:ownership-map` de Gate 2 y los comandos deterministas de verificación DoD están autorizados para sellar Gates 1–3 y ejecutar Gate 4–5 en Sesión B limpia *(Autorizado por el Stakeholder Humano el `2027-01-02` — "Aprobado")*.

<!-- sdd:gate-seal gate=3 sha256=2083878f980953589651dee0a668045bd128b56eede783bf31fab0c3706f4894 -->
