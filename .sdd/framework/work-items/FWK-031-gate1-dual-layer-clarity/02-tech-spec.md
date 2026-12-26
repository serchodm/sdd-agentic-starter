# Especificación Técnica: Gate 1 Dual-Layer Clarity (`FWK-031`)

- **ID del Work Item**: `FWK-031-gate1-dual-layer-clarity`
- **RFC Asociado**: [`RFC-017`](../../rfcs/RFC-017-gate1-dual-layer-clarity.md) (`Aceptado`)
- **Versión Objetivo**: `v1.6.1` *(SemVer PATCH/MINOR — 100 % retrocompatible con `v1.x`)*
- **Estado**: `Approved` *(Gate 2 aprobado por el Stakeholder Humano el `2026-12-21` y certificado `NICE + NICE` en Santa `PRE_GATE_2`)*
- **Especificación Funcional Asociada**: [`01-spec.md`](01-spec.md) (`Gate 1 Approved`)
- **Tech Lead / Arquitecto**: `@orchestrator` & `@architect`
- **Sub-Gate 2V (Visual)**: `N/A` *(Mejora de plantillas Markdown, contratos de agentes/reglas, sincronizador stdlib y tests offline; `0` pantallas `SCR-###`)*
- **Fecha de Creación**: 2026-12-21
- **Última Actualización**: 2026-12-21

---

## 0. Inventario *Research-First* y Fronteras de Propiedad (`ecc` & `rea`)

- **Activos y Módulos Reutilizados del Workspace (`pyproject.toml` stdlib-only Python `>= 3.12`)**:
  - `specs/templates/01-functional-spec.template.md` (`142L`) y `specs/templates/04-change-request-spec.template.md` (`61L`): plantillas canónicas de `01-spec.md` para `FEAT-XXX` y `CR-XXX`.
  - `.agents/agents/functional-analyst.md` (`39L`), `.agents/agents/orchestrator.md` (`30L`), `.agents/rules/01-sdd-lifecycle.md` (`17L`) y `.agents/rules/03-ears-requirements.md` (`19L`): contratos activos de agentes y reglas de Gate 1 (`53` archivos activos en `.agents/` con `93,910 B` / `23,477.5` tokens).
  - `specs/SDD_FRAMEWORK.md` (`401L`): fuente de verdad metodológica (`§4 Gate 1` y `§7.3 Change Requests`).
  - `scripts/sdd_sync.py` (`387L`) y `scripts/sdd_sync_prune.py` (`245L`): sincronizador bidireccional entre `sdd-agentic-starter` y proyectos derivados (`CORE_AGENT_FILES`, `CORE_RULE_PREFIXES`, `FRAMEWORK_PATHS`, `load_managed_lock_paths`, `is_syncable_framework_file`, `_compute_sync_plan`, `_execute_sync`, `apply_sync_transaction`, `pull_from_template`).
  - `scripts/sdd_agent_generator.py` (`445L`), `scripts/sdd_generator_tx.py` (`492L`, `compute_content_digest`, `verify_lock_integrity`) y `.agents/squad.lock.json` (`72L`, `schema_version: 2`): sellado y verificación SHA-256 auditados en CI por `scripts/sdd_ci.py::check_catalog_and_squad_lock` (línea 207).
  - `.agents/scripts/sdd_healthcheck.py` (`498L`, `check_spec_triads`, `check_done_features_git_clean`), `.agents/scripts/sdd_code_gate_guard.py` (`494L`, `_validate_gate_doc`) y `scripts/sdd_gate_seal.py` (`414L`, `_validate_approved_gate_doc`): verificadores *fail-closed* de triadas, features `Done` (`RN-SDD-IMMUTABLE-DONE`) y sellos SHA-256.
