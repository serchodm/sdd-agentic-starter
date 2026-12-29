# RFC-013: Adopción Sin Fricción y Revisión Anti-Fatiga — *Decision Digest* (`./sdd gate-digest`) y Carril Ligero Basado en Riesgo (`/micro-change`, `MICRO-XXX`) (`v1.7.0`)

- **ID:** `RFC-013`
- **Versión objetivo:** `v1.7.0` *(SemVer MINOR — 100% retrocompatible con proyectos `v1.x`, `sdd_sync.py`, `sdd_gate_seal.py`, `sdd_code_gate_guard.py` y `sdd_ci.py`)*
- **Estado:** `Aceptado` *(Aprobado explícitamente por el Stakeholder Humano en chat el `2026-12-27` — `RN-SDD-HUMAN-GATE-OWNERSHIP`)*
- **Fecha:** `2026-12-27`
- **Rama base:** `develop` (trabajo inicial en `feat/fwk-024-gate-digest` post-release `v1.6.1`)
- **Work Items asociados (orden estricto `P0` → `P1`):**
  1. **`FWK-024`** (`P0` — alcance de la sesión actual): *Decision Digest* Anti-Fatiga (`./sdd gate-digest` integrado en `sdd approve-gate`, consumiendo la doble capa `§0` / `En Sencillo` de `FWK-031`).
  2. **`FWK-023`** (`P1` — siguiente sesión independiente bajo `RN-SDD-SESSION-LIFECYCLE`): Carril Ligero Basado en Riesgo (`/micro-change`, `MICRO-XXX`: `<= 3` archivos, `<= 80L` de diff, 1 firma + sello SHA-256 y tests obligatorios fuera de zonas críticas).
- **Antecedentes:** [`RFC-004`](RFC-004-l5-perfection-hardening.md) (`FWK-010`, sellos SHA-256 y write-set DAG), [`RFC-008`](RFC-008-brownfield-adoption-and-spec-drift.md) (`FWK-016`, zonas `governed` / `legacy-readonly`), [`RFC-011`](RFC-011-gate-seal-state-sync.md) (`FWK-021`, sincronización atómica de `approve-gate`), [`RFC-012`](RFC-012-antigravity-skills-and-swarm-continue.md) (`FWK-022`, arquitectura *Skills-First* `< 25k` tokens) y [`RFC-017`](RFC-017-gate1-dual-layer-clarity.md) (`FWK-031`, *Gate 1 Dual-Layer Clarity* `v1.6.1`).

---

## 1. Motivación y Análisis Crítico

Con el cierre de `v1.6.1` (`FWK-031`), `sdd-agentic-starter` dispone de especificaciones de Gate 1 de doble capa (`§0` en lenguaje sencillo + columna `En Sencillo` junto a cada cláusula EARS) y de un motor de sellado criptográfico SHA-256 atómico (`sdd approve-gate` en `scripts/sdd_gate_seal.py`). Sin embargo, al escalar el uso diario del framework en proyectos reales y equipos mixtos (negocio + ingeniería), persisten **dos cuellos de botella de adopción y calidad de decisión**:

1. **Fatiga de Revisión Multi-Gate antes del Sellado Criptográfico (`FWK-024`, `P0`):**
   - Para aprobar con rigor un expediente completo (`01-*`, `02-*`, `03-tasks.md`) antes o durante `./sdd approve-gate`, el aprobador humano tiene que saltar manualmente entre tres documentos extensos y `specs/STACK.md` para responder cuatro preguntas críticas:
     1. *¿Qué valor funcional y qué límites (`§0` / `En Sencillo`) estoy autorizando y queda alguna ambigüedad `AMB-###` abierta?*
     2. *¿Qué contratos técnicos, fronteras de propiedad y pantallas (`Sub-Gate 2V` / `SCR-###`) se modifican?*
     3. *¿Cuál es el radio de escritura exacto en disco (`Write-Set` de `03-tasks.md`) y toca zonas protegidas o `legacy-readonly`?*
     4. *¿Qué alertas de riesgo objetivas existen antes de emitir el sello SHA-256 y desbloquear `sdd_code_gate_guard.py`?*
   - Actualmente `sdd approve-gate` imprime únicamente `[OK] Sealed gates for active work item: {"1": "sha256:...", ...}`, desaprovechando el momento exacto del sellado para presentar (y auditar *fail-closed*) una tarjeta ejecutiva determinista.

