# Especificación Técnica: Decision Digest Anti-Fatiga (`./sdd gate-digest` Integrado en `sdd approve-gate`) (`FWK-024`)

- **ID del Work Item**: `FWK-024-gate-digest`
- **RFC Asociado**: [`RFC-013`](../../rfcs/RFC-013-frictionless-adoption-and-gate-digest.md) (`Aceptado`)
- **Versión Objetivo**: `v1.7.0` *(SemVer MINOR — 100 % retrocompatible con `v1.x`)*
- **Estado**: `Approved` *(Gate 2 aprobado explícitamente por el Stakeholder Humano el `2026-12-27` tras auditoría `PRE_GATE_2` Santa)*
- **Especificación Funcional Asociada**: [`01-spec.md`](01-spec.md) (`Gate 1 Approved`)
- **Tech Lead / Arquitecto**: `@orchestrator` & `@architect`
- **Sub-Gate 2V (Visual)**: `N/A` *(Motor CLI determinista offline en stdlib Python 3.12+, integración `sdd_gate_seal.py` / `sdd_cli.py` / `sdd_dag.py`, regla normativa y suite offline; `0` pantallas gráficas `SCR-###`)*
- **Fecha de Creación**: 2026-12-27
- **Última Actualización**: 2026-12-27

---

## 0. Inventario *Research-First* y Fronteras de Propiedad (`ecc` & `rea`)

- **Activos y Módulos Reutilizados del Workspace (`pyproject.toml` stdlib-only Python `>= 3.12`)**:
  - `scripts/sdd_gate_seal.py` (`414L`): `_ALLOWED_SPEC_BUCKETS`, `_SEAL_LINE_RE`, `find_work_item_gate_files`, `_resolve_spec_dir`, `is_brownfield_mined_baseline`, `validate_brownfield_baseline_docs`, `_resolve_target_gates`, `compute_gate_doc_sha256`, `extract_inline_gate_seal`, `_normalize_seal_value`, `_validate_approved_gate_doc`, `seal_work_item_gates`, `verify_work_item_gate_seals` y `main`.
  - `scripts/sdd_cli.py` (`266L`): `_WORK_ITEM_ID_RE`, `_resolve_cli_repo_root`, `_resolve_work_item_spec_dir`, `DISPATCH_MAP` y `print_help`.
  - `scripts/sdd_dag.py` (`486L`): `DagError`, `DagCycleError`, `DagWriteSetCollisionError`, `DagTask`, `DagPlan`, `_SUB_DEP_RE`, `_SUB_OWNER_RE`, `_SUB_DOD_RE`, `_SUB_STATUS_RE`, `_SUB_PATHS_RE`, `_paths_overlap`, `parse_tasks_text` y `build_and_validate_dag`.
  - `scripts/sdd_ownership.py` (`498L`) y `scripts/sdd_stack_parser.py` (`437L`): `OwnershipError`, `OwnershipMapConfig`, `OwnershipZone`, `parse_ownership_map`, `detect_zone_overlaps`, `derive_candidate_roots`, `resolve_path_zone` y `_strip_html_comments_line`.
  - `.agents/scripts/sdd_healthcheck.py` (`498L`): `_split_markdown_row` y `_is_separator_row` para parseo seguro de tablas Markdown (`EARS` y `AMB-###`).
  - `.agents/scripts/sdd_stack_gate_guard.py` (`128L`) y `.agents/scripts/sdd_immutable_feature_guard.py`: `is_link_or_junction`, `resolve_repo_relative_path` y `strip_win32_extended_prefix`.
  - `scripts/sdd_sync.py` (`400L`): `FRAMEWORK_PATHS` ya incluye `"scripts"`, `"specs/SDD_FRAMEWORK.md"` y `CORE_RULE_PREFIXES` (`.agents/rules/01-sdd-lifecycle.md`), propagando `scripts/sdd_gate_digest.py` sin tocar `CORE_AGENT_FILES` ni `.agents/squad.lock.json`.
- **Hallazgos Críticos *Research-First* para Cero Regresiones (`198` tests existentes)**:
  1. **Techo de modularidad en `scripts/sdd_gate_seal.py` (`414L / 500L`)**: Con `86L` libres, toda la extracción, clasificación de riesgos y renderizado vive en `scripts/sdd_gate_digest.py` (`<= 475L`), mientras `sdd_gate_seal.py` añade únicamente `<= 40L` de integración *fail-closed* y guarda pre-`resolve` de `--repo-root`.
  2. **Extracción completa en `BUG-XXX` y `HOTFIX-XXX` (`scripts/sdd_dag.py:39-43`, `+0L` netas)**: Las plantillas `05-bug-fast-track.template.md` y `07-hotfix-fast-track.template.md` declaran sublíneas con dos puntos dentro de negrita (`- **Agente asignado:**`, `- **Dependencias:**`, `- **ALLOWED_FILES:**`), y `03-tasks.template.md:124` usa `- *Archivos a actualizar*:`. Ampliar in-place las 5 regexes `_SUB_*_RE` en `scripts/sdd_dag.py` (`486L -> 486L`) garantiza que tanto `sdd_dag.py` como `sdd_gate_digest.py` extraigan especialistas, olas y `write_set` en `BUG-XXX`/`HOTFIX-XXX`.
  3. **Compatibilidad con fixtures sintéticas (`test_sdd_l5_perfection.py` y `test_sdd_drift.py`), entornos POSIX/macOS y los `37` artefactos `FWK-005`..`FWK-021` sellados**:
     - `LEGACY_SINGLE_LAYER_SPEC` es `INFO` por defecto (`BLOCKER` solo bajo `--strict-dual-layer`), y un `03-tasks.md` sin tareas estructuradas donde `parse_tasks_text` devuelve `[]` sin error emite `NO_STRUCTURED_DAG_TASKS` (`INFO`).
     - Los `37` artefactos históricos sellados (`FWK-005`..`FWK-021`, incluido `FWK-014` con `- ` dentro de backticks) usan campos `- **Gate N Sign-off:**` con dos puntos dentro de `**...**`. La detección de `signed_off` separa dos ramas ancladas (checkbox real sin backtick o campo de metadato `Sign-off`/`Estado`/`Status`/`Aprobación` con dos puntos dentro o fuera de `**...**`), reconociendo el 100 % de los `54` artefactos post-`FWK-004` y rechazando viñetas de prosa con código inline.
     - `resolve_safe_repo_root` valida `(cand, cand.parent)` y segmentos relativos desde `Path.cwd()` más `resolved` (alineado con `scripts/sdd_brownfield.py::validate_repo_root`), evitando falsos rechazos sobre symlinks del sistema operativo en macOS/POSIX (`/var -> private/var`, `/tmp -> private/tmp` en `tempfile.TemporaryDirectory()`).
- **Fronteras Productoras Únicas (*Producing-Boundary Ownership*)**:
  1. `scripts/sdd_gate_digest.py` es la **única frontera productora** del modelo `GateDigestReport`, sanitización normativa de una sola pasada, cruce *write-set* $\leftrightarrow$ `sdd:ownership-map`, banderas `DigestRiskFlag` y renderizadores `text` / `markdown` / `json`.
  2. `scripts/sdd_gate_seal.py` es la **única frontera productora** de sellos criptográficos SHA-256 y transiciones `PENDING_APPROVAL -> IN_PROGRESS` en `.agents/active_work_item.json`, `worktree_states/` y `.agents/ACTIVE_STATE.md`, delegando mediante importación perezosa (`_load_gate_digest()`) la sanitización normativa y detección de firma humana (`sanitize_markdown_normative`, `is_gate_signed_off`) en `scripts/sdd_gate_digest.py` para evitar fronteras duales o ciclos de importación con `sdd_healthcheck.py`.