- **Hallazgos Críticos *Research-First* en `scripts/sdd_sync.py` + `squad.lock.json` (`RF-3106` / `CA-3105`)**:
  1. **Exclusión inadvertida de `CORE_AGENT_FILES` bajo `squad.lock.json` v2**: `scripts/sdd_sync.py:44-48` declara los 6 agentes artesanales Core en `CORE_AGENT_FILES`, pero `squad.lock.json` v2 los lista en `files` con `"owner": "core"`, y `load_managed_lock_paths()` (`sdd_sync.py:129`) devolvía todas las claves de `files` sin excepción, provocando que `get_all_framework_files(ROOT_DIR)` excluyera `functional-analyst.md` y `orchestrator.md`. Se corrige eximiendo estrictamente `norm in CORE_AGENT_FILES and isinstance(meta, dict) and meta.get("owner") == "core"`.
  2. **Migración sin falsos conflictos desde consumidores `v1.0.0`..`v1.6.0`**: Dado que en `v1.0.0`..`v1.6.0` `CORE_AGENT_FILES` no se exportaban a `.agents/.sdd-sync-state.json` (`prior_state`), los proyectos derivados ya tienen `.agents/agents/{functional-analyst,orchestrator,...}.md` en disco sin entrada en `prior_state`. Para cumplir `0` conflictos en `CA-3105` manteniendo seguridad *fail-closed*, se registra `LEGACY_CORE_AGENT_LF_HASHES` (`6` rutas, `26` digests SHA-256 LF crudos/sanitizados de `v1.0.0`..`v1.6.0`) en `scripts/sdd_sync_prune.py`: cuando `rel in CORE_AGENT_FILES and rel not in prior_state`, `_compute_sync_plan` clasifica el archivo como `updated` solo si su digest LF (crudo o `sanitize_payload_bytes`) coincide con `LEGACY_CORE_AGENT_LF_HASHES[rel]`, y lanza `SyncConflictError` si el consumidor lo modificó manualmente.
  3. **Coherencia transaccional post-sync de `.agents/squad.lock.json` en consumidores**: Como `.agents/squad.lock.json` pertenece a `EXCLUDE_EXACT` / `CONSUMER_PROTECTED_EXACT`, actualizar un `CORE_AGENT_FILES` en el consumidor dejaría obsoleto su `files[rel]["sha256"]` y `content_digest` frente a `verify_squad` / `sdd ci-verify`. Por ello, `_execute_sync` calcula `build_refreshed_core_lock_bytes(consumer, writes)` (actualizando únicamente los `sha256` de entradas `rel in CORE_AGENT_FILES` con `owner == "core"` presentes en `squad.lock.json` v2 y recalculando `content_digest` mediante `scripts.sdd_generator_tx.compute_content_digest`) e inyecta dicha escritura en `apply_sync_transaction` con backup y rollback byte a byte (`0` mutación en `--dry-run` y `0` impacto en builders/packs del consumidor).
- **Fronteras Productoras Únicas (*Producing-Boundary Ownership*)**:
  1. `scripts/sdd_sync.py::load_managed_lock_paths(base_dir, *, strict=False)` + `scripts/sdd_sync_prune.py::matches_legacy_core_agent_hash(rel_path, raw_bytes)` + `build_refreshed_core_lock_bytes(target_root, writes)` constituyen la frontera única y *fail-closed* de clasificación y actualización atómica de `CORE_AGENT_FILES` en sincronización.
  2. `scripts/sdd_agent_generator.py::materialize_squad()` es la frontera canónica de materialización y refresco de `.agents/squad.lock.json` en el repositorio starter.
- **Plan de Limpieza e Inmutabilidad (*Zero Zombie Code* & `RN-SDD-IMMUTABLE-DONE`)**:
  - `FWK-031` es un expediente evolutivo nuevo (`RFC-017`); **cero** archivos de `FWK-001`..`FWK-022`, `FEAT-*` o `CR-*` en estado `Done` se editan. Cero archivos `.bak` o temporales.

---

## 1. Arquitectura General, Flujo de Datos y Ownership Map

```mermaid
flowchart LR
    TPL01["specs/templates/01-functional-spec.template.md<br/>(§0 Lenguaje Sencillo + §4 EARS + Columna En Sencillo)"] --> G1["01-spec.md<br/>(FEAT-XXX / CR-XXX / FWK-XXX)"]
    TPL04["specs/templates/04-change-request-spec.template.md<br/>(§0 Lenguaje Sencillo + §4.1 EARS Delta + En Sencillo)"] --> G1
    RULES[".agents/rules/{01-sdd-lifecycle,03-ears-requirements}.md<br/>+ .agents/agents/{functional-analyst,orchestrator}.md"] --> CHAT["Presentación Obligatoria en Chat (Sign-off Gate 1):<br/>🎯 Objetivo · 📋 Punto por punto · 🛡️ Qué NO se toca · Link"]
    RULES --> LOCK[".agents/squad.lock.json<br/>(sdd_agent_generator.py --materialize)"]
    SYNC["scripts/sdd_sync.py + sdd_sync_prune.py<br/>(CORE_AGENT_FILES + LEGACY_CORE_AGENT_LF_HASHES + lock refresh)"] -->|pull_from_template| DERIVED["Proyectos Derivados v1.x<br/>(0 conflictos · verify_squad OK · Done intactos)"]
    TESTS["tests/test_sdd_gate1_clarity.py<br/>(100% offline · <= 240L · OVER_500=0)"] --> CI["./sdd ci-verify --mode framework<br/>(13 checks PASS · .agents/ < 25k tok)"]
```

### 1.1. Presupuesto Determinista de Contexto y Modularidad (`RF-3106`, `CTX-AGENTS-31`, `MOD-PY-31`)
*(Medición activa de `.agents/` según predicado canónico de `tests/test_sdd_governance.py:208-215`: ficheros con `p.is_file() and "__pycache__" not in p.parts and p.suffix in {".md", ".json", ".yaml", ".yml"} and "references" not in p.parts`)*:

