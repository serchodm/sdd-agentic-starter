# Especificación Técnica: Carril Ligero Basado en Riesgo (`/micro-change`, `MICRO-XXX`) (`FWK-023`)

- **ID del Work Item**: `FWK-023-micro-change`
- **RFC Asociado**: [`RFC-013`](../../rfcs/RFC-013-frictionless-adoption-and-gate-digest.md) (`Aceptado`)
- **Versión Objetivo**: `v1.7.0` *(SemVer MINOR — 100 % retrocompatible con `v1.x`)*
- **Estado**: `Approved` *(Gate 2 aprobado explícitamente por el Stakeholder Humano el `2027-01-02` tras certificación Santa `PRE_GATE_2` R3 `NICE + NICE`)*
- **Especificación Funcional Asociada**: [`01-spec.md`](01-spec.md) (`Gate 1 Approved`)
- **Tech Lead / Arquitecto**: `@orchestrator` & `@architect`
- **Sub-Gate 2V (Visual)**: `N/A` *(Motor CLI/hooks Python 3.12+ stdlib offline, plantilla Markdown `10-micro-change.template.md` y skill `.agents/skills/micro-change/SKILL.md`; `0` pantallas gráficas `SCR-###`)*
- **Fecha de Creación**: 2027-01-01
- **Última Actualización**: 2027-01-01

---

## 0. Inventario *Research-First* y Fronteras de Propiedad (`ecc` & `rea`)

- **Activos y Módulos Reutilizados del Workspace (`pyproject.toml` stdlib-only Python `>= 3.12`)**:
  - `scripts/sdd_gate_digest.py` (`461L`): `GateDigestError`, `GateDigestReport`, `Gate1Digest`, `Gate2Digest`, `Gate3Digest`, `RequirementDigestItem`, `AmbiguityDigestItem`, `WriteSetEntry`, `DigestRiskFlag`, `WorkItemKind`, `resolve_safe_repo_root`, `sanitize_markdown_normative`, `_has_visual_na`, `_VISUAL_APP_A_RE`, `_VISUAL_APP_B_RE`, `_VISUAL_UNCHECKED_RE`, `_SCR_ID_RE`, `_is_harness_path`, `_is_specs_or_docs_path`, `_is_test_path`, `_is_unsafe_target_path`, `build_gate_digest`, `assert_no_digest_blockers` y `render_gate_digest`.
  - `scripts/sdd_gate_seal.py` (`453L`): `_SEAL_LINE_RE`, `_SEAL_VALID_TAG_RE`, `compute_gate_doc_sha256`, `extract_inline_gate_seal`, `_normalize_seal_value`, `_sync_approved_markdown`, `seal_work_item_gates` y `verify_work_item_gate_seals`.
  - `scripts/sdd_ownership.py` (`498L`) y `scripts/sdd_dag.py` (`486L`): `OwnershipError`, `OwnershipMapConfig`, `OwnershipZone`, `_ZONE_KEYS`, `parse_ownership_map`, `detect_zone_overlaps`, `derive_candidate_roots`, `resolve_path_zone` y `_paths_overlap`.
  - `scripts/sdd_drift.py` (`467L`): `_WorkState`, `_collect_work_state`, `_collect_traceability_coverage`, `_check_git_drift` y `run_drift_check`.
  - `scripts/sdd_pack_registry.py` (`357L`) y `scripts/sdd_stack_parser.py` (`437L`): `StackConfigError`, `parse_yaml_subset` y `_strip_html_comments_line`.
  - `scripts/sdd_ci.py` (`492L`): `CheckResult`, `check_healthcheck`, `split_safe_chained_command`, `run_ci_verify` y `check_gate_seals`.
  - `.agents/scripts/sdd_code_gate_guard.py` (`494L`), `.agents/scripts/sdd_immutable_feature_guard.py` (`357L`), `.agents/scripts/sdd_stack_gate_guard.py` (`128L`) y `.agents/scripts/sdd_healthcheck.py` (`498L`): `is_link_or_junction`, `resolve_repo_relative_path`, `strip_win32_extended_prefix`, `get_done_work_items`, `check_stack_gate`, `_parse_backlog_entries`, `_split_markdown_row`, `_is_separator_row` y `check_prompt_injection_risks`.
  - `scripts/sdd_cli.py` (`269L`), `scripts/sdd_git_state.py` (`485L`), `scripts/sdd_release.py` (`459L`) y `scripts/sdd_sync.py` (`400L`): despacho CLI `work-item` (`show`/`set`/`clear`), gobernanza y ramas Git (`load_git_governance`, `resolve_branch_name`, `_discover_spec_dir`), `Gate 6` (`check_open_work_items`, `collect_release_items`) y propagación automática de `scripts/`, `specs/templates/`, `specs/SDD_FRAMEWORK.md` y `.agents/skills/` sin tocar `specs/micro/` del consumidor.
- **Hallazgos Críticos *Research-First* para Cero Regresiones (`204` tests existentes)**:
  1. **Grafo de Importación Acíclico (`TYPE_CHECKING` + carga perezosa `_load_*`)**: Como `scripts/sdd_gate_digest.py:18,21` importa en top-level `sdd_cli`, `sdd_gate_seal` y `sdd_healthcheck`, y `scripts/sdd_ci.py:17` importa `sdd_healthcheck`, `scripts/sdd_micro_change.py` **nunca** importa `sdd_gate_digest`, `sdd_gate_seal`, `sdd_ci` ni `sdd_healthcheck` en top-level de ejecución: usa `from __future__ import annotations` + `if TYPE_CHECKING:` para tipos estáticos y helpers perezosos `_load_gate_digest()`, `_load_gate_seal()`, `_load_sdd_ci()` y `_load_healthcheck()`, mientras los `11` módulos integrados cargan `sdd_micro_change` mediante `_load_micro_change()` (patrón idéntico a `_load_gate_digest()` en `scripts/sdd_gate_seal.py:23`).
  2. **Contención estricta `<= 500L` en cuatro módulos al límite (`sdd_ownership.py` `498L`, `sdd_healthcheck.py` `498L`, `sdd_code_gate_guard.py` `494L`, `sdd_ci.py` `492L`)**: Toda la lógica de `MICRO-XXX` reside en `scripts/sdd_micro_change.py` (`<= 485L`), conectándose con los `11` módulos existentes mediante delegaciones delgadas y compactación equivalente para mantener el 100 % de archivos `.py` en `<= 498L` (`OVER_500 == 0`).
  3. **Coherencia `target_gates = (1, 2, 3)` y `seal_status` en `GateDigestReport` (`scripts/sdd_gate_digest.py:77-83, 429`)**: `build_micro_gate_digest` fija `target_gates = (1, 2, 3)` y `requested_gates = explicit_gates or (1, 2, 3)` con `seal_status = {"micro": micro_state, "1": micro_state, "2": "EXEMPT", "3": "EXEMPT"}`, activando todas las banderas `BLOCKER` (`gate=1|2|3`) en `report.blockers` y `assert_no_digest_blockers` e imprimiendo `Seals: MICRO=<micro_state>` en `render_gate_digest`.
  4. **Orden de Intercepción sin Cortocircuito en `PreToolUse` y Transición Atómica a `IDLE` (`./sdd work-item clear`)**: En `sdd_code_gate_guard.main()`, **primero** se evalúa `micro_state = load_active_micro_state(repo_root)`: si hay sesión `MICRO-*` activa, **toda** ruta `rel_posix` del repositorio pasa por `validate_active_micro_repo_edit` (impidiendo tocar otro `specs/micro/MICRO-YYY.md`, `specs/STACK.md`, `Dockerfile*`, `*compose*.yml`, `pyproject.toml`, `.agents/active_work_item.json` o rutas fuera de `ALLOWED_FILES`); **solo cuando no hay sesión `MICRO-*` activa** (`micro_state is None`), las escrituras a `specs/micro/**` pasan por `validate_micro_spec_tool_edit`. Para cerrar limpiamente el ciclo sin editar `.agents/active_work_item.json` con herramientas de agente, `scripts/sdd_cli.py` incorpora `./sdd work-item clear` (y acepta `IDLE` en `./sdd work-item set IDLE`).
  5. **Integración con `scripts/sdd_drift.py` (`467L`) Acotada por Commit `Done` e Inventario `29` Core Skills**: `collect_micro_drift_state` acota la baseline de cada `MICRO-XXX` en `DONE_STATES` al commit exacto `done_sha` en que `MICRO-XXX` pasó a `Done` en `specs/BACKLOG.md` (y `_check_git_drift` audita tanto `FEAT-*` como `MICRO-*` en `DONE_STATES`), de modo que los cambios del `MICRO-XXX` hasta `done_sha` no disparan falso `UNLINKED_CODE_DRIFT` pero cualquier modificación posterior a `done_sha` sí se detecta. `tests/test_sdd_governance.py:160-164` actualiza el inventario de `28` a `29` Core Agent Skills (`138` totales).
