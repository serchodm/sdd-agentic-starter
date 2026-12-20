# Plan de Tareas (DAG): `FWK-022` Unificación *Skills-First* en Antigravity, `/swarm-continue` y Poda Transaccional en `sdd sync` (`v1.6.0`)

- **ID:** `FWK-022-antigravity-skills-and-swarm-continue`
- **RFC:** [`RFC-012`](../../rfcs/RFC-012-antigravity-skills-and-swarm-continue.md) (`Aceptado`)
- **Especificaciones de Referencia:**
  - Funcional (Qué): [`01-spec.md`](01-spec.md) (`Gate 1 Approved`)
  - Técnica (Cómo): [`02-tech-spec.md`](02-tech-spec.md) (`Gate 2 Approved`)
- **Estado:** `Approved`
- **Estrategia Operativa de Ejecución (Sesión B — `/swarm-continue` o `/continue`):**
  - **Prerrequisito de Activación Pre-Gate 4 en `v1.5.1` (`@orchestrator`, `FWK-021`):** Tras la firma humana de `RFC-012` y Gates `1..3`, y antes de despachar `T-01`, sobre una rama `feat/fwk-022-antigravity-skills-and-swarm-continue` limpia desde `develop`, `@orchestrator` ejecuta en orden: (1) registra `RFC-012` (`Aceptado`) y `FWK-022` (`In Progress`, Gates `1..3` marcados) en `.sdd/framework/BACKLOG.md` y lanza `uv run python scripts/sdd_cli.py work-item set FWK-022`; (2) ejecuta `uv run python scripts/sdd_cli.py approve-gate` para sincronizar `gate_1..3_approved: true`, `approved_by_human: true`, `status: "IN_PROGRESS"` y `gate_seals` (`enforce_gate_seals: true`) en `.agents/active_work_item.json`; y (3) actualiza `.agents/ACTIVE_STATE.md` (`Current Gate: Gate 4`, `<= 4` `Mandatory Context Files`).
  - **Oleada 1 (`Bloque A`, 4 workers paralelos):** Unificación de las `28` Core Agent Skills, creación de `/swarm-continue` y `git rm` completo de `.agents/workflows/*.md` (`T-01`..`T-04`).
  - **Oleada 2 (`Bloque B`, 3 workers paralelos):** Migración de los `23` pack workflows en `.sdd/catalog/packs/`, adaptación `<= 500L` del motor generador/importador y extracción modular de `scripts/sdd_sync_prune.py` + `scripts/sdd_sync.py` (`T-05`..`T-07`).
  - **Oleada 3 (`Bloque C`, 3 workers paralelos):** Alineación de `6` suites de gobernanza/materialización, creación de `tests/test_sdd_sync_prune.py` y actualización de directivas normativas Core (`T-08`..`T-10`).
  - **Oleada 4 (`Bloque D`, barrera QA Gate 4):** Verificación determinista Capa 1 (`unittest` + `ci-verify --mode framework`) + `/santa-loop` `GATE_4` (`T-11`).
  - **Oleadas 5 y 6 (`Bloque E`, Gate 5 `/gate5` + Gate 6 `/gate6-release`):** Consolidación bilingüe 0DD + Santa `GATE_5` (`T-12`) y preparación/verificación `REL-v1.6.0` (`T-13`).
- **Gate 3 Sign-off:** `[x] Gate 3 Approved (Human Sign-off)`

---

## Mapa Visual del Grafo DAG (5 Bloques · 6 Oleadas · 13 Tareas)