| Métrica | Baseline Actual | Delta Proyectado `FWK-031` | Total Proyectado | Límite *Fail-Closed* |
| :--- | :---: | :---: | :---: | :---: |
| Bytes activos en `.agents/` (`53` ficheros sin `references/`) | `93,910 B` (`23,477.5` tok) | `<= +1,350 B` (`<= +337.5` tok) | `<= 95,260 B` (`<= 23,815.0` tok) | `< 100,000 B` (`< 25,000` tok) |
| Bytes bajo demanda en `.agents/skills/*/references/` | `42,647 B` (`10,661.8` tok) | `0 B` | `42,647 B` (`10,661.8` tok) | `< 60,000 B` (`< 15,000` tok) |
| Líneas en `scripts/sdd_sync.py` / `scripts/sdd_sync_prune.py` | `387L` / `245L` | `~+12L` / `~+55L` | `~399L` / `~300L` | `<= 500L` |
| Líneas en `tests/test_sdd_gate1_clarity.py` (nuevo) | `0L` (`test_sdd_governance.py` intacto en `493L`) | `~210L` (`<= 240L`) | `~210L` | `<= 500L` (`OVER_500 == 0`) |

### 1.2. Ownership Map Declarativo del Work Item (`sdd:ownership-map`)
Todas las rutas modificadas o creadas en `03-tasks.md` (incluidas las rutas de cierre Gate 5) se particionan en `4` zonas 100 % disjuntas compatibles con `scripts/sdd_ownership.py` (declarando `archetype` únicamente en zonas de builder compilable):

```yaml sdd:ownership-map
unowned_policy: fail-closed
zones:
  - id: gate1-templates-and-framework-std
    owner: architect
    paths: ["specs/templates/01-functional-spec.template.md", "specs/templates/04-change-request-spec.template.md", "specs/SDD_FRAMEWORK.md"]
    dod: "uv run python -m unittest tests/test_sdd_terminology_unification.py -v"
    governance: governed
  - id: core-agents-rules-and-sync
    owner: back-engineer
    archetype: tier-backend
    paths: [".agents/agents/functional-analyst.md", ".agents/agents/orchestrator.md", ".agents/rules/01-sdd-lifecycle.md", ".agents/rules/03-ears-requirements.md", ".agents/squad.lock.json", "scripts/sdd_sync.py", "scripts/sdd_sync_prune.py"]
    dod: "uv run python scripts/sdd_agent_generator.py --verify"
    governance: governed
  - id: gate1-clarity-offline-tests
    owner: qa-tester
    paths: ["tests/test_sdd_gate1_clarity.py"]
    dod: "uv run python -m unittest tests/test_sdd_gate1_clarity.py -v"
    governance: governed
  - id: living-docs-0dd
    owner: documentator
    paths: ["README.md", "docs/es/**", "docs/en/**", "docs/knowledge/**", "docs/traceability/TRACEABILITY-MATRIX.md", ".sdd/framework/BACKLOG.md", ".sdd/framework/rfcs/RFC-017-gate1-dual-layer-clarity.md", ".agents/ACTIVE_STATE.md", ".agents/active_work_item.json"]
    dod: "uv run python scripts/sdd_cli.py ci-verify --mode framework"
    governance: governed
```

---

## 2. Contratos Exactos de Plantillas Gate 1 (`RF-3101`, `RF-3102`, `RN-3101`, `RN-3104`)

### 2.1. Contrato de `specs/templates/01-functional-spec.template.md`
1. **Inserción aditiva de `## 0.` antes de `## 1. Resumen, Contexto y Claridad Epistémica (\`morluto/rea\`)`** (manteniendo intactas `## 1.`, `## 1.1.`, `## 1.2.`, `## 2.`, `## 3.`, `## 4.`, `## 4.1.`, `## 4.2.`, `## 4.3.`, `## 5.`, `## 6.`, `## 7.` y `## 8.`):
   ```markdown
   ## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)
   > 👤 **Capa de Decisión Humana (Obligatoria en `01-spec.md` y en la presentación por pantalla del chat al pedir Sign-off de Gate 1):** Explica sin jerga interna ni siglas crípticas qué va a aprobar el Stakeholder / Product Owner.

   ### 🎯 Objetivo en una frase
   [Qué necesidad resuelve esta funcionalidad y qué valor directo aporta, explicado en una sola frase clara sin tecnicismos internos.]

   ### 📋 Qué se va a hacer, punto por punto (explicado sencillo)
   1. **[Comportamiento o capacidad 1]**: [Explicación en lenguaje cotidiano de qué hará el sistema, cómo interactúa el usuario y qué resultado obtendrá.]
   2. **[Comportamiento o flujo 2]**: [Explicación clara punto por punto.]
   3. **[Garantía de seguridad / respaldo ante fallos]**: [Qué ocurre de forma segura si falta un dato o falla un servicio.]

   ### 🛡️ Qué NO se toca / Límites claros
   - **[Módulos o comportamientos existentes intactos]**: [Qué partes actuales del sistema no sufren ningún cambio para garantizar cero sorpresas.]
   - **[Fuera de alcance en esta entrega]**: [Qué queda expresamente excluido o pospuesto.]
   ```
