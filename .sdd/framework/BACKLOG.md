# Backlog del Framework SDD

## RFCs

| ID | Título | Versión | Estado | Fecha |
| :--- | :--- | :--- | :--- | :--- |
| [`RFC-001`](./rfcs/RFC-001-ui-ux-pro-max.md) | Integración de UI UX Pro Max | v2 | Aceptado | 2026-11-10 |
| [`RFC-002`](./rfcs/RFC-002-gate-terminology-unification.md) | Unificación de Terminología de Gates, Estados y Ejecución DAG | v1 | Aceptado | 2026-11-13 |
| [`RFC-003`](./rfcs/RFC-003-audit-remediation-and-hardening.md) | Endurecimiento Integral Post-Auditoría Adversarial, Ownership Compiler, Concurrencia y Slimming (`AUD-001`..`AUD-025`) | v1 | Implementado / Done | 2026-11-14 |
| [`RFC-004`](./rfcs/RFC-004-l5-perfection-hardening.md) | Endurecimiento Nivel L5 (10/10) — Sello Criptográfico de Gates, Fronteras AST Políglotas, Write-Set DAG y Auditoría CI | v1 | Implementado / Done | 2026-11-15 |
| [`RFC-005`](./rfcs/RFC-005-ci-posix-time-determinism.md) | Portabilidad POSIX de Guards Win32 y Determinismo Temporal en Tests CI | v1 | Implementado / Done | 2026-11-16 |
| [`RFC-006`](./rfcs/RFC-006-coherence-and-catalog-alignment.md) | Alineación de Coherencia v1.1.1 (CLI, `HOTFIX`/`SPIKE`, `spec-miner` SDD y `release-finish`) | v1 | Implementado / Done | 2026-11-16 |
| [`RFC-007`](./rfcs/RFC-007-release-ops-ci-agnostic.md) | Motor CI-Agnóstico, `Gate 6` de Release Readiness y Changelog Determinista (`v1.2.0`) | v1 | Implementado / Done | 2026-11-16 |
| [`RFC-008`](./rfcs/RFC-008-brownfield-adoption-and-spec-drift.md) | Adopción Brownfield Incremental (*Strangler Fig*), `sdd adopt` y Detección de *Spec Drift* (`v1.3.0`) | v1 | Implementado / Done | 2026-11-17 |
| [`RFC-009`](./rfcs/RFC-009-portfolio-finops-multiservice.md) | Portfolio / Épicas, FinOps Agéntico y Contratos Multi-Servicio (`v1.4.0`) | v1 | Aceptado | 2026-11-21 |
| [`RFC-010`](./rfcs/RFC-010-skills-governance-and-enterprise-packs.md) | Gobernanza Core L4/L5 (`sdd-security-audit` + `references/`) y Expansión de Packs Enterprise (`v1.5.0`) | v1 | Implementado / Done | 2026-11-24 |
| [`RFC-011`](./rfcs/RFC-011-gate-seal-state-sync.md) | Sincronización Determinista de Flags de Aprobación y Estado en `sdd approve-gate` (`FWK-021`) | v1 | Implementado / Done | 2026-12-17 |
| [`RFC-012`](./rfcs/RFC-012-antigravity-skills-and-swarm-continue.md) | Unificación *Skills-First* en Antigravity, Orquestación Nativa `/swarm-continue` y Poda Transaccional en `sdd sync` (`v1.6.0`) | v1 | Implementado / Done | 2026-12-18 |
| [`RFC-013`](./rfcs/RFC-013-frictionless-adoption-and-gate-digest.md) | Adopción Sin Fricción y Revisión Anti-Fatiga: *Decision Digest* (`sdd gate-digest`) y Carril Ligero Basado en Riesgo (`/micro-change`, `MICRO-XXX`) (`v1.7.0`) | v1 | Implementado / Done | 2026-12-27 |
| `RFC-014` | Ejecución Autónoma Gobernada y Observabilidad de Valor: *SDD Autopilot* (`/autopilot`, `auto_merge.develop`) y Métricas Deterministas (`sdd metrics`) (`v1.8.0`) | v1 | Propuesto | 2026-12-21 |
| `RFC-015` | Escala de Equipos y Portabilidad Multi-IDE: Perfiles `--target` en `sdd sync` y Auditoría de Colisiones de Instintos (`sdd instincts audit`) (`v1.9.0`) | v1 | Propuesto | 2026-12-21 |
| `RFC-016` | Gobernanza Criptográfica Enterprise e Integración ALM: Firmas Humanas SSH/GPG (`Signed Gate Seals`) y Conector Offline-Safe de Trackers (`sdd_tracker_sync.py`) (`v2.0.0`) | v1 | Propuesto | 2026-12-21 |
| [`RFC-017`](./rfcs/RFC-017-gate1-dual-layer-clarity.md) | Gate 1 Dual-Layer Clarity — Resumen Ejecutivo y Funcional en Lenguaje Sencillo Integrado en `01-spec.md` y en la Presentación de Sign-off (`v1.6.1`) | v1 | Implementado / Done | 2026-12-21 |