- **Plan de Limpieza de Código Obsoleto (*Zero Zombie Code* & `RN-SDD-IMMUTABLE-DONE`)**:
  - Capacidad nueva (`v1.7.0`); cero código muerto, cero mutaciones en expedientes `Done` (`FWK-001`..`FWK-022`, `FWK-031`) y cero edición en `CORE_AGENT_FILES`.

---

## 1. Arquitectura General, Presupuestos y Ownership Map

```mermaid
flowchart TD
    CLI["./sdd gate-digest | ./sdd approve-gate<br/>(scripts/sdd_cli.py)"] --> DIGEST["scripts/sdd_gate_digest.py<br/>build_gate_digest() -> GateDigestReport"]
    CLI -->|approve-gate| SEAL["scripts/sdd_gate_seal.py<br/>seal_work_item_gates() + main()"]
    SEAL -->|1. Validate blockers before mutate| DIGEST

    G1["01-spec.md / 01-bug-report.md<br/>(§0 + EARS/En Sencillo + AMB-### + BDD)"] --> DIGEST
    G2["02-tech-spec.md / 02-fix-spec.md<br/>(Contratos + SCR-### + Sub-Gate 2V)"] --> DIGEST
    G3["03-tasks.md -> sdd_dag.py<br/>(Olas + Especialistas + DoD + Write-Set / ALLOWED_FILES)"] --> DIGEST
    STACK["specs/STACK.md -> sdd_ownership.py<br/>(parse_ownership_map + detect_zone_overlaps)"] --> DIGEST
    STATE[".agents/active_work_item.json<br/>(Estado y sellos SHA-256)"] --> DIGEST

    DIGEST -->|Applicable BLOCKER > 0| ABORT["Fail-Closed Abort (Exit 1 / GateDigestError)<br/>Cero mutación en active_work_item.json o specs"]
    DIGEST -->|Applicable BLOCKER == 0| RENDER["Salida Determinista Offline<br/>(text | markdown | json) + Sellos SHA-256"]
```

### 1.1. Presupuesto Determinista de Contexto, Modularidad y Rendimiento (`CTX-AGENTS-24`, `MOD-PY-24`, `PERF-DIGEST-24`)

| Métrica | Baseline Actual (`v1.6.1`) | Delta Proyectado `FWK-024` | Total Proyectado | Límite *Fail-Closed* |
| :--- | :---: | :---: | :---: | :---: |
| Total activo en `.agents/` (`.md/.json/.yaml/.yml` sin `references/`, incl. estado efímero) | `95,132 B` (`IDLE`) / `~95,600 B` (sesión activa) | `<= +350 B` estáticos | `< 96,500 B` (`< 24,125` tok) | `< 100,000 B` (`< 25,000` tok) |
| Ficheros normativos estáticos en `.agents/` (excl. `ACTIVE_STATE.md`, `active_work_item.json`, `worktree_states/`, `.sdd-sync-state.json`; `01-sdd-lifecycle.md` = `1,576 B`) | `93,479 B` (`1,576 B` en `01-sdd-lifecycle.md`) | `<= +350 B` en `01-sdd-lifecycle.md` | `<= 93,829 B` (`<= 1,926 B` en `01-sdd-lifecycle.md`) | Delta estático `<= +500 B` (`01-sdd-lifecycle.md <= 2,076 B`) |
| `CORE_AGENT_FILES` / `.agents/squad.lock.json` | `22` entradas verificadas | `0 B` (`0` cambios) | Sin cambios (`verify_squad == []`) | `0` discrepancias SHA-256 |
| `scripts/sdd_gate_digest.py` *(nuevo)* | `0L` | `~440L` (`<= 475L`) | `<= 475L` | `<= 500L` |
| `scripts/sdd_gate_seal.py` / `scripts/sdd_dag.py` / `scripts/sdd_cli.py` | `414L` / `486L` / `266L` | `<= +40L` / `+0L` / `<= +8L` | `<= 454L` / `486L` / `<= 274L` | `<= 500L` |
| `tests/test_sdd_gate_digest.py` *(nuevo)* | `0L` (`test_sdd_governance.py` intacto en `493L`) | `~420L` (`<= 475L`) | `<= 475L` | `<= 500L` (`OVER_500 == 0`) |
| Latencia wall-clock `build_gate_digest` (`<= 1,500L` Markdown) | `N/A` | `< 150 ms` local | `< 150 ms` | `< 500 ms` (`0` red) |

### 1.2. Ownership Map Declarativo del Work Item (`sdd:ownership-map`)

```yaml sdd:ownership-map
unowned_policy: fail-closed
zones:
  - id: gate-digest-engine-and-cli
    owner: back-engineer
    archetype: tier-backend
    paths: ["scripts/sdd_gate_digest.py", "scripts/sdd_gate_seal.py", "scripts/sdd_cli.py", "scripts/sdd_dag.py"]
    dod: "uv run python -m unittest tests/test_sdd_l5_perfection.py tests/test_sdd_drift.py tests/test_sdd_ownership_dag.py -v"
    governance: governed
  - id: framework-rules-and-std
    owner: architect
    paths: [".agents/rules/01-sdd-lifecycle.md", "specs/SDD_FRAMEWORK.md"]
    dod: "uv run python -m unittest tests/test_sdd_gate1_clarity.py -v"
    governance: governed
  - id: gate-digest-offline-tests
    owner: qa-tester
    paths: ["tests/test_sdd_gate_digest.py"]
    dod: "uv run python -m unittest tests/test_sdd_gate_digest.py -v"
    governance: governed
  - id: living-docs-0dd
    owner: documentator
    paths: ["README.md", "docs/es/**", "docs/en/**", "docs/knowledge/**", "docs/traceability/TRACEABILITY-MATRIX.md", ".sdd/framework/BACKLOG.md", ".agents/ACTIVE_STATE.md", ".agents/active_work_item.json"]
    dod: "uv run python scripts/sdd_cli.py ci-verify --mode framework"
    governance: governed
```

---

## 2. Contratos Tipados y API Pública (`scripts/sdd_gate_digest.py`)

### 2.1. Excepciones y Modelos Inmutables (`@dataclass(frozen=True)`)