2. **Actualización de la tabla EARS en `## 4. Requisitos del Sistema bajo Protocolo EARS (Easy Approach to Requirements Syntax)`**:
   - Conservar intacto el enlace a `.agents/rules/03-ears-requirements.md` (verificado por `tests/test_sdd_terminology_unification.py:321`).
   - Cabecera exacta de `6` columnas con `En Sencillo (Qué significa en la práctica)` inmediatamente en `índice + 1` respecto a `Cláusula EARS (Sintaxis Formal Canónica)`:
     ```markdown
     | ID Requisito | Fuente | Patrón EARS | Cláusula EARS (Sintaxis Formal Canónica) | En Sencillo (Qué significa en la práctica) | Componente Afectado |
     |---|---|---|---|---|---|
     ```
   - Actualizar las `6` filas guía (`RF-001`..`RF-006`: `Ubiquitous`, `Event-driven`, `State-driven`, `Unwanted`, `Optional`, `Complex`) añadiendo su explicación práctica no vacía en la columna `En Sencillo (Qué significa en la práctica)`.
3. **Actualización mínima del texto descriptivo de `## 8. Aprobación Formal Gate 1`**:
   - Mantener el marcador literal `- [ ] **Gate 1 Approved (Human Sign-off):**` (validado por `.agents/scripts/sdd_code_gate_guard.py::_validate_gate_doc` y `scripts/sdd_gate_seal.py::_validate_approved_gate_doc`) mencionando la revisión del resumen `§0` y de la tabla EARS + `En Sencillo`.

### 2.2. Contrato de `specs/templates/04-change-request-spec.template.md`
1. **Preservación estricta de cabeceras auditadas por `tests/test_sdd_terminology_unification.py:305-314`**:
   - Se mantienen literalmente sin renumerar:
     - `## 1. Motivo del Cambio y Resumen Ejecutivo`
     - `## 2. Alcance Delta (Delta Scope)`
     - `## 3. Matriz Comparativa del Delta (\`Antes en FEAT-XXX\` vs. \`Después en CR-XXX\`)`
     - `## 4. Historias de Usuario Delta y Criterios BDD (\`Given-When-Then\`)`
     - `## 5. Aprobación Formal del Stakeholder (\`RN-SDD-HUMAN-GATE-OWNERSHIP\`)`
     - `- [ ] **Gate 1 Approved (Human Sign-off):**`, `- [ ] **Gate 2 Approved (Human Sign-off):**`, `- [ ] **Gate 3 Approved (Human Sign-off):**`
2. **Inserción de `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)` antes de `## 1.`**:
   - Con exactamente los mismos `3` subapartados canónicos (`### 🎯 Objetivo en una frase`, `### 📋 Qué se va a hacer, punto por punto (explicado sencillo)`, `### 🛡️ Qué NO se toca / Límites claros`, enfatizando que la `FEAT-XXX` original permanece intacta bajo `RN-SDD-IMMUTABLE-DONE`).
3. **Incorporación de `### 4.1. Requisitos Delta bajo Protocolo EARS` dentro de `## 4.`**:
   - Enlaza a `.agents/rules/03-ears-requirements.md` y declara exactamente la misma cabecera de `6` columnas:
     ```markdown
     | ID Requisito | Fuente | Patrón EARS | Cláusula EARS (Sintaxis Formal Canónica) | En Sencillo (Qué significa en la práctica) | Componente Afectado |
     |---|---|---|---|---|---|
     ```
   - Incluye filas guía `RF-CR-01`..`RF-CR-03` (`Ubiquitous`, `Event-driven`, `Unwanted`) con valores no vacíos tanto en `Cláusula EARS` como en `En Sencillo`.

---

## 3. Contratos Quirúrgicos de Agentes, Reglas Core y `sdd_sync` (`RF-3103`, `RF-3106`, `RN-3102`, `RN-3103`)

### 3.1. Directrices Ultra-Concisas y Uniformes en los 4 Artefactos de `.agents/` (`<= +1,350 B` netos totales)
Para garantizar paridad contractual 100 % uniforme con `RF-3103`, `RF-3105` y `test_ca3103_and_ca3104`, **los 4 ficheros de `.agents/`** incorporan de forma compacta tanto la obligación de doble capa en `01-spec.md` (`Resumen Ejecutivo y Funcional` + `En Sencillo`) como el protocolo obligatorio de presentación en pantalla del chat al solicitar `[x] Gate 1 Approved (Human Sign-off)` (`Objetivo en una frase`, `punto por punto`, `Qué NO se toca` + enlace a `01-spec.md`):

