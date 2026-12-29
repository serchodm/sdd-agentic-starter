# Plan de Tareas (DAG): `FWK-024` Decision Digest Anti-Fatiga (`./sdd gate-digest` Integrado en `sdd approve-gate`) (`v1.7.0`)

- **ID del Expediente**: `FWK-024-gate-digest`
- **RFC Asociado**: [`RFC-013`](../../rfcs/RFC-013-frictionless-adoption-and-gate-digest.md) (`Aceptado`)
- **Estado**: `Approved` *(Gate 3 Approved por Stakeholder Humano)*
- **Orquestador Principal**: `@orchestrator`
- **Agentes Especialistas Asignados**: [`@back-engineer`, `@architect`, `@qa-tester`, `@documentator`]
- **Especificaciones de Referencia**:
  - Funcional (Qué): [`01-spec.md`](01-spec.md) (`Gate 1 Approved`)
  - Técnica (Cómo): [`02-tech-spec.md`](02-tech-spec.md) (`Gate 2 Approved`, `Sub-Gate 2V: N/A`)
- **Estrategia Operativa de Ejecución (Sesión B Limpia — `/swarm-continue` o `/continue`)**:
  - **Cierre de Sesión A y Sellado Pre-Gate 4 (`@orchestrator`, `FWK-021`)**: Tras recibir la firma humana explícita de **Gate 3**, `@orchestrator` marca `[x] Gate 3 Approved` en este documento y en `.sdd/framework/BACKLOG.md`, ejecuta `uv run python scripts/sdd_cli.py approve-gate --embed-inline` (persistiendo sellos SHA-256 de Gates 1..3 y transicionando `.agents/active_work_item.json` a `IN_PROGRESS` con `approved_by_human: true`) y deja `.agents/ACTIVE_STATE.md` preparado para abrir una **Sesión B limpia** invocando `/swarm-continue` o `/continue`.
  - **Oleada 1 (`Bloque A`, 2 workers paralelos con `Write-Set` 100 % disjunto)**: Motor `scripts/sdd_gate_digest.py` + integración `sdd_gate_seal.py` / `sdd_cli.py` / `sdd_dag.py` (`T-01`, `@back-engineer`) en paralelo con la actualización quirúrgica `<= +350 B` en `.agents/rules/01-sdd-lifecycle.md` + `specs/SDD_FRAMEWORK.md` (`T-02`, `@architect`).
  - **Oleadas 2 y 3 (`Bloque B`, QA Gate 4)**: Suite unitaria 100 % offline `tests/test_sdd_gate_digest.py` (`<= 475L`) (`T-03`, `@qa-tester`) seguida de verificación integral Capa 1 (`./sdd ci-verify --mode framework`), dogfooding `./sdd gate-digest --work-item FWK-024`, las 4 auditorías QA y `/santa-loop` en frontera `GATE_4` (`T-04`, `@qa-tester`).
  - **Oleada 4 (`Bloque C`, Gate 5 `/gate5`)**: Documentación viva bilingüe 0DD (`README.md`, `docs/es/`, `docs/en/`, `docs/knowledge/`, `TRACEABILITY-MATRIX.md`), `/santa-loop` en frontera `GATE_5`, cierre `Done` en `.sdd/framework/BACKLOG.md`, reseteo a `IDLE` y `git push origin feat/fwk-024-gate-digest` (`T-05`, `@documentator`).

---

## 🗺️ Mapa Visual del Grafo DAG (3 Bloques · 4 Oleadas · 5 Tareas)

