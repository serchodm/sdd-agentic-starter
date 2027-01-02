# Catálogo de Entidades y Modelos de Datos

## 1. Modelos Inmutables del Framework (`FWK-001`, `FWK-002` & `FWK-003`)

| Entidad / Modelo | Capa / Módulo | Propósito | Campos Clave | Relaciones / Restricciones |
| :--- | :--- | :--- | :--- | :--- |
| `StackConfig` | `scripts/sdd_pack_registry.py` (`@dataclass(frozen=True)`) | Configuración estructurada extraída del bloque `yaml sdd:stack-config` de `specs/STACK.md`. | `stack_approved: bool` (con alias `@property gate00_approved`), `preset: str`, `packs: tuple[str, ...]`, `uiux: dict[str, Any] \| None` | `preset` validado contra `DEFAULT_VALID_PRESETS`; soporte dual-accept `stack_approved`/`gate00_approved` (`FWK-004`); `uiux` validado por `_validate_uiux_config()` (`FWK-002`). |
| `PackActivation` | `scripts/sdd_pack_registry.py` (`@dataclass(frozen=True)`) | Registro de activación de un pack resuelto indicando su origen. | `name: str`, `pack_id: str`, `source: Literal["stack-config", "manual"]` | Deduplicado por `dir_name`; `"manual"` para `--packs` CLI. |
| `PackManifest` | `scripts/sdd_pack_registry.py` (`@dataclass(frozen=True)`) | Manifiesto validado de un pack cargado desde `.sdd/catalog/packs/<pack>/pack.json`. | `dir_name: str`, `pack_id: str`, `family: str`, `requires: tuple[str, ...]`, `description: str`, `rules`, `specialists`, `skills`, `workflows` (`tuple[str, ...]`), `targets: tuple[str, ...]`, `upstream: dict[str, Any] \| None` | `id` y `family` obligatorios no vacíos; `id` único en todo el catálogo; `targets` y `upstream` opcionales validados (`FWK-002`). |
| `ResolvedPackAssets` | `scripts/sdd_pack_registry.py` (`@dataclass(frozen=True)`) | Rutas físicas ya validadas dentro del directorio del pack listas para planificar. | `manifest: PackManifest`, `pack_dir: Path`, `agent_files: tuple[Path, ...]`, `skill_dirs: tuple[tuple[str, Path], ...]`, `rule_files: tuple[Path, ...]`, `workflow_files: tuple[Path, ...]` | Prohíbe rutas absolutas o `..`; toda skill exige `SKILL.md`; si `upstream.vendor_lock` existe, ejecuta `verify_vendor_lock()` antes de resolver. |
| `WorkspacePaths` | `scripts/sdd_agent_generator.py` (`@dataclass(frozen=True)`) | Mapa de rutas resueltas del workspace a partir de `repo_root`. | `root`, `agents_dir`, `overrides_dir`, `inbox_dir`, `pack_rules_dir`, `skills_dir`, `stack_path`, `lock_file`, `archetypes_dir`, `specialists_dir`, `packs_dir` (`pathlib.Path`) | `pack_rules_dir` apunta a `.agents/pack-rules` fuera de `.agents/rules/`. |
| `PlannedFile` | `scripts/sdd_agent_generator.py` (`@dataclass(frozen=True)`) | Unidad determinista planificada para prevalidación *fail-closed* y escritura. | `rel_path: str`, `content: bytes`, `sha256: str`, `owner: str`, `kind: Literal["agent", "skill", "rule", "workflow"]` | `rel_path` POSIX relativo al repo; `owner` es `"builder:<name>"`, `"specialists"` o `"pack:<dir_name>"`. |
| `PackDefinition` | `scripts/sdd_catalog_import.py` (`TypedDict`) | Definición tipada de cada pack integrado en `STACK_PACKS`. | `id`, `family`, `requires`, `description`, `rules`, `specialists`, `skills`, `workflows` | Mapea el catálogo importable desde `affaan-m/ecc` (sin incluir `capability-ui-design`). |
| `BuilderSpec` / `PresetSpec` | `scripts/sdd_agent_generator.py` (`TypedDict`) | Definición de builders y presets (`compact`, `granular`, `api-only`, `spa-only`). | `name`, `archetype`, `zone_paths`, `dod`, `forbidden` / `description`, `builders` | Compilados vía arquetipos o `.agents/overrides/<name>.md`. |
| `ValidationSeverity` | `scripts/sdd_tokens_validator.py` (`Enum(str)`) | Severidad de violaciones detectadas durante la validación de tokens. | `ERROR`, `WARNING`, `INFO` | `ERROR` invalida el resultado (`exit 1`); `WARNING` invalida solo si `strict=True` (`FWK-003`). |
| `TokenViolation` | `scripts/sdd_tokens_validator.py` (`@dataclass`) | Registro atómico de una discrepancia de tokens o literal de estilo prohibido. | `severity: ValidationSeverity`, `category: str`, `message: str`, `file_path: str`, `line_number: int`, `token_name: str`, `literal_value: str` | Trazabilidad por fichero y línea exacta en código fuente o specs (`FWK-003`). |
| `TokenValidationResult` | `scripts/sdd_tokens_validator.py` (`@dataclass`) | Resultado consolidado de la suite de validación de tokens de diseño. | `is_valid: bool`, `total_tokens_checked: int`, `total_sources_scanned: int`, `missing_in_master: list[str]`, `missing_in_json: list[str]`, `violations: list[TokenViolation]`, `skipped_reason: str \| None` | Serialización a JSON (`--format json`) o informe legible en texto plano (`FWK-003`). |
| `OwnershipZone` & `OwnershipMapConfig` | `scripts/sdd_ownership.py` (`@dataclass(frozen=True)`) | Zona individual de propiedad y configuración completa del bloque `yaml sdd:ownership-map` en `specs/STACK.md`. | `OwnershipZone`: `zone_id`, `owner`, `paths`, `archetype`, `dod`, `forbid_imports`, `governance` (`"governed"` \| `"legacy-readonly"`), `critical: bool = False`; `OwnershipMapConfig`: `zones`, `unowned_policy` (`"error"` \| `"warn"`), `preset` | Prohibido solapamiento de globs entre zonas; `governance` validado contra `VALID_ZONE_GOVERNANCE` (`FWK-016`); `critical` exige booleano estricto (`type(self.critical) is bool`, `FWK-023`) y excluye la zona del carril `/micro-change`; `forbid_imports` validado por AST en `verify_architecture_boundaries.py` (`FWK-006`). |
| `VerificationCommands` | `scripts/sdd_generator_tx.py` (`@dataclass(frozen=True)`) | Comandos deterministas DoD extraídos de `specs/STACK.md §2.5` (`yaml sdd:verification-commands`). | `lint`, `unit_test`, `integration_test`, `build`, `infra`, `full_suite`, `builders` (`Mapping[str, str]`) | Rechaza placeholders genéricos (`todo`, `tbd`, `test command`, `migration check`) cuando Gate S0 está aprobado (`FWK-006`). |
| `DagTask`, `DagPlan` & `InboxTicket` | `scripts/sdd_dag.py` (`@dataclass(frozen=True)`) | Nodos del grafo de tareas `03-tasks.md`, plan topológico por olas y transición atómica de tickets en `.agent-inbox/`. | `DagTask`: `task_id`, `title`, `owner`, `owners`, `block`, `mode`, `depends_on`, `status`, `dod_command`, `line_no`; `DagPlan`: `tasks`, `order`, `waves`, `adjacency`, `dependencies`; `InboxTicket`: `task_id`, `agent`, `state`, `previous_state`, `ticket_path`, `depends_on` | Estados válidos: `{"pending", "in_progress", "done", "blocked"}`; prohíbe `pending -> done` directo o iniciar tarea con dependencias no completadas (`FWK-006`). |
| `SyncPlan` | `scripts/sdd_sync.py` (`@dataclass(frozen=True)`) | Plan calculado y resultado de sincronización bidireccional entre proyecto y plantilla (incluyendo poda transaccional de rutas retiradas desde `v1.6.0` / `FWK-022`). | `direction`, `source_root`, `target_root`, `added`, `updated`, `conflicts`, `skipped`, `removed=()`, `prune_conflicts=()`, `applied`, `dry_run` | Retrocompatible (`removed` y `prune_conflicts` con default `()`); aborta con `SyncConflictError` si `conflicts` no está vacío y `force=False`; bajo `force=True`, `prune_conflicts` se enruta a `removals` sin `KeyError` sobre `payloads` (`FWK-009`, `FWK-022`). |
| `RETIRED_FRAMEWORK_PATHS` / `LEGACY_WORKFLOW_LF_HASHES` | `scripts/sdd_sync_prune.py` (constantes inmutables) | Registro histórico de rutas retiradas y sus hashes SHA-256 LF (`v1.0.0`..`v1.5.1`) para poda segura por procedencia dual en consumidores sin `.sdd-sync-state.json`. | `RETIRED_FRAMEWORK_PATHS`: `(".agents/workflows",)`; `LEGACY_WORKFLOW_LF_HASHES`: `dict[str, frozenset[str]]` (`15` rutas / `40` digests SHA-256 LF); `CONSUMER_PROTECTED_EXACT`, `CONSUMER_PROTECTED_PREFIXES`, `PROTECTED_PRUNE_TOP_DIRS` | Solo aplica cuando `direction == "pull"`; nunca poda rutas de consumidor, `squad.lock.json` (`strict=True`), `GENERATED_MARKER` ni raíces protegidas (`FWK-022`). |
| `CheckResult` & `CiVerifyReport` | `scripts/sdd_ci.py` (`@dataclass(frozen=True)`) | Resultado atómico de un check CI y reporte agregado de `sdd ci-verify`. | `CheckResult`: `name`, `status` (`PASS` \| `FAIL` \| `SKIPPED_OPT_IN` \| `SKIPPED_NO_APPLICABLE`), `detail`, `duration_ms`, `data`; `CiVerifyReport`: `mode` (`framework` \| `project`), `overall_status` (`PASS` \| `FAIL`), `checks`, `repo_root` | Valida estados permitidos en `__post_init__`; serializable vía `report_to_dict()` a JSON o `format_report_text()` (`FWK-013`). |
| `SrcCitation`, `DriftFinding` & `DriftReport` | `scripts/sdd_drift.py` (`@dataclass(frozen=True)`) | Cita de fuente `SRC-###` extraída de `FEAT-*`/`CR-*`, hallazgo determinista de deriva y reporte consolidado de `sdd drift`. | `SrcCitation`: `feature_id`, `src_id`, `rel_path`, `symbol`, `commit_sha`; `DriftFinding`: `kind`, `severity`, `feature_id`, `path`, `symbol`, `detail`; `DriftReport`: `repo_root`, `status` (`PASS` \| `FAIL`), `findings`, `governed_files`, `legacy_readonly_files`, `covered_files`, `citations_checked`, `warnings` | `kind` validado contra `VALID_FINDING_KINDS` (`UNCOVERED_FILE`, `MISSING_SOURCE_FILE`, `MISSING_SYMBOL`, `UNLINKED_CODE_DRIFT`) y `severity` contra `VALID_SEVERITIES` (`error`, `warning`) en `__post_init__` (`FWK-016`). |
| `RiceScore`, `PortfolioFeature`, `EpicSummary`, `PortfolioFinding`, `PortfolioReport` & `PortfolioError` | `scripts/sdd_portfolio.py` (`@dataclass(frozen=True)` / `ValueError`) | Contratos de priorización *RICE*/*MoSCoW*, estado de features, *rollup* por Épica `EPIC-XXX`, hallazgos de validación y reporte consolidado de `sdd portfolio`. | `RiceScore`: `reach`, `impact`, `confidence`, `effort`, `score`; `PortfolioFeature`: `feature_id`, `title`, `epic_id`, `status`, `priority`, `depends_on`, `rice`, `ready`, `blocked_by`; `EpicSummary`: `epic_id`, `title`, `status`, `priority`, `source_file`, `total_features`, `done_features`, `in_progress_features`, `blocked_features`, `progress_pct`, `feature_ids`, `ready_features`, `rice`; `PortfolioFinding`: `code`, `severity`, `detail`, `subject`; `PortfolioReport`: `repo_root`, `has_portfolio_data`, `status`, `epics`, `features`, `waves`, `critical_path`, `findings` | `PortfolioError(ValueError)` *fail-closed* ante rutas inseguras, symlinks/junctions, IDs inválidos o sintaxis YAML malformada; `effort > 0` y valores no negativos en `RiceScore`; `priority` normalizada a `Must\|Should\|Could\|Wont` (`FWK-017`). |
| `GateDigestReport`, `Gate1Digest`, `Gate2Digest`, `Gate3Digest`, `RequirementDigestItem`, `AmbiguityDigestItem`, `WriteSetEntry`, `DigestRiskFlag` & `GateDigestError` | `scripts/sdd_gate_digest.py` (`@dataclass(frozen=True)` / `ValueError`) | Modelos inmutables en modo solo lectura del *Decision Digest* de 4 dimensiones para `FEAT`, `CR`, `BUG`, `HOTFIX`, `FWK`, baselines `brownfield-mined` `(1, 2)` y expedientes `MICRO` (`WorkItemKind`). | `GateDigestReport`: `work_item_id`, `work_item_kind`, `spec_dir`, `target_gates`, `requested_gates`, `overall_readiness` (`BLOCKED` \| `PENDING_SIGNATURES` \| `READY_TO_SEAL` \| `SEALED` \| `EXEMPT`), `gate_1`, `gate_2`, `gate_3`, `risks`, `seal_status` (+ propiedades `blockers`, `warnings`, `to_dict()`); `DigestRiskFlag`: `code`, `severity` (`BLOCKER` \| `WARNING` \| `INFO`), `gate`, `detail` | Cero mutaciones en disco (`RN-2401`); en `MICRO-XXX` fija `work_item_kind="MICRO"`, `target_gates=(1, 2, 3)` y `seal_status={"micro": m_seal, "1": m_seal, "2": "EXEMPT", "3": "EXEMPT"}` (`FWK-024`, `FWK-023`). |
| `MicroChangeSpec` & `MicroChangeError` | `scripts/sdd_micro_change.py` (`@dataclass(frozen=True)` / `ValueError`) | Contrato tipado resultante de parsear y validar en una sola pasada `specs/micro/MICRO-XXX-<slug>.md`. | `micro_id` (`"MICRO-001"`), `full_id` (`"MICRO-001-slug"`), `rel_path`, `signed_off`, `has_section_zero`, `has_plain_column`, `objective`, `action_points`, `untouched_limits`, `requirements: tuple[RequirementDigestItem, ...]`, `ambiguities: tuple[AmbiguityDigestItem, ...]`, `open_ambiguities`, `bdd_scenarios_count`, `visual_gate_status`, `detected_screens`, `raw_allowed_files`, `allowed_files`, `dod_command`, `parse_errors` | `MicroChangeError(ValueError)` *fail-closed* ante symlinks/junctions, IDs/rutas inválidas o JSON de estado corrupto; exige `1..3` requisitos EARS con `En Sencillo` sin placeholders, `>= 1` escenario BDD, `1..3` `allowed_files` exactos sin globs y `dod_command` seguro (`FWK-023`). |
| `MicroFileDiffStat`, `MicroDiffAudit` & `MicroDriftState` | `scripts/sdd_micro_change.py` (`@dataclass(frozen=True)`) | Métricas por archivo, auditoría GitFlow/prospectiva del presupuesto `<= 3` archivos y `<= 80L` de diff, y estado acotado por `done_sha` para el detector de *Spec Drift*. | `MicroFileDiffStat`: `path`, `insertions`, `deletions`, `@property total_lines`; `MicroDiffAudit`: `base_ref`, `payload_files`, `unauthorized_files`, `metadata_files`, `total_insertions`, `total_deletions`, `git_error`, `@property total_changed_lines`, `@property payload_file_count`; `MicroDriftState`: `open_micro_files: frozenset[str]`, `closed_micro_shas_by_file: dict[str, tuple[str, ...]]`, `covered_by_micro: dict[str, set[str]]` | Techo duro `payload_file_count <= 3` y `total_changed_lines <= 80` excluyendo solo metadatos SDD del ciclo (`AMB-001`, `RN-2302`); `closed_micro_shas_by_file` asocia cada archivo al commit exacto `done_sha` de cierre en `specs/BACKLOG.md` (`FWK-023`). |

---

## 2. Esquemas Persistidos y Contratos JSON / YAML

### 2.1. Bloque `yaml sdd:stack-config` en `specs/STACK.md`
- Debe existir `0` o `1` bloque vallado ```` ```yaml sdd:stack-config ```` en `specs/STACK.md` (más de uno o bloque sin cerrar lanza `StackConfigError`).
- Campos: `stack_approved` (canónica, `true`/`false` estricto) o `gate00_approved` (legacy, `true`/`false` estricto; si ambas coexisten con valores contradictorios lanza `StackConfigError`), `preset` (clave en `DEFAULT_VALID_PRESETS`, por defecto `"compact"`), `packs` (lista de strings no vacíos), `uiux` (mapa opcional).
- La activación automática exige simultáneamente firma humana canónica `[x] Gate S0 Approved` (o legacy `[x] Gate 00 Approved`) en el documento y `stack_approved: true` (o `gate00_approved: true`). Si hay firma humana sin bloque `sdd:stack-config` → `StackConfigError`.

#### 2.1.1. Esquema Estricto de `uiux` en `sdd:stack-config` (`FWK-002`)
Cuando `uiux` está presente (si es `None` o se omite sigue siendo válido):
- **Claves permitidas (`_UIUX_ALLOWED_KEYS`):** `{"enabled", "provider", "version", "hifi_format", "brand_constraints"}`. Cualquier clave desconocida lanza `StackConfigError`.
- **`enabled` (`bool`, obligatorio):** booleano estricto (`true`/`false`). Si `enabled is True` con `preset == "api-only"` → `StackConfigError`.
- **`provider` (`str`, opcional):** string no vacío; cuando `enabled is True`, debe valer `"ui-ux-pro-max"`.
- **`version` (`str`, opcional):** string no vacío (en plantilla base `"2.15.0"`).
- **`hifi_format` (`str`, opcional):** perteneciente a `{"html", "figma", "html+figma"}`.
- **`brand_constraints` (`str | None`, opcional):** `null` (`None`) o ruta relativa segura sin prefijos absolutos POSIX/Windows, unidad de disco ni `..` / `.`.
- **Coherencia con `packs` (`resolve_active_packs`):** cuando `effective_gate00_approved` es `True`, `uiux.enabled is True` debe coincidir exactamente con la presencia de `capability-ui-design` (`capability:ui-design`) en `packs`; cualquier discordancia lanza `StackConfigError`.

### 2.2. `.agents/squad.lock.json` (`schema_version: 2`)
| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `schema_version` | `int` (`2`) | Versión del esquema de bloqueo y trazabilidad por fichero. |
| `timestamp` | `str` (ISO-8601 UTC) | Marca temporal de generación; desacoplada del hash determinista (`content_digest`) y conservada sin reescribir si no hay cambios. |
| `content_digest` | `str` (SHA-256 hex, 64 chars) | Resumen determinista calculado sobre toda la configuración y hashes de ficheros gestionados (incluyendo `core_agents`), excluyendo `timestamp` (`FWK-006`). |
| `stack_approved` | `bool` | Estado efectivo de Gate S0 (`has_human_signoff and config.stack_approved`). |
| `gate00_approved` | `bool` | Alias retrocompatible para lectores v2 existentes (`== stack_approved`). |
| `preset` | `str` | Preset efectivo aplicado (`compact`, `granular`, `api-only`, `spa-only`). |
| `tech_stack` | `str` | Etiqueta de stack (`"Multi-Stack"` por defecto). |
| `core_agents` | `list[str]` | Lista ordenada de los 6 agentes core (`architect`, `devops`, `documentator`, `functional-analyst`, `orchestrator`, `qa-tester`), cuyos ficheros también se verifican en `files` con `"owner": "core"` (`FWK-006`). |
| `builders` | `list[str]` | Builders materializados según el preset activo. |
| `specialists` | `list[str]` | Especialistas universales activos por defecto desde `.sdd/catalog/specialists/` (`["security-reviewer"]` en starter base; los 19 opt-in residen en `.sdd/catalog/specialists-optin/`). |
| `active_packs` | `list[object]` | Lista de `{ "name": str, "id": str, "source": "stack-config" \| "manual" }`. |
| `files` | `dict[str, object]` | Diccionario por ruta POSIX relativa con `{ "sha256": str, "owner": str, "kind": "agent" \| "skill" \| "rule" \| "workflow" }`. |

### 2.3. Cabecera de Procedencia `GENERATED` y Jerarquía de Errores
- **Cabecera Markdown:** `<!-- GENERATED by sdd_agent_generator (<owner>). Do not edit directly. -->` (insertada justo tras el cierre `---` del YAML frontmatter si existe; en línea 1 si no tiene frontmatter; omitida en ficheros no Markdown como `.py`).
- **Excepciones (`SddGeneratorError`, código de salida CLI `1`):** `StackConfigError`, `InvalidManifestError`, `PackDependencyError`, `CollisionError`, `ManualModificationConflictError`.
- **Integridad de Vendor (`scripts/sdd_vendor_update.py`):** `VendorIntegrityError` (convertida en `InvalidManifestError` durante `sdd_pack_registry.resolve_pack_assets()`).

### 2.4. Esquema Extendido de `pack.json` (`targets` y `upstream`, `FWK-002`)
Además de `id`, `family`, `requires`, `description`, `rules`, `specialists`, `skills` y `workflows`:

| Campo | Tipo | Obligatoriedad | Validación / Contrato |
| :--- | :--- | :--- | :--- |
| `targets` | `list[str]` | Opcional | Si se declara, debe ser lista de strings no vacíos (p. ej. `["web"]` en `capability-ui-design`). |
| `upstream` | `dict[str, Any]` | Opcional | Objeto JSON con procedencia externa (`repo`, `package`, `license`, `version`, `copyright`, `vendor_lock`). Si incluye `vendor_lock`, debe ser string relativo seguro no vacío verificado contra traversal y symlinks. |

### 2.5. Manifiesto `VENDOR.lock.json` (`schema_version: 1`, `FWK-002`)
Ubicado en `.sdd/catalog/packs/capability-ui-design/vendor/ui-ux-pro-max/VENDOR.lock.json`:

| Campo | Tipo | Descripción / Reglas `verify_vendor_lock()` |
| :--- | :--- | :--- |
| `schema_version` | `int` (`1`) | Versión estricta del esquema del lock de vendorización (`type(...) is int` y valor `1`). |
| `package` | `str` | Paquete npm upstream fijado (`"ui-ux-pro-max-cli"`). |
| `version` | `str` | Versión semver no vacía fijada y aprobada (`"2.15.0"`). |
| `license` | `str` | Identificador SPDX de licencia (`"MIT"`). |
| `upstream_repo` | `str` | Repositorio fuente (`"nextlevelbuilder/ui-ux-pro-max-skill"`). |
| `updated_at` | `str` | Marca temporal ISO-8601 UTC de generación del lock. |
| `vendor_subdir` | `str` | Subruta relativa del proveedor (`"vendor/ui-ux-pro-max"`). |
| `files` | `dict[str, {"sha256": str, "bytes": int}]` | Mapa no vacío (`46` entradas en `2.15.0`: `LICENSE` + `45` ficheros runtime). Toda clave debe ser ruta relativa POSIX segura (sin `/`, `\`, `..`, unidad ni `VENDOR.lock.json`), coincidir 1:1 con disco (ignorando `__pycache__/` y `*.pyc`, rechazando symlinks) en tamaño exacto `bytes` y digest `sha256` (64 hex). |

### 2.6. Esquema Normativo de `docs/design-system/` (Proyectos con UI Activa, `FWK-002`)
> **Nota:** El repositorio starter vacío **no** incluye `docs/design-system/`. Esta estructura nace en el proyecto usuario durante la feature fundacional `Design System Foundation`.

| Artefacto | Propósito | Campos / Secciones Normativas |
| :--- | :--- | :--- |
| `docs/design-system/MASTER.md` | Fuente normativa visual global (neutra de idioma) | Cabecera YAML (`design_system_version`, `owner_feature`, `provider`, `hifi_format`, `brand_constraints`), paleta semántica con ratios WCAG, tipografía, espaciado, radios, sombras, motion, breakpoints, componentes y antipatrones. Prohibido `--force` sobre `MASTER.md` existente. |
| `docs/design-system/design-tokens.json` | Tokens estructurados sincronizados 1:1 con `MASTER.md` | Claves raíz obligatorias: `version`, `meta` (`owner_feature`, `provider`, `hifi_format`, `brand_constraints`), `colors`, `typography`, `spacing`, `radii`, `shadows`, `motion`, `breakpoints`. |
| `docs/design-system/CHANGELOG.md` | Historial semver trazado a `FEAT-XXX` / `CR-XXX` | `MAJOR` (`X.0.0`, incompatible, lista obligatoria de `SCR-###` afectados), `MINOR` (`0.X.0`, adiciones retrocompatibles), `PATCH` (`0.0.X`, ajuste de valor sin ruptura). |
| `docs/design-system/pages/SCR-XXX.md` | Overrides específicos por pantalla (`SCR-XXX`) | Cabecera (`screen_id`, `owner_feature`, `design_system: MASTER@<rango>`), referencia exclusiva a tokens de `design-tokens.json` (cero literales `#hex`/`px` sin token). |

### 2.7. Estructura Canónica DTCG de `design-tokens.json` y Convención de Escape (`FWK-003`)

El validador `scripts/sdd_tokens_validator.py` valida la jerarquía normalizada de tokens basada en el estándar W3C DTCG (*Design Tokens Community Group*):

```json
{
  "$schema": "https://design-tokens.github.io/community-group/format/",
  "version": "1.0.0",
  "color": {
    "brand": {
      "primary": { "value": "#2563eb", "type": "color", "description": "Color principal de marca" },
      "secondary": { "value": "#475569", "type": "color" }
    },
    "feedback": {
      "error": { "value": "#dc2626", "type": "color" },
      "success": { "value": "#16a34a", "type": "color" },
      "warning": { "value": "#f59e0b", "type": "color" }
    },
    "background": {
      "default": { "value": "#ffffff", "type": "color" },
      "subtle": { "value": "#f8fafc", "type": "color" }
    },
    "text": {
      "primary": { "value": "#0f172a", "type": "color" },
      "muted": { "value": "#64748b", "type": "color" }
    }
  },
  "typography": {
    "fontFamily": {
      "base": { "value": "Inter, sans-serif", "type": "fontFamily" },
      "heading": { "value": "Inter, sans-serif", "type": "fontFamily" }
    },
    "fontSize": {
      "sm": { "value": "0.875rem", "type": "dimension" },
      "base": { "value": "1rem", "type": "dimension" },
      "lg": { "value": "1.125rem", "type": "dimension" },
      "xl": { "value": "1.25rem", "type": "dimension" }
    }
  },
  "spacing": {
    "1": { "value": "0.25rem", "type": "dimension" },
    "2": { "value": "0.5rem", "type": "dimension" },
    "4": { "value": "1rem", "type": "dimension" },
    "6": { "value": "1.5rem", "type": "dimension" },
    "8": { "value": "2rem", "type": "dimension" }
  }
}
```

- **Aplanamiento a Dot-Notation**: Las hojas del árbol que contienen `value` o `$value` se aplanan a notación de puntos (p. ej. `color.brand.primary` con valor `#2563eb`, `spacing.4` con `1rem`). Los metadatos (`$schema`, `version`, `meta`) son excluidos automáticamente del aplanamiento.
- **Convención de Escape de Literales en Ficheros Fuente**: Cuando sea estrictamente necesario emplear un literal de estilo sin token (casos de borde o estilos de depuración aislados), se admiten comentarios de escape en la misma línea:
  - En TypeScript / TSX / JavaScript / JSX: `// sdd-token-ignore`
  - En CSS / SCSS / SASS / Less / HTML / Vue / Svelte: `/* sdd-token-ignore */`
  El escáner `--check-sources` ignora cualquier línea que contenga estos marcadores, evitando falsos positivos sin relajar las restricciones globales.

### 2.8. Contratos JSON de Concurrencia Multi-Worktree y Sincronización (`FWK-008` & `FWK-009`)
- **`.agents/worktree_states/<wt_id>.json` (`scripts/sdd_git_state.py`):** Estado activo aislado por worktree (`work_item_id`, `branch`, `gate`, `spec_dir`, `worktree_path`, `backend_port`, `frontend_port`, `updated_at`), evitando colisiones sobre el singleton global `.agents/active_work_item.json`.
- **`.agents/worktree_states/ports_registry.json` (`scripts/sdd_git_worktree.py`):** Mapa `{ "<wt_slug>": { "backend_port": int, "frontend_port": int } }` protegido por `.ports.lock` y verificado con bind TCP real en `127.0.0.1`, `0.0.0.0` y `::1` dentro de los rangos `8000..8899` (backend) y `3000..3899` (frontend).
- **`.agents/.sdd-sync-state.json` (`scripts/sdd_sync.py`):** Instantánea base `{ "schema_version": 1, "direction": "pull" | "push", "files": { "<rel_posix_path>": "<sha256>" } }` usada para detectar divergencias locales frente al último estado sincronizado antes de sobrescribir.
- **`gate_seals`, `enforce_gate_seals` y propagación de aprobación en `.agents/active_work_item.json` (`scripts/sdd_gate_seal.py`, `FWK-010` & `FWK-021`):** Mapa `{ "1": "sha256:<64hex>", "2": "sha256:<64hex>", "3": "sha256:<64hex>" }` y flag `enforce_gate_seals: true` (complementados opcionalmente por comentarios inline `<!-- sdd:gate-seal gate=<1|2|3> sha256=<64hex> -->` en `01-*`, `02-*` y `03-tasks.md`). Al sellar cada Gate `g` validado, `seal_work_item_gates()` activa `gate_{g}_approved: true` (y `gates[str(g)] = true` si existe) bajo `.agents/.state.lock` + `atomic_write_text`, y solo cuando la triada `(1, 2, 3)` está sellada y aprobada promueve `approved_by_human: true` y `status` (`None | "" | "IDLE" | "PENDING_APPROVAL"` -> `"IN_PROGRESS"`, incluido `git.status`), replicando los campos en `<common_root>/.agents/worktree_states/<wt_id>.json` (en worktrees enlazados) y sincronizando `.agents/ACTIVE_STATE.md`.
- **`DagTask.target_paths` (`scripts/sdd_dag.py`, `FWK-010`):** Tupla inmutable `tuple[str, ...]` con las rutas o globs normalizados extraídos de `- *Archivos exactos*:`, `- *Target paths*:`, `- *Files*:` o `- *Write-set*:` en `03-tasks.md` para detección de colisiones de escritura por ola paralela (`DagWriteSetCollisionError`).
- **Marcador `Origin: brownfield-mined` (`scripts/sdd_gate_seal.py` & `.agents/scripts/sdd_healthcheck.py`, `FWK-016` & `FWK-021`):** Metadato estructurado `^(?:[-*]\s+)?(?:\*\*)?(?:Origin|Origen)(?:\*\*)?\s*:\s*`?brownfield-mined`?\s*$` en `specs/features/FEAT-XXX-*/01-spec.md` (evaluado tras `strip_non_normative_markdown`, ignorando comentarios HTML y bloques vallados). Exime `03-tasks.md` únicamente si `01-spec.md` y `02-tech-spec.md` contienen contenido sustantivo y `[x] Gate 1 Approved` + `[x] Gate 2 Approved` reales, sellando únicamente los Gates `(1, 2)` en `active_work_item.json` sin activar `gate_3_approved`, `approved_by_human` ni `status: "IN_PROGRESS"`.

### 2.9. Esquema `yaml sdd:epic` (`specs/epics/EPIC-XXX-<slug>.md`) y Columnas Opcionales de `BACKLOG.md` (`FWK-017`)
Definido por `specs/templates/09-epic-roadmap.template.md` (`38L`, `0` bytes en `.agents/`) y validado offline sin PyYAML por `scripts/sdd_portfolio.py` (`476L`):
- **Bloque vallado ```` ```yaml sdd:epic ````:**
  - `epic_id` (`^EPIC-\d{3,4}$`), `title` (`str`), `status` (`Draft` | `Active` | `Completed` | `On Hold`), `priority` (*MoSCoW*: `Must` | `Should` | `Could` | `Wont`, case-insensitive normalizado; por defecto `Should`), `rice` opcional (`{ reach, impact, confidence, effort }` con `effort > 0` y valores no negativos; `score = (reach * impact * confidence) / effort`) y `features` (lista de `{ id: "FEAT-XXX", title, priority, status, depends_on: [...], rice? }`).