1. **`.agents/agents/functional-analyst.md` (`+3` líneas en `§1. Flujo SDD (Gate 0 y Gate 1)`, `~+360 B`)**:
   - Añadir punto `3` (renumerando `Transición` a `4`):
     `3. **Doble Capa y Presentación Gate 1:** Todo \`01-spec.md\` (\`FEAT-XXX\` o \`CR-XXX\`) incluye \`## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo\` y la columna \`En Sencillo\` junto a cada cláusula EARS. Al pedir \`[x] Gate 1 Approved (Human Sign-off)\` en el chat, muestra siempre en pantalla ese resumen (\`🎯 Objetivo en una frase\`, \`📋 Qué se va a hacer, punto por punto\`, \`🛡️ Qué NO se toca\` + enlace a \`01-spec.md\`), sin volcados crípticos.`
2. **`.agents/agents/orchestrator.md` (ampliación de la viñeta `Gate 1` en `§2`, `~+310 B`, conservando intactos todos los tokens de `Gate 2` auditados por `tests/test_sdd_ui_design.py:445-447`)**:
   - Reemplazar `- **Gate 1 (\`01-spec.md\`):** Exige requisitos **EARS** y escenarios **Given-When-Then**, más aprobación humana.` por:
     `- **Gate 1 (\`01-spec.md\`):** Exige doble capa (\`## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo\`, requisitos **EARS** + columna \`En Sencillo\` y escenarios **Given-When-Then**); al solicitar \`[x] Gate 1 Approved (Human Sign-off)\` en el chat, presenta siempre en pantalla \`🎯 Objetivo en una frase\`, \`📋 Qué se va a hacer, punto por punto\`, \`🛡️ Qué NO se toca\` y enlace a \`01-spec.md\`.`
3. **`.agents/rules/01-sdd-lifecycle.md` (`+2` líneas al pie de `§1`, `~+290 B`)**:
   - Actualizar el criterio de la fila `**Gate 1**` a `\`[x] Gate 1 Approved (Human Sign-off)\` (\`§0\` sencillo + EARS/\`En Sencillo\` + Given-When-Then)` y añadir nota inmediata bajo la tabla `§1`:
     `> **Sign-off Gate 1 en Chat:** Todo \`01-spec.md\` incluye \`## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo\` y columna \`En Sencillo\`; al pedir \`[x] Gate 1 Approved (Human Sign-off)\`, mostrar en pantalla \`🎯 Objetivo en una frase\`, \`📋 Qué se va a hacer, punto por punto\`, \`🛡️ Qué NO se toca\` y enlace a \`01-spec.md\`.`
4. **`.agents/rules/03-ears-requirements.md` (`+4` líneas en nueva sección `## 3.`, `~+340 B`)**:
   - Añadir al final:
     ```markdown
     ## 3. Doble Capa y Presentación de Gate 1 (`01-spec.md`)
     - Incluir siempre `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo` al inicio de `01-spec.md` (`FEAT-XXX` y `CR-XXX`) y la columna `En Sencillo (Qué significa en la práctica)` junto a `Cláusula EARS (Sintaxis Formal Canónica)`.
     - Al solicitar `[x] Gate 1 Approved (Human Sign-off)` en el chat, mostrar en pantalla `🎯 Objetivo en una frase`, `📋 Qué se va a hacer, punto por punto`, `🛡️ Qué NO se toca` y enlace a `01-spec.md`.
     ```
5. **Re-materialización determinista de `.agents/squad.lock.json`**:
   - Ejecutar `uv run python scripts/sdd_agent_generator.py --materialize` y verificar `uv run python scripts/sdd_agent_generator.py --verify` (`0` discrepancias SHA-256 en `functional-analyst.md`, `orchestrator.md` y `content_digest`).

### 3.2. Contrato de Sincronización de `CORE_AGENT_FILES` y `squad.lock.json` en `scripts/sdd_sync.py` + `scripts/sdd_sync_prune.py`
1. **Exención Acotada en `scripts/sdd_sync.py::load_managed_lock_paths(base_dir, *, strict=False) -> set[str]`**:
   - Solo exime rutas que pertenezcan simultáneamente a `CORE_AGENT_FILES` y declaren `"owner": "core"` en `squad.lock.json["files"]`:
     ```python
     return {
         norm
         for key, meta in files_entry.items()
         if isinstance(key, str)
         and (norm := _normalize_rel_path(key))
         and not (norm in CORE_AGENT_FILES and isinstance(meta, dict) and meta.get("owner") == "core")
     }
     ```
   - Cualquier archivo generado (`builder:*`, `specialists`, `pack:*`, o una clave ajena a `CORE_AGENT_FILES` aunque declare `"owner": "core"`) permanece bloqueado en `effective_lock`.