2. **Sobrecarga Ceremonial en Micro-Cambios Evolutivos de Bajo Riesgo (`FWK-023`, `P1`):**
   - Hoy todo cambio no-defectuoso sobre el producto exige abrir una triada completa (`FEAT-XXX` o `CR-XXX`: 3 ficheros Markdown, 3 firmas humanas y 3 sellos SHA-256), mientras que `BUG-XXX` / `HOTFIX-XXX` está reservado a defectos y también requiere 3 artefactos (`01-bug-report.md`, `02-fix-spec.md`, `03-tasks.md`).
   - En micro-ajustes evolutivos acotados (ej. ajuste de textos/copy, constante no crítica, formato menor de salida CLI o retoque de componente local) con radio mínimo (`<= 3` archivos, `<= 80` líneas modificadas) y fuera de fronteras sensibles, la triada completa introduce fricción desproporcionada.
   - Sin un carril ligero gobernado criptográficamente, los equipos corren el riesgo de acumular "cambios fantasma" fuera de SDD o abusar indebidamente de `BUG-XXX`.

### 1.1. Por qué `FWK-024` (`P0`) precede a `FWK-023` (`P1`) y habilita `v1.8.0` (`FWK-029`)

```mermaid
flowchart LR
    FWK031["FWK-031 (v1.6.1 Done)<br/>Gate 1 Dual-Layer: §0 + En Sencillo"] --> FWK024["FWK-024 (v1.7.0 P0)<br/>sdd_gate_digest.py + sdd approve-gate"]
    FWK010["FWK-010 / FWK-021 (Done)<br/>SHA-256 Gate Seals + DAG Write-Set"] --> FWK024
    FWK024 -->|Reutiliza extractor Write-Set, Zonas de Riesgo y Digest| FWK023["FWK-023 (v1.7.0 P1)<br/>/micro-change (MICRO-XXX <=3 files, <=80L)"]
    FWK024 -->|Provee GateDigestReport JSON determinista| FWK029["FWK-029 (v1.8.0 P1)<br/>SDD Autopilot pre-sealed queue"]
```

Construir primero **`FWK-024`** consolida en un módulo único y reutilizable (`scripts/sdd_gate_digest.py`, 100% stdlib y offline) el motor de extracción de `§0`/`En Sencillo`, contratos, *write-set* consolidado, cruce con `sdd:ownership-map` y banderas de riesgo deterministas. Sobre ese mismo motor se apoya después **`FWK-023`** para validar *fail-closed* si un `MICRO-XXX` respeta las fronteras de bajo riesgo, y **`FWK-029`** (`v1.8.0`) para auditar colas pre-selladas en modo autónomo.

---

## 2. Arquitectura y Decisiones de Diseño (`v1.7.0`)

### 2.1. Pilar 1 (`FWK-024`, `P0`) — Motor Determinista Offline `./sdd gate-digest` (`scripts/sdd_gate_digest.py`)

1. **Extracción Determinista Multi-Expediente (100% Offline, Cero LLM):**
   - Nuevo módulo `scripts/sdd_gate_digest.py` (`<= 500L`, solo librería estándar Python 3.12+) registrado en `scripts/sdd_cli.py` como subcomando `./sdd gate-digest`.
   - Soporta todos los tipos de expediente activos del ecosistema SDD: `FEAT-XXX` (`specs/features/`), `CR-XXX` (`specs/changes/`), `BUG-XXX` y `HOTFIX-XXX` (`specs/bugs/`), `FWK-XXX` (`.sdd/framework/work-items/`), baselines brownfield (`Origin: brownfield-mined`, Gates `1..2`) y extensión limpia para `MICRO-XXX` (`FWK-023`).
   - Sanitiza previamente comentarios HTML y bloques de código vallados (`strip_non_normative_markdown` / `_strip_fences`) para impedir *spoofing* de firmas, requisitos, pantallas `SCR-###` o estados `AMB-###` dentro de ejemplos o plantillas embebidas.