- **Fronteras Productoras Únicas (*Producing-Boundary Ownership*)**:
  1. `scripts/sdd_micro_change.py` es la **única frontera productora** de `MicroChangeSpec`, `MicroDiffAudit` y `MicroDriftState`, parseo estricto de `specs/micro/MICRO-XXX-<slug>.md`, detección de `[x] Micro-Gate Approved`, carga de sesión `load_active_micro_state`, clasificación de zonas críticas/sensibles, bloqueo `Done`, simulación prospectiva `PreToolUse` y auditoría GitFlow `<= 3` archivos / `<= 80L` diff.
  2. `scripts/sdd_gate_digest.py` sigue siendo la **única frontera productora** de `GateDigestReport` y `render_gate_digest`, delegando expedientes `MICRO-XXX` en `sdd_micro_change.build_micro_gate_digest`.
  3. `scripts/sdd_gate_seal.py` y `scripts/sdd_cli.py` siguen siendo las **únicas fronteras productoras** de mutaciones en `.agents/active_work_item.json`, `worktree_states/` y `.agents/ACTIVE_STATE.md` bajo `.state.lock`.
- **Plan de Limpieza de Código Obsoleto (*Zero Zombie Code* & `RN-SDD-IMMUTABLE-DONE`)**:
  - Capacidad nueva (`v1.7.0`); cero código obsoleto, cero modificaciones a expedientes históricos `Done` (`FWK-001`..`FWK-022`, `FWK-024`, `FWK-031`) y `0` cambios en `CORE_AGENT_FILES` ni `.agents/squad.lock.json`.

---

## 1. Arquitectura General, Presupuestos y Ownership Map

```mermaid
flowchart TD
    SPEC["specs/micro/MICRO-XXX-<slug>.md<br/>(§0 + 1..3 EARS/En Sencillo + BDD + yaml sdd:micro-change + Micro-Gate)"] --> MC["scripts/sdd_micro_change.py<br/>(lazy _load_* imports, 0 circular imports)"]
    STACK["specs/STACK.md (Gate S0 + sdd:ownership-map<br/>governance: legacy-readonly | critical: true)"] --> MC

    CLI["./sdd work-item set MICRO-XXX | clear<br/>(scripts/sdd_cli.py — rejects Done, resets IDLE)"] --> STATE[".agents/active_work_item.json<br/>PENDING_APPROVAL -> IN_PROGRESS -> IDLE"]
    DIG["./sdd gate-digest<br/>(scripts/sdd_gate_digest.py)"] --> MC
    SEAL["./sdd approve-gate | verify-gates<br/>(scripts/sdd_gate_seal.py — must_enforce=True)"] -->|assert_no_digest_blockers -> gate_seals['micro']| MC
    SEAL --> STATE

    HOOK["PreToolUse Guard<br/>(1. load_active_micro_state -> validate_active_micro_repo_edit<br/>2. else specs/micro/* -> validate_micro_spec_tool_edit)"] --> MC
    HC_CI["./sdd healthcheck | ./sdd drift | ./sdd ci-verify | ./sdd release<br/>(bidirectional BACKLOG check + done_sha drift bound)"] --> MC
```

### 1.1. Presupuesto Determinista de Contexto, Modularidad y Rendimiento (`CTX-AGENTS-23`, `MOD-PY-23`, `PERF-MICRO-23`)

| Métrica | Baseline Actual (`post-FWK-024`) | Delta Proyectado `FWK-023` | Total Proyectado | Límite *Fail-Closed* |
| :--- | :---: | :---: | :---: | :---: |
| Total activo en `.agents/` (`.md/.json/.yaml/.yml` sin `references/` ni `worktree_states/`) | `95,403 B` (`23,850.8` tok) | `<= +1,200 B` (`.agents/skills/micro-change/SKILL.md <= 25L`) | `<= 96,603 B` (`<= 24,151` tok) | `< 100,000 B` (`< 25,000` tok; delta `<= +1,500 B`) |
| Plantilla `specs/templates/10-micro-change.template.md` | `0 B` | `~2,400 B` (`0 B` en `.agents/`) | `0 B` en `.agents/` | `0 B` de impacto en contexto activo |
| `CORE_AGENT_FILES` / `.agents/squad.lock.json` | `22` entradas verificadas | `0 B` (`0` cambios) | Sin cambios (`verify_squad == []`) | `0` discrepancias SHA-256 |
| `scripts/sdd_micro_change.py` *(nuevo)* | `0L` | `~465L` (`<= 485L`) | `<= 485L` | `<= 500L` |
| Módulos `.py` cercanos al límite (`sdd_ownership.py`, `sdd_healthcheck.py`, `sdd_code_gate_guard.py`, `sdd_ci.py`) | `498L`, `498L`, `494L`, `492L` | Compactación neta `<= 0..+4L` | `<= 498L` cada uno | `<= 500L` (`OVER_500 == 0`) |
| Resto de módulos `.py` integrados (`sdd_git_state.py`, `sdd_drift.py`, `sdd_gate_digest.py`, `sdd_release.py`, `sdd_gate_seal.py`, `sdd_immutable_feature_guard.py`, `sdd_cli.py`) | `485L`, `467L`, `461L`, `459L`, `453L`, `357L`, `269L` | `+4..+28L` | `<= 495L` cada uno | `<= 500L` (`OVER_500 == 0`) |
| `tests/test_sdd_micro_change.py` *(nuevo)* / `tests/test_sdd_governance.py` | `0L` / `493L` | `<= 480L` / `<= +3L` | `<= 480L` / `<= 496L` | `<= 500L` (`OVER_500 == 0`) |
| Latencia `parse_micro_change_spec` + `audit_micro_diff_budget` | `N/A` | `< 150 ms` estático / `< 300 ms` con git | `< 300 ms` | `< 600 ms` (`0` red) |

### 1.2. Ownership Map Declarativo del Work Item (`sdd:ownership-map`)

```yaml sdd:ownership-map
unowned_policy: fail-closed
zones:
  - id: micro-engine-and-governance-guards
    owner: back-engineer
    archetype: tier-backend
    paths:
      - "scripts/sdd_micro_change.py"
      - "scripts/sdd_ownership.py"
      - "scripts/sdd_cli.py"
      - "scripts/sdd_gate_seal.py"
      - "scripts/sdd_gate_digest.py"
      - "scripts/sdd_drift.py"
      - "scripts/sdd_ci.py"
      - "scripts/sdd_git_state.py"
      - "scripts/sdd_release.py"
      - ".agents/scripts/sdd_code_gate_guard.py"
      - ".agents/scripts/sdd_immutable_feature_guard.py"
      - ".agents/scripts/sdd_healthcheck.py"
    dod: "uv run python -m unittest tests/test_sdd_gate_digest.py tests/test_sdd_l5_perfection.py tests/test_sdd_drift.py tests/test_sdd_ci.py tests/test_sdd_release.py -v"
    governance: governed
  - id: micro-template-skill-and-normative
    owner: architect
    paths:
      - "specs/templates/10-micro-change.template.md"
      - ".agents/skills/micro-change/SKILL.md"
      - "specs/SDD_FRAMEWORK.md"
      - "specs/BACKLOG.md"
    dod: "uv run python -m unittest tests/test_sdd_gate1_clarity.py -v"
    governance: governed
  - id: micro-offline-tests
    owner: qa-tester
    paths:
      - "tests/test_sdd_micro_change.py"
      - "tests/test_sdd_governance.py"
    dod: "uv run python -m unittest tests/test_sdd_micro_change.py tests/test_sdd_governance.py -v"
    governance: governed
  - id: living-docs-0dd
    owner: documentator
    paths:
      - "README.md"
      - "docs/es/**"
      - "docs/en/**"
      - "docs/knowledge/**"
      - "docs/traceability/TRACEABILITY-MATRIX.md"
      - ".sdd/framework/BACKLOG.md"
      - ".agents/ACTIVE_STATE.md"
      - ".agents/active_work_item.json"
    dod: "uv run python scripts/sdd_cli.py ci-verify --mode framework"
    governance: governed
```

---