2. **Procedencia Histórica *Fail-Closed* (`LEGACY_CORE_AGENT_LF_HASHES`) en `scripts/sdd_sync_prune.py` y `_compute_sync_plan`**:
   - En `scripts/sdd_sync_prune.py` (`245L -> ~300L <= 500L`), definir `LEGACY_CORE_AGENT_LF_HASHES: dict[str, frozenset[str]]` con los `26` digests SHA-256 LF históricos (`v1.0.0`..`v1.6.0`, variantes crudas y sanitizadas) de los `6` ficheros `CORE_AGENT_FILES`, junto con `matches_legacy_core_agent_hash(rel_path: str, raw_bytes: bytes) -> bool`:
     - Normaliza `raw_bytes` y `sanitize_payload_bytes(raw_bytes)` a LF (`\r\n` / `\r` -> `\n`) y verifica pertenencia en `LEGACY_CORE_AGENT_LF_HASHES.get(rel_path, frozenset())`.
   - En `scripts/sdd_sync.py::_compute_sync_plan()` (`L243-246`):
     ```python
     elif prior_state.get(rel) == hashlib.sha256(dst_bytes).hexdigest() or (
         rel not in prior_state and rel in CORE_AGENT_FILES and matches_legacy_core_agent_hash(rel, dst_bytes)
     ):
         updated.append(rel)
     else:
         conflicts.append(rel)
     ```
   - Si el consumidor `v1.x`/`v1.6.0` conserva el agente Core upstream sin modificar, se actualiza limpiamente (`0` conflictos). Si lo editó manualmente (hash desconocido), se clasifica en `conflicts` y lanza `SyncConflictError` salvo `--force`.
3. **Refresco Transaccional de Digests `owner == "core"` en `squad.lock.json` del Destino (`build_refreshed_core_lock_bytes`)**:
   - En `scripts/sdd_sync_prune.py`, añadir `build_refreshed_core_lock_bytes(target_root: pathlib.Path, writes: Sequence[tuple[str, bytes]], core_agent_files: frozenset[str]) -> bytes | None`:
     - Si `writes` no incluye ninguna ruta en `core_agent_files`, o `target_root / ".agents/squad.lock.json"` no existe, devuelve `None`.
     - Carga el JSON de `squad.lock.json` (ya validado contra symlinks/corrupción por `load_managed_lock_paths(..., strict=True)`); si `payload.get("schema_version") != 2` o `not isinstance(payload.get("files"), dict)`, devuelve `None`.
     - Para cada `(rel, data)` con `rel in core_agent_files`, si `isinstance(meta := payload["files"].get(rel), dict)` y `meta.get("owner") == "core"`, actualiza `meta["sha256"] = hashlib.sha256(data).hexdigest()`.
     - Si hubo algún cambio de digest, recalcula `payload["content_digest"] = compute_content_digest(payload)` (importado de `scripts.sdd_generator_tx` con fallback `sdd_generator_tx`) y devuelve `(json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")`; en caso contrario devuelve `None`.
   - En `scripts/sdd_sync.py::_execute_sync()`, cuando `dry_run is False`, si `lock_bytes := build_refreshed_core_lock_bytes(consumer, writes, frozenset(CORE_AGENT_FILES))` no es `None`, pasa `[*writes, (LOCK_REL_PATH.as_posix(), lock_bytes)]` a `apply_sync_transaction(...)` sin alterar `desired_hashes` ni el contador impreso `len(writes)`. Así `squad.lock.json` goza de backup/rollback atómico y `verify_squad(repo_root=consumer)` queda en `[]` (`0` mismatches) inmediatamente después del `pull`.

---

## 4. Contrato Metodológico en `specs/SDD_FRAMEWORK.md` (`RF-3104`)

1. **`§4 — ### Gate 1: Especificación Funcional (\`01-spec.md\`)` (`specs/SDD_FRAMEWORK.md:164-173`)**:
   - Formalizar la arquitectura de **Doble Capa Obligatoria en Gate 1**:
     - **Capa 1 — Claridad Ejecutiva y Funcional para Decisión Humana (`§0` + Columna `En Sencillo`):** sección inicial `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)` (`🎯 Objetivo en una frase`, `📋 Qué se va a hacer, punto por punto`, `🛡️ Qué NO se toca / Límites claros`) y columna `En Sencillo (Qué significa en la práctica)` adyacente a cada cláusula formal EARS.
     - **Capa 2 — Rigor Contractual Determinista para Ingeniería (`§1`–`§8`):** fuentes `SRC-###`, ambigüedades `AMB-###`, historias de usuario, alcance In/Out, cláusulas canónicas EARS, reglas `RN-###`, Example Mapping, métricas Planguage, criterios BDD `Given-When-Then` y Pre-Mortem.
   - **Protocolo de Presentación en Pantalla para Sign-off (`Gate 1 Approved`):** al solicitar `[x] Gate 1 Approved (Human Sign-off)` en el chat, `@functional-analyst` y `@orchestrator` deben mostrar en pantalla dicho Resumen Ejecutivo y Funcional punto por punto (`🎯 Objetivo en una frase` + `📋 Qué se va a hacer, punto por punto` + `🛡️ Qué NO se toca` + enlace a `01-spec.md`), prohibiendo resúmenes crípticos de rutas o siglas.