```mermaid
flowchart TD
    subgraph BA ["Bloque A: Core Skills & /swarm-continue [PARALLEL]"]
        T01["T-01 (@architect): Merge 3 collisions + <220c trims"]
        T02["T-02 (@architect): Author swarm-continue/SKILL.md"]
        T03["T-03 (@architect): Migrate 6 Core workflows (Batch 1) + git rm"]
        T04["T-04 (@architect): Migrate 6 Core workflows (Batch 2) + git rm remaining"]
    end
    subgraph BB ["Bloque B: Catalog Packs, Generator & sdd_sync Prune [PARALLEL]"]
        T05["T-05 (@back-engineer): Migrate 23 pack workflows -> 109 pack skills"]
        T06["T-06 (@back-engineer): Generator/Registry/Tx/Importer + orchestrator lock"]
        T07["T-07 (@back-engineer): sdd_sync_prune.py + sdd_sync.py (<=500L)"]
    end
    subgraph BC ["Bloque C: Test Suites & Normative Standards [PARALLEL]"]
        T08["T-08 (@qa-tester): Update 6 governance & materialization test suites"]
        T09["T-09 (@qa-tester): test_sdd_sync_prune.py + sync fixtures (<=500L)"]
        T10["T-10 (@documentator): AGENTS.md + SDD_FRAMEWORK.md + Standard"]
    end
    subgraph BD ["Bloque D: Gate 4 Holistic QA [SEQUENTIAL]"]
        T11["T-11 (@qa-tester): Layer 1 ci-verify + /santa-loop GATE_4"]
    end
    subgraph BE ["Bloque E: Gate 5 0DD & Gate 6 REL-v1.6.0 [SEQUENTIAL]"]
        T12["T-12 (@documentator): Bilingual 0DD + Knowledge + TRACEABILITY + Santa GATE_5"]
        T13["T-13 (@devops): /gate6-release REL-v1.6.0 + CHANGELOG + human sign-off"]
    end
    BA --> BB --> BC --> BD --> T12 --> T13
```

---

## Grafo DAG por Bloques de Ejecución (Write-Sets 100% Disjuntos)

### Bloque A: Unificación Core *Skills-First*, `/swarm-continue` y Retirada de `.agents/workflows/` [PARALLEL: BLOCK_A]