## Work Items

| ID | RFC | Título | Prioridad | Depende de | Gate 1 | Gate 2 | Gate 3 | Gate 4 | Gate 5 | Estado |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `FWK-001` | RFC-001 | Materialización y activación fiables de packs | P0 | — | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-002` | RFC-001 | Pack `capability-ui-design` (UI UX Pro Max) | P1 | FWK-001 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-003` | RFC-001 | Quality gates visuales condicionales | P2 | FWK-002 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-004` | RFC-002 | Unificar terminología de Gates | P3 | — | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-005` | RFC-003 | Stop-the-Line P0 Seguridad, Hooks Fail-Closed, Anti-RCE y Contención Worktrees | P0 | FWK-004 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-006` | RFC-003 | Compilador `sdd:ownership-map`, Registry Targets, Generador Transaccional y DAG Engine | P1 | FWK-005 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-007` | RFC-003 | Slimming de Contexto (`<25k` tokens), Limpieza PACO y Fast-Track `BUG-XXX` / `domains/` | P1 | FWK-005 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-008` | RFC-003 | Concurrencia Multi-Worktree en `sdd_git` (`<=500L`) y Sincronía `ACTIVE_STATE` | P1 | FWK-005 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-009` | RFC-003 | Sync Seguro (`--dry-run`), Hardening CI/0DD, `pyproject.toml` y Split Modular `<=500L` | P2 | FWK-005 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-010` | RFC-004 | Sello SHA-256 de Gates (`sdd approve-gate`), Fronteras Políglotas, Write-Set DAG y Step CI | P1 | FWK-009 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-011` | RFC-005 | Portabilidad POSIX de Guards Win32 y Determinismo Temporal en Tests CI | P0 | — | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-012` | RFC-006 | Alineación de Coherencia v1.1.1 (CLI, `HOTFIX`/`SPIKE`, `spec-miner` y `release-finish`) | P1 | — | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-013` | RFC-007 | Motor CI-Agnóstico (`sdd ci-verify`), Desacoplo de `ci.yml` y Plantillas Multi-CI | P0 | — | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-014` | RFC-007 | `Gate 6` (`REL-vX.Y.Z`), Motor de Release Readiness (`sdd_release.py`) y `CHANGELOG.md` Determinista | P1 | FWK-013 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-015` | RFC-008 | Motor de Adopción Brownfield (`sdd adopt`), Descubrimiento Determinista y Workflow `@spec-miner` | P0 | — | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-016` | RFC-008 | Detector de *Spec Drift* (`sdd drift`), Zonas *Strangler Fig* y Baseline Retroactiva Ligera | P1 | FWK-015 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-017` | RFC-009 | Portfolio, Épicas (`EPIC-XXX`), Roadmap y Dependencias entre Features (`sdd portfolio`) | P0 | — | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-018` | RFC-009 | FinOps Agéntico: Imputación Acumulada, Coste por Work Item/Épica y Presupuestos (`sdd finops`) (`v1.8.0`) | P1 | FWK-017 | [ ] | [ ] | [ ] | [ ] | [ ] | Backlog |
| `FWK-019` | RFC-009 | Multi-Servicio / Monorepo y Verificador de Contratos Compartidos (`sdd contracts`) (`v1.9.0`) | P2 | FWK-017 | [ ] | [ ] | [ ] | [ ] | [ ] | Backlog |
| `FWK-020` | RFC-010 | Gobernanza Core (`sdd-security-audit` + `references/` L4), Saneamiento ECC y Expansión de Packs Enterprise (`v1.5.0`) | P0 | — | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-021` | RFC-011 | Sincronización de Flags Booleanos (`gate_1..3_approved`, `approved_by_human`) y Estado `IN_PROGRESS` en `sdd approve-gate` | P0 | FWK-010 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-022` | RFC-012 | Unificación *Skills-First* en Antigravity (`28` Core + `109` Pack Skills), `/swarm-continue` y Poda Transaccional en `sdd sync` (`v1.6.0`) | P0 | FWK-020, FWK-021 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-023` | RFC-013 | Carril Ligero Basado en Riesgo (`/micro-change`, `MICRO-XXX`: `<= 3` archivos, `<= 80L`, 1 firma SHA-256 + tests fuera de zonas críticas) (`v1.7.0`) | P1 | FWK-010, FWK-024 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-024` | RFC-013 | *Decision Digest* Anti-Fatiga (`./sdd gate-digest` integrado en `sdd approve-gate`: requisitos `§0`/`En Sencillo`, contratos, write-set y riesgos) (`v1.7.0`) | P0 | FWK-021, FWK-031 | [x] | [x] | [x] | [x] | [x] | Done |
| `FWK-025` | RFC-015 | Adaptadores Nativos Multi-IDE/Motor en `sdd sync` (`--target antigravity,claude-code,cursor,codex,generic` + `ide_targets`) (`v1.9.0`) | P1 | FWK-022, FWK-031 | [ ] | [ ] | [ ] | [ ] | [ ] | Candidate |
| `FWK-026` | RFC-016 | Firmas Humanas Criptográficas Verificables (`approve-gate --signed` SSH/GPG y `ci-verify --require-signed-gates` con `.sdd/ALLOWED_APPROVERS`) (`v2.0.0`) | P2 | FWK-021 | [ ] | [ ] | [ ] | [ ] | [ ] | Candidate |
| `FWK-027` | RFC-015 | Gobernanza de Instintos en Equipo (`./sdd instincts audit` / detector de contradicciones en `sdd ci-verify` previo a `/evolve`) (`v1.9.0`) | P2 | — | [ ] | [ ] | [ ] | [ ] | [ ] | Candidate |
| `FWK-028` | RFC-014 | Métricas Deterministas Offline de Valor y Salud (`./sdd metrics`: colisiones DAG evitadas, bloqueos Santa/Seguridad, *Spec Drift* y contexto) (`v1.8.0`) | P2 | FWK-016, FWK-018 | [ ] | [ ] | [ ] | [ ] | [ ] | Candidate |
| `FWK-029` | RFC-014 | *SDD Autopilot* y `auto_merge.develop` Condicionado (`./sdd autopilot`, `/autopilot` y `feature-finish` sobre cola pre-sellada de `sdd portfolio` con *circuit-breaker*) (`v1.8.0`) | P1 | FWK-017, FWK-018, FWK-022, FWK-024 | [ ] | [ ] | [ ] | [ ] | [ ] | Candidate |
| `FWK-030` | RFC-016 | Conector Corporativo Offline-Safe de Trackers (`sdd_tracker_sync.py`: GitHub Issues/Projects y Linear manteniendo `specs/BACKLOG.md` como SSOT) (`v2.0.0`) | P3 | FWK-017, FWK-026 | [ ] | [ ] | [ ] | [ ] | [ ] | Candidate |
| `FWK-031` | RFC-017 | Gate 1 Dual-Layer Clarity — Resumen Ejecutivo y Funcional Sencillo Integrado en `01-spec.md` y en la Presentación de Sign-off (`v1.6.1`) | P0 | FWK-022 | [x] | [x] | [x] | [x] | [x] | Done |

*Estados: `Candidate` → `Backlog` → `In Progress` → `In Review` → `Done`. Los items de un RFC solo pasan a `In Progress` tras su aceptación.*

## Hoja de Ruta Repriorizada (`v1.6.1` → `v2.0.0` · Orden Estricto `P0` → `P3`)

1. **`v1.6.1` — Claridad Ejecutiva y Funcional de Doble Capa en Gate 1 (`RFC-017`, `P0` Inmediato):** `FWK-031` (*Gate 1 Dual-Layer Clarity*: `§0` en lenguaje sencillo + columna `En Sencillo` junto a EARS + presentación obligatoria en chat para Sign-off de Gate 1, base estructural para `FWK-024`).
2. **`v1.7.0` — Fricción Cero y Revisión Anti-Fatiga Multi-Gate (`RFC-013`, `P0` → `P1`):** `FWK-024` (`P0`, *Decision Digest* `./sdd gate-digest` consumiendo la doble capa de `FWK-031`) → `FWK-023` (`P1`, `/micro-change`, `MICRO-XXX`).
3. **`v1.8.0` — FinOps Agéntico, Ejecución Autónoma Gobernada y Observabilidad (`RFC-009` + `RFC-014`, `P1` → `P2`):** `FWK-018` (`P1`, `./sdd finops`) → `FWK-029` (`P1`, *SDD Autopilot* & `auto_merge.develop`) → `FWK-028` (`P2`, `./sdd metrics`).
4. **`v1.9.0` — Portabilidad Multi-IDE, Escala de Equipos y Monorepos (`RFC-009` + `RFC-015`, `P1` → `P2`):** `FWK-025` (`P1`, `sdd sync --target`) → `FWK-019` (`P2`, `./sdd contracts`) → `FWK-027` (`P2`, `./sdd instincts audit`).
5. **`v2.0.0` — Gobernanza Criptográfica Enterprise e Integración ALM (`RFC-016`, `P2` → `P3`, Major):** `FWK-026` (`P2`, `Signed Gate Seals` SSH/GPG) → `FWK-030` (`P3`, `sdd_tracker_sync.py`).