```mermaid
flowchart TD
    subgraph Block_A ["Bloque A: Motor Gate Digest, CLI/Seal & Normativa [PARALLEL]"]
        T01["T-01 (@back-engineer): sdd_gate_digest.py + sdd_gate_seal.py + sdd_cli.py + sdd_dag.py"]
        T02["T-02 (@architect): 01-sdd-lifecycle.md (<= +350B) + SDD_FRAMEWORK.md"]
    end

    subgraph Block_B ["Bloque B: Suite Offline & Certificación Gate 4 [SEQUENTIAL]"]
        T03["T-03 (@qa-tester): tests/test_sdd_gate_digest.py (<= 475L, 100% offline)"]
        T04["T-04 (@qa-tester): ci-verify (13 checks) + 4 QA Audits + Santa GATE_4"]
    end

    subgraph Block_C ["Bloque C: Living Docs 0DD & Cierre Gate 5 [SEQUENTIAL]"]
        T05["T-05 (@documentator): README + docs/{es,en,knowledge,traceability} + BACKLOG Done + push"]
    end

    T01 --> T03
    T02 --> T03
    T03 --> T04
    T04 --> T05
```

---

## 📋 Grafo DAG por Bloques de Ejecución (Write-Sets 100 % Disjuntos)

### 🔹 Bloque A: Motor Determinista `./sdd gate-digest`, Integración *Fail-Closed* y Normativa SDD [PARALLEL: BLOCK_A]