## 2. Contratos Tipados y API Pública (`scripts/sdd_micro_change.py`)

### 2.1. Aislamiento de Importación (`TYPE_CHECKING`), Constantes y Modelos Inmutables (`@dataclass(frozen=True)`)

```python
from __future__ import annotations
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
import pathlib
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from scripts.sdd_gate_digest import AmbiguityDigestItem, GateDigestReport, RequirementDigestItem
    from scripts.sdd_ownership import OwnershipMapConfig

MICRO_MAX_FILES: int = 3
MICRO_MAX_DIFF_LINES: int = 80
MICRO_MIN_REQS: int = 1
MICRO_MAX_REQS: int = 3

SENSITIVE_MICRO_TOKENS: frozenset[str] = frozenset({
    "auth", "authn", "authz", "webauthn", "security", "crypto", "jwt", "oauth",
    "billing", "payment", "payments", "secret", "secrets",
})
FORBIDDEN_MICRO_PREFIXES: tuple[str, ...] = (
    ".agents", ".sdd", "scripts", ".githooks", ".github", "specs", "ddbb", "migrations", "alembic",
)
FORBIDDEN_MICRO_BASENAMES: frozenset[str] = frozenset({"pyproject.toml", "schema.prisma"})
FORBIDDEN_MICRO_SEGMENTS: frozenset[str] = frozenset({"migrations", "alembic", "ddbb"})


class MicroChangeError(ValueError):
    """Fail-closed error raised on invalid MICRO-XXX path, schema, seal, critical zone, or diff budget."""


@dataclass(frozen=True)
class MicroChangeSpec:
    micro_id: str                                        # Canonical short ID, e.g. "MICRO-001"
    full_id: str                                         # File stem, e.g. "MICRO-001-copy-tweak"
    rel_path: str                                        # Repo-relative POSIX path, e.g. "specs/micro/MICRO-001-copy-tweak.md"
    signed_off: bool                                     # True iff normative [x] Micro-Gate Approved marker is present
    has_section_zero: bool                               # True iff ## 0. Resumen Ejecutivo y Funcional has non-placeholder objective & actions
    has_plain_column: bool                               # True iff EARS table has non-empty, non-placeholder 'En Sencillo' cells
    objective: str
    action_points: tuple[str, ...]
    untouched_limits: tuple[str, ...]
    requirements: tuple[RequirementDigestItem, ...]      # Full parsed EARS + En Sencillo rows
    ambiguities: tuple[AmbiguityDigestItem, ...]         # Full parsed AMB-### rows
    open_ambiguities: tuple[str, ...]                    # Open AMB-### IDs
    bdd_scenarios_count: int
    visual_gate_status: Literal["APPROVED", "NA", "PENDING", "NOT_REQUIRED"]
    detected_screens: tuple[str, ...]
    raw_allowed_files: tuple[str, ...]
    allowed_files: tuple[str, ...]                       # Validated exact repo-relative POSIX file paths
    dod_command: str
    parse_errors: tuple[str, ...]                        # Schema / YAML / wildcard / placeholder / DoD errors


@dataclass(frozen=True)
class MicroFileDiffStat:
    path: str
    insertions: int
    deletions: int

    @property
    def total_lines(self) -> int:
        return self.insertions + self.deletions


@dataclass(frozen=True)
class MicroDiffAudit:
    base_ref: str | None
    payload_files: tuple[MicroFileDiffStat, ...]
    unauthorized_files: tuple[str, ...]
    metadata_files: tuple[str, ...]
    total_insertions: int
    total_deletions: int
    git_error: str | None = None

    @property
    def total_changed_lines(self) -> int:
        return self.total_insertions + self.total_deletions

    @property
    def payload_file_count(self) -> int:
        return len(self.payload_files)


@dataclass(frozen=True)
class MicroDriftState:
    open_micro_files: frozenset[str]                     # Exact ALLOWED_FILES of non-Done / active MICRO-XXX items
    closed_micro_shas_by_file: dict[str, tuple[str, ...]] # file_rel_posix -> bounded Done closure SHAs
    covered_by_micro: dict[str, set[str]]                # file_rel_posix -> {"MICRO-001", ...}
```

### 2.2. Firmas Públicas Completas (`1..15`) y Semántica *Fail-Closed* de `scripts/sdd_micro_change.py`

1. `is_micro_work_item_id(raw_id: str | None) -> bool`:
   - Devuelve `True` si `raw_id` coincide con `^MICRO-\d{3,4}(?:-[A-Za-z0-9._-]+)?$` (case-insensitive, sin `..`).
2. `load_active_micro_state(repo_root: pathlib.Path) -> dict[str, object] | None`:
   - Verifica `.agents` y `.agents/active_work_item.json`: si cualquiera de ellos es symlink/junction, o si `active_work_item.json` existe pero no es fichero regular, contiene JSON corrupto o su raíz no es `dict` -> **lanza `MicroChangeError` *fail-closed***.
   - Devuelve `None` si `active_work_item.json` no existe, o si `str(state.get("status") or "").strip().upper() == "IDLE"`, o si `active_work_item_id` está vacío/`"IDLE"`, o si ni `is_micro_work_item_id(active_id)` ni `str(state.get("spec_dir") or "").replace("\\", "/").lstrip("/").lower().startswith("specs/micro/")` se cumplen. En caso contrario devuelve el `dict` de estado de la sesión `MICRO-*` activa.
3. `is_micro_done_in_backlog(repo_root: pathlib.Path, micro_id: str, *, fail_if_missing: bool = False) -> bool`:
   - Consulta `get_done_work_items(repo_root / "specs" / "BACKLOG.md", fail_if_missing=fail_if_missing)` (rechazando symlinks/junctions y lanzando error si `fail_if_missing=True` y `specs/BACKLOG.md` no existe) y devuelve `True` si el ID corto canónico (`MICRO-\d{3,4}`) figura en estado `Done` / `Completado` / `Completed`.
4. `resolve_micro_spec_file(repo_root: pathlib.Path, raw_id: str, spec_path_raw: str | None = None) -> tuple[pathlib.Path, str]`:
   - Valida `repo_root` con `_load_gate_digest().resolve_safe_repo_root` y resuelve el fichero regular no-enlace `specs/micro/MICRO-\d{3,4}(?:-[A-Za-z0-9._-]+)?\.md` comparando contra `entry.stem` (soportando tanto `MICRO-001-slug.md` como `MICRO-001.md` y rechazando ausentes, directorios, symlinks/junctions o coincidencias múltiples con `MicroChangeError`).
5. `is_micro_gate_signed_off(norm_text: str) -> bool`:
   - Detección anclada en dos ramas (homóloga a `is_gate_signed_off`):
     - Rama A: checkbox real de lista/cita `^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?Micro-Gate[ \t]+Approved(?:\*\*)?\b`.
     - Rama B: campo de metadato `Micro-Gate Sign-off` / `Estado` / `Status` / `Aprobación` seguido de `[x] Micro-Gate Approved`.
     - Nunca coincide dentro de celdas de tabla (`|`), comentarios HTML, bloques vallados ni viñetas de prosa con backticks, y rechaza líneas con placeholders `<...>`.
