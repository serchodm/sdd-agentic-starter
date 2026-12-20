# Tech Spec: Unificación *Skills-First* en Antigravity, Orquestación `/swarm-continue` y Poda Transaccional en `sdd sync` (`FWK-022`)

- **ID:** `FWK-022-antigravity-skills-and-swarm-continue`
- **RFC:** [`RFC-012`](../../rfcs/RFC-012-antigravity-skills-and-swarm-continue.md) (`Aceptado`)
- **Versión objetivo:** `v1.6.0` *(SemVer MINOR — 100% retrocompatible con proyectos `v1.x`)*
- **Estado:** `Approved`
- **Especificación Funcional:** [`01-spec.md`](01-spec.md) (`Gate 1 Approved`)
- **Sub-Gate 2V (Visual):** `N/A` *(sin pantallas `SCR-###`)*
- **Gate 2 Sign-off:** `[x] Gate 2 Approved (Human Sign-off)`

---

## 1. Arquitectura General, Presupuestos, Ownership Map y Limpieza (`RF-2201`, `RF-2209`)

### 1.1. Evolución del Inventario y Plan *Zero Zombie Code*
- **Core (`.agents/skills/`):** pasa de `15` a **`28` skills Core activas por defecto** (`3` colisiones fusionadas en `opsx-delegate`, `opsx-pickup` y `pipeline-run` + `12` workflows migrados + `1` nueva skill `swarm-continue`).
- **Eliminación limpia de `.agents/workflows/`:** `git rm` sobre los `15` ficheros `.agents/workflows/*.md` eliminando el directorio `.agents/workflows/` con **`0` ficheros `.bak`**.
- **Catálogo *Opt-in* (`.sdd/catalog/packs/`):** los `23` ficheros `workflows/*.md` repartidos en `11` packs migran a `skills/<slug>/SKILL.md` (`git rm` de cada `workflows/*.md`), pasando de `86` a **`109` pack skills** en los `25` packs (`0` directorios `workflows/` en catálogo).
- **Total del starter `v1.6.0`:** **`137` skills** (`28` Core + `109` Pack), manteniendo `active_packs: []` en `.agents/squad.lock.json` (`schema_version: 2`).
- **Fronteras Productoras Únicas (*Producing-Boundary Ownership*):**
  1. `scripts/sdd_pack_registry.py::load_pack_manifest()` valida y normaliza esquemas `pack.json`.
  2. `scripts/sdd_sync_prune.py::compute_retired_prune_plan()` clasifica de forma determinista candidatos retirados (`removed` vs. `prune_conflicts`).
  3. `scripts/sdd_gate_seal.py::verify_work_item_gate_seals()` certifica sellos SHA-256 LF de Gates `1..3` antes de ejecutar código en `Gate 4`.
- **Prerrequisito Determinista de Transición Gate 3 -> Gate 4 en `v1.5.1` (`FWK-021` — `scripts/sdd_cli.py`, `scripts/sdd_gate_seal.py`, `sdd_code_gate_guard.py`):** tras el sign-off humano de `RFC-012` y Gates `1..3` (y antes de despachar `T-01`), sobre una rama `feat/fwk-022-antigravity-skills-and-swarm-continue` limpia desde `develop`, `@orchestrator` ejecuta la secuencia determinista: (1) registra `RFC-012` (`Aceptado`) y `FWK-022` (`In Progress`, Gates `1..3` marcados) en `.sdd/framework/BACKLOG.md` y ejecuta `uv run python scripts/sdd_cli.py work-item set FWK-022`; (2) ejecuta `uv run python scripts/sdd_cli.py approve-gate` para sincronizar automáticamente `gate_1..3_approved: true`, `approved_by_human: true`, `status: "IN_PROGRESS"` y `gate_seals` (`enforce_gate_seals: true`) en `.agents/active_work_item.json`; y (3) sincroniza `.agents/ACTIVE_STATE.md` (`Current Gate: Gate 4`, `<= 4` `Mandatory Context Files`).

```mermaid
flowchart LR
    AS[".agents/ACTIVE_STATE.md<br/>+ Mandatory Context Files"] --> SC["/swarm-continue<br/>(.agents/skills/swarm-continue/SKILL.md)"]
    SC --> VG["Pre-Flight: sdd verify-gates<br/>+ sdd_dag.py --plan"]
    VG -->|swarm mounted| SW["Antigravity Native Swarm<br/>Authors (workspace: share)<br/>Verifiers & Santa (workspace: inherit)"]
    VG -->|swarm unavailable| FB["Fallback Waves<br/>opsx-delegate + invoke_subagent"]
    TPL["Template v1.6.0<br/>28 Core Skills · 0 workflows/"] -->|sdd sync --pull-from-template| PR["sdd_sync_prune.py<br/>Two-Source Provenance + SHA-256<br/>- REMOVE / ! CONFLICT / Rollback"]
```

### 1.2. Presupuesto de Contexto (`< 25k` Activo, `< 15k` Lazy `references/`, `< 20k` Metadatos AGY)
1. **Medición base `v1.5.1` (`bytes / 4.0` sobre `.md/.json/.yaml/.yml`):**
   - Activo (`"references" not in p.parts`): `92,648 B` (`23,162.0 / 25,000` tokens), donde `.agents/workflows/*.md` consume `18,864 B` (`4,716.0` tokens) y `.agents/skills/*/SKILL.md` consume `31,090 B`.
   - Bajo demanda (`"references" in p.parts`): `42,647 B` (`10,661.8 / 15,000` tokens).
2. **Proyección determinista post-migración `v1.6.0`:**
   - `git rm .agents/workflows/*.md`: `-18,864 B` -> base activa cae a `73,784 B` (`18,446.0` tokens).
   - Fusión en `3` skills colisionadas (`opsx-delegate`, `opsx-pickup`, `pipeline-run`): `~+450 B`.
   - `12` skills Core migradas (`bug-fast-track <= 3,200 B / <= 48L`, `brownfield-adopt <= 25L`, `gate6-release <= 25L` + `9` skills concisas `13–22L`): `~+14,750 B`.
   - Nueva `.agents/skills/swarm-continue/SKILL.md` (`<= 45L`, `<= 3,000 B`): `~+3,000 B`.
   - **Total Activo Proyectado:** `~91,984 B` (**`~22,996 < 25,000` tokens / `< 100,000 B`**), logrando **reducción neta** frente a `v1.5.1` con `> 2,000` tokens de margen.
   - **Metadatos Antigravity:** las `28` Core skills cumplen `len(description) < 220` caracteres (`~6,258` chars totales = `~1,564 / 20,000` tokens de metadatos en Antigravity, `< 8%`).

### 1.3. Ownership Map Declarativo del Work Item (`sdd:ownership-map`)
Todas las rutas modificadas o eliminadas en `03-tasks.md` se particionan en `6` zonas 100% disjuntas compatibles con `scripts/sdd_ownership.py`:

```yaml sdd:ownership-map
unowned_policy: fail-closed
zones:
  - id: core-skills-and-legacy-workflows
    owner: architect
    archetype: core-architect
    paths: [".agents/skills/**", ".agents/workflows/**"]
    dod: "uv run python scripts/sdd_cli.py healthcheck"
    governance: governed
  - id: catalog-packs-and-generator-engine
    owner: back-engineer
    archetype: tier-backend
    paths: [".sdd/catalog/packs/**", "scripts/sdd_pack_registry.py", "scripts/sdd_agent_generator.py", "scripts/sdd_generator_tx.py", "scripts/sdd_catalog_import.py", ".agents/agents/orchestrator.md", ".agents/rules/04-multiagent-dag.md", ".agents/squad.lock.json"]
    dod: "uv run python scripts/sdd_agent_generator.py --verify"
    governance: governed
  - id: sync-transactional-prune-engine
    owner: back-engineer
    archetype: tier-backend
    paths: ["scripts/sdd_sync.py", "scripts/sdd_sync_prune.py"]
    dod: "uv run python -m unittest tests/test_sdd_sync_and_modularity.py -q"
    governance: governed
  - id: framework-qa-and-test-suites
    owner: qa-tester
    archetype: core-qa
    paths: ["tests/test_sdd_governance.py", "tests/test_sdd_brownfield.py", "tests/test_sdd_release.py", "tests/test_sdd_ui_design.py", "tests/test_sdd_pack_materialization.py", "tests/test_sdd_enterprise_packs.py", "tests/test_sdd_sync_and_modularity.py", "tests/test_sdd_sync_prune.py"]
    dod: "uv run python -m unittest discover -s tests -q"
    governance: governed
  - id: living-docs-and-governance-standards
    owner: documentator
    archetype: core-docs
    paths: ["AGENTS.md", "README.md", "specs/SDD_FRAMEWORK.md", "docs/standards/MULTIAGENT_ORCHESTRATION_STANDARD.md", "docs/es/**", "docs/en/**", "docs/knowledge/**", "docs/traceability/TRACEABILITY-MATRIX.md", ".sdd/framework/BACKLOG.md", ".agents/ACTIVE_STATE.md", ".agents/active_work_item.json"]
    dod: "uv run python scripts/sdd_cli.py ci-verify --mode framework"
    governance: governed
  - id: release-ops-gate6
    owner: devops
    archetype: core-devops
    paths: ["CHANGELOG.md", "specs/releases/REL-v1.6.0.md"]
    dod: "uv run python scripts/sdd_cli.py release verify --version v1.6.0 --stage start"
    governance: governed
```

---

## 2. Pilar 1 — Migración *Skills-First* en Core, Catálogo y Generador (`RF-2201`..`RF-2203`)

### 2.1. Fusión de las 3 Colisiones Exactas de Slug (`T-01`)
1. **`.agents/skills/opsx-delegate/SKILL.md` (`<= 24L`):** conserva sus 4 pasos (auditoría DoR, filtro de preset `STACK.md`, redacción atómica de ticket en `.agent-inbox/<agent>/` y notificación) e incorpora desde `workflows/opsx-delegate.md`: convención `$ARGUMENTS = <agent> <work-item-id>`, verificación previa `uv run python scripts/sdd_cli.py verify-gates` cuando `enforce_gate_seals` aplique, y aislamiento opcional de worktree con `uv run python scripts/sdd_git.py worktree-create --spec <work-item-id>` (eliminando `python` desnudo).
2. **`.agents/skills/opsx-pickup/SKILL.md` (`<= 22L`):** conserva `BLOCKED_DOR_{id}.md` / `BLOCKED_{id}.md`, auditoría `sdd:ownership-map` + `RN-SDD-IMMUTABLE-DONE`, máximo 3 reintentos DoD, marcado `[x]` en `03-tasks.md` y limpieza del ticket; fusiona el vínculo obligatorio con el worktree/zona activa en `.agents/active_work_item.json` (y `.agents/worktree_states/<wt_id>.json` cuando haya worktree aislado) + `$ARGUMENTS = [<agent> <work-item-id>]` opcional.
3. **`.agents/skills/pipeline-run/SKILL.md` (`<= 30L`):** conserva Pre-Flight, despacho `[PARALLEL]`/`[SEQUENTIAL]`, auditorías Layer 1 (`sdd-{spec-compliance,silent-failure,test-quality,security}-audit`) + Layer 2 condicional `santa-method`, captura condicional `sdd_instincts.py record` y cierre Gate 5; fusiona `$ARGUMENTS = <work-item-id>` (`FEAT|CR|BUG|HOTFIX`), añade `uv run python scripts/sdd_cli.py verify-gates` en Pre-Flight y referencia `/swarm-continue` como vía nativa de enjambre en Sesión B.
4. **Alineación auxiliar en `T-01`:** recortar/normalizar `description` en 3.ª persona (`1–2` frases, `< 220` chars) en `santa-method/SKILL.md` (`221 -> 190c`), `sdd-execution-guardrails/SKILL.md` (`222 -> 202c`) y `sdd-change-gate/SKILL.md` (`198 -> 199c`, eliminando el imperativo en 2.ª persona `"Activate whenever..."` y reduciendo de 3 a 2 frases), y actualizar `strategic-compact/SKILL.md` (`L10`) para citar las Agent Skills `/continue`, `/swarm-continue` y `/gate5`.

### 2.2. Estructura de las 12 Skills Core Migradas (`T-03`, `T-04`) y `git rm .agents/workflows/*.md`

| Skill (`.agents/skills/<slug>/SKILL.md`) | Techo Estricto | Contrato Operativo y Enlaces Sin Duplicación |
| :--- | :---: | :--- |
| `brownfield-adopt` | **`<= 25L`** (`test_sdd_brownfield.py`) | (1) `sdd_cli.py adopt --format text` (`--dry-run` -> `--apply [--with-repo-map]`), (2) sign-off humano `Gate S0` + `sdd_cli.py generate --materialize`, (3) `sdd_cli.py repo-map <ctx>`, (4) `@spec-miner` genera `01-spec.md` (`SRC`/`AMB`/EARS/BDD) + `domains/<slug>/{overview,decisions}.md` sin editar `src/` ni auto-aprobar Gate 1. Enlaza `sdd-bootstrap`, `sdd-execution-guardrails`. |
| `bug-fast-track` | **`<= 48L` / `<= 3,200 B`** | §1 Elegibilidad (`BUG-XXX` acotado vs. escalado `FEAT`/`CR`/`HOTFIX` vía `sdd-change-gate`), §2 Invariantes (`Gate S0`, `specs/BACKLOG.md`, tríada `01-bug-report`+`02-fix-spec`+`03-tasks`, firma humana Gates 1–3 + `sdd approve-gate`), §3 Pasos 1–4 (Triage -> RCA + tareas `Red->Fix->Green` con DoD -> Test-First + `sdd_healthcheck.py` + `verify_architecture_boundaries.py` -> 0DD ligero vía `gate5` y push en `fix/BUG-XXX`). |
| `build-fix` | `<= 18L` | Bucle quirúrgico `@build-error-resolver`: aislar con comando DoD de `STACK.md §2.5`, diagnosticar imports/contratos espejo/nulabilidad/mocks, aplicar diff mínimo fiel a `02-tech-spec.md` (`0` `any`/`# type: ignore`/`@ts-ignore`) y re-verificar `exit 0`. Enlaza `sdd-spec-compliance-audit`, `sdd-silent-failure-audit`. |
| `checkpoint` | `<= 16L` | `RN-SDD-AUTO-CHECKPOINT`: detener despachos, sobrescribir `.agents/ACTIVE_STATE.md` (`<= 25L`: Work Item, rama, Gate, siguiente tarea, tier de modelo y `<= 4` `Mandatory Context Files`) y emitir banner de relevo hacia `/continue`, `/swarm-continue` o `/gate5` con cero lecturas extra. Enlaza `strategic-compact`. |
| `continue` | `<= 20L` | Reanudación estándar `@orchestrator` (`Turn 1/15 | Blocks 0/2`, oleadas `invoke_subagent`): leer **solo** `.agents/ACTIVE_STATE.md` + `Mandatory Context Files`, ejecutar `uv run python scripts/sdd_cli.py verify-gates` antes de código en Gate 4, emitir resumen de 3 líneas, despachar siguiente bloque sin pedir re-confirmación de Gates ya firmados, actualizar `ACTIVE_STATE.md` y pie de semáforo. Enlaza `opsx-delegate`, `swarm-continue`. |
| `evolve` | `<= 18L` | Runbook `/evolve`: `uv run python scripts/sdd_instincts.py list` / `evolve` (`@conversation-analyzer` opcional), agrupar instintos convergentes (`confidence >= 0.75`), proponer promoción revisada por humano a `.agents/skills/<slug>/SKILL.md` o `.agents/rules/`, y podar duplicados. Delega teoría de decaimiento en `continuous-learning-v2`. |
| `gan-build` | `<= 18L` | Bucle intra-bloque Gate 4: `gan-planner` fija contrato del bloque -> `gan-generator` implementa según `03-tasks.md` -> `gan-evaluator` ejecuta DoD `STACK.md §2.5` y puntúa (`>= 8.5/10` y ejes `>= 7.0` -> `PASS`; si no, `ITERATE` con `file:line`). Delega rúbrica 35/25/20/20 en `gan-style-harness` y fronteras de Gate en `santa-method`. |
| `gate5` | `<= 22L` | Sesión aislada `@documentator`: leer `ACTIVE_STATE.md`, `.agents/rules/06-functional-doc-0dd.md` y tríada `01..03`; actualizar por rangos acotados `docs/{es,en}/`, `TRACEABILITY-MATRIX.md` y `docs/knowledge/{API_CATALOG,DATA_MODELS,ADRS,SYSTEM_TOPOLOGY}.md`; evaluar triggers `santa-method` `GATE_5` + `sdd_instincts.py record`/`evolve` (solo lectura); marcar `Done` en `BACKLOG.md`, resetear estado a `IDLE` y `git commit`/`push` fuera de `main`. |
| `gate6-release` | **`<= 25L`** (`test_sdd_release.py`) | (1) `sdd git release-start --version X.Y.Z`, (2) `sdd release prepare --version X.Y.Z` (`REL-vX.Y.Z.md` con `[ ] Gate 6 Approved` sin marcar + `CHANGELOG.md`), (3) completar riesgos/rollback sin `<...>`, sincronizar `vX.Y.Z` en `README.md` y `docs/{en,es}/README.md`, commit y `sdd ci-verify`, (4) parada obligatoria para firma humana `[x] Gate 6 Approved`, (5) `sdd release verify --version X.Y.Z --stage finish` + `sdd git release-finish --version X.Y.Z`. |
| `harness-audit` | `<= 20L` | Auditoría read-only: (1) `sdd_agent_generator.py --list` y `--verify` (`squad.lock.json`, `.agents/agents/`, `.agent-inbox/`), (2) verificar `0` colisiones de slugs (`.agents/skills/` vs `.sdd/catalog/packs/*/skills/`), presencia de `.agents/{rules,skills,contexts,hooks.json}` y **ausencia del directorio retirado `.agents/workflows/`**, (3) ejecutar `sdd_healthcheck.py`, `verify_architecture_boundaries.py` y `sdd ci-verify`. |
| `learn` | `<= 18L` | Captura atómica en sesión: detectar señales (`user_preference`, `self_lesson`, invariante `project`), formular `trigger`/`action`/`confidence` (`0.30–0.95`)/`scope`, persistir con `uv run python scripts/sdd_instincts.py record` en `.agents/instincts.json` y verificar con `sdd_instincts.py list`. Enlaza `continuous-learning-v2`. |
| `santa-loop` | `<= 22L` | Wrapper ejecutable sobre `santa-method`: (1) exigir Capa 1 determinista en verde antes de Gate 4, (2) construir *The List* con rúbrica `PRE_GATE_2`/`GATE_4`/`GATE_5` (`../santa-method/references/sdd-rubrics.md`), (3) lanzar en paralelo Reviewer B y Reviewer C frescos en solo lectura (`../santa-method/references/reviewer-prompt.md`, 0 contexto compartido), (4) Verdict Gate (`NICE+NICE` certifica; `NAUGHTY` escala `upstream_spec_conflicts` en `01-spec.md` o aplica fix estricto sobre `critical_issues` + revisores frescos, máx. 3 rondas). |