2. **Las 4 Dimensiones Canónicas del *Decision Digest* (`GateDigestReport`):**
   - **Dimensión 1 — Claridad Funcional (`Gate 1` / Doble Capa `FWK-031`):**
     - Extrae de `01-spec.md` el bloque `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo` (`🎯 Objetivo en una frase`, puntos de `📋 Qué se va a hacer` y `🛡️ Qué NO se toca`).
     - Parsea la tabla EARS (`§4` en `FEAT`/`FWK` o `§4.1` en `CR`) priorizando la columna **`En Sencillo (Qué significa en la práctica)`** junto al ID `RF-###` y su patrón EARS.
     - *Compatibilidad retroactiva controlada:* Si inspecciona un expediente legacy pre-`v1.6.1` o un `01-bug-report.md` (que usa `§1 Síntoma` y `§2 Análisis de Impacto` en lugar de `§0` + tabla EARS), extrae determinísticamente el resumen disponible y registra la nota informativa `LEGACY_SINGLE_LAYER_SPEC` (o `FAST_TRACK_BUG_SPEC`), bloqueando únicamente si el usuario invoca `--strict-dual-layer`.
     - Audita la tabla `1.2. Registro de Ambigüedades` (`AMB-###`), contabilizando resueltas vs abiertas (`Open` / `Pending` / `Abierta`) y el total de escenarios BDD (`Escenario:` / `Given-When-Then`).
   - **Dimensión 2 — Contratos, Fronteras y Diseño Visual (`Gate 2` / `Sub-Gate 2V`):**
     - Extrae de `02-tech-spec.md` (o `02-fix-spec.md`) las cabeceras/ítems clave de arquitectura y contratos (Frontera Productora Única, Plan `Zero Zombie Code`, interfaces/módulos principales, causa raíz en bugs), estado de `[x] Gate 2 Approved` y estado de **`Sub-Gate 2V`**: detecta referencias normativas a pantallas `SCR-\d{3}` y verifica si `[x] Gate 2 Visual Sign-off` (o declaración explícita `N/A`) está presente.
   - **Dimensión 3 — *Write-Set* Consolidado, Zonas de Ownership y Plan DAG (`Gate 3`):**
     - Reutiliza `scripts/sdd_dag.py` (`parse_tasks_markdown`, `build_and_validate_dag`) sobre `03-tasks.md` para extraer el grafo de bloques/olas, especialistas asignados, comandos DoD deterministas y el **`write_set` consolidado** (`target_paths` / `ALLOWED_FILES` deduplicados y ordenados).
     - Cuando `specs/STACK.md` define `yaml sdd:ownership-map`, cruza cada ruta del *write-set* con `sdd_ownership.resolve_path_zone` / `sdd_drift.inspect_ownership_path` para etiquetar zonas afectadas (`governed`, `legacy-readonly`, `unowned`) además de rutas sensibles del arnés (`.agents/`, `scripts/`, `.github/`, `specs/STACK.md`).
   - **Dimensión 4 — Banderas Deterministas de Riesgo y Salud (*Risk & Readiness Flags*):**
     - Evalúa reglas deterministas clasificadas en severidad **`BLOCKER`** vs **`WARNING`** vs **`INFO`**:
       - `OPEN_AMBIGUITIES` (`BLOCKER` al sellar Gate 1+): existe al menos un `AMB-###` en estado `Open` / `Pending` en `01-spec.md`.
       - `UNAPPROVED_VISUAL_GATE` (`BLOCKER` al sellar Gate 2+): existen pantallas `SCR-###` activas sin declaración `N/A` y sin `[x] Gate 2 Visual Sign-off`.
       - `DAG_VALIDATION_ERROR` (`BLOCKER` al sellar Gate 3): ciclo, dependencia colgante o colisión intra-ola (`DagWriteSetCollisionError`) en `03-tasks.md`.
       - `LEGACY_READONLY_TARGET` (`BLOCKER` en proyectos con `ownership-map` salvo migración explícita): el *write-set* apunta a una zona declarada `governance: legacy-readonly`.
       - `HARNESS_OR_PROTECTED_TARGET` (`INFO` en modo `framework` / `WARNING` en modo `project`): el *write-set* modifica `.agents/`, `scripts/`, `.githooks/` o `specs/STACK.md`.
       - `WIDE_WRITE_SET` (`WARNING`): el *write-set* supera un umbral informativo (`> 12` archivos/globs) para alertar de posible partición o fatiga de revisión.
       - `LEGACY_SINGLE_LAYER_SPEC` (`INFO`, o `BLOCKER` con `--strict-dual-layer`): `01-spec.md` de `FEAT`/`CR`/`FWK` sin `§0` o sin columna `En Sencillo`.