- **Fusión con `specs/BACKLOG.md`:** `BACKLOG.md` es fuente de verdad para el `status` de cada `FEAT-XXX` listado y admite columnas opcionales `Épica`/`Epic`, `Prioridad`/`Priority`/`MoSCoW`, `Depende de`/`Depends on`/`Depends_on` y `RICE` (`reach/impact/confidence/effort` o pares `clave=valor`). Si una feature figura como `In Progress`, `In Review` o `Done` en `EPIC-*.md` sin existir en `BACKLOG.md`, se emite `ORPHAN_FEATURE_REF`.
- **Códigos de `PortfolioFinding` (`severity` en `{"error", "warning"}`):** `CYCLE_DETECTED` (`error`), `UNKNOWN_DEPENDENCY` (`error`), `INVALID_PRIORITY` (`error`), `INVALID_RICE` (`error`), `DUPLICATE_EPIC` (`error`), `DUPLICATE_FEATURE_EPIC` (`error`), `ORPHAN_FEATURE_REF` (`warning`), `PRIORITY_INVERSION` (`warning` cuando `Must` depende de `Could` o `Wont`).
- **Salida JSON (`--format json`):** Serializa `PortfolioReport` añadiendo `rice_score` calculado en cada elemento de `features`.

### 2.10. Esquema `yaml sdd:micro-change` (`specs/micro/MICRO-XXX-<slug>.md`), `OwnershipZone.critical` y Estado `Micro-Gate` (`FWK-023`)
Definido por `specs/templates/10-micro-change.template.md` (`79L`, `0` bytes en `.agents/`) y validado offline sin PyYAML por `scripts/sdd_micro_change.py` (`477L`):
- **Bloque vallado ```` ```yaml sdd:micro-change ```` (con fallback normativo por viñetas `ALLOWED_FILES` / `DoD`):**
  - Debe existir `0` o `1` bloque vallado cerrado `yaml sdd:micro-change` fuera de comentarios HTML; únicamente se admiten las claves `{"allowed_files", "dod_command"}` (claves desconocidas, bloque sin cerrar o bloques duplicados generan `MICRO_SPEC_PARSE_ERROR`).
  - `allowed_files` (`list[str]`, `1..3` rutas POSIX exactas relativas a `repo_root`): prohíbe comodines (`*`, `?`, `[`, `]`, `{`, `}`), placeholders `<...>` / `[...]`, rutas absolutas POSIX/Windows, escapes `..`, duplicados, directorios y symlinks/junctions (`MICRO_ALLOWED_FILES_INVALID`, `RN-2301`).
  - `dod_command` (`str` no vacío): sin placeholders y validado por `split_safe_chained_command` (`MICRO_DOD_INVALID`, `RN-2304`).
- **Atributo `critical: bool = False` en `yaml sdd:ownership-map` (`scripts/sdd_ownership.py`, `495L`):**
  - Clave opcional por zona en `_ZONE_KEYS`; exige booleano estricto (`true`/`false`, `type(self.critical) is bool`, lanzando `OwnershipError` ante strings u otros tipos). Toda zona con `critical: true` (al igual que `governance: legacy-readonly`, rutas del arnés/infra/contenedores, migraciones DDL/SQL/schemas y rutas con tokens en `SENSITIVE_MICRO_TOKENS`) queda bloqueada *fail-closed* para `MICRO-XXX` (`MICRO_CRITICAL_ZONE_FORBIDDEN`, `RN-2303`).
- **Extensión de `.agents/active_work_item.json` y Sello `gate=micro` (`scripts/sdd_cli.py` & `scripts/sdd_gate_seal.py`):**
  - `./sdd work-item set MICRO-XXX`: persiste `active_work_item_id: "MICRO-XXX-<slug>"` (stem sin `.md`), `spec_dir: "specs/micro/MICRO-XXX-<slug>.md"` (ruta POSIX al fichero regular), `status: "PENDING_APPROVAL"`, `gate_1..3_approved: false`, `micro_gate_approved: false`, `approved_by_human: false`, `enforce_gate_seals: true`, `gate_seals: {}` (rechazando expedientes `MICRO-XXX` ya marcados `Done` en `specs/BACKLOG.md`).
  - `./sdd approve-gate [--embed-inline]`: tras verificar `[x] Micro-Gate Approved` en una sola pasada y `0` bloqueadores en `GateDigestReport` (`work_item_kind="MICRO"`), persiste `gate_seals: {"micro": "sha256:<64hex>"}` (e incrusta `<!-- sdd:gate-seal gate=micro sha256=<64hex> -->` con `--embed-inline`), activando `micro_gate_approved: true`, `approved_by_human: true` y `status: "IN_PROGRESS"` (manteniendo `gate_1..3_approved: false`) y exigiendo `must_enforce = True` incondicional en `verify_work_item_gate_seals`.
  - `./sdd work-item clear` (o `./sdd work-item set IDLE`): resetea atómicamente `.agents/active_work_item.json`, `worktree_states/<wt_id>.json` y `.agents/ACTIVE_STATE.md` a `IDLE` (`active_work_item_id: null`, `spec_dir: null`, `micro_gate_approved: false`, `approved_by_human: false`, `gate_seals: {}`) bajo `.state.lock`.

---

## 3. Entidades de Negocio de la Aplicación *(Pendiente de Gate 00)*

| Entidad / Tabla | Capa | Propósito | Campos Clave | Relaciones |
| :--- | :--- | :--- | :--- | :--- |
| *(Inicialmente vacío hasta aprobación de `specs/STACK.md`)* | - | - | - | - |