### 2.3. Frontmatter YAML Exacto Verificado (`< 220` Caracteres, 3.ª Persona y *Negative Triggers*) (`RF-2202`)

```yaml
# 3 Skills Core Fusionadas
name: opsx-delegate
description: Delegates DoR-verified tasks from an approved FEAT-XXX, CR-XXX, or BUG-XXX to .agent-inbox/<agent>/ (preparing isolated worktrees when enabled). Do not use to implement tasks (use opsx-pickup).

name: opsx-pickup
description: Picks up a pending ticket from .agent-inbox/<agent>/, audits DoR and Ownership Map boundaries fail-closed, implements in the active worktree, and verifies DoD. Do not use to dispatch tasks (use opsx-delegate).

name: pipeline-run
description: Orchestrates the full Gate 4 DAG and Gate 5 0DD lifecycle for an approved FEAT-XXX, CR-XXX, or BUG-XXX across specialist subagents. Do not use to resume a mid-flight checkpoint (use continue or swarm-continue).

# 12 Skills Core Migradas desde .agents/workflows/
name: brownfield-adopt
description: Adopts existing brownfield repositories non-destructively into SDD via sdd adopt, Gate S0 sign-off, AST repo-map, and @spec-miner. Do not use for greenfield stack setup (use sdd-bootstrap).

name: bug-fast-track
description: Executes the fast-track SDD triad (01-bug-report, 02-fix-spec, 03-tasks) and Red-Fix-Green repair for bounded BUG-XXX defects. Do not use for new features or Done-feature evolutions (use sdd-change-gate).

name: build-fix
description: Repairs compile, lint, typecheck, or test failures with minimal surgical diffs strictly honoring 02-tech-spec.md contracts (zero any or type-ignore). Do not use for spec redesigns.

name: checkpoint
description: Persists active Work Item, Gate, next DAG target, and <=4 Mandatory Context Files into .agents/ACTIVE_STATE.md for clean session handoff. Do not use to resume work (use continue or swarm-continue).

name: continue
description: Resumes the active SDD session cleanly via standard subagent waves by reading only .agents/ACTIVE_STATE.md and Mandatory Context Files. Do not use for native parallel board swarms (use swarm-continue).

name: evolve
description: Clusters high-confidence (>=0.75) atomic instincts from .agents/instincts.json via sdd_instincts.py and proposes human-reviewed promotions to skills or rules. Do not use to record single lessons (use learn).

name: gan-build
description: Runs the iterative intra-block GAN-Style Harness loop (gan-planner -> gan-generator -> gan-evaluator, pass >=8.5/10) during Gate 4 construction. Do not use for Gate boundary certification (use santa-loop).

name: gate5
description: Executes isolated Gate 5 Living Docs (0DD) updates across docs/{es,en,knowledge,traceability}/, conditional instinct capture, BACKLOG Done closure, and non-main git sync.

name: gate6-release
description: Executes the PR-first Gate 6 release readiness workflow (release-start, REL-vX.Y.Z.md, deterministic CHANGELOG, human Gate 6 sign-off, and release-finish PR to main).

name: harness-audit
description: Audits SDD harness integrity across .agents/, .sdd/catalog/, squad.lock.json, skill slug collisions, architecture boundaries, and deterministic governance checks in read-only mode.

name: learn
description: Extracts atomic session lessons (user preferences, technical corrections, project invariants) and persists them to .agents/instincts.json via sdd_instincts.py. Do not use for cluster promotion (use evolve).

name: santa-loop
description: Executes dual isolated adversarial verification (Checking It Twice) at PRE_GATE_2, GATE_4, or GATE_5 until unanimous NICE+NICE verdict (max 3 rounds). Do not use before Layer 1 deterministic checks pass.

# 1 Nueva Skill Core Nativa de Enjambre
name: swarm-continue
description: Resumes Session B (Gate 4 DAG waves or Gate 5 0DD) in one step from .agents/ACTIVE_STATE.md using Antigravity native swarm workers (workspace share/inherit) with invoke_subagent wave fallback.

# 3 Ajustes < 220c / 3.ª Persona sobre Skills Core Preexistentes
name: santa-method
description: Defines dual isolated adversarial verification (Checking It Twice) triggers, invariants, and rubrics at Pre-Gate 2, Gate 4, and Gate 5 requiring unanimous NICE verdicts from fresh reviewers.

name: sdd-execution-guardrails
description: Enforces operational guardrails for deterministic Python execution on Windows (uv run python), Git Worktree isolation (.worktrees/), non-main branch verification, and human sign-off on Gates S0 and 1-3.

name: sdd-change-gate
description: Enforces the SDD Pre-Edit Decision Gate before editing existing features, contracts, or specs/ (RN-SDD-IMMUTABLE-DONE and RN-SDD-1-TO-1-CR). Do not use for bounded BUG-XXX fixes (use bug-fast-track).
```