```python
from __future__ import annotations
from collections.abc import Collection, Sequence
from dataclasses import asdict, dataclass
import pathlib
from typing import Literal

WorkItemKind = Literal["FEAT", "CR", "BUG", "HOTFIX", "FWK"]
VisualGateStatus = Literal["APPROVED", "NA", "PENDING", "NOT_REQUIRED"]
WriteSetCategory = Literal["governed", "legacy-readonly", "unowned", "harness", "specs-docs"]
RiskSeverity = Literal["BLOCKER", "WARNING", "INFO"]
SealState = Literal["SEALED", "STALE", "MALFORMED", "UNSEALED", "EXEMPT"]
ReadinessStatus = Literal["BLOCKED", "PENDING_SIGNATURES", "READY_TO_SEAL", "SEALED", "EXEMPT"]
DigestFormat = Literal["text", "markdown", "json"]


class GateDigestError(ValueError):
    """Fail-closed error raised on unsafe paths, symlinks/junctions, missing work items, or digest blockers."""


@dataclass(frozen=True)
class RequirementDigestItem:
    req_id: str
    pattern: str
    formal_ears: str
    plain_summary: str
    component: str


@dataclass(frozen=True)
class AmbiguityDigestItem:
    amb_id: str
    status: str
    is_open: bool
    summary: str


@dataclass(frozen=True)
class Gate1Digest:
    present: bool
    doc_path: str | None
    signed_off: bool
    has_section_zero: bool
    has_plain_column: bool
    is_bug_fast_track: bool
    is_brownfield_baseline: bool
    objective: str
    action_points: tuple[str, ...]
    untouched_limits: tuple[str, ...]
    requirements: tuple[RequirementDigestItem, ...]
    ambiguities: tuple[AmbiguityDigestItem, ...]
    open_ambiguities_count: int
    bdd_scenarios_count: int


@dataclass(frozen=True)
class Gate2Digest:
    present: bool
    doc_path: str | None
    signed_off: bool
    visual_gate_status: VisualGateStatus
    detected_screens: tuple[str, ...]
    producing_boundaries: tuple[str, ...]
    key_contracts: tuple[str, ...]
    zero_zombie_plan: tuple[str, ...]


@dataclass(frozen=True)
class WriteSetEntry:
    path: str
    category: WriteSetCategory
    zone_id: str | None
    owner: str | None


@dataclass(frozen=True)
class Gate3Digest:
    present: bool
    doc_path: str | None
    signed_off: bool
    exempt_brownfield: bool
    dag_valid: bool
    dag_error: str | None
    task_count: int
    wave_count: int
    waves: tuple[tuple[str, ...], ...]
    specialists: tuple[str, ...]
    dod_commands: tuple[str, ...]
    write_set: tuple[WriteSetEntry, ...]


@dataclass(frozen=True)
class DigestRiskFlag:
    code: str
    severity: RiskSeverity
    gate: int | None
    detail: str


@dataclass(frozen=True)
class GateDigestReport:
    work_item_id: str
    work_item_kind: WorkItemKind
    spec_dir: str
    target_gates: tuple[int, ...]
    requested_gates: tuple[int, ...]
    overall_readiness: ReadinessStatus
    gate_1: Gate1Digest
    gate_2: Gate2Digest
    gate_3: Gate3Digest
    risks: tuple[DigestRiskFlag, ...]
    seal_status: dict[str, SealState]

    def _in_scope(self, flag: DigestRiskFlag) -> bool:
        return flag.gate is None or flag.gate in self.requested_gates

    @property
    def blockers(self) -> tuple[DigestRiskFlag, ...]:
        return tuple(r for r in self.risks if r.severity == "BLOCKER" and self._in_scope(r))

    @property
    def warnings(self) -> tuple[DigestRiskFlag, ...]:
        return tuple(r for r in self.risks if r.severity == "WARNING" and self._in_scope(r))

    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["blockers"] = [asdict(r) for r in self.blockers]
        payload["warnings"] = [asdict(r) for r in self.warnings]
        payload["blocker_count"] = len(self.blockers)
        payload["warning_count"] = len(self.warnings)
        return payload
```

### 2.2. Funciones Públicas de `scripts/sdd_gate_digest.py`

1. **`resolve_safe_repo_root(raw_root: pathlib.Path | str | None, default_root: pathlib.Path) -> pathlib.Path`**:
   - Si `raw_root is None`, toma `default_root`. Limpia con `strip_win32_extended_prefix(str(raw_root).strip())` (lanzando `GateDigestError` si es vacío).
   - Alineado con `scripts/sdd_brownfield.py::validate_repo_root` para compatibilidad POSIX/macOS (`tempfile.TemporaryDirectory()` bajo `/var` o `/tmp`):
     - Si `not cand.is_absolute()`, recorre los segmentos relativos desde `pathlib.Path.cwd()` rechazando symlinks/junctions intermedios.
     - Verifica `is_link_or_junction(cand)` e `is_link_or_junction(cand.parent)` **antes** de `.resolve()` (sin ascender a ancestros del SO por encima de `cand.parent`).
     - Verifica `cand.exists() and cand.is_dir()`, resuelve `resolved = pathlib.Path(strip_win32_extended_prefix(str(cand.resolve(strict=True))))`, verifica `not is_link_or_junction(resolved) and resolved.is_dir()` y devuelve `resolved` (o lanza `GateDigestError`).

2. **`build_gate_digest(repo_root: pathlib.Path, work_item_id: str | None = None, *, gates: Sequence[int] | None = None, strict_dual_layer: bool = False, _spec_dir: tuple[pathlib.Path, str] | None = None, _state: dict[str, object] | None = None) -> GateDigestReport`**:
   - Valida `repo_root = resolve_safe_repo_root(repo_root, _REPO_ROOT)`.
   - Valida `gates`: si `gates is not None`, exige colección no vacía con elementos en `{1, 2, 3}` (ordenados y deduplicados en `explicit_gates`), lanzando `GateDigestError` en caso contrario.
   - **Precedencia determinista de resolución de expediente (`(spec_dir, rel_spec, effective_id, active_state)`)**:
     1. Si `_spec_dir is not None`: valida `rel_spec = resolve_repo_relative_path(_spec_dir[1], repo_root)` (cubriendo symlinks intermedios dentro de `repo_root`), comprueba que `spec_dir = repo_root / rel_spec` es directorio real no-symlink, deriva `effective_id` de `work_item_id.strip()` (si no es vacío) o de `spec_dir.name`, y usa `_state` si se pasó.
     2. En su defecto, si `work_item_id is not None and work_item_id.strip()`: resuelve `(spec_dir, rel_spec)` invocando `sdd_cli._resolve_work_item_spec_dir(repo_root, work_item_id.strip(), None)` (convirtiendo `ValueError` en `GateDigestError`). Si `.agents` o `.agents/active_work_item.json` es symlink/junction, o si `.agents/active_work_item.json` existe pero no es JSON objeto válido, lanza `GateDigestError` *fail-closed*; si es válido y su `spec_dir` o `active_work_item_id` coincide con el expediente resuelto, carga ese `state` para consultar `gate_seals`.
     3. En su defecto (`work_item_id` omitido o vacío): usa `_state` si se suministró o carga `.agents/active_work_item.json` (rechazando symlinks/corrupción JSON o estado ausente/`IDLE`/`REL-*` con `GateDigestError`), resuelve `(spec_dir, rel_spec)` con `sdd_gate_seal._resolve_spec_dir(repo_root, state)` y toma `effective_id = str(state.get("active_work_item_id") or "").strip() or spec_dir.name`.
   - Recorre `spec_dir.iterdir()` comprobando `is_link_or_junction(entry)` **antes** de `.exists()` (detectando también symlinks rotos *fail-closed*).
   - Determina `target_gates` (`(1, 2)` para baselines `Origin: brownfield-mined` sin `03-tasks.md`; `(1, 2, 3)` en el resto) y `requested_gates = explicit_gates if gates is not None else target_gates`.
   - Calcula `seal_status` para `"1"`, `"2"`, `"3"`:
     - Si `g not in target_gates`: `"EXEMPT"`.
     - Si `extract_inline_gate_seal(raw_text, g) == "INVALID"` o `_normalize_seal_value(raw_state_entry) == "INVALID"`: `"MALFORMED"` ($\rightarrow$ `MALFORMED_GATE_SEAL` `BLOCKER`, `gate=g`).
     - Si existen tanto `state_seal` como `inline_seal` y difieren entre sí, o si `expected = state_seal or inline_seal` difiere de `compute_gate_doc_sha256(raw_text)`: `"STALE"` ($\rightarrow$ `TAMPERED_GATE_SEAL` `BLOCKER`, `gate=g`).
     - Si `expected` existe y coincide con `compute_gate_doc_sha256(raw_text)`: `"SEALED"`.
     - Si no existe sello previo ni inline ni en estado: `"UNSEALED"`.
   - Calcula `overall_readiness` sobre `requested_gates`:
     1. `"BLOCKED"` si `len(blockers_in_requested_gates) > 0`.
     2. `"EXEMPT"` si todos los `g in requested_gates` tienen `seal_status[str(g)] == "EXEMPT"` (ej. `--gate 3` sobre baseline brownfield `(1, 2)`).
     3. `"PENDING_SIGNATURES"` si alguna puerta activa `g in requested_gates` (`g in target_gates`) no está presente o tiene `signed_off is False`.
     4. `"SEALED"` si existe al menos una puerta activa en `requested_gates` y todas las puertas activas de `requested_gates` tienen `seal_status[str(g)] == "SEALED"`.
     5. `"READY_TO_SEAL"` en caso contrario.