- [x] `T-01` [`@back-engineer`] `[PARALLEL: BLOCK_A]`: Implementar `scripts/sdd_gate_digest.py` (`<= 475L`, stdlib Python 3.12+ offline) con los contratos tipados `@dataclass(frozen=True)` (`GateDigestReport`, `Gate1Digest`, `Gate2Digest`, `Gate3Digest`, `RequirementDigestItem`, `AmbiguityDigestItem`, `WriteSetEntry`, `DigestRiskFlag`), `resolve_safe_repo_root` compatible con Windows/POSIX/macOS, sanitización normativa de una sola pasada (`sanitize_markdown_normative`), detección anclada de sign-off en dos ramas (`is_gate_signed_off`), extracción de las 4 dimensiones (`§0` + `En Sencillo` + `AMB-###` + BDD/`gherkin`, `Sub-Gate 2V` en 4 pasos + resúmenes `02-tech-spec`/`02-fix-spec`, `WriteSetEntry` con `parse_ownership_map` + `detect_zone_overlaps` + `_paths_overlap` priorizando `legacy-readonly` + `_matches_prefix`, y las `14` banderas `DigestRiskFlag`), `build_gate_digest`, `assert_no_digest_blockers`, `render_gate_digest` (`text`/`markdown`/`json`) y CLI (`--repo-root`, `--work-item`, `--gate`, `--format`, `--require-clean`, `--strict`, `--strict-dual-layer`); ampliar in-place `_SUB_*_RE` en `scripts/sdd_dag.py` (`486L -> 486L`) para plantillas `03`/`05`/`07` (`Dependencias`, `Agente asignado`, `ALLOWED_FILES`, `Archivos a actualizar`); integrar *fail-closed* en `scripts/sdd_gate_seal.py` (`<= 458L`) mediante `_load_gate_digest()` perezoso (reutilizando `resolve_safe_repo_root`, `sanitize_markdown_normative` e `is_gate_signed_off` en `_validate_approved_gate_doc` / `is_brownfield_mined_baseline`, validando `assert_no_digest_blockers(..., ignore_codes=("TAMPERED_GATE_SEAL",))` antes de mutar disco, refrescando sellos inline previos y emitiendo el digest post-sellado desde el estado activo con `--no-digest`, `--strict-dual-layer` y `--digest-format`); y registrar `"gate-digest"` en `DISPATCH_MAP` y `print_help()` de `scripts/sdd_cli.py` (`<= 274L`).
  - *Zona Ownership Map*: `gate-digest-engine-and-cli`
  - *Archivos exactos*: `scripts/sdd_gate_digest.py`, `scripts/sdd_gate_seal.py`, `scripts/sdd_cli.py`, `scripts/sdd_dag.py`
  - *Contrato de referencia*: `02-tech-spec.md` §0, §1.1, §1.2, §2.1, §2.2, §3.1–§3.5, §4.1, §4.2 (`RF-2401`..`RF-2407`, `RN-2401`..`RN-2405`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_l5_perfection.py tests/test_sdd_drift.py tests/test_sdd_ownership_dag.py -v`

- [x] `T-02` [`@architect`] `[PARALLEL: BLOCK_A]`: Incorporar al final de `§1` en `.agents/rules/01-sdd-lifecycle.md` (`19L -> 20L`, `1,576 B -> <= 1,926 B`, delta estático `<= +350 B`, `0` cambios en `CORE_AGENT_FILES` ni `.agents/squad.lock.json`) la directriz concisa sobre `./sdd gate-digest` y el bloqueo *fail-closed* de riesgos `BLOCKER` en `./sdd approve-gate`; y documentar en `specs/SDD_FRAMEWORK.md` (`§4 Gate 3 — Transición a Sesión B`) el uso de `./sdd gate-digest` como ficha ejecutiva anti-fatiga previa a la firma de Gates 1–3 y su validación automática integrada en `./sdd approve-gate`.
  - *Zona Ownership Map*: `framework-rules-and-std`
  - *Archivos exactos*: `.agents/rules/01-sdd-lifecycle.md`, `specs/SDD_FRAMEWORK.md`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §1.2, §5 (`RF-2407`, `RN-2405`, `CTX-AGENTS-24`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_gate1_clarity.py -v`

---

### 🔹 Bloque B: Suite Offline de Decision Digest y Certificación Holística Gate 4 [SEQUENTIAL: Requiere BLOCK_A]

- [x] `T-03` [`@qa-tester`] `[SEQUENTIAL: Requiere BLOCK_A]`: Crear la suite de pruebas unitarias e integración CLI 100 % offline `tests/test_sdd_gate_digest.py` (`<= 475L`, stdlib-only, `OVER_500=0`) implementando los 6 grupos de verificación de `02-tech-spec.md §7.1` (`CA-2401`..`CA-2406`): extracción completa de doble capa (`§0` + `En Sencillo` + `AMB-###` + BDD/`gherkin`), contratos y `Write-Set` en `text`/`markdown`/`json` (`blockers`, `warnings`, `blocker_count`, `warning_count`), filtro `--gate` e inmutabilidad `RN-2401`; retrocompatibilidad con specs pre-`v1.6.1` (`--strict-dual-layer`), sign-offs históricos `- **Gate N Sign-off:**`, `BUG-XXX`/`HOTFIX-XXX` (`ALLOWED_FILES`) y baselines brownfield `(1, 2)` (`EXEMPT` en `--gate 3`); bloqueo *fail-closed* sin mutación en `./sdd approve-gate` ante `OPEN_AMBIGUITIES`, `UNAPPROVED_VISUAL_GATE`, `DAG_VALIDATION_ERROR`, `OWNERSHIP_MAP_INVALID`, `LEGACY_READONLY_TARGET` y `MALFORMED_GATE_SEAL` (permitiendo tareas en `tests/**`); renderizado automático, `--no-digest`, `--digest-format json` con prefijos `--work-item` y re-sellado sin deadlock; sanitización anti-spoofing de una sola pasada, prefijos de directorio tras `rstrip("/")` y rechazo pre-`resolve` de symlinks/junctions/symlinks rotos; y SLAs (`PERF-DIGEST-24 < 500 ms`, `CTX-AGENTS-24 < 100,000 B` + `01-sdd-lifecycle.md <= 2,076 B`, `MOD-PY-24 OVER_500 == 0` y sincronización `sdd_sync.pull_from_template`).
  - *Zona Ownership Map*: `gate-digest-offline-tests`
  - *Archivos exactos*: `tests/test_sdd_gate_digest.py`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §1.2, §7.1, §7.2 (`RF-2401`..`RF-2407`, `CA-2401`..`CA-2406`)
  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_sdd_gate_digest.py -v`

- [x] `T-04` [`@qa-tester`] `[SEQUENTIAL: Requiere T-03]`: Ejecutar en modo solo lectura la suite determinista completa (`uv run python -m unittest discover -s tests -v`), `uv run python scripts/sdd_cli.py ci-verify --mode framework` (`13` checks en `PASS`), dogfooding `uv run python scripts/sdd_cli.py gate-digest --work-item FWK-024 --require-clean --format text`, las 4 auditorías QA (`sdd-spec-compliance-audit`, `sdd-silent-failure-audit`, `sdd-test-quality-audit`, `sdd-security-audit`) y `/santa-loop` en frontera `GATE_4` (`>= 2` bloques DAG -> veredicto unánime `NICE + NICE`).
  - *Zona Ownership Map*: `gate-digest-offline-tests`
  - *Archivos exactos*: `N/A`
  - *Contrato de referencia*: `02-tech-spec.md` §1.1, §7.1, §7.2 (`RF-2407`, `CA-2406`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py ci-verify --mode framework`

---

### 🔹 Bloque C: Documentación Viva Bilingüe (0DD) y Cierre Gate 5 [SEQUENTIAL: Requiere BLOCK_B]

- [ ] `T-05` [`@documentator`] `[SEQUENTIAL: Requiere BLOCK_B]`: Actualizar con paridad semántica bilingüe (0DD) `README.md`, `docs/es/` y `docs/en/` (documentando `./sdd gate-digest` y el bloqueo *fail-closed* de riesgos en `./sdd approve-gate`), la base de conocimiento `docs/knowledge/` (`SYSTEM_TOPOLOGY.md`, `API_CATALOG.md` —registrando `sdd_gate_digest.py` y corrigiendo la firma documental de `check_stack_gate(repo_root: Path)`— y `ADRS.md` añadiendo el ADR de `FWK-024` sin mutar ADRs previos) y `docs/traceability/TRACEABILITY-MATRIX.md`; ejecutar `/santa-loop` en frontera `GATE_5` (`NICE + NICE`), marcar `FWK-024` como `Done` (`Gates 1..5 [x]`) en `.sdd/framework/BACKLOG.md`, resetear `.agents/ACTIVE_STATE.md` y `.agents/active_work_item.json` a `IDLE`, verificar `ci-verify --mode framework` y realizar commit semántico + `git push origin feat/fwk-024-gate-digest` (`RN-SDD-BRANCH-SYNC`).
  - *Zona Ownership Map*: `living-docs-0dd`
  - *Archivos exactos*: `README.md`, `docs/es/**`, `docs/en/**`, `docs/knowledge/**`, `docs/traceability/TRACEABILITY-MATRIX.md`, `.sdd/framework/BACKLOG.md`, `.agents/ACTIVE_STATE.md`, `.agents/active_work_item.json`
  - *Contrato de referencia*: `02-tech-spec.md` §1.2, §4.1, §4.2, §5 (`RF-2407`, `RN-SDD-0DD`, `RN-SDD-BRANCH-SYNC`)
  - *Comando de verificación DoD*: `uv run python scripts/sdd_cli.py ci-verify --mode framework`

---

## 🚦 Aprobación Formal Gate 3 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA tienen prohibido marcar esta casilla por su cuenta):
- [x] **Gate 3 Approved (Human Sign-off):** El grafo de dependencias DAG (`3` bloques, `4` oleadas, `5` tareas), los `Write-Sets` 100 % disjuntos alineados con el `sdd:ownership-map` de Gate 2 y los comandos deterministas de verificación DoD están autorizados para sellar Gates 1–3 y ejecutar Gate 4–5 en Sesión B limpia.

<!-- sdd:gate-seal gate=3 sha256=64b5802b4407ed0819b12d9a219eb785405fa8eb304807df1265963fc1503f1c -->