### 2.4. Migración de los 23 Pack Workflows y Actualización de Scripts del Generador (`RF-2203`, `T-05`, `T-06`)
1. **Catálogo `.sdd/catalog/packs/` (`11` packs, `23` ficheros, `0` colisiones — `T-05`):**
   - Mover cada `workflows/<slug>.md` a `skills/<slug>/SKILL.md` (`git rm` del origen), añadir `name: <slug>` en su frontmatter YAML, normalizar `description` en los `23` ficheros a 3.ª persona (`1–2` frases, `< 220` chars), y actualizar `pack.json` añadiendo `"skills/<slug>"` a `"skills"` y dejando `"workflows": []`, en:
     - `capability-ui-design`: `ui-design-review` (*trim `< 220c`*: `"Executes the 6-step Gate 2 UI/UX design review for SCR-### screens using offline ui-ux-pro-max, WCAG 2.2 AA @a11y-architect audit, §6.1 MASTER@version contract, and human Visual Sign-off."`).
     - `framework-fastapi`: `fastapi-review`.
     - `framework-react`: `react-build` (*trim `< 220c`*: `"Resolves React build, JSX/TSX, bundler, RSC boundary, and hydration failures incrementally via react-build-resolver with minimal diffs. Do not use for non-React errors (use build-fix)."`), `react-review` (*trim `< 220c`*: `"Reviews React components and hooks for React 19 idioms, state/effect safety, accessibility, bundle performance, and security via react-reviewer."`), `react-test`.
     - `framework-vue`: `vue-review` (*trim `< 220c`*: `"Reviews Vue 3 Composition API, Pinia, Vue Router, and Nuxt 4 code for reactivity pitfalls, SSR safety, accessibility, and performance via vue-reviewer."`).
     - `lang-cpp`: `cpp-build`, `cpp-review`, `cpp-test` · `lang-dart`: `flutter-build`, `flutter-review`, `flutter-test` · `lang-go`: `go-build`, `go-review`, `go-test` · `lang-java`: `gradle-build` · `lang-kotlin`: `kotlin-build`, `kotlin-review`, `kotlin-test` · `lang-python`: `python-review` · `lang-rust`: `rust-build`, `rust-review`, `rust-test`.
   - Limpiar las `3` referencias textuales en el catálogo: `capability-ui-design/NOTICE.md:26` (`skills/ui-design-review/SKILL.md`), `capability-devops/skills/helm-gitops-patterns/SKILL.md:19,209,224` (`.agents/skills/gate6-release/SKILL.md`) y `capability-ai-llm/skills/ai-regression-testing/SKILL.md:201` (`<!-- .agents/skills/bug-fast-track/SKILL.md -->`).
2. **Motor de Registro, Generador, Transacción e Importador (`<= 500L` — `T-06`):**
   - `scripts/sdd_pack_registry.py` (`355L -> ~358L <= 500L`): en `load_pack_manifest()`, hacer `"workflows"` opcional (`_validate_str_list(data, "workflows", manifest_path) if "workflows" in data else ()`), aceptando tanto `"workflows": []` como su omisión y conservando la validación anti-*traversal* si un pack externo custom aún declara `workflows`.
   - `scripts/sdd_agent_generator.py` (`430L -> ~442L <= 500L`): en `_build_materialization_plan()`, eliminar `".agents/workflows"` como destino; si un pack externo legado provee `assets.workflow_files`, materializar cada `src` en `.agents/skills/{src.stem}/SKILL.md` (`kind="skill"`, inyectando `name: {src.stem}` en frontmatter si falta y lanzando `CollisionError` si colisiona).
   - `scripts/sdd_generator_tx.py` (`491L -> 492L <= 500L`): tras `_prune_empty_dirs(ws_paths.pack_rules_dir, deleted, True, journal)`, añadir `_prune_empty_dirs(ws_paths.root / ".agents" / "workflows", deleted, True, journal)` para eliminar `.agents/workflows/` vacío cuando un proyecto existente re-materialice desde `prev_files`.
   - `scripts/sdd_catalog_import.py` (`474L -> ~496L <= 500L`): en `import_packs()`, convertir entradas ECC `meta["workflows"]` (`commands/<slug>.md`) directamente a `pack_dir / "skills" / slug / "SKILL.md"` (inyectando `name: <slug>` con helper compacto `adapt_command_frontmatter`), añadirlas a `manifest["skills"]` deduplicando con `list(dict.fromkeys(...))` frente a `prev["skills"]` para mantener idempotencia en re-importaciones, fijar `"workflows": []` y no crear `pack_dir / "workflows"`.
   - `.agents/agents/orchestrator.md:24` y `.agents/rules/04-multiagent-dag.md:17`: sustituir `.agents/workflows/ui-design-review.md` por `.agents/skills/ui-design-review/SKILL.md` en `orchestrator.md:24`, añadir mención concisa de despacho nativo por oleadas `/swarm-continue` en `04-multiagent-dag.md:17`, y ejecutar `uv run python scripts/sdd_agent_generator.py --materialize` para refrescar el SHA-256 de `orchestrator.md` en `.agents/squad.lock.json`.

---

## 3. Pilar 2 — Contrato Normativo de `.agents/skills/swarm-continue/SKILL.md` (`RF-2204`..`RF-2206`)

Fichero `.agents/skills/swarm-continue/SKILL.md` (`<= 45` líneas, `<= 3,000` bytes) estructurado en `6` cláusulas deterministas:

1. **Entrada Atómica en Un Solo Paso (`/swarm-continue [optional-block-or-wave]`):** inicia o reanuda la **Sesión B** (`Gate 4` ejecución de oleadas DAG o `Gate 5` cierre 0DD) inmediatamente en el Turno 1 sin pedir confirmación adicional de Gates ya aprobados ni encadenar `/swarm /continue`.
2. **Carga Selectiva Estricta (`RN-SDD-SELECTIVE-CONTEXT`):** el coordinador lee **únicamente** `.agents/ACTIVE_STATE.md` (+ `.agents/active_work_item.json`) y los `<= 4` ficheros de `Mandatory Context Files` (cero exploración ciega, cero carga masiva de `.agents/rules/*`). Aborta en modo *fail-closed* si `Current Gate` es `IDLE` o `PENDING_APPROVAL` (`RN-SDD-HUMAN-GATE-OWNERSHIP`, `RN-SDD-GATE2-CODE-LOCK`).
3. **Pre-Flight Criptográfico y Plan Topológico (Gate 4):** ejecuta `uv run python scripts/sdd_cli.py verify-gates` (salvo expedientes `REL-*` de Gate 6) y `uv run python scripts/sdd_dag.py --plan <spec-dir>/03-tasks.md --format json` para obtener las oleadas libres de `DagWriteSetCollisionError`; ante cualquier error aplica *Stop-the-Line*.
4. **Desbloqueo Normativo de `swarm` y Configuración del Turno Inicial:**
   - **Cláusula explícita de habilitación:** *"When the `swarm` tool is available in your tool declarations, you MUST invoke `swarm`, `post_message`, `read_board`, and `swarm_wait` directly as the swarm coordinator (never mix `invoke_subagent` into an active `swarm`, and never write `src/` or `tests/` code yourself per `RN-SDD-ORCHESTRATOR-SUBAGENTS`)."*
   - **`swarm_pane` y `plan.json`:** si `swarm_pane` aparece en `<skills>` disponibles del entorno, leer su `SKILL.md` antes de añadir workers y escribir `<appDataDir>/brain/<conversation-id>/.system_generated/swarm/plan.json` (`goal`, `tasks`, `threads` por oleada), actualizándolo al avanzar de oleada.
   - **Título y Helpers Condicionales (sin forzar `model`):** invocar `swarm{action: "title", title: "<Active Work Item> — <Current Gate> (<Wave/Block>)"}`; en el turno inicial añadir `narrator` (`model` omitido) **solo si** `swarm_narrator` está en `<skills>` disponibles y `swarm_pane` no lo sustituye (o el usuario lo pide), y añadir `monitor` (`model` omitido) **si** `swarm_monitor` está en `<skills>` disponibles al lanzar `2+` workers (el coordinador nunca carga `swarm_narrator` ni `swarm_monitor`); cerrar el turno inicial emitiendo el valor exacto `open_board` en su propia línea.