3. **`assert_no_digest_blockers(report: GateDigestReport, *, gates: Sequence[int] | None = None, ignore_codes: Collection[str] = ()) -> None`**:
   - Filtra `scope_gates = tuple(gates) if gates is not None else report.requested_gates` e `ignored = frozenset(ignore_codes)`.
   - Recolecta `applicable = [r for r in report.risks if r.severity == "BLOCKER" and r.code not in ignored and (r.gate is None or r.gate in scope_gates)]`.
   - Si `applicable` no está vacío, lanza `GateDigestError("SDD Decision Digest Blocker(s): " + "; ".join(f"[{r.code}] {r.detail}" for r in applicable))`.

4. **`render_gate_digest(report: GateDigestReport, fmt: DigestFormat = "text") -> str`**:
   - `fmt == "json"`: `json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n"`.
   - `fmt in ("text", "markdown")`: renderizado determinista sin timestamps volátiles con cabecera del expediente (`ID`, `Kind`, `Readiness`, `Target Gates`, `Requested Gates`, `Seals`), únicamente las secciones de puertas incluidas en `report.requested_gates`, y únicamente los `DigestRiskFlag` con `r.gate is None or r.gate in report.requested_gates` (o `0 blockers`).

---

## 3. Reglas Deterministas de Sanitización, Extracción y Riesgos (`RF-2402`..`RF-2407`)

### 3.1. Sanitización Anti-Spoofing en Una Sola Pasada y Detección Hermética de Sign-off (`RN-2403`)
- Se implementa `sanitize_markdown_normative(raw_text: str, *, keep_gherkin_fences: bool = False) -> str` procesando línea a línea en **una sola pasada con estado conjunto** (`in_comment: bool` vía `_strip_html_comments_line` + `fence_char: str`, `fence_len: int`, `keep_fence_body: bool`):
  - Mientras `fence_char` está abierto, solo busca la línea de cierre de valla (`^[ \t]*{fence_char}{fence_len,}[ \t]*$`), conservando el cuerpo únicamente cuando `keep_gherkin_fences and info_lang == "gherkin"`.
  - Fuera de vallas, elimina primero comentarios HTML (`<!-- ... -->`, incluidos comentarios multilínea o sin cerrar al EOF) antes de evaluar apertura de vallas ```` ``` ```` / `~~~`, impidiendo ocultar filas `AMB-###` o pantallas `SCR-###` mediante comentarios HTML con delimitadores de valla.
- **Detección de firmas humanas (`is_gate_signed_off(norm_text: str, gate_num: int) -> bool` -> `signed_off`) en dos ramas disjuntas (100 % compatible con los `54` artefactos post-`FWK-004`, reutilizada también por `sdd_gate_seal._validate_approved_gate_doc` e inmune a celdas de tabla o viñetas de prosa con backticks)**:
  - Sobre `norm_text = sanitize_markdown_normative(raw_text)`, una puerta `g` (`1..3`) tiene `signed_off = True` si coincide cualquiera de las dos ramas ancladas a inicio de línea:
    1. **Rama A (Checkbox Markdown real sin backtick inicial)**:
       `^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?Gate[ \t]+{g}[ \t]+Approved(?:\*\*)?\b`
    2. **Rama B (Campo explícito de metadato `Sign-off` / `Estado` / `Status` / `Aprobación` con `:` dentro o fuera de `**...**`)**:
       `^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?(?:\*\*)?(?:Gate[ \t]+{g}[ \t]+Sign-off|Sign-off(?:[ \t]+Gate[ \t]+{g})?|Estado|Status|Aprobaci[oó]n[^*:\n]*)(?:[ \t]*:[ \t]*\*\*|\*\*[ \t]*:|[ \t]*:)[ \t]*`?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?Gate[ \t]+{g}[ \t]+Approved(?:\*\*)?\b`

### 3.2. Extracción Funcional en Gate 1 (`Gate1Digest`)
- **Sección `§0` (`has_section_zero`)**: detecta `^##\s+0\.\s+Resumen\s+Ejecutivo\s+y\s+Funcional` en `norm_text` y extrae `objective` (`### 🎯 Objetivo en una frase`), `action_points` (`### 📋 Qué se va a hacer...`, hasta `8` puntos) y `untouched_limits` (`### 🛡️ Qué NO se toca...`, hasta `6` puntos). Si `has_section_zero is False`, extrae como `objective` la primera línea sustantiva bajo `## 1.`, y si tampoco existe `## 1.` (stubs legacy mínimos), toma la primera línea sustantiva no-metadato/no-checkbox posterior al título `# ...` (o el propio título `# ...`).
- **Tabla EARS y Columna `En Sencillo` (`has_plain_column`)**: parsea filas con `_split_markdown_row` en tablas cuya cabecera contenga `Cláusula EARS` o `Patrón EARS`; si existe columna `En Sencillo`, fija `has_plain_column = True` y puebla `plain_summary` desde dicha columna (usando `formal_ears` como respaldo legacy cuando `has_plain_column is False`).
- **Tabla de Ambigüedades (`AMB-###`)**:
  - Escanea filas de tabla cuya primera celda limpia coincida con `^AMB-\d{3,4}$` (ignorando placeholders `AMB-XXX` / `AMB-###`).
  - Estados cerrados reconocidos en la última celda normalizada: `{"resolved", "resuelta", "resuelto", "closed", "cerrada", "cerrado", "n/a", "na", "none"}`. Cualquier otro valor marca `is_open = True` (*fail-closed*).