- [x] `T-01` [`@architect`] `[PARALLEL: BLOCK_A]`: Fusionar sin pérdida normativa los deltas de las 3 colisiones (`$ARGUMENTS`, `sdd_cli.py verify-gates`, enlace con `active_work_item.json`/`worktree_states/` y comandos `uv run python scripts/sdd_git.py worktree-create`) en `opsx-delegate`, `opsx-pickup` y `pipeline-run` (referenciando `/swarm-continue`), aplicar los frontmatters en 3.ª persona y `< 220` caracteres de §2.3 (incluyendo el ajuste en `santa-method`, `sdd-execution-guardrails` y `sdd-change-gate`), y alinear la nota de relevo de Sesión B en `strategic-compact/SKILL.md`.
  - *Zona Ownership Map*: `core-skills-and-legacy-workflows`
  - *Write-Set*: `.agents/skills/opsx-delegate/SKILL.md`, `.agents/skills/opsx-pickup/SKILL.md`, `.agents/skills/pipeline-run/SKILL.md`, `.agents/skills/santa-method/SKILL.md`, `.agents/skills/sdd-execution-guardrails/SKILL.md`, `.agents/skills/sdd-change-gate/SKILL.md`, `.agents/skills/strategic-compact/SKILL.md`
  - *Contrato de referencia*: `02-tech-spec.md` §1.2, §1.3, §2.1, §2.3 (`RF-2201`, `RF-2202`, `CA-2201`, `CA-2202`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py healthcheck`

- [x] `T-02` [`@architect`] `[PARALLEL: BLOCK_A]`: Crear la nueva skill Core `.agents/skills/swarm-continue/SKILL.md` (`<= 45L`, `<= 3,000 B`, frontmatter `< 220c` de §2.3) con las 6 cláusulas normativas para Sesión B en un solo paso: contexto selectivo (`ACTIVE_STATE.md` + `<= 4` `Mandatory Context Files`), pre-flight (`sdd_cli.py verify-gates` + `sdd_dag.py --plan`), desbloqueo explícito de `swarm` (`swarm_pane`/`plan.json`, `title`, `narrator`/`monitor` condicionales sin forzar `model`, `open_board`), autores paralelos de Gate 4 en `workspace: "share"` con `Write-Set` disjunto y prohibición acotada a dichos autores `share` de editar fuera de su `Write-Set` o tocar `<spec-dir>/01..03*.md`, `.agents/{ACTIVE_STATE.md,active_work_item.json,worktree_states/**,.sdd-sync-state.json}` y backlogs (permitiendo el cierre secuencial único de Gate 5 en `workspace: "inherit"`), integración de commits en rama no-`main` antes de `kill`, verificadores `workspace: "inherit"` (DoD + auditorías + `santa-method` con `DO NOT call read_board` y nombres sufijados por ronda), re-sellado `sdd approve-gate` (con `--embed-inline` si hay sello inline) en toda barrera de oleada + `RN-SDD-CONTEXT-SEMAPHORE`, y fallback limpio `invoke_subagent`.
  - *Zona Ownership Map*: `core-skills-and-legacy-workflows`
  - *Write-Set*: `.agents/skills/swarm-continue/SKILL.md`
  - *Contrato de referencia*: `02-tech-spec.md` §1.2, §2.3, §3, §5 (`RF-2204`, `RF-2205`, `RF-2206`, `CA-2204`..`CA-2206`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py healthcheck`

- [x] `T-03` [`@architect`] `[PARALLEL: BLOCK_A]`: Migrar el Lote 1 de 6 workflows Core (`brownfield-adopt` `<= 25L`, `bug-fast-track` `<= 48L / <= 3,200 B`, `build-fix`, `checkpoint`, `continue`, `evolve`) a `.agents/skills/<slug>/SKILL.md` con frontmatter `< 220c` de §2.3 y enlaces sin duplicación, y eliminar mediante `git rm` sus 6 ficheros origen `.agents/workflows/<slug>.md` (`0` `.bak`).
  - *Zona Ownership Map*: `core-skills-and-legacy-workflows`
  - *Write-Set*: `.agents/skills/brownfield-adopt/SKILL.md`, `.agents/skills/bug-fast-track/SKILL.md`, `.agents/skills/build-fix/SKILL.md`, `.agents/skills/checkpoint/SKILL.md`, `.agents/skills/continue/SKILL.md`, `.agents/skills/evolve/SKILL.md`, `.agents/workflows/brownfield-adopt.md`, `.agents/workflows/bug-fast-track.md`, `.agents/workflows/build-fix.md`, `.agents/workflows/checkpoint.md`, `.agents/workflows/continue.md`, `.agents/workflows/evolve.md`
  - *Contrato de referencia*: `02-tech-spec.md` §1.2, §2.2, §2.3 (`RF-2201`, `RF-2202`, `CA-2201`, `CA-2202`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py healthcheck`

- [x] `T-04` [`@architect`] `[PARALLEL: BLOCK_A]`: Migrar el Lote 2 de 6 workflows Core (`gan-build`, `gate5`, `gate6-release` `<= 25L`, `harness-audit` verificando ausencia de `.agents/workflows/`, `learn`, `santa-loop`) a `.agents/skills/<slug>/SKILL.md` con frontmatter `< 220c` de §2.3, y eliminar mediante `git rm` sus 6 ficheros origen más los 3 ficheros colisionados `.agents/workflows/{opsx-delegate,opsx-pickup,pipeline-run}.md`, dejando eliminado por completo `.agents/workflows/` con `0` ficheros `.bak` y contexto activo `< 25k` tokens.
  - *Zona Ownership Map*: `core-skills-and-legacy-workflows`
  - *Write-Set*: `.agents/skills/gan-build/SKILL.md`, `.agents/skills/gate5/SKILL.md`, `.agents/skills/gate6-release/SKILL.md`, `.agents/skills/harness-audit/SKILL.md`, `.agents/skills/learn/SKILL.md`, `.agents/skills/santa-loop/SKILL.md`, `.agents/workflows/gan-build.md`, `.agents/workflows/gate5.md`, `.agents/workflows/gate6-release.md`, `.agents/workflows/harness-audit.md`, `.agents/workflows/learn.md`, `.agents/workflows/santa-loop.md`, `.agents/workflows/opsx-delegate.md`, `.agents/workflows/opsx-pickup.md`, `.agents/workflows/pipeline-run.md`
  - *Contrato de referencia*: `02-tech-spec.md` §1.2, §2.2, §2.3 (`RF-2201`, `RF-2202`, `CA-2201`, `CA-2202`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py healthcheck`

### Bloque B: Catálogo de Packs, Motor Generador y Poda Transaccional `sdd_sync` [PARALLEL: After BLOCK_A]

- [x] `T-05` [`@back-engineer`] `[PARALLEL: BLOCK_B]`: Migrar los `23` `workflows/<slug>.md` de los `11` packs de `.sdd/catalog/packs/` (`capability-ui-design`, `framework-fastapi`, `framework-react`, `framework-vue`, `lang-{cpp,dart,go,java,kotlin,python,rust}`) a `skills/<slug>/SKILL.md` (`git rm` de los `23` orígenes, adición de `name: <slug>` en frontmatter, normalización en 3.ª persona y `< 220c` de las `23` descripciones incluyendo los recortes de `ui-design-review`, `react-build`, `react-review` y `vue-review`, actualización de `"skills"` y `"workflows": []` en sus `11` `pack.json` alcanzando `109` pack skills), y limpiar las 3 referencias a workflows en `capability-ui-design/NOTICE.md`, `capability-devops/skills/helm-gitops-patterns/SKILL.md` y `capability-ai-llm/skills/ai-regression-testing/SKILL.md` cumpliendo `R0`–`R4`.
  - *Zona Ownership Map*: `catalog-packs-and-generator-engine`
  - *Write-Set*: `.sdd/catalog/packs/**`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §2.4.1 (`RF-2203`, `CA-2203`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_agent_generator.py --list`

- [x] `T-06` [`@back-engineer`] `[PARALLEL: BLOCK_B]`: Actualizar `scripts/sdd_pack_registry.py` (`<= 500L`, `"workflows"` opcional en `load_pack_manifest`), `scripts/sdd_agent_generator.py` (`<= 500L`, redirección de cualquier `workflow_files` legado externo a `.agents/skills/{stem}/SKILL.md` con `CollisionError` y cero escrituras en `.agents/workflows/`), `scripts/sdd_generator_tx.py` (`491L -> <= 493L`, poda transaccional de `.agents/workflows/` vacío) y `scripts/sdd_catalog_import.py` (`474L -> <= 498L`, conversión directa e idempotente con deduplicación `dict.fromkeys` de `commands/<slug>.md` a `skills/<slug>/SKILL.md`); actualizar `.agents/agents/orchestrator.md:24` (`skills/ui-design-review/SKILL.md`) y `.agents/rules/04-multiagent-dag.md:17` (`/swarm-continue`), y ejecutar `sdd_agent_generator.py --materialize` para refrescar `.agents/squad.lock.json`.
  - *Zona Ownership Map*: `catalog-packs-and-generator-engine`
  - *Write-Set*: `scripts/sdd_pack_registry.py`, `scripts/sdd_agent_generator.py`, `scripts/sdd_generator_tx.py`, `scripts/sdd_catalog_import.py`, `.agents/agents/orchestrator.md`, `.agents/rules/04-multiagent-dag.md`, `.agents/squad.lock.json`
  - *Contrato de referencia*: `02-tech-spec.md` §2.4.2 (`RF-2203`, `RF-2209`, `CA-2203`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_agent_generator.py --verify`

- [x] `T-07` [`@back-engineer`] `[PARALLEL: BLOCK_B]`: Crear `scripts/sdd_sync_prune.py` (`<= 260L`, stdlib-only, `shell=False`) con `RETIRED_FRAMEWORK_PATHS`, `CONSUMER_PROTECTED_EXACT`, `CONSUMER_PROTECTED_PREFIXES`, `PROTECTED_PRUNE_TOP_DIRS`, `LEGACY_WORKFLOW_LF_HASHES` (`15` rutas / `40` digests SHA-256 LF `v1.0.0`..`v1.5.1`), `compute_retired_prune_plan()` (procedencia dual + soporte LF/CRLF/sanitizado `P.A.C.O.`/`@jarvis`), `apply_sync_transaction()` y `_restore_sync_backups()`; y refactorizar `scripts/sdd_sync.py` (`484L -> <= 400L`) retirando `".agents/workflows"` de `FRAMEWORK_PATHS`, pasando `load_managed_lock_paths(..., strict=True)` tanto en `_compute_sync_plan` como en `get_all_framework_files`, extendiendo `SyncPlan` (`removed`, `prune_conflicts`), separando `write_targets` vs. `removals` bajo `--force` y actualizando `_print_sync_plan`.
  - *Zona Ownership Map*: `sync-transactional-prune-engine`
  - *Write-Set*: `scripts/sdd_sync.py`, `scripts/sdd_sync_prune.py`
  - *Contrato de referencia*: `02-tech-spec.md` §4.1–§4.3, §5 (`RF-2207`, `RF-2208`, `RF-2209`, `CA-2207`, `CA-2208`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_sync.py --help`

### Bloque C: Suites de Pruebas Automatizadas (`<= 500L`) y Estándares Normativos Core [PARALLEL: After BLOCK_B]

- [x] `T-08` [`@qa-tester`] `[PARALLEL: BLOCK_C]`: Alinear las `6` suites de gobernanza y materialización con la arquitectura *Skills-First* manteniendo cada fichero en `<= 500` líneas: `tests/test_sdd_governance.py` (`28` Core skills, frontmatter `< 220c`, `.agents/workflows` inexistente, contratos clave de `swarm-continue/SKILL.md`, presupuestos `< 25k` activo / `< 15k` `references/` y `R0`–`R4`), `tests/test_sdd_brownfield.py` (`.agents/skills/brownfield-adopt/SKILL.md <= 25L`), `tests/test_sdd_release.py` (`.agents/skills/gate6-release/SKILL.md <= 25L`), `tests/test_sdd_ui_design.py` (`skills/ui-design-review/SKILL.md`, incluida la aserción `'ui-design-review.md'` en `L445` sobre `orchestrator.md`), `tests/test_sdd_pack_materialization.py` (`<= 498L`, edición *in-place* sin helpers multilínea extra para materialización/redirección de pack workflows a `.agents/skills/<slug>/SKILL.md`, poda de `.agents/workflows/` vacío e importación de `22` command-skills) y `tests/test_sdd_enterprise_packs.py` (`109` pack skills en `25` packs).
  - *Zona Ownership Map*: `framework-qa-and-test-suites`
  - *Write-Set*: `tests/test_sdd_governance.py`, `tests/test_sdd_brownfield.py`, `tests/test_sdd_release.py`, `tests/test_sdd_ui_design.py`, `tests/test_sdd_pack_materialization.py`, `tests/test_sdd_enterprise_packs.py`
  - *Contrato de referencia*: `02-tech-spec.md` §6.1.1–§6.1.5 (`CA-2201`..`CA-2206`, `CA-2209`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_governance.py tests/test_sdd_brownfield.py tests/test_sdd_release.py tests/test_sdd_ui_design.py tests/test_sdd_pack_materialization.py tests/test_sdd_enterprise_packs.py -q`

- [x] `T-09` [`@qa-tester`] `[PARALLEL: BLOCK_C]`: Migrar en `tests/test_sdd_sync_and_modularity.py` (`<= 365L`) todos los fixtures y aserciones de sincronización activa que usaban `.agents/workflows/*.md` en `_seed_sync_pair` (`L56-57`) y en los 4 métodos de `TestSddSyncHardening` (`L111-140`, `L146-180`, `L186-200`, `L206-239`) hacia `.agents/skills/<slug>/SKILL.md` (conservando en `L99` el test de rechazo de trampa symlink sobre `RETIRED_FRAMEWORK_PATHS` `.agents/workflows`), y crear `tests/test_sdd_sync_prune.py` (`<= 300L`, 100% offline con `tempfile.TemporaryDirectory()`) cubriendo `CA-2207` y `CA-2208`: poda `- [REMOVE]` vía `.sdd-sync-state.json` y `LEGACY_WORKFLOW_LF_HASHES` (LF/CRLF y sanitizado `P.A.C.O.`/`@jarvis`), eliminación de `.agents/workflows/` vacío preservando `.agents/`, `--dry-run`, `! [CONFLICT]` (`SyncConflictError`) vs `--force`, cero falsos positivos sobre ficheros de consumidor/`squad.lock.json` (`strict=True` en pull y push -> `SyncConfigError`)/`GENERATED_MARKER`, guardas anti-symlink/traversal (`SyncSecurityError`) y rollback byte a byte ante fallo intermedio.
  - *Zona Ownership Map*: `framework-qa-and-test-suites`
  - *Write-Set*: `tests/test_sdd_sync_and_modularity.py`, `tests/test_sdd_sync_prune.py`
  - *Contrato de referencia*: `02-tech-spec.md` §4.1–§4.3, §5, §6.1.6 (`CA-2207`, `CA-2208`, `CA-2209`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_sync_and_modularity.py tests/test_sdd_sync_prune.py -q`

- [x] `T-10` [`@documentator`] `[PARALLEL: BLOCK_C]`: Actualizar las directivas normativas del framework en `AGENTS.md` (Sesión B `L34` y `RN-SDD-CONTEXT-SEMAPHORE & AUTO-HANDOFF` `L52–53` referenciando `/continue`, `/swarm-continue` y `/gate5` como Agent Skills), `specs/SDD_FRAMEWORK.md` (§2.2 Nivel 5 `.agents/skills/<slug>/SKILL.md` y §4 transición a Sesión B) y `docs/standards/MULTIAGENT_ORCHESTRATION_STANDARD.md` (§6 invocación de Agent Skills).
  - *Zona Ownership Map*: `living-docs-and-governance-standards`
  - *Write-Set*: `AGENTS.md`, `specs/SDD_FRAMEWORK.md`, `docs/standards/MULTIAGENT_ORCHESTRATION_STANDARD.md`
  - *Contrato de referencia*: `02-tech-spec.md` §6.2 (`RF-2210`, `CA-2210`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py healthcheck`

### Bloque D: Auditoría Integral Gate 4 (Capa 1 Determinista + Capa 2 Semántica) [SEQUENTIAL: AFTER BLOCK_C]

- [x] `T-11` [`@qa-tester`] `[SEQUENTIAL: AFTER BLOCK_C]`: Ejecutar la certificación completa de `Gate 4`: **Capa 1 Determinista** (`uv run python -m unittest discover -s tests -v`, `uv run python scripts/sdd_cli.py ci-verify --mode framework` con sus `13` checks en `PASS`, `verify_architecture_boundaries.py` y `sdd_healthcheck.py`) seguida de **Capa 2 Semántica** (`/santa-loop` con rúbrica `GATE_4` y `2` revisores frescos aislados hasta veredicto unánime `NICE + NICE`).
  - *Zona Ownership Map*: `N/A`
  - *Write-Set*: `N/A`
  - *Contrato de referencia*: `02-tech-spec.md` §5, §6.1, §6.2, §7 (`RF-2209`, `CA-2209`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py ci-verify --mode framework`

### Bloque E: Documentación Viva 0DD (Gate 5) y Release Readiness `v1.6.0` (Gate 6) [SEQUENTIAL: AFTER T-11]

- [ ] `T-12` [`@documentator`] `[SEQUENTIAL: AFTER T-11]`: Actualizar con paridad semántica bilingüe (0DD) `README.md`, `docs/es/README.md`, `docs/en/README.md`, `docs/{es,en}/00-governance/DOCUMENTATION-INDEX.md`, `docs/{es,en}/02-functional/modules/{MOD-001/pack-materialization,MOD-002/capability-ui-design,MOD-003/gate-terminology-unification}.md`, `docs/knowledge/{SYSTEM_TOPOLOGY,API_CATALOG,DATA_MODELS,ADRS}.md` (añadiendo nuevo ADR para `RFC-012`/`FWK-022` sin mutar ADRs históricos) y `docs/traceability/TRACEABILITY-MATRIX.md` (lecturas acotadas `RN-SDD-SELECTIVE-CONTEXT`), marcar `RFC-012` (`Implementado / Done`) y `FWK-022` (`Done`) en `.sdd/framework/BACKLOG.md` (normalizando a `Backlog` cualquier fila `FWK-*` de RFC en `Propuesto` según `.sdd/framework/BACKLOG.md:45`), resetear `.agents/ACTIVE_STATE.md` y `.agents/active_work_item.json` a `IDLE`, certificar `/santa-loop` (`GATE_5` -> `NICE + NICE`) y verificar `sdd ci-verify --mode framework` en `PASS`.
  - *Zona Ownership Map*: `living-docs-and-governance-standards`
  - *Write-Set*: `README.md`, `docs/es/**`, `docs/en/**`, `docs/knowledge/**`, `docs/traceability/TRACEABILITY-MATRIX.md`, `.sdd/framework/BACKLOG.md`, `.agents/ACTIVE_STATE.md`, `.agents/active_work_item.json`
  - *Contrato de referencia*: `02-tech-spec.md` §6.2 (`RF-2210`, `CA-2210`, `RN-SDD-0DD`, `RN-SDD-BRANCH-SYNC`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py ci-verify --mode framework`

- [ ] `T-13` [`@devops`] `[SEQUENTIAL: AFTER T-12]`: Ejecutar la preparación formal de `Gate 6` (`REL-v1.6.0`, SemVer MINOR `v1.5.1 -> v1.6.0`) mediante `uv run python scripts/sdd_cli.py release prepare --version v1.6.0` y `uv run python scripts/sdd_cli.py release changelog --version v1.6.0`, completar las secciones de riesgos/migración y rollback en `specs/releases/REL-v1.6.0.md` eliminando todo marcador `<...>`, mantener `[ ] Gate 6 Approved (Human Sign-off)` **sin marcar** para solicitar firma humana explícita (`RN-SDD-HUMAN-GATE-OWNERSHIP`), y verificar el expediente con `sdd release verify --version v1.6.0 --stage start` (y `--stage finish` tras la firma humana).
  - *Zona Ownership Map*: `release-ops-gate6`
  - *Write-Set*: `CHANGELOG.md`, `specs/releases/REL-v1.6.0.md`
  - *Contrato de referencia*: `02-tech-spec.md` §6.2 (`RF-2210`, `CA-2210`, `.agents/skills/gate6-release/SKILL.md`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py release verify --version v1.6.0 --stage start`

---

## Aprobación Formal Gate 3 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano**:
- [x] **Gate 3 Approved (Human Sign-off):** El grafo DAG de `5` bloques (`6` oleadas, `13` tareas), los `Write-Sets` disjuntos alineados con `sdd:ownership-map` y los comandos deterministas DoD han sido revisados y autorizados para iniciar `Gate 4`.