5. **Despacho por Oleadas, Protección de Sellos SHA-256 y Verificación Independiente:**
   - **Autores paralelos de Gate 4 (`workspace: "share"`, `model` omitido):** 1 worker por tarea independiente de la oleada activa (`workspace: "inherit"` cuando una oleada o el cierre secuencial de Gate 5 tiene 1 única tarea acoplada). Cada *brief* público de un autor paralelo `workspace: "share"` en Gate 4 especifica: (a) `Write-Set` exacto validado contra `sdd:ownership-map`, (b) **prohibición estricta (acotada a autores paralelos `workspace: "share"` en Gate 4) de editar cualquier ruta fuera de su `Write-Set` asignado y de tocar artefactos de estado/sellos/backlog del coordinador (`<spec-dir>/01..03*.md`, `.agents/ACTIVE_STATE.md`, `.agents/active_work_item.json`, `.agents/worktree_states/**`, `.agents/.sdd-sync-state.json`, `specs/BACKLOG.md`, `.sdd/framework/BACKLOG.md`)** (evitando conflictos Git entre copias `share` e invalidación del sello SHA-256 de `03-tasks.md` a mitad de oleada, sin bloquear tareas de framework cuyo `Write-Set` legítimo incluya `.agents/skills/**` o `.agents/squad.lock.json`, ni el cierre secuencial único de Gate 5 en `workspace: "inherit"` que marca `Done` y resetea a `IDLE`), (c) contratos exactos de `02-tech-spec.md` (+ `SCR-###`/`MASTER@version` si aplica), (d) comando DoD determinista de `specs/STACK.md §2.5` (`uv run python` en Windows, sin `&&` en PowerShell 5.1) y (e) instrucción de comitear sus ficheros en su copia `share` y publicar `@coordinator [done] <commit-sha & DoD summary>`.
   - **Aterrizaje de commits antes de `kill`:** tras recibir `[done]`, el coordinador verifica evidencia DoD, comprueba `git branch --show-current != main` (`RN-SDD-BRANCH-SYNC`), integra el commit del worker en la rama activa (merge/cherry-pick), ejecuta un *smoke check* y **solo entonces** llama a `swarm{action: "kill", name: "<worker>"}`.
   - **Verificadores independientes (`workspace: "inherit"`, `model` omitido):** workers read-only que ejecutan suites DoD `STACK.md §2.5`, las 4 auditorías QA (`sdd-{spec-compliance,silent-failure,test-quality,security}-audit`), `verify_architecture_boundaries.py` y `sdd_healthcheck.py`; en fronteras `GATE_4` / `GATE_5` con triggers de `santa-method`, lanza **2 revisores frescos aislados por ronda** con nombres sufijados por ronda (`santa-rev-b-r1`, `santa-rev-c-r1`, ..., `workspace: "inherit"`, rúbrica binaria idéntica de `santa-method/references/sdd-rubrics.md`, e instrucción obligatoria **`DO NOT call read_board`** en sus *briefs* para garantizar aislamiento total en pizarra compartida) hasta `NICE + NICE` (máx. 3 rondas).
   - **Cierre de oleada y telemetría:** en **cada** barrera de oleada de Gate 4 (incluida la última oleada de implementación, antes de que Gate 4 QA o `ci-verify` ejecuten `check_gate_seals()`), el coordinador marca `[x]` en `03-tasks.md` y re-sella obligatoriamente mediante `uv run python scripts/sdd_cli.py approve-gate` (pasando `--embed-inline` siempre que `03-tasks.md` contenga un comentario inline `<!-- sdd:gate-seal -->` para evitar divergencia entre `state_seal` e `inline_seal`), actualiza `.agents/ACTIVE_STATE.md`, publica `[done] <summary>` sin `@` al cerrar el enjambre para silenciar a `monitor`, y emite el pie **`RN-SDD-CONTEXT-SEMAPHORE`** (parando en Rojo `Turn >= 15` o `Blocks >= 3`).
6. **Fallback Limpio (`invoke_subagent` cuando `swarm` no está montado):** ejecuta las mismas oleadas topológicas mediante `opsx-delegate` (`.agent-inbox/<agent>/`) + invocaciones `invoke_subagent` concurrentes (con `.worktrees/` vía `sdd_git.py worktree-create` si hay escritura paralela), manteniendo idénticas barreras DoD, `santa-loop`, actualización de `ACTIVE_STATE.md` y semáforo.

---

## 4. Pilar 3 — Poda Transaccional de Archivos Retirados en `sdd_sync` (`RF-2207`, `RF-2208`)

### 4.1. Arquitectura Modular (`<= 500L` Garantizado) y Extensión de `SyncPlan`
1. **`scripts/sdd_sync_prune.py` (NUEVO, objetivo `~235–260L <= 500L`, stdlib-only):** aloja `RETIRED_FRAMEWORK_PATHS`, `CONSUMER_PROTECTED_EXACT`, `CONSUMER_PROTECTED_PREFIXES`, `PROTECTED_PRUNE_TOP_DIRS`, `LEGACY_WORKFLOW_LF_HASHES`, `compute_retired_prune_plan()`, `apply_sync_transaction()` y `_restore_sync_backups()`.
2. **`scripts/sdd_sync.py` (MODIFICADO, `484L -> ~385–400L <= 500L`):**
   - Retira `".agents/workflows"` de `FRAMEWORK_PATHS` activo y lo importa en `RETIRED_FRAMEWORK_PATHS = (".agents/workflows",)` (impidiendo que `--push-to-template` desde un consumidor antiguo re-exporte `.agents/workflows/*.md` hacia la plantilla `v1.6.0`, mientras `_could_contain_framework_files()` sigue inspeccionando `RETIRED_FRAMEWORK_PATHS` contra trampas symlink/reparse).
   - Extiende `SyncPlan` de forma 100% retrocompatible:
     ```python
     @dataclass(frozen=True)
     class SyncPlan:
         direction: str
         source_root: pathlib.Path
         target_root: pathlib.Path
         added: tuple[str, ...]
         updated: tuple[str, ...]
         conflicts: tuple[str, ...]
         skipped: tuple[str, ...]
         removed: tuple[str, ...] = ()
         prune_conflicts: tuple[str, ...] = ()
         applied: bool = False
         dry_run: bool = False
     ```
   - La poda se ejecuta **exclusivamente** cuando `direction == "pull"` (`pull_from_template` / `--pull-from-template`).

### 4.2. Invariantes de Protección del Consumidor y Regla de Procedencia Dual (Cero Falsos Positivos)
1. **Rutas Protegidas del Consumidor:**
   - `CONSUMER_PROTECTED_EXACT`: `.agents/ACTIVE_STATE.md`, `.agents/active_work_item.json`, `.agents/instincts.json`, `.agents/squad.lock.json`, `.agents/.sdd-sync-state.json`, `.agents/.state.lock`, `.agents/.active_state_md.lock`.
   - `CONSUMER_PROTECTED_PREFIXES`: `.agents/overrides/`, `.agents/worktree_states/`, `.agents/pack-rules/`, `.agent-inbox/` (más `*.pyc` y `__pycache__`).
   - `PROTECTED_PRUNE_TOP_DIRS`: `{".agents", ".sdd", "scripts", "docs", "specs", ".github", ".githooks"}`.
2. **Endurecimiento *Fail-Closed* de `load_managed_lock_paths(base_dir, *, strict: bool = False)`:**
   - Siempre lanza `SyncSecurityError` si `.agents/squad.lock.json` es symlink o reparse point Win32.
   - Con `strict=True` (invocado tanto sobre `consumer_root` en `_compute_sync_plan` como sobre `base_resolved` en `get_all_framework_files`), lanza `SyncConfigError` si `squad.lock.json` existe pero tiene JSON/esquema corrupto en vez de devolver `set()`, impidiendo que assets no-`.md` de packs materializados (ej. `.agents/skills/ui-ux-pro-max/scripts/search.py`, `data/styles.csv`) pierdan protección de lock tanto en `pull` como en `push`. Todo fichero en `managed_lock_paths` o con `GENERATED_MARKER` en sus primeros `4096` chars queda excluido de poda y exportación.