- **Conteo BDD (`bdd_scenarios_count`)**: evaluado sobre `sanitize_markdown_normative(raw_text, keep_gherkin_fences=True)` para contabilizar encabezados `### Escenario` / `#### Scenario` y bloques ```` ```gherkin ```` con `Escenario:` / `Scenario:` (o bloques `Dado`/`DADO` + `Cuando`/`CUANDO` + `Entonces`/`ENTONCES`).

### 3.3. Extracción Técnica y `Sub-Gate 2V` en Gate 2 (`Gate2Digest`, `RN-2404`)
- **Detección de Pantallas (`detected_screens`)**: unión ordenada en mayúsculas de `re.findall(r"\bSCR-\d{3,4}\b", norm_g1 + "\n" + norm_g2, flags=re.I)` (excluye placeholders `SCR-XXX` / `SCR-###` y bloques vallados/comentarios).
- **Resolución *fail-closed* de `visual_gate_status` en 4 pasos estrictos**:
  1. **`"APPROVED"`** (dos ramas ancladas idénticas en disciplina a `§3.1`, inmunes a viñetas con backtick sin etiqueta de metadato):
     - Rama A (checkbox real sin backtick): `^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?(?:Gate[ \t]+2[ \t]+)?Visual[ \t]+Sign-off(?:\*\*)?\b`.
     - Rama B (etiqueta de metadato visual con `:` dentro o fuera de `**...**`): `^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?(?:\*\*)?[^*:\n]*(?:Visual[ \t]+Sign-off|Sub-Gate[ \t]*2V)[^*:\n]*(?:[ \t]*:[ \t]*\*\*|\*\*[ \t]*:|[ \t]*:)[ \t]*`?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?(?:Gate[ \t]+2[ \t]+)?Visual[ \t]+Sign-off(?:\*\*)?\b`.
  2. **Guarda contra casilla visual sin marcar (`"PENDING"`)**: si `norm_g2` contiene una casilla visual **sin marcar** (`^[ \t]*(?:>[ \t]*)?[-*+][ \t]*\[[ \t]\][ \t]*(?:\*\*)?(?:Gate[ \t]+2[ \t]+)?Visual[ \t]+Sign-off\b`) y `len(detected_screens) > 0`, devuelve inmediatamente `"PENDING"` ($\rightarrow$ `UNAPPROVED_VISUAL_GATE` `BLOCKER`).
  3. **`"NA"`**: si en `norm_g2` (o en `norm_g1` cuando `norm_g2` no tiene checkbox visual pendiente) existe una línea dedicada de estado visual —que **no** comience por checkbox sin marcar `^[ \t]*(?:>[ \t]*)?[-*+][ \t]*\[[ \t]\]` y **no** contenga alternativas de plantilla sin editar (`"|"` ni `"o evidencia visual"`)— coincidente con (admitiendo alias legacy `Visual Sign-off (Human)`, `:` dentro/fuera de `**...**` y puntuación final opcional `.` / `;`):
     `^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?(?:\*\*)?(?:Estado[ \t]+Sub-Gate[ \t]*2V|Requiere[ \t]+Sub-Gate[ \t]*2V(?:[ \t]*\(UI\))?|Sub-Gate[ \t]*2V(?:[ \t]*\([^)\n]*\))?|(?:Gate[ \t]+2[ \t]+)?Visual[ \t]+Sign-off(?:[ \t]*\(Human\))?)(?:[ \t]*:[ \t]*\*\*|\*\*[ \t]*:|[ \t]*:)[ \t]*(?:\*\*)?[ \t]*`?(?:N/?A|No(?:[ \t]*\(N/?A\))?)`?(?:\*\*)?(?:[ \t]*(?:\([^|\n]*\)|\*[^|\n]*\*))?[ \t]*[.;]?[ \t]*$`.
  4. **Fallback por presencia de pantallas**: si `len(detected_screens) > 0` $\rightarrow$ `"PENDING"`; si `len(detected_screens) == 0` $\rightarrow$ `"NOT_REQUIRED"`.
- **Extracción determinista de resúmenes contractuales en `Gate2Digest` (`02-tech-spec.md` y `02-fix-spec.md`, máximo `5` ítems limpios por tupla)**:
  - `producing_boundaries`:
    - En `02-tech-spec.md`: viñetas/ítems numerados bajo el bloque o viñeta `Frontera(?:s)?\s+Productora(?:s)?|Producing-Boundary`.
    - En `02-fix-spec.md` (`BUG`/`HOTFIX`): viñetas bajo `## 1. Causa Raíz` (`Ubicación exacta`, `Mecanismo de fallo`).
  - `key_contracts`:
    - En `02-tech-spec.md`: títulos limpios de subsecciones `### ...` (o primera viñeta sustantiva si la sección carece de `###`) dentro de las secciones `## 2.`..`## 5.` (excluyendo secciones `Aprobación`, `Diseño Visual` y `Pruebas`).
    - En `02-fix-spec.md` (`BUG`/`HOTFIX`): viñetas bajo `## 2. Diseño del Fix` / `Parche` y `## 3. Estrategia Test-First`.
  - `zero_zombie_plan`:
    - En `02-tech-spec.md`: viñetas bajo `Plan de Limpieza` / `Zero Zombie Code`.
    - En `02-fix-spec.md` (`BUG`/`HOTFIX`): viñetas bajo `Riesgos / Seguridad / Migración` (o `()` si no consta).