2. **`§7.3 — Expedientes Formales de Cambio (Change Requests - CR)` (`specs/SDD_FRAMEWORK.md:326`)**:
   - Alinear `Gate 1 (01-spec.md)` de `CR-XXX` indicando que incluye igualmente `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo`, matriz comparativa `Antes vs. Después`, requisitos delta EARS con columna `En Sencillo` y escenarios BDD `Given-When-Then`, bajo el mismo protocolo de presentación en pantalla.

---

## 5. Pruebas Unitarias Offline y Matriz de Trazabilidad 1:1 (`RF-3105`, `RF-3106`)

### 5.1. Suite Dedicada `tests/test_sdd_gate1_clarity.py` (`100 % Offline`, `<= 240L`)
Módulo estándar `unittest.TestCase` sin red y con `shell=False` en cualquier invocación Git local dentro de `tempfile.TemporaryDirectory`:

1. `test_ca3101_templates_have_section_zero_before_section_one_and_preserve_all_rigor`:
   - Verifica en `01-functional-spec.template.md` y `04-change-request-spec.template.md` que `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)` precede estrictamente a `## 1.`, contiene en orden `### 🎯 Objetivo en una frase`, `### 📋 Qué se va a hacer, punto por punto (explicado sencillo)` y `### 🛡️ Qué NO se toca / Límites claros`, y preserva intactas todas las secciones formales (`SRC-###`, `AMB-###`, `RN-###`, Example Mapping, Planguage, BDD, Pre-Mortem y `[ ] **Gate 1 Approved (Human Sign-off):**` en `01`; `## 1.`..`## 5.` y matriz `Antes` vs `Después` en `04`).
2. `test_ca3102_ears_tables_have_adjacent_en_sencillo_column_and_populated_rows`:
   - Ignora bloques cercados de código, extrae la tabla EARS de `01-functional-spec.template.md` (`§4`) y de `04-change-request-spec.template.md` (`§4.1`), verifica que `headers.index("En Sencillo (Qué significa en la práctica)") == headers.index("Cláusula EARS (Sintaxis Formal Canónica)") + 1`, y comprueba que cada fila `RF-*` tiene valores no vacíos tanto en `Cláusula EARS` como en `En Sencillo`.
3. `test_ca3103_and_ca3104_agents_rules_and_framework_mandate_dual_layer_and_chat_signoff`:
   - Verifica en los `5` ficheros normativos (`.agents/agents/functional-analyst.md`, `.agents/agents/orchestrator.md`, `.agents/rules/01-sdd-lifecycle.md`, `.agents/rules/03-ears-requirements.md` y `specs/SDD_FRAMEWORK.md`) la presencia de los literales de doble capa (`Resumen Ejecutivo y Funcional`, `En Sencillo`) y del protocolo de presentación en pantalla del chat (`Objetivo en una frase`, `punto por punto`, `Qué NO se toca`, `01-spec.md`, `Gate 1 Approved`).
4. `test_ca3105_sdd_sync_propagates_updated_artifacts_to_v160_consumer_preserving_done_features_and_lock`:
   - En un `tempfile.TemporaryDirectory()`, inicializa un consumidor derivado `v1.6.0` con repositorio Git local offline (`subprocess.run(["git", ...], cwd=consumer, check=True)` con `shell=False`), una feature histórica `specs/features/FEAT-001-core/{01-spec,02-tech-spec,03-tasks}.md` marcada `Done` en `specs/BACKLOG.md` y comiteada en Git, los agentes Core sembrados con contenido histórico `v1.6.0` (registrado en `LEGACY_CORE_AGENT_LF_HASHES`, **ausentes** de `.agents/.sdd-sync-state.json` tal como ocurría en `v1.6.0`), `specs/STACK.md` base + `.agents/squad.lock.json` v2 canónico (`materialize_squad(repo_root=consumer)`), y verifica:
     - **(a) Flujo nominal (`0` conflictos):** `sdd_sync.pull_from_template(consumer, ROOT_DIR)` aplica con `plan.conflicts == ()`, sincroniza al consumidor `01-functional-spec.template.md`, `04-change-request-spec.template.md`, `SDD_FRAMEWORK.md`, `functional-analyst.md`, `orchestrator.md`, `01-sdd-lifecycle.md` y `03-ears-requirements.md`, preserva intacto `back-engineer.md`, refresca `consumer/.agents/squad.lock.json` de modo que `sdd_agent_generator.verify_squad(repo_root=consumer) == []`, y tanto `sdd_healthcheck.check_spec_triads(consumer / "specs", consumer / "specs/BACKLOG.md")` como `sdd_healthcheck.check_done_features_git_clean(consumer, {"FEAT-001"}, backlog_text)` devuelven `[]`.
     - **(b) Frontera *fail-closed* ante edición manual en consumidor:** si otro consumidor `v1.6.0` editó manualmente `functional-analyst.md` (digest ausente de `prior_state` y de `LEGACY_CORE_AGENT_LF_HASHES`), `pull_from_template(consumer2, ROOT_DIR, force=False)` lanza `SyncConflictError`.