3. **Regla de Procedencia Dual:** una ruta `rel` ausente en `src_files` (`producer_root`) es candidata a poda **si y solo si** `rel in prior_state` (`.agents/.sdd-sync-state.json["files"]`) **o** `rel in LEGACY_WORKFLOW_LF_HASHES`. Cualquier skill, workflow o script propio creado por el consumidor (ej. `.agents/skills/my-skill/SKILL.md`, `scripts/local_tool.py`, `.github/workflows/deploy.yml`, `.agents/workflows/custom.md`) no pertenece a ninguna de las dos fuentes y permanece **100% intacto**.

### 4.3. Clasificación por Hash, Registro `LEGACY_WORKFLOW_LF_HASHES` y Ejecución Transaccional
Para cada candidato `rel` en `sorted((set(prior_state) | set(LEGACY_WORKFLOW_LF_HASHES)) - src_files)`:
1. Validar `dst_file = _resolve_safe_member(consumer_root, rel)` (`SyncSecurityError` ante `..`, rutas absolutas, `:`, `\` o symlink/junction en cualquier segmento).
2. Omitir si `rel` está protegido por `CONSUMER_PROTECTED_EXACT`, `CONSUMER_PROTECTED_PREFIXES`, `consumer_managed_lock_paths` o `GENERATED_MARKER`.
3. Si `not dst_file.exists()`: ya ausente en disco; omitir de `desired_hashes` para limpiar la clave obsoleta de `.sdd-sync-state.json`. Si existe y `not dst_file.is_file()` (ej. directorio): añadir a `conflicts` y `prune_conflicts`.
4. Leer `dst_bytes = dst_file.read_bytes()` y calcular `raw_sha = sha256(dst_bytes)`, `lf_bytes = dst_bytes.replace(b"\r\n", b"\n").replace(b"\r", b"\n")`, `lf_sha = sha256(lf_bytes)` y `sanitized_lf_sha` (aplicando la normalización UTF-8 `P.A.C.O.`/`PACO` -> `Project` y `@jarvis` -> `@orchestrator` de `_prepare_payload` sobre `lf_bytes`).
5. **Coincidencia limpia (`- [REMOVE]`):** si `(rel in prior_state and prior_state[rel] in {raw_sha, lf_sha})` o `(rel in LEGACY_WORKFLOW_LF_HASHES and bool({lf_sha, sanitized_lf_sha} & LEGACY_WORKFLOW_LF_HASHES[rel]))`, añadir `rel` a `removed`. En caso contrario, añadir `rel` a `conflicts` **y** `prune_conflicts` (`! [CONFLICT]`).
6. **Separación crítica con `--force` en `_execute_sync()`:**
   - `write_targets = sorted([*plan.added, *plan.updated, *(c for c in plan.conflicts if c not in prune_conflict_set)] if force else [*plan.added, *plan.updated])` -> `writes = [(rel, payloads[rel]) for rel in write_targets]` (evita `KeyError` sobre `payloads[rel]` en ficheros retirados).
   - `removals = sorted([*plan.removed, *(plan.prune_conflicts if force else ())])`. Sin `--force`, cualquier `plan.conflicts` no vacío lanza `SyncConflictError` antes de tocar disco.
   - `_print_sync_plan`: imprime `  - [REMOVE] {rel}`, distingue conflictos de poda (`retired upstream / local divergence` vs `forced removal`) y resume `Summary: add=... update=... remove={len(plan.removed)} conflict=... skip=...`.
7. **Registro Histórico Exacto `LEGACY_WORKFLOW_LF_HASHES` (`15` rutas · `40` digests SHA-256 LF `v1.0.0`..`v1.5.1`):**
   ```python
   LEGACY_WORKFLOW_LF_HASHES: dict[str, frozenset[str]] = {
       ".agents/workflows/brownfield-adopt.md": frozenset({"27861b8202bb3742d5f91d4b84ba685adb7cc660cab85bcf9fc26e208923f71a"}),
       ".agents/workflows/bug-fast-track.md": frozenset({"3f3cfe3178dec153d9e568e1460ec5201e113fd26d76591e688985c6c4116ddb", "634ec0af41ace6fc8de3283d8b8e7753bf718ac405c3b89b7dcb7cf0dddeeffe"}),
       ".agents/workflows/build-fix.md": frozenset({"81bab6149545945f6c9aec395c76c189a3cd9380f4b2147daafbbbf394368069", "bb5f5352ed38f50c595803437f2d57f085ed6293eec5ba6406941b0fcebb6159"}),
       ".agents/workflows/checkpoint.md": frozenset({"d7c6f3dcb6e429c47376f3f7fa2191a64e94249b7c5082dd530373affc4f4510", "eeeb195e13de07c6a98a0fe6c51d883689366dd6faef5e98ff40d5a624994532"}),
       ".agents/workflows/continue.md": frozenset({"1a04c95bbdb4794903b4a8048894af10108750bc18f4472fbd7d3e96ebe4277d", "6d4d7f06839c02ced528a24f9f72c9dfae5c7660ed786a79784f1ac98f5ec8c4", "d7d717e213b97cbeb4c9cca8a942ed83d70913ba1645b47db1ad316272d74e96"}),
       ".agents/workflows/evolve.md": frozenset({"080d90bc89d470e0a87540c43d454f1b4a4d31201acc8b69ec55fd400ee71164", "426fb2f96c03b3fcb90693afbe99c112f9c8c54ed251855593329b5e2251c672"}),
       ".agents/workflows/gan-build.md": frozenset({"10ab816196f570eadacea776f8df23809dd8b520ba24ba792070d25a2adb1562", "62f064e8db377aa5fdf25cb2a16fa533eebcc63269f5d69000cbb99089c9362f", "9eccfd78f2d6ede093c89ca02626b909ddaf539c8d919bb55afd34371d00c065"}),
       ".agents/workflows/gate5.md": frozenset({"42cb2f451ee78dba4f0a14f45bd25ce6b71002fac11372f9a380ace8091a32bc", "463a9839e3bb761b829ad73fe67b75b9f82f8538717a549b5b95a1becd212a4c", "59f9b519ce356426a8f48ef04f48770c175616f1ee233f93ed428c11d15ab569", "983cbf025b88195422dd3d4df9533f1b5725d7ae3ebb5ce6ae739dcfe673af09", "c1b9953f148eb25ee9adb85fa06526e0b83bdfe2e5081bb5c1bb060e523edd67", "d4010de5424cb2d77f43718446849ad9fe7a458063affaa7a633925189a69fb8"}),
       ".agents/workflows/gate6-release.md": frozenset({"7da54199d5a50fd7b06dfeb746dbe7e96ff69895a7bdc9d3a74abc924ef66b94", "a35c39c3c2e6dc1e25e02ac843d430780da633b393a4e018a2db8db5d109ed9b"}),
       ".agents/workflows/harness-audit.md": frozenset({"7dd806d5758fb36e0c47699e309509b9715a2c044d06d7e3e1259d542c13da50", "f81e65ad4fe09503b00dd7f9c835cb896d1d82ad6a68408d1e93a374261f49c6"}),
       ".agents/workflows/learn.md": frozenset({"45d26533f9d14526245185b30b775daffe71b54709e7ac89bd20258a7526ed3f", "9a0d5702433b91c7fdb33bee1a62b3493f3b32501550ebefe02fea79d9bc2526"}),
       ".agents/workflows/opsx-delegate.md": frozenset({"81b4d095f7b6e4e38bc045f644d7b820d315fa24c0fb4fe69bd09c8df53351b7", "c32cbe6f32fa55ef81d70e530e08e9a756afa3be5c624d99e62524b648822aa9", "c601881b5cf23bb0ef20a7d76ff983d473ccb828c9e313ab4b8f87d9c75bcd40"}),
       ".agents/workflows/opsx-pickup.md": frozenset({"29a31979c448ab33e4511b12c4b9fb648411c3b45a433408eafb8b37279223a7", "645bc75b6af54ae8618b3efd490716a8ccd015b5d03a5a122c161c6787d4b127", "d3037db9cdc98196c254162d07cb418e78b1ada12070ff9230068375141ccb3d"}),
       ".agents/workflows/pipeline-run.md": frozenset({"26cdb93a54403e28d790fb38a263c8d36ffe69c7be5c6ee271148379d6da9f08", "2910303d046df8a5a388a580e5daec89886f5e7551772a41290105c75e8b3770", "aa4e419fe377cbff55753bce5e5b7475453af3185cb074a27b53363831e13d43"}),
       ".agents/workflows/santa-loop.md": frozenset({"2d4dc84b7c35b6dd267a2bd99d5fd5afb0ca9ca0fae862fa5609a3963aa98b9b", "369ea33c7d9c1782191775a1c29bd9d2a48af10508aa8e3aeb2dad33f2641065", "a6fe56f7f922d5ea2e6d0a1ceeaff9c30e14c13cf59c7d366ed3d1c54b216794", "da6a3605070db4d1d3582391c89c8fcf1035f4bbad144a9010a273816d798ba8"}),
   }
   ```
8. **Transacción Atómica, Poda de Directorios Vacíos y Rollback (`apply_sync_transaction`):**
   - *Early-exit:* `if not all_entries and not removals: return` (ejecuta la poda aunque todos los ficheros activos estén en `skipped`).
   - *Staging & Backup previo:* respalda en `backup_dir / rel` cada fichero sobrescrito en `all_entries` y cada fichero en `removals` (si un destino en `removals` es directorio, lanza `IsADirectoryError` antes de mutar).
   - *Mutación:* escribe `tx_items` (`writes` + `.sdd-sync-state.json` purgado), hace `unlink()` de `files_to_unlink` y asciende desde `rm_file.parent` mientras `cur != consumer_root` y `cur.relative_to(consumer_root).as_posix() not in PROTECTED_PRUNE_TOP_DIRS`, ejecutando `cur.rmdir()` si está vacío y no es symlink/reparse (registrándolo en `pruned_dirs`, lo que elimina `.agents/workflows/` y se detiene en `.agents`).
   - *Rollback (`except BaseException:`):* recrea `reversed(pruned_dirs)`, elimina `reversed(created_files)`, restaura byte a byte `reversed(backed_up)` (sobrescritos + eliminados + `.sdd-sync-state.json`) y limpia `reversed(created_dirs)`.

---

## 5. Seguridad y Modelo de Amenazas STRIDE (`sdd-security-audit`)

- **Activos Protegidos:** árbol del proyecto consumidor (`.agents/`, `scripts/`, `src/`), sellos criptográficos SHA-256 de Gates `1..3` (`active_work_item.json`), bloqueos `squad.lock.json` / `.sdd-sync-state.json` y ramas protegidas (`main`).
- **Fronteras de Confianza Activas:** `TB-02` (*Manifiestos JSON / YAML <-> Motores CLI*), `TB-03` (*Motor `sdd_sync_prune` <-> Filesystem Consumidor*), `TB-04` (*Copias `workspace: "share"` de Workers <-> Rama Activa del Coordinador*).

| Categoría STRIDE | Vector de Amenaza en `FWK-022` | Mitigación *Fail-Closed* Obligatoria | Test Negativo en Gate 4 |
| :--- | :--- | :--- | :--- |
| **S — Spoofing** | Suplantación de estado de aprobación de Gate o ejecución de workers `swarm` sobre specs sin firma humana. | `/swarm-continue` ejecuta `sdd_cli.py verify-gates` antes de despachar workers y aborta si el Gate es `IDLE`/`PENDING_APPROVAL`; `RFC-012` y Gates `1..3`/`6` nunca se autoaprueban (`RN-SDD-HUMAN-GATE-OWNERSHIP`). | Validación de sellos `check_gate_seals` en `ci-verify` y test de `REL-v1.6.0` con `[ ] Gate 6 Approved`. |
| **T — Tampering** | Escape del árbol mediante symlinks/junctions Win32 o `..` en `.sdd-sync-state.json`, o corrupción de `03-tasks.md` por workers `share` concurrentes. | `_resolve_safe_member()` valida cada segmento con `_is_reparse_or_symlink()` (`FILE_ATTRIBUTE_REPARSE_POINT`) y `is_relative_to()`; los workers `share` tienen prohibido editar fuera de su `Write-Set` o tocar `<spec-dir>/01..03*.md`, `.agents/{ACTIVE_STATE.md,active_work_item.json,worktree_states/**,.sdd-sync-state.json}` y backlogs. | `test_sdd_sync_prune.py`: inyección de symlink/junction y ruta `../escape` -> `SyncSecurityError`. |
| **R — Repudiation** | Eliminación silenciosa de archivos locales en `sdd sync` o fusión de código de workers sin rastro de autoría/DoD. | `_print_sync_plan` registra cada `- [REMOVE]` y `! [CONFLICT]`, actualizando `.sdd-sync-state.json` de forma determinista; cada worker `share` reporta `@coordinator [done] <commit-sha & DoD>`. | `test_sdd_sync_prune.py`: aserción sobre salida `plan.removed`, `plan.prune_conflicts` y `.sdd-sync-state.json`. |
| **I — Information Disclosure** | Fuga de secretos locales o inclusión accidental de `.env` / estados privados en sincronización hacia plantilla. | `EXCLUDE_EXACT` / `CONSUMER_PROTECTED_*` excluyen estados locales; `push_to_template` sanitiza identificadores de proyecto y jamás recorre rutas fuera de `FRAMEWORK_PATHS` / `.agents/skills/`. | Escaneo AST y guardas de `sdd_healthcheck.py` + test de protección de consumidor en `test_sdd_sync_prune.py`. |
| **D — Denial of Service** | Borrado destructivo de skills del consumidor o de packs materializados si `squad.lock.json` está corrupto o falla E/S a mitad de poda, o inflación `> 25k` tokens en `.agents/`. | `load_managed_lock_paths(..., strict=True)` aborta con `SyncConfigError` ante lock corrupto; `apply_sync_transaction()` restaura backups y `pruned_dirs` ante cualquier excepción; tests imponen `< 25k` / `< 15k` tokens y `<= 500L`. | `test_sdd_sync_prune.py`: lock corrupto -> `SyncConfigError`; fallo inyectado a mitad de unlink -> rollback 100% byte a byte. |
| **E — Elevation of Privilege** | Ejecución arbitraria de comandos shell (`shell=True`), auto-activación no autorizada de `swarm` o push directo a `main`. | Prohibido `shell=True`/`os.system`/`os.popen` (auditado por AST en `sdd_healthcheck.py`); `swarm` se acota al contrato explícito de `swarm-continue/SKILL.md` con verificación `branch != main` antes de aterrizar commits. | `sdd_healthcheck.py` AST scan (`0` hallazgos) + `ci-verify --mode framework`. |

---

## 6. Pilar 4 — Suites de Pruebas (`<= 500L`), Documentación 0DD, CI y Gate 6 (`RF-2209`, `RF-2210`)

### 6.1. Plan Exacto de Pruebas Automatizadas (`tests/`, `<= 500L` por `.py` — `T-08`, `T-09`)
1. `tests/test_sdd_governance.py` (`487L -> <= 496L`): actualizar `len(core_skills) == 28`, añadir `self.assertFalse((ROOT_DIR / ".agents" / "workflows").exists())` y validación de frontmatter `name == folder` + `0 < len(description) < 220` en las `28` Core skills, manteniendo `< 25,000` tokens activos (`< 100,000 B`), `< 15,000` tokens en `references/` y `audit_catalog_pack_references` (`R0`–`R4`) == `[]`.
2. `tests/test_sdd_brownfield.py` (`376L -> <= 382L`) y `tests/test_sdd_release.py` (`381L -> <= 387L`): apuntar a `.agents/skills/brownfield-adopt/SKILL.md` (`<= 25L`) y `.agents/skills/gate6-release/SKILL.md` (`<= 25L`).
3. `tests/test_sdd_ui_design.py` (`480L -> <= 484L`): actualizar referencias `workflows/ui-design-review.md` -> `skills/ui-design-review/SKILL.md` (incluida la aserción sin prefijo `'ui-design-review.md'` sobre `.agents/agents/orchestrator.md` en `L445` -> `'skills/ui-design-review/SKILL.md'`).
4. `tests/test_sdd_pack_materialization.py` (`493L -> <= 498L`): sustituir *in-place* (sin añadir helpers multilínea para preservar margen bajo `500L`) las aserciones de materialización de pack workflows hacia `.agents/skills/<slug>/SKILL.md` (incluyendo redirección de `workflow_files` legado externo y poda de `.agents/workflows/` vacío) e importación offline de `22` command-skills ECC.
5. `tests/test_sdd_enterprise_packs.py` (`376L -> <= 380L`): actualizar conteo total de skills en los `25` packs de `86` a **`109`**.
6. `tests/test_sdd_sync_and_modularity.py` (`351L -> <= 365L`) + **nuevo `tests/test_sdd_sync_prune.py` (`<= 300L`)**: migrar en `test_sdd_sync_and_modularity.py` todos los fixtures y aserciones de sincronización activa que usaban `.agents/workflows/*.md` tanto en `_seed_sync_pair` (`L56-57`) como en los 4 métodos de `TestSddSyncHardening` (`L111-140`, `L146-180`, `L186-200`, `L206-239`) hacia `.agents/skills/<slug>/SKILL.md` (conservando en `L99` el test de rechazo de trampa symlink sobre `RETIRED_FRAMEWORK_PATHS` `.agents/workflows`); y cubrir en `test_sdd_sync_prune.py` (`CA-2207`, `CA-2208`): poda limpia por `prior_state` y `LEGACY_WORKFLOW_LF_HASHES` (LF/CRLF + sanitizado `P.A.C.O.`/`@jarvis`), eliminación de `.agents/workflows/` vacío conservando `.agents/`, `--dry-run`, `! [CONFLICT]` (`SyncConflictError`) vs `--force`, cero falsos positivos sobre consumidor/`squad.lock.json` (`strict=True` en pull y push)/`GENERATED_MARKER`, `SyncSecurityError` ante symlinks/traversal y rollback transaccional completo.

### 6.2. Documentación Viva 0DD, `ci-verify` (`13` Checks) y Gate 6 `REL-v1.6.0` (`T-10`..`T-13`)
- **Directivas Normativas (`T-10`):** `AGENTS.md` (`L34, L52, L53`: Sesión B y `RN-SDD-CONTEXT-SEMAPHORE` citando `/continue`, `/swarm-continue` y `/gate5` como Agent Skills), `specs/SDD_FRAMEWORK.md` (§2.2 Nivel 5 `.agents/skills/<slug>/SKILL.md` y §4) y `docs/standards/MULTIAGENT_ORCHESTRATION_STANDARD.md` (§6).
- **Living Docs Bilingües, Knowledge Base y Cierre `IDLE` en Gate 5 (`T-12`):** `README.md` (`v1.6.0`, `28` Core Skills + `109` Pack Skills, cero `.agents/workflows/`), `docs/{es,en}/README.md`, `docs/{es,en}/00-governance/DOCUMENTATION-INDEX.md`, `docs/{es,en}/02-functional/modules/{MOD-001/pack-materialization,MOD-002/capability-ui-design,MOD-003/gate-terminology-unification}.md`, `docs/knowledge/{SYSTEM_TOPOLOGY,API_CATALOG,DATA_MODELS,ADRS}.md` (nuevo ADR de `RFC-012`/`FWK-022` sin editar ADRs previos), `docs/traceability/TRACEABILITY-MATRIX.md`, actualización de `.sdd/framework/BACKLOG.md` (`RFC-012` -> `Implementado / Done`, `FWK-022` -> `Done`, y normalización a `Backlog` de cualquier fila `FWK-*` cuyo RFC siga en `Propuesto` según la regla de `.sdd/framework/BACKLOG.md:45`) y reseteo de `.agents/ACTIVE_STATE.md` + `.agents/active_work_item.json` a `IDLE` (dejando `0` work items bloqueantes para `sdd_release.py::check_open_work_items()`).
- **Certificación CI (`T-11`, `T-12`):** `uv run python scripts/sdd_cli.py ci-verify --mode framework` en `PASS` en sus `13` checks (`hooks`, `healthcheck`, `odd_compliance`, `boundaries`, `catalog_verify`, `dag_verify`, `gate_seals`, `git_and_instincts`, `tokens`, `spec_drift`, `portfolio`, `framework_tests`, `stack_commands`) + `/santa-loop` (`GATE_4` y `GATE_5` -> `NICE + NICE`).
- **Release Readiness `v1.6.0` (`T-13`):** `sdd release prepare --version v1.6.0` + `sdd release changelog --version v1.6.0` generando `specs/releases/REL-v1.6.0.md` (secciones §3 Riesgos/Migración y §4 Rollback completas sin `<...>`, dejando `[ ] Gate 6 Approved (Human Sign-off)` sin marcar) y `CHANGELOG.md` (`## [v1.6.0]`), seguido tras sign-off humano de `sdd release verify --version v1.6.0 --stage finish`.

---

## 7. Matriz de Trazabilidad Técnica (`01-spec.md` <-> `02-tech-spec.md`)

| Requisito EARS | Escenario BDD | Secciones `02-tech-spec.md` | Componentes y Tests Verificadores |
| :--- | :--- | :---: | :--- |
| `RF-2201` | `CA-2201` | §1.1, §2.1, §2.2 | `.agents/skills/*` (`28` Core), `git rm .agents/workflows/*.md` · `test_sdd_governance.py` |
| `RF-2202` | `CA-2202` | §1.2, §2.2, §2.3 | Frontmatter YAML `< 220c` y límites `<= 25L` / `<= 48L` · `test_sdd_governance.py`, `test_sdd_brownfield.py`, `test_sdd_release.py` |
| `RF-2203` | `CA-2203` | §2.4, §6.1 | `.sdd/catalog/packs/**` (`109` pack skills), `sdd_{pack_registry,agent_generator,generator_tx,catalog_import}.py` · `test_sdd_pack_materialization.py`, `test_sdd_ui_design.py`, `test_sdd_enterprise_packs.py` |
| `RF-2204` | `CA-2204` | §3 (1–3) | `.agents/skills/swarm-continue/SKILL.md` (Pre-Flight `verify-gates` + `sdd_dag.py --plan`) · `test_sdd_governance.py` |
| `RF-2205` | `CA-2205` | §3 (4–5), §5 | `.agents/skills/swarm-continue/SKILL.md` (native `swarm`, `share`/`inherit`, seal protection, `RN-SDD-CONTEXT-SEMAPHORE`) · `test_sdd_governance.py` |
| `RF-2206` | `CA-2206` | §3 (6) | `.agents/skills/swarm-continue/SKILL.md` (`opsx-delegate` + `invoke_subagent` fallback) · `test_sdd_governance.py` |
| `RF-2207` | `CA-2207` | §4.1–§4.3 | `scripts/sdd_sync.py`, `scripts/sdd_sync_prune.py` (`LEGACY_WORKFLOW_LF_HASHES`, `- [REMOVE]`, `--dry-run`, empty-dir prune) · `test_sdd_sync_prune.py` |
| `RF-2208` | `CA-2208` | §4.2, §4.3, §5 | `scripts/sdd_sync_prune.py`, `load_managed_lock_paths(strict=True)`, `! [CONFLICT]`/`--force`, rollback · `test_sdd_sync_prune.py` |
| `RF-2209` | `CA-2209` | §1.2, §1.3, §6.1 | Presupuesto `< 25k`/`< 15k`, `.py <= 500L`, `13` checks CI · `test_sdd_sync_and_modularity.py`, `sdd_ci.py` |
| `RF-2210` | `CA-2210` | §6.2 | `AGENTS.md`, `SDD_FRAMEWORK.md`, `README.md`, `docs/{es,en,knowledge,traceability}/`, `REL-v1.6.0.md`, `CHANGELOG.md` · `sdd_release.py`, `sdd_ci.py` |

---

## 8. Aprobación Formal Gate 2 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Sin esta aprobación permanece bloqueada toda edición de código por `sdd_code_gate_guard.py`):
- [x] **Gate 2 Approved (Human Sign-off):** La arquitectura *Skills-First*, el Ownership Map, el contrato de `/swarm-continue`, el motor transaccional `sdd_sync_prune.py`, el modelado STRIDE y la estrategia de pruebas/release `v1.6.0` han sido revisados y validados.