6. `parse_micro_change_spec(repo_root: pathlib.Path, spec_file: pathlib.Path, rel_path: str) -> MicroChangeSpec`:
   - Sanitiza en una sola pasada con `sanitize_markdown_normative`. Extrae `§0` **exclusivamente** desde la sección `## 0. Resumen Ejecutivo y Funcional...` (aceptando subencabezados `### 🎯 Objetivo...`, `### 📋 Qué se va a hacer...` o `### 📋 Qué cambia...`, y `### 🛡️ Qué NO se toca...`, **sin** fallback a `§1` ni a `# H1`), exigiendo `objective` y `action_points` no vacíos y libres de placeholders `<...>` / `[...]` para fijar `has_section_zero = True`.
   - Parsea directamente las celdas crudas de la tabla EARS y `AMB-###`: exige que exista la columna `En Sencillo` y que en cada fila `RF-###` tanto `Cláusula EARS` como `En Sencillo` sean no vacías y sin placeholders `<...>` / `[Explicación...]` (sin enmascarar celdas vacías mediante `plain or ears`). Evalúa BDD (`keep_gherkin_fences=True`) y `Sub-Gate 2V`.
   - Extrae `0` o `1` bloque vallado ```` ```yaml sdd:micro-change ```` fuera de comentarios HTML (`parse_yaml_subset`; `> 1` bloques, bloque sin cerrar o claves fuera de `{"allowed_files", "dod_command"}` -> añade a `parse_errors`), con fallback normativo por viñetas (`- **ALLOWED_FILES**:` y `- **Comando de verificación DoD**:` / `- **DoD**:`) cuando no exista el bloque YAML.
   - Valida cada entrada de `allowed_files` (`RN-2301`: no vacía, sin `*`/`?`/`[`/`]`/`{`/`}`, sin placeholders, sin `..`/prefijos absolutos/Win32, `resolve_repo_relative_path`, sin duplicados y que en disco no sea directorio ni symlink/junction) y valida `dod_command` (`RN-2304`: no vacío, sin placeholders `<...>` y aceptado por `_load_sdd_ci().split_safe_chained_command`).
7. `classify_forbidden_micro_target(rel_posix: str, ownership_cfg: OwnershipMapConfig | None = None) -> str | None`:
   - Devuelve `None` si la ruta está permitida para `MICRO-XXX`, o el motivo exacto de prohibición (`RN-2303`):
     - Arnés/gobernanza/infra (a cualquier profundidad): `low = rel_posix.lower()`, `bname = PurePosixPath(low).name`; bloquea si `bname in FORBIDDEN_MICRO_BASENAMES` (`pyproject.toml`, `schema.prisma`), `_matches_prefix(low, FORBIDDEN_MICRO_PREFIXES)`, `bname.startswith(("dockerfile", "containerfile"))`, `bname.endswith(".dockerfile")` o `bool(re.search(r"compose.*\.ya?ml$", bname))`.
     - DDL / persistencia: `low.endswith(".sql")` o cualquier segmento de `PurePosixPath(low).parts` en `FORBIDDEN_MICRO_SEGMENTS` (`migrations`, `alembic`, `ddbb`).
     - `sdd:ownership-map`: cualquier zona `z` en `ownership_cfg.zones` que coincida (`any(_paths_overlap(rel_posix, zg) for zg in z.paths)`) con `z.governance == "legacy-readonly"` o `z.critical is True`.
     - Tokens sensibles con frontera letra-dígito y `camelCase` (`AMB-002`): separa `camelCase` (`([a-z0-9])([A-Z]) -> \1_\2` y `([A-Z]+)([A-Z][a-z]) -> \1_\2`) y divide tanto por `[^a-zA-Z0-9]+` como por `[^a-zA-Z]+`, bloqueando cualquier coincidencia en `SENSITIVE_MICRO_TOKENS` (`oauth2`, `OAuth2Client`, `auth0`, `jwt2`, `webauthn`, `billing`, `secrets`, etc.) sin bloquear `author` ni `authority`.
8. `compute_prospective_file_text(repo_root: pathlib.Path, rel_posix: str, tool_name: str, tool_input: Mapping[str, object]) -> tuple[bool, str]`:
   - Acepta únicamente `tool_name.lower() in {"write_file", "edit_file"}` (cualquier otro `tool_name` -> `(False, "Unsupported tool for prospective micro diff simulation")`). Simula `write_file` (overwrite o `Append=True`) y `edit_file` (`Target`/`Replacement`, alias `old_string`/`new_string` o lista `Edits=[{Target, Replacement}, ...]`, exigiendo no-solapamiento y existencia exacta de cada `Target` en el fichero existente). Rechaza *fail-closed* symlinks/junctions y ficheros con bytes nulos (`\x00`).
9. `audit_micro_diff_budget(repo_root: pathlib.Path, spec: MicroChangeSpec, *, state: Mapping[str, object] | None = None, prospective_override: tuple[str, str] | None = None) -> MicroDiffAudit`:
   - **Metadatos SDD exentos del techo `80L` (`AMB-001`, `RN-2302`)**: únicamente `{spec.rel_path.lower(), "specs/backlog.md", "docs/traceability/traceability-matrix.md", ".agents/active_work_item.json", ".agents/active_state.md"}` y `.agents/worktree_states/*.json` (ignorando `.agents/.*\.lock`).
   - **Requisito estricto de árbol Git válido y resolución GitFlow de `base_sha` (*Zero Silent Fallback*)**:
     - Todos los subprocesos Git se ejecutan con `["git", "-c", "core.quotePath=false", ...]` (`shell=False`, `timeout=10`).
     - Exige `git rev-parse --is-inside-work-tree == "true"` y `head_sha = git rev-parse --verify --quiet HEAD^{commit}` no vacío; si no existe `.git`, está corrupto o `HEAD` no tiene commits aún, retorna `git_error="Valid Git repository with HEAD commit is required for MICRO-XXX diff audit"` (`MICRO_GIT_BASE_UNRESOLVABLE`).
     - Obtiene `curr_branch = git branch --show-current` (`""` en detached `HEAD`) y construye `base_names = {integration, production, "develop", "main", "master"}` junto a la lista priorizada de candidatos deduplicada (evitando doble prefijo `origin/origin/` si `base_hint` ya empieza por `origin/` y priorizando `base_hint` exacto antes de `origin/<base_hint>` cuando se ramificó desde `develop` local): `[*( (base_hint, *( () if base_hint.startswith("origin/") else (f"origin/{base_hint}",) )) if base_hint else () ), integration, f"origin/{integration}", "develop", "origin/develop", production, f"origin/{production}", "main", "origin/main", "master", "origin/master"]` desde `state["git"]["base_branch"]` y `load_git_governance(repo_root / "specs" / "STACK.md")["branches"]`.
     - **Caso A — Rama de trabajo (`curr_branch != ""` y `curr_branch not in base_names`, ej. `change/MICRO-001`)**: selecciona el **primer** candidato existente en Git (`cand != curr_branch`) para el que `mb = git merge-base <cand> HEAD` tenga éxito y fija `base_sha = mb` (**incluso si `mb == head_sha`** cuando la rama acaba de crearse desde `develop` con `0` commits propios, sin saltar `develop` hacia `main`). Si ningún candidato existe -> retorna `git_error="Cannot resolve base branch ref for MICRO topic branch"`.
     - **Caso B — Rama base o detached `HEAD` (`curr_branch == ""` o `curr_branch in base_names`)**: para impedir que commits directos sobre `develop` reseteen `HEAD..HEAD` a `0L`, exige una referencia remota/distinta existente `cand != curr_branch` (p. ej. `origin/<curr_branch>`) donde `mb = git merge-base <cand> HEAD` exista y (`mb != head_sha` o `curr_branch != "" and cand == f"origin/{curr_branch}"`); en caso contrario retorna `git_error="MICRO-XXX must run on a topic branch (change/MICRO-XXX) or have origin/<base> ref"`.
     - Recolecta todos los caminos tocados con `git -c core.quotePath=false diff --name-only --no-renames <base_sha>` y `git -c core.quotePath=false status --porcelain -uall` (desdoblando ambos lados de `old -> new`) más `prospective_override[0]`.
   - **Cálculo exacto de `(insertions, deletions)`**:
     - Toda ruta no-metadato fuera de `spec.allowed_files` se añade a `unauthorized_files`. Para cada ruta en `spec.allowed_files`, obtiene `base_lines` (`git show <base_sha>:<path>` si existe en `base_sha`, si no `[]`) y `curr_lines` (`prospective_override[1]` o fichero en disco, rechazando `\x00`), sumando en `difflib.SequenceMatcher(None, base_lines, curr_lines, autojunk=False).get_opcodes()`:
       - `tag == "replace"` -> `insertions += (j2 - j1)`, `deletions += (i2 - i1)`;
       - `tag == "insert"` -> `insertions += (j2 - j1)`;
       - `tag == "delete"` -> `deletions += (i2 - i1)`.
10. `build_micro_gate_digest(repo_root: pathlib.Path, spec_file: pathlib.Path, rel_spec: str, *, state: Mapping[str, object] | None = None, gates: Sequence[int] | None = None) -> GateDigestReport`:
    - Construye `GateDigestReport` con `work_item_kind="MICRO"`, `target_gates=(1, 2, 3)`, `requested_gates=tuple(sorted(set(gates))) if gates is not None else (1, 2, 3)` y `seal_status={"micro": micro_seal_state, "1": micro_seal_state, "2": "EXEMPT", "3": "EXEMPT"}`, poblando `Gate1Digest`, `Gate2Digest`, `Gate3Digest` y las banderas de `§3.1` (incluyendo `MICRO_ALREADY_DONE` cuando `is_micro_done_in_backlog(repo_root, spec.micro_id)`).
11. `validate_micro_spec_tool_edit(repo_root: pathlib.Path, rel_posix: str, tool_name: str, tool_input: Mapping[str, object]) -> tuple[bool, str]`:
    - Valida cualquier escritura de agente en `specs/micro/**`: exige nombre `^specs/micro/(MICRO-\d{3,4})(?:-[A-Za-z0-9._-]+)?\.md$`, bloquea si `is_micro_done_in_backlog(repo_root, micro_id, fail_if_missing=False)`, simula `prospective` con `compute_prospective_file_text` y aplica bloqueo dual `RN-SDD-HUMAN-GATE-OWNERSHIP` (deniega si el fichero existente ya estaba firmado con `[x] Micro-Gate Approved` o si `prospective` introduce `[x] Micro-Gate Approved`).
12. `validate_active_micro_repo_edit(repo_root: pathlib.Path, state: Mapping[str, object], rel_posix: str, tool_name: str, tool_input: Mapping[str, object]) -> tuple[bool, str]`:
    - Ejecutada en `PreToolUse` sobre **toda** ruta `rel_posix` cuando `load_active_micro_state(repo_root)` devuelve una sesión activa:
      1. Si `rel_posix.lower().startswith("specs/micro/")`: exige `rel_posix.lower() == active_rel_spec.lower()` (denegando crear/editar otro `MICRO-YYY.md` durante `MICRO-XXX`) y delega en `validate_micro_spec_tool_edit`.
      2. Si `rel_posix.lower() in {"specs/backlog.md", "docs/traceability/traceability-matrix.md", ".agents/active_state.md"}`: permite la actualización de trazabilidad SDD (verificando no-symlink). Deniega explícitamente `.agents/active_work_item.json`, `.agents/worktree_states/*`, `specs/STACK.md`, `specs/features/**` y cualquier ruta no listada en `ALLOWED_FILES`.
      3. Para el resto de rutas: exige `check_stack_gate(repo_root)` (`Gate S0` aprobado), `!is_micro_done_in_backlog(repo_root, spec.micro_id, fail_if_missing=True)` (**`fail_if_missing=True`** obligatorio en `PreToolUse`), `state.get("approved_by_human") is True`, `state.get("micro_gate_approved") is True`, `verify_work_item_gate_seals(repo_root, state=dict(state), require_seals=True)`, `0` bloqueadores estáticos en `MicroChangeSpec`, `rel_posix in spec.allowed_files` (`UNAUTHORIZED_MICRO_FILE` si no), `classify_forbidden_micro_target is None`, guardas `RN-ECC-DOC-SPRAWL` / `MAX_SOURCE_LINES`, y `audit_micro_diff_budget(..., state=state, prospective_override=(rel_posix, prospective_text))` con `git_error is None`, `not audit.unauthorized_files`, `audit.payload_file_count <= 3` y `audit.total_changed_lines <= 80`.
13. `check_micro_health(repo_root: pathlib.Path, specs_root: pathlib.Path, backlog_path: pathlib.Path, backlog_text: str | None = None) -> list[str]`:
    - Audita **bidireccionalmente** `specs/micro/` $\leftrightarrow$ `specs/BACKLOG.md`:
      - Dirección `specs/micro/ -> specs/BACKLOG.md`: todo fichero en `specs/micro/` debe tener nombre válido sin symlinks, pasar `check_prompt_injection_risks` y (si `specs/BACKLOG.md` existe) estar registrado en `specs/BACKLOG.md` (`[Backlog Traceability Error]`, cumpliendo `RF-2307`).
      - Dirección `specs/BACKLOG.md -> specs/micro/`: todo `MICRO-XXX` en `ACTIVE_WORK_STATES | DONE_STATES` debe tener su fichero en `specs/micro/` (`[SDD Backlog Orphan]`) y esquema/zonas válidos.
      - Inmutabilidad Git `Done`: ningún `specs/micro/MICRO-*.md` en `DONE_STATES` puede tener cambios locales o commits posteriores al commit en que `MICRO-XXX` pasó a `Done` en `specs/BACKLOG.md`.
14. `run_micro_ci_check(repo_root: pathlib.Path) -> tuple[str, str, dict[str, object]]`:
    - Retorna `("SKIPPED_NO_APPLICABLE", ...)` si no hay ficheros en `specs/micro/`, ni entradas `MICRO-*` en `specs/BACKLOG.md`, ni sesión `MICRO-*` activa. Si aplica: verifica `check_micro_health`, exige fila en `docs/traceability/TRACEABILITY-MATRIX.md` para todo `MICRO-*` `Done`, y para cualquier `MICRO-*` activo verifica sello SHA-256 (`require_seals=True`), `0` bloqueadores en `build_micro_gate_digest` y `audit_micro_diff_budget` (`git_error is None`, `<= 3` archivos, `<= 80L`, `0` `unauthorized_files`).
15. `collect_micro_drift_state(repo_root: pathlib.Path, statuses: dict[str, str]) -> MicroDriftState`:
    - Para `MICRO-XXX` abiertos/activos (no `Done`/cancelados): registra sus `allowed_files` validados en `open_micro_files` y `covered_by_micro`.
    - Para `MICRO-XXX` en `DONE_STATES`: registra sus `allowed_files` en `covered_by_micro` y resuelve determinísticamente el **commit exacto de cierre `done_sha`** inspeccionando `git -c core.quotePath=false log --no-merges --format=%H -- specs/BACKLOG.md` para hallar el commit `sha` donde `MICRO-XXX` figura en `DONE_STATES` en `sha:specs/BACKLOG.md` y no figuraba en `DONE_STATES` en `sha^:specs/BACKLOG.md` (o el commit raíz si `sha^` no existe). Asocia `done_sha` en `closed_micro_shas_by_file[af]` para cada `af in spec.allowed_files`, de modo que los cambios del `MICRO-XXX` hasta `done_sha` queden autorizados y cualquier modificación posterior a `done_sha` dispare `UNLINKED_CODE_DRIFT`.

---

## 3. Catálogo Cerrado de Banderas `DigestRiskFlag` para `MICRO-XXX` y Contratos de Integración

### 3.1. Banderas Deterministas en `build_micro_gate_digest` (`target_gates = (1, 2, 3)`)

| Código (`DigestRiskFlag.code`) | Severidad | Gate | Condición Determinista de Disparo |
| :--- | :---: | :---: | :--- |
| `MALFORMED_GATE_SEAL` | `BLOCKER` | `1` | `extract_inline_gate_seal(raw, "micro") == "INVALID"` o `gate_seals["micro"]` con formato SHA-256 inválido. |
| `TAMPERED_GATE_SEAL` | `BLOCKER` | `1` | `MICRO-XXX-<slug>.md` modificado respecto a `gate_seals["micro"]` o discrepancia entre sello inline y estado (ignorado solo en `assert_no_digest_blockers(..., ignore_codes=("TAMPERED_GATE_SEAL",))` al re-sellar con `approve-gate`). |
| `MICRO_ALREADY_DONE` | `BLOCKER` | `1` | `is_micro_done_in_backlog(repo_root, spec.micro_id)` es `True` cuando el expediente está activo o se intenta sellar (`RF-2306`). |
| `LEGACY_SINGLE_LAYER_SPEC` | `BLOCKER` | `1` | Falta `## 0. Resumen Ejecutivo y Funcional` sin placeholders o falta columna `En Sencillo` con celdas reales sin placeholders en la tabla EARS. |
| `OPEN_AMBIGUITIES` | `BLOCKER` | `1` | Al menos una fila `AMB-###` en estado abierto (`Open` / `Pending` / `Abierta`). |
| `MICRO_REQUIREMENTS_COUNT_INVALID` | `BLOCKER` | `1` | Recuento de requisitos EARS válidos fuera del rango `1..3`. |
| `MICRO_BDD_MISSING` | `BLOCKER` | `1` | `bdd_scenarios_count < 1`. |
| `UNAPPROVED_VISUAL_GATE` | `BLOCKER` | `2` | Referencia a pantallas `SCR-\d{3}` sin `[x] Gate 2 Visual Sign-off` ni `Sub-Gate 2V: N/A`. |
| `MICRO_SPEC_PARSE_ERROR` | `BLOCKER` | `3` | Error de sintaxis/multiplicidad en `yaml sdd:micro-change` o `parse_errors` estructurales. |
| `MICRO_ALLOWED_FILES_INVALID` | `BLOCKER` | `3` | `ALLOWED_FILES` vacío, `> 3` entradas, duplicados, comodines (`*`, `?`, `[`, `{`), traversal, directorio o symlink/junction. |
| `MICRO_DOD_INVALID` | `BLOCKER` | `3` | `dod_command` vacío, con placeholder `<...>` o rechazado por `split_safe_chained_command`. |
| `OWNERSHIP_MAP_INVALID` | `BLOCKER` | `3` | `specs/STACK.md` contiene un `sdd:ownership-map` malformado o con globs solapados. |
| `MICRO_CRITICAL_ZONE_FORBIDDEN` | `BLOCKER` | `3` | Alguna ruta de `ALLOWED_FILES` cae en zona prohibida (arnés/infra, DDL/SQL/migrations, `legacy-readonly`, `critical: true` o `SENSITIVE_MICRO_TOKENS`). |
| `MICRO_GIT_BASE_UNRESOLVABLE` | `BLOCKER` | `3` | `audit.git_error is not None` (sin repositorio Git/HEAD válido o sin referencia base resoluble). |
| `UNAUTHORIZED_MICRO_FILE` | `BLOCKER` | `3` | El árbol Git / rama modifica archivos fuera de `ALLOWED_FILES` y de los metadatos SDD permitidos. |
| `MICRO_BUDGET_EXCEEDED` | `BLOCKER` | `3` | `audit.payload_file_count > 3` o `audit.total_changed_lines > 80` frente a la rama base. |
| `MICRO_FAST_TRACK_LANE` | `INFO` | `1` | Nota informativa identificando el carril ligero `MICRO-XXX` (`<= 3` archivos, `<= 80L`). |

### 3.2. Integración Modular en los 11 Módulos Existentes (`OVER_500 == 0`)

1. **`scripts/sdd_ownership.py` (`498L -> <= 498L`)**:
   - Añadir `"critical"` a `_ZONE_KEYS` y `critical: bool = False` a `OwnershipZone` (verificando `type(self.critical) is bool` en `__post_init__` y en `_parse_zone_entry`, lanzando `OwnershipError` ante valores no booleanos).
2. **`scripts/sdd_cli.py` (`269L -> <= 292L`)**:
   - Ampliar `_WORK_ITEM_ID_RE` con `MICRO`. En `_resolve_work_item_spec_dir`, delegar `MICRO-` (o `--spec-dir specs/micro/...`) en `resolve_micro_spec_file`.
   - En `_cmd_work_item_set`: si `work_item_id.strip().upper() == "IDLE"`, delegar en `_cmd_work_item_clear(repo_root)`; para `MICRO-*`, rechazar *fail-closed* si `is_micro_done_in_backlog(repo_root, canonical_id, fail_if_missing=False)` (`RF-2306`), usar `eff_id = spec_path.stem if spec_path.is_file() else spec_path.name` tanto en `active_work_item.json` como en `sync_active_state_md` y en el mensaje `[OK]`, e incluir `"micro_gate_approved": False`.
   - Añadir subcomando `work-item clear [--repo-root PATH]` (`_cmd_work_item_clear`): resetea atómicamente `.agents/active_work_item.json` bajo `.state.lock` a `IDLE` (`active_work_item_id: None`, `spec_dir: None`, `status: "IDLE"`, `gate_1..3_approved: False`, `micro_gate_approved: False`, `approved_by_human: False`, `gate_seals: {}`), adquiriendo después `worktree_states/.state.lock` (mismo orden de locks que `seal_work_item_gates`) si es worktree enlazado y sincronizando `.agents/ACTIVE_STATE.md` a `IDLE`.
3. **`scripts/sdd_gate_seal.py` (`453L -> <= 490L`)**:
   - Ampliar `_SEAL_VALID_TAG_RE` a `gate=(\d+|micro)` y en `extract_inline_gate_seal(text, gate_num: int | str | None = None)` comparar `tag_gate.lower() != str(gate_num).lower()` (sin `int(tag_gate)`), exigiendo `tag_gate is not None and tag_gate.lower() == "micro"` cuando `gate_num == "micro"`.
   - En `_resolve_spec_dir`, soportar ficheros regulares `specs/micro/MICRO-*.md`.
   - En `seal_work_item_gates`: para `MICRO-*`, exigir incondicionalmente `!is_micro_done_in_backlog(repo_root, micro_id, fail_if_missing=True)`, validar firma `is_micro_gate_signed_off`, evaluar `gd.assert_no_digest_blockers(digest_report, gates=(1, 2, 3), ignore_codes=("TAMPERED_GATE_SEAL",))` **antes** de mutar disco, persistir `new_seals = {"micro": digest}` (e inline `gate=micro`), actualizar estado con `micro_gate_approved=True`, `approved_by_human=True`, `status="IN_PROGRESS"` (sin activar `gate_1..3_approved`), replicar en `worktree_states/<wt_id>.json` y sincronizar `.agents/ACTIVE_STATE.md`.
   - En `verify_work_item_gate_seals`: aceptar `spec_dir` explícito tanto directorio como fichero regular `specs/micro/MICRO-*.md`, **forzar `must_enforce = True`** incondicionalmente para `MICRO-*` (`RN-2305`) y verificar `is_micro_gate_signed_off`, sello inline y `gate_seals["micro"]`.
4. **`scripts/sdd_gate_digest.py` (`461L -> <= 478L`)**:
   - Ampliar `WorkItemKind` y `_WORK_ITEM_KIND_RE` con `"MICRO"`; en `_resolve_work_item_context` y `build_gate_digest`, si el objetivo resuelto es un fichero `specs/micro/MICRO-*.md` (`is_file()`, `spec_path.stem`), delegar en `_load_micro_change().build_micro_gate_digest(...)`; en `render_gate_digest`, mostrar `Seals: MICRO={report.seal_status['micro']}` cuando `report.work_item_kind == "MICRO"`.
5. **`.agents/scripts/sdd_code_gate_guard.py` (`494L -> <= 498L`) y `.agents/scripts/sdd_immutable_feature_guard.py` (`357L -> <= 380L`)**:
   - `sdd_immutable_feature_guard.py`: añadir `MICRO` a `_WORK_ITEM_ID_RE` y `section_pattern`, y bloquear ediciones a `specs/micro/(MICRO-\d{3,4})(?:-[^/]*)?\.md` cuando esté `Done` en `specs/BACKLOG.md` (`fail_if_missing=True`).
   - `sdd_code_gate_guard.py`: en `main()`, **en orden estricto sin cortocircuito y antes de `_PROTECTED_STACK_RE`, `inspect_ownership_path` e `is_protected_code_path`**:
     1. **Paso 1 (Sesión `MICRO-*` activa primero)**: invocar `micro_state = _load_micro_change().load_active_micro_state(repo_root)` (si lanza `MicroChangeError` -> `_deny(...)`); si `micro_state is not None`, retornar inmediatamente `_allow()` o `_deny()` según `validate_active_micro_repo_edit(repo_root, micro_state, rel_posix, tool_name, tool_input)` para **cualquier** `rel_posix` (incluyendo el bloqueo sobre `specs/micro/MICRO-YYY.md` distinto del activo).
     2. **Paso 2 (Guarda permanente `specs/micro/**` sin sesión `MICRO-*` activa)**: si `micro_state is None` y `rel_posix.lower().startswith("specs/micro/")`, retornar inmediatamente `_allow()` o `_deny()` según `validate_micro_spec_tool_edit(repo_root, rel_posix, tool_name, tool_input)`.
     3. **Paso 3**: continuar con el flujo existente (`_PROTECTED_STACK_RE`, `inspect_ownership_path`, `is_protected_code_path`, etc.).
6. **`.agents/scripts/sdd_healthcheck.py` (`498L -> <= 498L`) y `scripts/sdd_ci.py` (`492L -> <= 498L`)**:
   - `sdd_healthcheck.py`: reconocer `"id micro"` en `_parse_backlog_entries` e invocar `check_micro_health(repo_root, specs_root, backlog_path, backlog_text)`.
   - `sdd_ci.py`: incluir `*check_micro_health(repo_root, specs_root, backlog_path, backlog_text)` también en el fallback en-proceso de `check_healthcheck` (`scripts/sdd_ci.py:171-175`) y añadir `check_micro_changes(root)` en `run_ci_verify` delegando en `run_micro_ci_check(root)`.
7. **`scripts/sdd_drift.py` (`467L -> <= 496L`)**:
   - Invocar `collect_micro_drift_state(root, statuses)`, reconocer IDs `FEAT-\d{3,4}` y `MICRO-\d{3,4}` en `_collect_traceability_coverage`, fusionar `covered_by_micro` en `coverage`, y en `_check_git_drift`: (a) evaluar baselines `Done` para `oid.startswith(("FEAT-", "MICRO-"))` en `DONE_STATES`, (b) eximir `rel_path` si pertenece a `open_micro_files`, y (c) incorporar `closed_micro_shas_by_file.get(rel_path, ())` en `closed_shas` para verificar ausencia de drift posterior a `done_sha`.
8. **`scripts/sdd_git_state.py` (`485L -> <= 494L`) y `scripts/sdd_release.py` (`459L -> <= 472L`)**:
   - `sdd_git_state.py`: añadir `("MICRO-", "prefix_change")` en `resolve_branch_name` (`change/MICRO-XXX`) y buscar ficheros regulares `specs/micro/*.md` comparando `pat.match(entry.stem)` en `_discover_spec_dir`.
   - `sdd_release.py`: incluir `"id micro"` en `_load_backlog_metadata`, ampliar `_SDD_ID_RE` con `MICRO`, `prefix_cat["MICRO"] = "changes"` y buscar en `specs/micro/*.md` comparando `id_re.match(entry.stem)` en `_find_spec_heading_title`.

---

## 4. Plantilla `10-micro-change.template.md`, Skill `/micro-change` y Seguridad STRIDE

### 4.1. Plantilla `specs/templates/10-micro-change.template.md` y Skill `.agents/skills/micro-change/SKILL.md`
- **`specs/templates/10-micro-change.template.md` (`0 B` en `.agents/`)**: estructura canónica con metadatos (`ID`, `Estado`, `Sub-Gate 2V: N/A`), `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo` (`🎯 Objetivo en una frase`, `📋 Qué se va a hacer, punto por punto`, `🛡️ Qué NO se toca`), `## 1. Fuentes y Ambigüedades (SRC-### / AMB-###)`, `## 2. Requisitos Atómicos EARS (1..3 cláusulas)` con columna `En Sencillo`, `## 3. Criterios de Aceptación (BDD / Given-When-Then)`, `## 4. Perímetro Cerrado (sdd:micro-change)` con bloque ```` ```yaml sdd:micro-change ```` (`allowed_files` `1..3` rutas exactas + `dod_command`) y `## 5. Aprobación Formal Micro-Gate` (`- [ ] **Micro-Gate Approved (Human Sign-off):** ...`).
- **`.agents/skills/micro-change/SKILL.md` (`<= 25L`, `<= 1,200 B`)**: frontmatter YAML (`name: micro-change`, `description` `< 220` caracteres) y procedimiento en 5 pasos: (1) elegibilidad de riesgo (`<= 3` archivos, `<= 80L`, cero zonas críticas) y creación de rama `change/MICRO-XXX`, (2) registro en `specs/BACKLOG.md` + creación de `specs/micro/MICRO-XXX-<slug>.md` + `./sdd work-item set MICRO-XXX`, (3) presentación `§0` en chat y parada obligatoria para firma humana `[x] Micro-Gate Approved` + `./sdd approve-gate --embed-inline`, (4) implementación confinada a `ALLOWED_FILES` + ejecución del `dod_command` y `./sdd ci-verify`, (5) cierre 0DD ligero en `TRACEABILITY-MATRIX.md`, `specs/BACKLOG.md` (`Done`), `./sdd work-item clear` (reseteo atómico a `IDLE`) y `git push` en `change/MICRO-XXX` (nunca `main`).

### 4.2. Seguridad y Modelo de Amenazas STRIDE (`sdd-security-audit`)
- **Activos protegidos**: integridad de puertas humanas (`RN-SDD-HUMAN-GATE-OWNERSHIP`), sellos SHA-256 (`active_work_item.json` / inline), código en zonas críticas/sensibles e historial inmutable `Done` (`RN-SDD-IMMUTABLE-DONE`).
- **Fronteras de confianza activas**:
  - `TB-01` Payload JSON `stdin` del hook `PreToolUse` (`write_file` / `edit_file`) sobre cualquier ruta del repo $\leftrightarrow$ `sdd_code_gate_guard.py` / `sdd_immutable_feature_guard.py`.
  - `TB-02` Contenido Markdown/YAML de `specs/micro/MICRO-*.md` y `specs/STACK.md` $\leftrightarrow$ `sdd_micro_change.py`.
  - `TB-03` Argumentos CLI / rutas del sistema de ficheros y subprocesos `git -c core.quotePath=false` (`shell=False`) $\leftrightarrow$ `repo_root`.
- **Mitigaciones *Fail-Closed* por categoría STRIDE**:
  - **S — Spoofing**: Sanitización de una sola pasada (`sanitize_markdown_normative`) antes de evaluar `[x] Micro-Gate Approved`, y bloqueo dual en `PreToolUse` (`validate_micro_spec_tool_edit`) que impide tanto auto-aprobar `[x] Micro-Gate Approved` como editar por IA un `MICRO-*.md` ya firmado por el humano.
  - **T — Tampering**: Sello SHA-256 obligatorio con `must_enforce = True` incondicional en `verify_work_item_gate_seals`, bloqueo de edición directa por agente a `.agents/active_work_item.json` (transición a `IDLE` exclusivamente vía `./sdd work-item clear`), `fail_if_missing=True` sobre `specs/BACKLOG.md` en `PreToolUse`, `resolve_repo_relative_path` + `is_link_or_junction`, e inmutabilidad `Done` en `work-item set`, `approve-gate`, `sdd_immutable_feature_guard.py`, `sdd_healthcheck.py` y `sdd_drift.py`.
  - **R — Repudiation**: Auditoría bidireccional `specs/micro/` $\leftrightarrow$ `specs/BACKLOG.md`, trazabilidad obligatoria en `docs/traceability/TRACEABILITY-MATRIX.md`, `sdd_drift.py` acotado por `done_sha` y `CHANGELOG.md` (`Gate 6`).
  - **I — Information Disclosure**: Errores deterministas confinados a rutas relativas sin volcar secretos, y bloqueo de tokens `secret`/`secrets` (incluyendo variantes con dígitos y `camelCase`).
  - **D — Denial of Service**: Cotas duras (`<= 3` archivos, `<= 80` líneas), rechazo de binarios `\x00`, `SequenceMatcher(..., autojunk=False)` acotado y `timeout=10` con `shell=False` en `git`.
  - **E — Elevation of Privilege**: Intercepción global `PreToolUse` sin cortocircuito cuando `MICRO-*` está activo, prohibición a cualquier profundidad de `pyproject.toml`, `schema.prisma`, `Dockerfile*`, `*.dockerfile`, `Containerfile*`, `*compose*.y*ml`, `.agents/**`, `.sdd/**`, `scripts/**`, `.github/**`, `.githooks/**`, `specs/**`, DDL/SQL, `legacy-readonly`, `critical: true` y `SENSITIVE_MICRO_TOKENS` (frontera letra-dígito para `oauth2`, `auth0`, `jwt2`, `webauthn`), y `split_safe_chained_command` sobre `dod_command`.

---

## 5. Diseño Visual (`SCR-###` & Design System)
- **Estado Sub-Gate 2V**: `N/A` *(Capacidad de gobernanza CLI/hooks sin pantallas `SCR-###`)*.

---

## 6. Pruebas Offline y Matriz de Trazabilidad 1:1 (`tests/test_sdd_micro_change.py <= 480L`)

### 6.1. Casos de Prueba Unitarios e Integración CLI/Hooks (100 % Offline)
1. `test_ca2301_micro_happy_path_gitflow_new_branch_seal_guard_and_clear_idle`:
   - Crea repositorio Git temporal donde `develop` va commits por delante de `main` y se crea la rama nueva `change/MICRO-001` desde `develop` con `0` commits iniciales (`HEAD == develop != main`), `Gate S0` aprobado, `MICRO-001` en `specs/BACKLOG.md` (`In Progress`) y `specs/micro/MICRO-001-copy-tweak.md` desde `10-micro-change.template.md`. Verifica ausencia de ciclos de importación, `work-item set MICRO-001` (`MICRO-001-copy-tweak` sin `.md`), `gate-digest --format json|text|markdown` (`0` blockers, sin contaminar diff con `develop..main`), `approve-gate --embed-inline`, `sdd_code_gate_guard` `"allow"` sobre `ALLOWED_FILES`, `verify-gates` (`must_enforce=True`) y reseteo limpio a `IDLE` con `./sdd work-item clear`.
2. `test_ca2302_critical_zones_digit_tokens_wildcards_full_repo_guard_and_ownership_critical`:
   - Verifica bloqueo *fail-closed* en `approve-gate` y `PreToolUse` ante comodines, `> 3` archivos, `§0`/`En Sencillo` vacíos o con placeholders, edición de otro `specs/micro/MICRO-002.md` mientras `MICRO-001` está activo, ausencia de `specs/BACKLOG.md` (`fail_if_missing=True`), rutas fuera de `is_protected_code_path` (`specs/STACK.md`, `Dockerfile`, `app.dockerfile`, `podman-compose.yml`, `packages/sub/pyproject.toml`, `.github/workflows/ci.yml`, `.agents/skills/x/SKILL.md`, `.agents/active_work_item.json`, `config/secrets.json`), DDL (`migrations/001.sql`, `packages/db/schema.prisma`), zonas `legacy-readonly` y `critical: true` (rechazando `critical: "yes"`), y tokens sensibles con dígitos/`camelCase` (`src/oauth2/client.py`, `src/OAuth2Client.ts`, `src/auth0/callback.ts`, `src/jwt2/key.py`, `src/webauthn/passkey.ts`, `src/billing/charge.py`), permitiendo `src/blog/author_bio.py` y `src/ui/authority_badge.tsx`.
3. `test_ca2303_prospective_and_git_diff_budget_80_lines_3_files_and_metadata_exemption`:
   - Verifica orientación exacta `(insertions, deletions)` en `replace`/`insert`/`delete`, bloqueo `UNAUTHORIZED_MICRO_FILE` (incluyendo renombrados), permiso hasta `80` líneas (`write_file`, `Append=True`, `edit_file`, `Edits=[...]`) y denegación exacta en `81` líneas, bloqueo `MICRO_GIT_BASE_UNRESOLVABLE` cuando falta `.git`/`HEAD` o se intenta operar directamente en `develop` sin `origin/develop` o en rama huérfana, y exención de metadatos SDD (`specs/micro/MICRO-001-copy-tweak.md`, `specs/BACKLOG.md`, `docs/traceability/TRACEABILITY-MATRIX.md`).
4. `test_ca2304_anti_self_approval_post_sign_lock_anti_spoofing_and_done_immutability`:
   - Verifica denegación en `PreToolUse` al auto-aprobar `[x] Micro-Gate Approved` o al editar un `MICRO-*.md` ya firmado por el humano, ignorado de marcadores en comentarios HTML/fences/tablas, invalidación de sello SHA-256 ante tamper en disco, y bloqueo post-`Done` en `work-item set`, `approve-gate`, `sdd_immutable_feature_guard.py`, `sdd_code_gate_guard.py` y `sdd_healthcheck.py` más exigencia de fila en `TRACEABILITY-MATRIX.md` en `ci-verify`.
5. `test_ca2305_git_branch_bidirectional_health_drift_done_sha_and_release_gate6`:
   - Verifica `resolve_branch_name("MICRO-001", gov) == "change/MICRO-001"` y `_discover_spec_dir` (`MICRO-001.md` / `MICRO-001-slug.md`); detección bidireccional de huérfanos `specs/micro/ <-> specs/BACKLOG.md` en `sdd_healthcheck` y `sdd_ci.check_healthcheck`; ausencia de `UNLINKED_CODE_DRIFT` en `sdd_drift.run_drift_check` hasta `done_sha` y **detección efectiva de `UNLINKED_CODE_DRIFT` si el archivo vuelve a editarse después de `done_sha`**; bloqueo de `Gate 6` si `MICRO-001` está `In Progress`; y paso limpio de `Gate 6` + inclusión en `CHANGELOG.md` tras `Done` + `./sdd work-item clear`.
6. `test_ca2306_symlinks_slas_token_budget_29_core_skills_modularity_and_sync`:
   - Verifica rechazo de symlinks/junctions, latencia `< 600 ms` (`PERF-MICRO-23`), `.agents/` `< 100,000 B` (delta `<= 1,500 B`, `micro-change/SKILL.md <= 25L` & `<= 1,200 B`), `29` Core Skills en `test_sdd_governance.py`, `OVER_500 == 0` en todos los `.py` y sincronización `sdd_sync.pull_from_template` preservando `specs/micro/` del consumidor.

### 6.2. Matriz de Trazabilidad 1:1 (`01-spec.md` $\leftrightarrow$ `02-tech-spec.md`)

| Requisito / Regla / SLA (`01-spec.md`) | Diseño Técnico (`02-tech-spec.md`) | Verificación Automatizada |
| :--- | :--- | :--- |
| `RF-2301`, `RN-2301`, `RN-2304`, `CA-2301` | `§2.1`, `§2.2` (`MicroChangeSpec`, `parse_micro_change_spec` `§0` directo y anti-placeholder) y `§4.1` (`10-micro-change.template.md`, `micro-change/SKILL.md`) | `test_ca2301_...` & `test_ca2302_...` |
| `RF-2302`, `AMB-003`, `CA-2301` | `§2.2` (`build_micro_gate_digest`), `§3.1` y `§3.2` (`sdd_cli.py` `set`/`clear`, `sdd_gate_seal.py`, `sdd_gate_digest.py`) | `test_ca2301_micro_happy_path_gitflow_new_branch_seal_guard_and_clear_idle` |
| `RF-2303`, `RF-2305`, `RN-2302`, `AMB-001`, `CA-2303` | `§2.2` (`load_active_micro_state`, `compute_prospective_file_text`, `audit_micro_diff_budget`, `validate_active_micro_repo_edit`), `§3.1` y `§3.2` (`sdd_code_gate_guard.py`, `sdd_ci.py`) | `test_ca2303_prospective_and_git_diff_budget_80_lines_3_files_and_metadata_exemption` |
| `RF-2304`, `RN-2303`, `AMB-002`, `CA-2302` | `§2.1` (`SENSITIVE_MICRO_TOKENS`, `FORBIDDEN_MICRO_*`), `§2.2` (`classify_forbidden_micro_target` letra-dígito) y `§3.2` (`sdd_ownership.py` `critical`) | `test_ca2302_critical_zones_digit_tokens_wildcards_full_repo_guard_and_ownership_critical` |
| `RF-2306`, `RN-2305`, `CA-2304` | `§2.2` (`is_micro_done_in_backlog(..., fail_if_missing=...)`, `validate_micro_spec_tool_edit`), `§3.2` (`sdd_cli.py`, `sdd_gate_seal.py`, `sdd_immutable_feature_guard.py`, `sdd_healthcheck.py`) y `§4.2` | `test_ca2304_anti_self_approval_post_sign_lock_anti_spoofing_and_done_immutability` |
| `RF-2307`, `CA-2305` | `§2.2` (`check_micro_health` bidireccional, `collect_micro_drift_state` con `done_sha`) y `§3.2` (`sdd_git_state.py`, `sdd_drift.py`, `sdd_healthcheck.py`, `sdd_ci.py`, `sdd_release.py`) | `test_ca2305_git_branch_bidirectional_health_drift_done_sha_and_release_gate6` |
| `RF-2308`, `RN-2306`, `PERF-MICRO-23`, `CTX-AGENTS-23`, `MOD-PY-23`, `CA-2306` | `§0` (`TYPE_CHECKING` + `_load_*`), `§1.1`, `§1.2`, `§3.2` y `§6.1` | `test_ca2306_symlinks_slas_token_budget_29_core_skills_modularity_and_sync` & `./sdd ci-verify --mode framework` |

---

## 7. Aprobación Formal Gate 2 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Sin esta aprobación y la de Gate 3 queda bloqueada toda edición de código/tests por `sdd_code_gate_guard.py`):
- [x] **Gate 2 Approved (Human Sign-off):** La arquitectura modular acíclica (`scripts/sdd_micro_change.py <= 485L` + integraciones delgadas `<= 498L` en los 11 módulos SDD incluido `sdd_drift.py` y `./sdd work-item clear`), los `15` contratos tipados completos, la intercepción global `PreToolUse` sin cortocircuito, la resolución GitFlow *fail-closed* de `base_sha` y `done_sha`, el modelo STRIDE, la plantilla `10-micro-change.template.md`, la skill `micro-change/SKILL.md` (`<= 25L`, `<= 1,200 B`, `.agents/ < 25k` tokens) y el plan de pruebas offline han sido revisados y validados *(Autorizado por el Stakeholder Humano el `2027-01-02` — "Aprobado")*.
- **Gate 2 Visual Sign-off (Human)**: `N/A` *(sin pantallas `SCR-###`)*.

<!-- sdd:gate-seal gate=2 sha256=67d877b1d8362f7f09fa2ebb4b9a48fd988ef0acbd8f1f11359018d03ce4341d -->