5. `test_ca3106_agents_token_budget_squad_lock_and_python_modularity`:
   - Mide los bytes activos de `.agents/` filtrando `p.is_file() and "__pycache__" not in p.parts and p.suffix in {".md", ".json", ".yaml", ".yml"} and "references" not in p.parts` y verifica `< 100,000 B` (`< 25,000` tokens), verifica `sdd_agent_generator.verify_squad(repo_root=ROOT_DIR) == []`, y verifica que todos los ficheros `.py` en `scripts/`, `.agents/scripts/` y `tests/` cumplen `<= 500` líneas (`OVER_500 == 0`).

### 5.2. Matriz de Trazabilidad 1:1 (`01-spec.md` $\leftrightarrow$ `02-tech-spec.md`)

| Requisito / Regla / Escenario (`01-spec.md`) | Sección Técnica (`02-tech-spec.md`) | Prueba Automatizada / Verificador |
| :--- | :--- | :--- |
| `RF-3101`, `RN-3101`, `CA-3101` | `§2.1` y `§2.2` (`## 0.` + preservación de `§1..§8` y `§1..§5`) | `test_ca3101_templates_have_section_zero_...` + `test_sdd_terminology_unification.py` |
| `RF-3102`, `RN-3104`, `CA-3102` | `§2.1` (`§4` tabla EARS `01`) y `§2.2` (`§4.1` tabla EARS delta `04`) | `test_ca3102_ears_tables_have_adjacent_en_sencillo_column_...` |
| `RF-3103`, `RN-3102`, `CA-3103` | `§3.1` (`.agents/agents/{functional-analyst,orchestrator}.md`, `.agents/rules/{01,03}*.md`) | `test_ca3103_and_ca3104_agents_rules_...` + `test_sdd_ui_design.py` |
| `RF-3104`, `CA-3104` | `§4` (`specs/SDD_FRAMEWORK.md` `§4 Gate 1` y `§7.3`) | `test_ca3103_and_ca3104_agents_rules_...` |
| `RF-3105` | `§5.1` (`tests/test_sdd_gate1_clarity.py` completo `#1`..`#5`) | `test_ca3101_...` .. `test_ca3106_...` en `tests/test_sdd_gate1_clarity.py` |
| `RF-3106`, `RN-3103`, `CTX-AGENTS-31`, `MOD-PY-31`, `CA-3105`, `CA-3106` | `§0`, `§1.1`, `§3.1` (`squad.lock.json`) y `§3.2` (`sdd_sync.py` + `sdd_sync_prune.py`) | `test_ca3105_...` + `test_ca3106_...` + `test_sdd_sync_*.py` + `./sdd ci-verify --mode framework` |

---

## 6. Diseño Visual (`SCR-###` & Design System)
- **Estado Sub-Gate 2V**: `N/A` *(Este Work Item no crea ni modifica interfaces gráficas web/móviles ni pantallas `SCR-###`)*.

---

## 7. Aprobación Formal Gate 2 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Sin esta aprobación y la de Gate 3 queda bloqueada toda edición de código/reglas por `sdd_code_gate_guard.py`):
- [x] **Gate 2 Approved (Human Sign-off):** La arquitectura, contratos de plantillas/agentes/reglas, sincronización `CORE_AGENT_FILES` con procedencia histórica y refresco transaccional de `squad.lock.json` en `sdd_sync.py`/`sdd_sync_prune.py`, Ownership Map y plan de pruebas offline han sido validados *(Autorizado por el Stakeholder Humano el `2026-12-21` — "Aprobados")*.
- **Gate 2 Visual Sign-off (Human)**: `N/A` *(sin pantallas `SCR-###`)*.

<!-- sdd:gate-seal gate=2 sha256=627e62861a031bc6033c302058bc5e499834a125eb05960a4cccf3569dd5496f -->