3. **Modos de Salida y Uso Pre-Firma / Post-Firma:**
   - `./sdd gate-digest [--work-item ID] [--gate {1,2,3,all}] [--format {text,markdown,json}] [--strict] [--strict-dual-layer] [--repo-root PATH]`:
     - Puede ejecutarse **antes** de que los checkboxes `[x] Gate 1..3 Approved` estén marcados (mostrando `Gate Status: PENDING_SIGNATURE` para asistir la revisión humana en Sesión A) o **después** de firmarlos (`READY_TO_SEAL` / `SEALED`).
     - Devuelve código `0` cuando no hay `BLOCKER` (o sin `WARNING` bajo `--strict`), y código `1` *fail-closed* ante rutas inseguras, symlinks/junctions, corrupción de estado o presencia de `BLOCKER` cuando se exige `--require-clean` / `--strict`.

### 2.2. Pilar 2 (`FWK-024`, `P0`) — Integración *Fail-Closed* en `./sdd approve-gate` (`scripts/sdd_gate_seal.py`)

1. **Emisión Automática del *Decision Digest* al Sellar:**
   - Al ejecutar `./sdd approve-gate` (`sdd_gate_seal.py --approve`), antes de persistir los sellos SHA-256 y transicionar `.agents/active_work_item.json` a `IN_PROGRESS`, `seal_work_item_gates` (o el flujo CLI de `sdd_gate_seal.py`) construye el `GateDigestReport` sobre `target_gates`:
     - Si el digest detecta cualquier riesgo **`BLOCKER`** aplicable a las puertas que se están sellando (`OPEN_AMBIGUITIES`, `UNAPPROVED_VISUAL_GATE`, `DAG_VALIDATION_ERROR`, `LEGACY_READONLY_TARGET`), **aborta *fail-closed* antes de mutar `.agents/active_work_item.json` o incrustar comentarios `sdd:gate-seal`**, reportando la causa exacta.
     - En flujo CLI estándar, imprime por `stdout` el *Decision Digest* compacto (`text`, o `json` si se solicita `--format json`, con `--no-digest` disponible solo para suprimir la tarjeta visual sin desactivar jamás las validaciones `BLOCKER`) seguido de la confirmación `[OK] Sealed gates...`.
2. **Modularidad Estricta (`<= 500L`):**
   - `scripts/sdd_gate_seal.py` (`414L` actuales) delega toda la lógica de digest y evaluación de banderas en `scripts/sdd_gate_digest.py`, añadiendo `<= 35` líneas de integración para mantenerse holgadamente bajo `<= 450L` (`OVER_500=0`).

### 2.3. Pilar 3 (`FWK-023`, `P1` — Visión Conjunta `v1.7.0`) — Carril Ligero Basado en Riesgo (`/micro-change`, `MICRO-XXX`)

> *Nota de alcance de sesión (`RN-SDD-SESSION-LIFECYCLE`): Este pilar define la arquitectura acordada en `RFC-013` para `v1.7.0`, pero su especificación detallada Gates 1–3 e implementación Gate 4–5 se ejecutarán exclusivamente en el Work Item posterior `FWK-023` una vez cerrado `FWK-024`.*