### 3.4. Soporte `BUG`/`HOTFIX` en `scripts/sdd_dag.py` y Clasificación *Write-Set* en Gate 3 (`Gate3Digest`)
1. **Ampliación sin incremento de líneas en `scripts/sdd_dag.py` (`486L -> 486L`)**:
   - Actualizar `_SUB_DEP_RE`, `_SUB_OWNER_RE`, `_SUB_DOD_RE`, `_SUB_STATUS_RE` y `_SUB_PATHS_RE` (`scripts/sdd_dag.py:39-43`) con el separador `(?:[ \t]*:[ \t]*(?:[*_`]+)?|(?:[*_`]+)?[ \t]*:)[ \t]*` e incorporando `Dependencias` (`_SUB_DEP_RE`), `Agente(?:\s+asignado)?` (`_SUB_OWNER_RE`), `ALLOWED_FILES` y `Archivos(?:\s+(?:exactos|a\s+actualizar))?` (`_SUB_PATHS_RE`).
2. **Validación DAG y Cruce *Fail-Closed* de `Write-Set` con Precedencia `legacy-readonly` Primero**:
   - Si `target_gates == (1, 2)` (baseline brownfield sin `03-tasks.md`), devuelve `Gate3Digest(..., present=False, exempt_brownfield=True, dag_valid=True, ...)`.
   - En expedientes con Gate 3: ejecuta `tasks = parse_tasks_text(raw_g3, source=rel_g3)` y `plan = build_and_validate_dag(tasks)` (capturando `DagError` como `dag_valid=False`, `DAG_VALIDATION_ERROR` `BLOCKER`).
   - Recolecta `raw_paths` deduplicados y ordenados desde `task.target_paths` (ya normalizados sin `/` final por `sdd_dag._norm_path_token`). Rechaza con `DAG_VALIDATION_ERROR` (`BLOCKER`) cualquier ruta vacía/degenerada (`p in {"", "."}`), con `".."` en `PurePosixPath(p).parts`, comienzo absoluto (`/`, drive Windows `^[A-Za-z]:`) o prefijo `\\?\`.
   - Carga `specs/STACK.md` si existe:
     - Verifica `is_link_or_junction(repo_root / "specs")` e `is_link_or_junction(stack_path)` (lanzando `GateDigestError` si alguno es symlink/junction).
     - Ejecuta `ownership_cfg = parse_ownership_map(stack_path)` y, si `ownership_cfg is not None`, invoca inmediatamente `detect_zone_overlaps(ownership_cfg)`; si cualquiera lanza `OwnershipError`, registra `OWNERSHIP_MAP_INVALID` (`BLOCKER`, `gate=3`) y fija `ownership_cfg = None`.
   - Define `_matches_prefix(p_low: str, roots: Sequence[str]) -> bool`: `any(p_low == r or p_low.startswith(f"{r}/") for r in roots)` (capturando tanto objetivos de directorio completo tras `rstrip("/")`, ej. `"scripts"`, `".agents"`, `"docs"`, `"tests"`, como ficheros anidados):
     - `_is_harness_path(p)`: `p.lower() in {"specs/stack.md", "pyproject.toml"} or _matches_prefix(p.lower(), (".agents", "scripts", ".githooks", ".github"))`.
     - `_is_specs_or_docs_path(p)`: `p.lower() in {"readme.md", "changelog.md", "third_party_notices.md"} or _matches_prefix(p.lower(), ("specs", "docs", ".sdd", "domains"))`.
     - `_is_test_path(p)`: `_matches_prefix(p.lower(), ("tests", "test", "__tests__"))`.
   - **Precedencia de clasificación por ruta `p`** (evaluando `ownership_cfg` mediante `sdd_dag._paths_overlap(p, zg)` **antes** de `harness` / `specs-docs` para no ocultar zonas `legacy-readonly`):
     1. Si `ownership_cfg is not None`: calcula `matching_zones = [z for z in ownership_cfg.zones if any(_paths_overlap(p, zg) for zg in z.paths)]`.
        - Si alguna `z in matching_zones` tiene `z.governance == "legacy-readonly"` $\rightarrow$ `category = "legacy-readonly"`, `zone_id = z_leg.id`, `owner = z_leg.owner`.
        - En su defecto, si `matching_zones` no está vacía $\rightarrow$ `category = "governed"`, priorizando `resolve_path_zone(ownership_cfg, p)` o `matching_zones[0]`.
     2. Si ninguna zona de `ownership_cfg` coincidió:
        - Si `_is_harness_path(p)` $\rightarrow$ `category = "harness"`.
        - En su defecto, si `_is_specs_or_docs_path(p)` $\rightarrow$ `category = "specs-docs"`.
        - En su defecto $\rightarrow$ `category = "unowned"`.
   - **Emisión independiente de `HARNESS_OR_PROTECTED_TARGET` y `UNOWNED_WRITE_TARGET`**:
     - Si cualquier `p in raw_paths` cumple `_is_harness_path(p)`, emite `HARNESS_OR_PROTECTED_TARGET` (`INFO` para `FWK`, `WARNING` para `FEAT`/`CR`/`BUG`/`HOTFIX`).
     - Si `ownership_cfg is not None`, emite `UNOWNED_WRITE_TARGET` con severidad **`WARNING`** únicamente para rutas `category == "unowned"` que **no** cumplan `_is_test_path(p)` e intersecten `derive_candidate_roots(ownership_cfg)` (`any(_paths_overlap(p, cr) for cr in derive_candidate_roots(ownership_cfg))`).

### 3.5. Tabla Canónica de Banderas de Riesgo (`DigestRiskFlag`)

| Código (`code`) | Severidad | Gate | Condición Exacta de Disparo |
| :--- | :---: | :---: | :--- |
| `MISSING_GATE_ARTIFACT` | `BLOCKER` | `1\|2\|3` | Falta el fichero requerido `01-*`, `02-*` o `03-tasks.md` dentro de `target_gates`. |
| `MALFORMED_GATE_SEAL` | `BLOCKER` | `1\|2\|3` | `seal_status[str(g)] == "MALFORMED"` (comentario `sdd:gate-seal` o entrada de estado con formato inválido). |
| `TAMPERED_GATE_SEAL` | `BLOCKER` | `1\|2\|3` | `seal_status[str(g)] == "STALE"` (el documento cambió tras un sellado previo o difieren sello inline y de estado). |
| `OPEN_AMBIGUITIES` | `BLOCKER` | `1` | `gate_1.open_ambiguities_count > 0` (lista los IDs `AMB-###` abiertos). |
| `UNAPPROVED_VISUAL_GATE` | `BLOCKER` | `2` | `gate_2.visual_gate_status == "PENDING"` (lista `SCR-###` detectadas sin sign-off ni `N/A`). |
| `DAG_VALIDATION_ERROR` | `BLOCKER` | `3` | `gate_3.present and not gate_3.dag_valid` (ciclo, dependencia colgante, colisión intra-ola o ruta con traversal/escape). |
| `OWNERSHIP_MAP_INVALID` | `BLOCKER` | `3` | `parse_ownership_map` o `detect_zone_overlaps` lanza `OwnershipError` sobre `specs/STACK.md`. |
| `LEGACY_READONLY_TARGET` | `BLOCKER` | `3` | Algún `WriteSetEntry` intersecta una zona `governance: legacy-readonly`. |
| `LEGACY_SINGLE_LAYER_SPEC` | `BLOCKER` / `INFO` | `1` | Expediente `FEAT`/`CR`/`FWK` con `not (has_section_zero and has_plain_column)` (`BLOCKER` si `strict_dual_layer=True`; `INFO` por defecto). |
| `UNOWNED_WRITE_TARGET` | `WARNING` | `3` | Ruta `category == "unowned"` bajo `derive_candidate_roots(ownership_cfg)` (fuera de `_is_test_path`) con `ownership-map` activo. |
| `HARNESS_OR_PROTECTED_TARGET` | `WARNING` / `INFO` | `3` | Ruta del *write-set* bajo `_is_harness_path` (`INFO` si `work_item_kind == "FWK"`; `WARNING` en `FEAT`/`CR`/`BUG`/`HOTFIX`). |
| `WIDE_WRITE_SET` | `WARNING` | `3` | `len(gate_3.write_set) > 12` rutas/globs objetivo. |
| `NO_STRUCTURED_DAG_TASKS` | `INFO` | `3` | `gate_3.present and gate_3.dag_valid and gate_3.task_count == 0`. |
| `FAST_TRACK_BUG_SPEC` | `INFO` | `1` | `work_item_kind in {"BUG", "HOTFIX"}` con `01-bug-report.md`. |

---

## 4. Contratos de Integración CLI (`sdd_cli.py`) y Sellado (`sdd_gate_seal.py`)

### 4.1. CLI de `scripts/sdd_gate_digest.py` y Despacho en `scripts/sdd_cli.py`
- **Argumentos CLI de `scripts/sdd_gate_digest.py` (`./sdd gate-digest`)**:
  - `--repo-root PATH` (validado con `resolve_safe_repo_root` antes de `.resolve()`).
  - `--work-item ID` (opcional; inspecciona `ID` explícito o el activo en `.agents/active_work_item.json`).
  - `--gate {1,2,3,all}` (por defecto `all`).
  - `--format {text,markdown,json}` (por defecto `text`).
  - `--require-clean`: devuelve código `1` si `len(report.blockers) > 0`.
  - `--strict`: devuelve código `1` si `len(report.blockers) > 0 or len(report.warnings) > 0`.
  - `--strict-dual-layer`: activa `strict_dual_layer=True` (elevando `LEGACY_SINGLE_LAYER_SPEC` a `BLOCKER`) y devuelve código `1` si `len(report.blockers) > 0`.
  - Sin flags de enforcement (`--require-clean` / `--strict` / `--strict-dual-layer`), opera como inspector puro de diagnóstico devolviendo código `0` (y código `1` ante `GateDigestError` por rutas inseguras, symlinks, JSON corrupto o work item inexistente/ambiguo).
- **Registro en `scripts/sdd_cli.py` (`266L -> <= 274L`)**:
  - Añadir `"gate-digest": ROOT_DIR / "scripts" / "sdd_gate_digest.py"` en `DISPATCH_MAP` y su línea de ayuda en `print_help()`.

### 4.2. Integración *Fail-Closed* sin Frontera Dual ni Deadlock de Re-Sellado en `scripts/sdd_gate_seal.py` (`414L -> <= 458L`, `RN-2402`)
1. **Unificación de frontera anti-spoofing y guarda anti-symlink previa a `.resolve()`**:
   - Cargar `sdd_gate_digest` mediante helper perezoso `_load_gate_digest()` dentro de `scripts/sdd_gate_seal.py` (evitando importación circular cuando `.agents/scripts/sdd_healthcheck.py` importa `sdd_gate_seal` en carga inicial).
   - Reutilizar `sanitize_markdown_normative` en `is_brownfield_mined_baseline()` y tanto `sanitize_markdown_normative` como `is_gate_signed_off(cleaned, gate_num)` en `_validate_approved_gate_doc(doc_path, gate_num)`, garantizando **cero divergencia** entre `sdd_gate_seal.py` y `sdd_gate_digest.py` (ninguna celda de tabla, viñeta de prosa con backticks ni combinación `<!--` + valla + `-->` puede aprobar `_validate_approved_gate_doc`).
   - En `sdd_gate_seal.main()`, ejecutar `repo_root = resolve_safe_repo_root(args.repo_root, _REPO_ROOT)` dentro de `try ... except ValueError` **antes** tanto de la rama `--verify` como de `--approve`, rechazando `--repo-root` cuando `cand` o `cand.parent` sea un symlink o junction (`CA-2405`).
2. **Validación previa a mutación en `seal_work_item_gates(repo_root, work_item_id=None, *, gates=(1, 2, 3), embed_inline=False, strict_dual_layer=False) -> dict[str, str]`**:
   - Validar `repo_root = resolve_safe_repo_root(repo_root, _REPO_ROOT)` (y en `verify_work_item_gate_seals` devolver `(False, ...)` si falla `resolve_safe_repo_root`).
   - Dentro de `with acquire_file_lock(agents_dir / ".state.lock"):`, tras validar `_validate_approved_gate_doc(doc_path, g)` para cada `g in target_gates` y **antes** de escribir ficheros o actualizar `state_file`:
     ```python
     digest_report = build_gate_digest(
         repo_root, active_id or None, gates=target_gates, strict_dual_layer=strict_dual_layer,
         _spec_dir=(spec_dir, rel_spec), _state=state,
     )
     assert_no_digest_blockers(digest_report, gates=target_gates, ignore_codes=("TAMPERED_GATE_SEAL",))
     ```
   - `MALFORMED_GATE_SEAL` **nunca** se ignora (ni siquiera con `embed_inline=True`), garantizando que etiquetas `<!-- sdd:gate-seal ...` corruptas en mitad de línea o multilínea no sobrevivan en disco ni rompan `verify_work_item_gate_seals`.
   - Si `not embed_inline` pero `doc_path` ya contenía un sello inline válido (`extract_inline_gate_seal(raw_text, g) not in (None, "INVALID")`) con digest distinto al recién calculado, se actualiza también esa línea `_SEAL_LINE_RE` existente para mantener sincronía 1:1 entre `state_seal` e `inline_seal` tras re-sellar.
3. **Emisión visual coherente post-sellado en `sdd_gate_seal.main()` (`./sdd approve-gate`)**:
   - Añade flags `--no-digest`, `--strict-dual-layer` y `--digest-format {text,markdown,json}` (default `"text"`).
   - Tras completar `seals = seal_work_item_gates(repo_root, work_item_id=args.work_item, embed_inline=args.embed_inline, strict_dual_layer=args.strict_dual_layer)`, cuando `not args.no_digest`:
     - Construye `post_report = build_gate_digest(repo_root, None, strict_dual_layer=args.strict_dual_layer)` leyendo directamente el estado activo recién sellado en `.agents/active_work_item.json` (Precedencia #3, evitando re-entrar en `_resolve_work_item_spec_dir` con prefijos `--work-item`).
     - Si `args.digest_format == "json"`, emite un único objeto JSON válido en `stdout` (`payload = post_report.to_dict(); payload["sealed_gates"] = seals; print(json.dumps(payload, indent=2, ensure_ascii=False))`); si `args.digest_format in ("text", "markdown")`, imprime `render_gate_digest(post_report, args.digest_format)` seguido de `[OK] Sealed gates for active work item: {json.dumps(seals)}`.

---

## 5. Actualización Normativa Quirúrgica (`RF-2407`, `CTX-AGENTS-24`)

1. **`.agents/rules/01-sdd-lifecycle.md` (`19L -> 20L`, `1,576 B -> <= 1,926 B`, delta `<= +350 B`, `0` cambios en `CORE_AGENT_FILES`)**:
   - Añadir nota concisa al final de `§1`:
     `> **Decision Digest (Gates 1–3):** Usar \`./sdd gate-digest\` para auditar \`§0\`/\`En Sencillo\`, contratos, *write-set* y riesgos antes o después de firmar; \`./sdd approve-gate\` muestra el digest y bloquea *fail-closed* ante cualquier \`BLOCKER\`.`
2. **`specs/SDD_FRAMEWORK.md` (`§4 Gate 3 — Transición a Sesión B`)**:
   - Documentar `./sdd gate-digest` como ficha ejecutiva anti-fatiga previa a la firma humana y su validación automática *fail-closed* integrada en `./sdd approve-gate`.

---

## 6. Diseño Visual (`SCR-###` & Design System)
- **Estado Sub-Gate 2V**: `N/A` *(Herramienta CLI y motor Python stdlib sin pantallas `SCR-###`)*.

---

## 7. Pruebas Offline y Matriz de Trazabilidad 1:1 (`tests/test_sdd_gate_digest.py <= 475L`)

### 7.1. Casos de Prueba Unitarios e Integración CLI (100 % Offline)
1. `test_ca2401_dual_layer_digest_formats_gate_filter_and_pure_readonly`:
   - Semilla `FEAT-020` con doble capa completa (`§0` + tabla EARS con `En Sencillo` + `AMB-001` `Resolved` + escenarios BDD en encabezado y bloque ```` ```gherkin ````), `02-tech-spec.md` (`Sub-Gate 2V: N/A`, fronteras productoras, contratos y `Zero Zombie Code`), `03-tasks.md` (2 olas, `Write-Set` gobernado en `specs/STACK.md`). Verifica salidas `json` (incluyendo claves `blockers: []`, `warnings`, `blocker_count`, `warning_count`), `text` y `markdown`, filtrado `--gate 1..3`, transición `PENDING_SIGNATURES -> READY_TO_SEAL` e inmutabilidad byte a byte del workspace (`RN-2401`).
2. `test_ca2402_backward_compat_legacy_spec_bug_hotfix_and_brownfield_baseline`:
   - Verifica: (a) spec legacy pre-`v1.6.1` y sign-offs históricos estilo `- **Gate N Sign-off:**` (`LEGACY_SINGLE_LAYER_SPEC` `INFO`, código `0` por defecto y `BLOCKER` con código `1` bajo `--strict-dual-layer`); (b) expedientes `BUG-005` y `HOTFIX-002` con `01-bug-report.md`, `02-fix-spec.md` (`Causa Raíz` / `Diseño del Fix`) y `03-tasks.md` usando `- **Agente asignado:**`, `- **Dependencias:**`, `- **ALLOWED_FILES:**`; y (c) baseline `Origin: brownfield-mined` con `target_gates == (1, 2)`, `gate_3.exempt_brownfield is True` y `overall_readiness == "EXEMPT"` al consultar `--gate 3`.
3. `test_ca2403_approve_gate_blocks_fail_closed_without_mutation_on_all_blockers`:
   - Verifica que `./sdd approve-gate` (con y sin `--no-digest`) devuelve código `1` sin mutar `.agents/active_work_item.json` ni Markdown ante: (a) `OPEN_AMBIGUITIES` (`AMB-001` `Open`), (b) `UNAPPROVED_VISUAL_GATE` (`SCR-001` con checkbox visual sin marcar o plantilla sin editar), (c) `DAG_VALIDATION_ERROR` (colisión intra-ola o ruta con `../`), (d) `OWNERSHIP_MAP_INVALID` (globs solapados entre zonas), (e) `LEGACY_READONLY_TARGET` (incluyendo directorio/glob amplio `app/**` que intersecta `app/legacy/**` o zona `legacy-readonly` bajo `docs/`/`scripts/`), y (f) `MALFORMED_GATE_SEAL` inline incluso con `--embed-inline`, mientras tareas en `tests/` o `tests/**` no bloquean el sellado.
4. `test_ca2404_approve_gate_renders_digest_supports_no_digest_json_and_reseal`:
   - Verifica sellado inicial con emisión automática del *Decision Digest* (en `text` y JSON válido único con `--digest-format json`, incluso pasando un prefijo `--work-item FEAT-020` con otra carpeta `FEAT-020-other` en `specs/`), supresión visual con `--no-digest`, detección de `TAMPERED_GATE_SEAL` tras marcar una tarea completada en `03-tasks.md`, y re-sellado exitoso sin deadlock al volver a ejecutar `./sdd approve-gate`.
5. `test_ca2405_single_pass_anti_spoofing_directory_prefixes_and_symlink_rejection`:
   - Verifica que comentarios HTML combinados con vallas (`<!--` + triple backtick + `-->`), viñetas de prosa con backticks iniciales sin etiqueta de metadato y celdas de tabla no engañan al parser; que objetivos de directorio como `scripts/` o `.agents/` emiten `HARNESS_OR_PROTECTED_TARGET`; y que `--repo-root` symlink, `spec_dir` symlink o un symlink roto dentro de `spec_dir` fallan *fail-closed* con código `1` sin afectar directorios temporales estándar de `tempfile.TemporaryDirectory()`.
6. `test_ca2406_slas_static_and_active_token_budget_modularity_and_sdd_sync`:
   - Cronometra `build_gate_digest` (`< 500 ms`, `PERF-DIGEST-24`), verifica total activo de `.agents/` `< 100,000 B` (`< 25,000` tokens) + tamaño estático de `.agents/rules/01-sdd-lifecycle.md <= 2,076 B` (delta `<= +500 B` sobre `1,576 B`), `OVER_500 == 0` en todos los `.py`, y sincronización limpia mediante `sdd_sync.pull_from_template`.

### 7.2. Matriz de Trazabilidad 1:1 (`01-spec.md` $\leftrightarrow$ `02-tech-spec.md`)

| Requisito / Regla / SLA (`01-spec.md`) | Diseño Técnico (`02-tech-spec.md`) | Verificación Automatizada |
| :--- | :--- | :--- |
| `RF-2401`, `RN-2401`, `CA-2401` | `§2.1`, `§2.2` (`build_gate_digest`, `render_gate_digest`, `to_dict`) y `§4.1` (`sdd_cli.py`) | `test_ca2401_dual_layer_digest_formats_gate_filter_and_pure_readonly` |
| `RF-2402`, `AMB-001`, `CA-2402` | `§3.2` (`Gate1Digest`: `§0`, `En Sencillo`, `AMB-###`, `BDD` incl. `gherkin`, fallbacks) y `§3.5` | `test_ca2402_backward_compat_legacy_spec_bug_hotfix_and_brownfield_baseline` |
| `RF-2403`, `RN-2404`, `CA-2401`, `CA-2402` | `§3.3` (`Gate2Digest` + `Sub-Gate 2V` 4 pasos) y `§3.4` (`sdd_dag.py` BUG/HOTFIX + `WriteSetEntry` con `_paths_overlap` y `_matches_prefix`) | `test_ca2401_...`, `test_ca2402_...` & `test_ca2403_...` |
| `RF-2404`, `RN-2402`, `AMB-002`, `CA-2403` | `§2.2` (`assert_no_digest_blockers`), `§3.4` (`detect_zone_overlaps`), `§3.5` y `§4.2` (`seal_work_item_gates`) | `test_ca2403_approve_gate_blocks_fail_closed_without_mutation_on_all_blockers` |
| `RF-2405`, `RF-2406`, `CA-2404` | `§4.1` (`--strict-dual-layer`) y `§4.2` (`--no-digest`, `--digest-format`, post-render desde estado activo y re-sellado) | `test_ca2402_...`, `test_ca2403_...` & `test_ca2404_...` |
| `RF-2407`, `RN-2403`, `RN-2405`, `PERF-DIGEST-24`, `CTX-AGENTS-24`, `MOD-PY-24`, `CA-2405`, `CA-2406` | `§1.1`, `§2.2` (`resolve_safe_repo_root` POSIX-safe), `§3.1`, `§5` y `§7.1` | `test_ca2405_...`, `test_ca2406_...` & `./sdd ci-verify --mode framework` |

---

## 8. Aprobación Formal Gate 2 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Sin esta aprobación y la de Gate 3 queda bloqueada toda edición de código/tests por `sdd_code_gate_guard.py`):
- [x] **Gate 2 Approved (Human Sign-off):** La arquitectura modular (`scripts/sdd_gate_digest.py <= 475L` + integración `<= 40L` en `scripts/sdd_gate_seal.py` + `scripts/sdd_dag.py` + `scripts/sdd_cli.py`), los contratos tipados, la sanitización anti-spoofing de una sola pasada, las reglas de clasificación de riesgos *fail-closed* sin deadlock de re-sellado, el presupuesto `< 25k` tokens (`<= +350 B` estáticos en `.agents/`) y el plan de pruebas offline han sido revisados y validados *(Autorizado por el Stakeholder Humano el `2026-12-27` — "Aprobado")*.
- **Gate 2 Visual Sign-off (Human)**: `N/A` *(sin pantallas `SCR-###`)*.

<!-- sdd:gate-seal gate=2 sha256=4dbfd87bfe0bc174e2e913f3db9437bf5b785859c5a9de30aaaab8d8475b41c6 -->