1. **Artefacto Único Compacto (`specs/micro/MICRO-XXX-<slug>.md`):**
   - Plantilla `specs/templates/10-micro-change.template.md` (`0` bytes en `.agents/`) que unifica en un solo documento auditable:
     - `§0` Resumen en lenguaje sencillo (`🎯 Objetivo en una frase`, `📋 Qué cambia`, `🛡️ Qué NO se toca`).
     - Requisitos atómicos EARS + `En Sencillo` (`1..3` cláusulas) y criterio BDD verificable.
     - Declaración cerrada de **`ALLOWED_FILES`** (`1..3` archivos exactos, prohibidos comodines amplios `**`) y comando DoD determinista obligatorio.
     - Casilla única de autoridad humana: `- [ ] **Micro-Gate Approved (Human Sign-off)**` sellada con SHA-256 mediante `./sdd approve-gate` (`gate_seals["micro"]` o mapeo canónico equivalente).
2. **Guardarraíles *Fail-Closed* Basados en Riesgo (Cero Atajos de Seguridad):**
   - **Presupuesto Duro de Tamaño:** Máximo **`3` archivos** tocados y **`<= 80` líneas totales de diff** (`insertions + deletions <= 80` frente a la rama base `develop`), verificado tanto en `PreToolUse` (`sdd_code_gate_guard.py`) como en `./sdd ci-verify` (`sdd_ci.py`). Si el cambio crece a `81L` o un `4º` archivo, el guard bloquea *fail-closed* exigiendo promoción a `FEAT-XXX` o `CR-XXX`.
   - **Exclusión Estricta de Zonas Críticas (reutilizando `sdd_gate_digest.py`):** Quedan terminantemente excluidos de `MICRO-XXX`:
     - Rutas del arnés y gobernanza (`.agents/**`, `scripts/**`, `.githooks/**`, `.github/**`, `specs/STACK.md`, `pyproject.toml`, `*compose*.yml`, `Dockerfile*`).
     - Migraciones DDL / esquemas de persistencia (`DDBB/**`, `migrations/**`, `*.sql`, `schema.prisma`, `alembic/**`).
     - Zonas marcadas `governance: legacy-readonly` o `critical: true` en `sdd:ownership-map`, y rutas que coincidan con patrones sensibles de autenticación, autorización, criptografía, pagos o secretos (`auth`, `security`, `crypto`, `jwt`, `oauth`, `billing`, `secrets`).
     - Mutación directa de carpetas `specs/features/FEAT-XXX-*/` en estado `Done` (`RN-SDD-IMMUTABLE-DONE` permanece inquebrantable; `MICRO-XXX` registra su trazabilidad en `specs/BACKLOG.md` y `TRACEABILITY-MATRIX.md`).
   - **Tests y 0DD Ligero Obligatorios:** Ningún `MICRO-XXX` puede cerrarse sin ejecutar su comando de tests DoD en verde y registrar su fila de trazabilidad en `specs/BACKLOG.md` y `docs/traceability/TRACEABILITY-MATRIX.md`.
   - **Skill `/micro-change` (`.agents/skills/micro-change/SKILL.md`):** Skill concisa (`<= 25L`, `< 1,200 B`) dentro del presupuesto global `< 25k` tokens.

---

## 3. Descomposición en Work Items (`v1.7.0`)

| Orden | ID | Título | Prioridad | Depende de | Entregables Principales |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **1** | **`FWK-024`** | *Decision Digest* Anti-Fatiga (`./sdd gate-digest` integrado en `sdd approve-gate`: requisitos `§0`/`En Sencillo`, contratos, write-set y riesgos) | **P0** | `FWK-021`, `FWK-031` | `scripts/sdd_gate_digest.py` (`<= 500L`), subcomando `gate-digest` en `scripts/sdd_cli.py`, integración *fail-closed* en `scripts/sdd_gate_seal.py` (`<= 500L`), actualización quirúrgica opcional `<= 500 B` en `.agents/rules/01-sdd-lifecycle.md` + `specs/SDD_FRAMEWORK.md`, suite offline `tests/test_sdd_gate_digest.py` (`<= 500L`) y cierre bilingüe Gate 5 0DD. |
| **2** | **`FWK-023`** | Carril Ligero Basado en Riesgo (`/micro-change`, `MICRO-XXX`: `<= 3` archivos, `<= 80L`, 1 firma SHA-256 + tests fuera de zonas críticas) | **P1** | `FWK-010`, `FWK-024` | Plantilla `specs/templates/10-micro-change.template.md`, skill `.agents/skills/micro-change/SKILL.md` (`<= 25L`), soporte `MICRO-XXX` en `sdd_cli.py`, `sdd_gate_seal.py`, `sdd_gate_digest.py`, `sdd_code_gate_guard.py`, `sdd_healthcheck.py` y `sdd_ci.py` (guardas `<= 3` archivos, `<= 80L` y zonas críticas), suite offline `tests/test_sdd_micro_change.py` (`<= 500L`) y cierre Gate 5 0DD. |

---

## 4. Invariantes Transversales, Seguridad y Presupuestos

1. **Autoridad Humana Intacta (`RN-SDD-HUMAN-GATE-OWNERSHIP`):** Ni `sdd gate-digest`, ni `sdd approve-gate`, ni `/micro-change` marcan jamás casillas `[x]` por cuenta propia ni relajan el bloqueo `PreToolUse` de `sdd_code_gate_guard.py`.
2. **100% Offline, Determinista y Stdlib-Only:** Cero llamadas de red, cero invocaciones a LLMs externos, cero dependencias fuera de la librería estándar de Python 3.12+; ejecución determinista idéntica en Windows (`Win32`) y Linux/macOS (`POSIX`).
3. **Endurecimiento *Fail-Closed* Anti-Traversal y Anti-Spoofing:** Rechazo explícito de symlinks y junctions (`is_link_or_junction`), normalización `strip_win32_extended_prefix` (`\\?\`), contención en `repo_root` (`resolve_repo_relative_path`) e ignorado estricto de comentarios HTML y bloques vallados Markdown antes de evaluar firmas o ambigüedades.
4. **Presupuesto Activo de `.agents/` `< 25,000` Tokens (`< 100,000 B`):**
   - Línea base actual (`v1.6.1`): `95,132 B` (`23,783.0` tokens; margen disponible: `4,868 B`).
   - Presupuesto máximo asignado a `FWK-024`: `<= 500 B` netos en `.agents/` (sin tocar `CORE_AGENT_FILES` salvo necesidad estricta documentada en `LEGACY_CORE_AGENT_LF_HASHES`).
   - Presupuesto máximo asignado a `FWK-023`: `<= 1,500 B` netos en `.agents/` (skill `micro-change/SKILL.md` compacta), preservando `> 2,800 B` de colchón libre tras completar toda la versión `v1.7.0`.
5. **Modularidad Python Estricta (`OVER_500=0`):** Todo archivo `.py` en `scripts/`, `.agents/scripts/` y `tests/` deberá mantenerse estrictamente en `<= 500` líneas verificadas en CI.
6. **Sincronización Limpia (`sdd_sync.py`):** Los nuevos scripts en `scripts/`, plantillas en `specs/templates/` y documentación normativa en `specs/SDD_FRAMEWORK.md` entran automáticamente en `FRAMEWORK_PATHS` de `scripts/sdd_sync.py` para propagarse sin fricción a proyectos derivados.

---

## 5. Aprobación Formal del RFC (`RN-SDD-HUMAN-GATE-OWNERSHIP`)

- [x] **RFC-013 Approved (Human Sign-off):** Propuesta de diseño conjunto para `v1.7.0` (`FWK-024` *Decision Digest* + `FWK-023` *Micro-Change* basado en riesgo) revisada y autorizada por el Stakeholder Humano para pasar de `Propuesto` a `Aceptado` (`2026-12-27`, *"Ok"*).
