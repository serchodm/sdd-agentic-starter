# Release Readiness (Gate 6): `REL-v1.6.1`

> **Uso obligatorio:** Generar en `specs/releases/REL-v1.6.1.md` mediante `./sdd release prepare --version 1.6.1` conforme a `specs/SDD_FRAMEWORK.md §4 (Gate 6)`. Debe permanecer no vacío, con plan de despliegue/rollback completo y sin autoaprobación para superar `./sdd release verify --version 1.6.1 --stage finish` y `.agents/scripts/sdd_healthcheck.py`.

- **ID:** `REL-v1.6.1`
- **Versión SemVer:** `v1.6.1`
- **Tag previo:** `v1.6.0`
- **Fecha objetivo:** `2026-12-26`
- **Rama de release:** `release/v1.6.1` (PR hacia `main` y backport a `develop` según `RN-SDD-BRANCH-SYNC`)
- **Estado del Documento:** `Approved`

---

## 1. Alcance y Work Items `Done`
- **Resumen ejecutivo de la release:** Entrega PATCH (`FWK-031` / `RFC-017`, `v1.6.1`) que incorpora **Gate 1 Dual-Layer Clarity** preservando íntegramente el rigor formal y el presupuesto de contexto base (`.agents/` `< 25.000` tokens): añade la sección obligatoria `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)` (`Objetivo en una frase`, `Qué hace esto (punto por punto)` y `Qué NO se toca`) junto a la columna adyacente `En Sencillo (Qué significa en la práctica)` en las plantillas `specs/templates/01-functional-spec.template.md` y `specs/templates/04-change-request-spec.template.md`; establece el protocolo obligatorio de presentación en lenguaje sencillo en chat antes de solicitar `[x] Gate 1 Approved` en `.agents/agents/{functional-analyst,orchestrator}.md`, `.agents/rules/{01-sdd-lifecycle,03-ears-requirements}.md` y `specs/SDD_FRAMEWORK.md §4`/`§7.3`; y habilita en `scripts/sdd_sync.py` (`400L`) y `scripts/sdd_sync_prune.py` (`305L`) la exención `CORE_AGENT_FILES` (`owner == "core"`) con verificación de procedencia dual (`LEGACY_CORE_AGENT_LF_HASHES`, `6` rutas / `26` digests SHA-256) y refresco transaccional `build_refreshed_core_lock_bytes` de `.agents/squad.lock.json`. Suite offline ampliada a `198/198` tests en verde (`19` módulos, incluida `tests/test_sdd_gate1_clarity.py` `215L` `CA-3101`..`CA-3106`, `OVER_500=0`) con doble veredicto unánime `NICE + NICE` en `Santa GATE_4` y `Santa GATE_5`, documentación viva bilingüe 0DD y `ADR-017`.
- **Work Items incluidos (estado `Done` en `BACKLOG.md`):**
- `FWK-031` (framework, `done`): Gate 1 Dual-Layer Clarity — Resumen Ejecutivo y Funcional Sencillo Integrado en 01-spec.md y en la Presentación de Sign-off (v1.6.1)
- **CHANGELOG sincronizado:** Sección `## [v1.6.1] - 2026-12-26` generada y verificada en `CHANGELOG.md`.

---

## 2. Checklist Automático de Calidad y Seguridad
- [x] Cero work items abiertos (`In Progress`, `In Review`, `Blocked` en backlog o `.agents/active_work_item.json` distinto de `IDLE`/`REL-v1.6.1`).
- [x] `./sdd ci-verify` ejecutado en verde (`PASS`, `198` tests offline + `OVER_500=0` + presupuestos de tokens `.agents/` `< 25.000` y `references/` `< 15.000`).
- [x] `.agents/scripts/sdd_healthcheck.py` y `verify_architecture_boundaries.py` ejecutados en verde.
- [x] `CHANGELOG.md` actualizado de forma determinista con la versión `v1.6.1`.
- [x] Cero secretos expuestos, árbol de trabajo limpio y sin commits directos a `main`.

---

## 3. Riesgos, Breaking Changes y Migraciones
- **Breaking changes y deprecaciones:** Ninguno. Release PATCH `v1.6.1` 100% retrocompatible con proyectos derivados `v1.6.0`, `specs/STACK.md`, hooks `PreToolUse`, `./sdd`, las `28` Core Skills y los `25` packs del catálogo (`109` Pack Skills). Los expedientes `01-spec.md` históricos o en estado `Done` permanecen inmutables (`RN-SDD-IMMUTABLE-DONE`); `§0` y la columna `En Sencillo` aplican a nuevas especificaciones funcionales y Change Requests en `Gate 1`.
- **Migraciones de datos / configuración / entorno:** N/A para datos persistentes ni variables de entorno. En proyectos derivados que actualicen desde `v1.x` a `v1.6.1` mediante `./sdd sync`: los ficheros core declarados en `CORE_AGENT_FILES` (`owner == "core"`) se actualizan sin falsos conflictos cuando su hash LF coincide con `LEGACY_CORE_AGENT_LF_HASHES` (`6` rutas / `26` digests SHA-256 en `scripts/sdd_sync_prune.py`), protegiendo *fail-closed* cualquier personalización del usuario como `! [CONFLICT]` (requiere revisión o `--force`), mientras `.agents/squad.lock.json` se refresca transaccionalmente vía `build_refreshed_core_lock_bytes` con rollback byte a byte ante fallo. Para revertir (`Down`), restaurar el tag `v1.6.0` o ejecutar `git checkout v1.6.0 -- .agents/ specs/templates/ scripts/`.
- **Matriz de riesgos y mitigación:**

| Riesgo | Impacto / Probabilidad | Mitigación preventiva |
| :--- | :--- | :--- |
| Sobrescritura accidental de personalizaciones locales en agentes o reglas core durante `./sdd sync` | Alto / Bajo | Verificación *fail-closed* por procedencia dual (`LEGACY_CORE_AGENT_LF_HASHES`, `6` rutas / `26` digests SHA-256) y `owner == "core"` en `scripts/sdd_sync.py` / `scripts/sdd_sync_prune.py`: los ficheros personalizados se marcan como `! [CONFLICT]` sin sobrescribirse y todo fallo dispara rollback byte a byte (`tests/test_sdd_gate1_clarity.py`). |
| Desincronización de digests en `.agents/squad.lock.json` tras sincronizar ficheros core v1.x | Medio / Bajo | Refresco transaccional determinista mediante `build_refreshed_core_lock_bytes` validado por `sdd_agent_generator.py --verify` y suite offline `tests/test_sdd_gate1_clarity.py`. |
| Incremento del consumo de tokens del contexto base `.agents/` por las directivas Dual-Layer | Medio / Bajo | Redacción compacta validada por `sdd_healthcheck.py` y `ci-verify` (`.agents/` `~23.9k` tokens `< 25.000`, `OVER_500=0` y `198/198` tests en verde). |
| Desincronización entre `main` y `develop` tras el merge de la PR de release | Medio / Bajo | Flujo PR-first hacia `main` con `.github/workflows/release.yml` (etiquetado `v1.6.1`, GitHub Release *Latest* y back-merge automático a `develop`). |

---

## 4. Plan de Despliegue y Rollback
- **Secuencia de despliegue:**
  1. Verificar rama `release/v1.6.1` actualizada y checks CI/CD en verde (`./sdd release verify --version 1.6.1 --stage finish`).
  2. Ejecutar `./sdd git release-finish --version 1.6.1` para abrir Pull Request hacia `main` (`RN-SDD-BRANCH-SYNC`).
  3. Tras aprobación y merge de la PR en `main`, `.github/workflows/release.yml` crea el tag `v1.6.1`, publica la GitHub Release como *Latest* e intenta el back-merge a `develop`.
- **Verificación post-despliegue (Smoke Test):**
  - Ejecutar `uv run python scripts/sdd_cli.py ci-verify --mode framework --format text` y `uv run python scripts/sdd_agent_generator.py --verify` en `main` tras el merge, confirmando `PASS` (`198/198` tests), la presencia del tag `v1.6.1`, la GitHub Release *Latest* y la sección `## [v1.6.1] - 2026-12-26` en `CHANGELOG.md`.
- **Plan de Rollback (Reversión Determinista):**
  - **Criterio de activación:** Fallo crítico S1 en validación post-despliegue, degradación grave o regresión de seguridad.
  - **Procedimiento de reversión:**
    1. Detener la promoción del artefacto y revertir el commit de merge en `main` mediante Pull Request de reversión (`git revert -m 1 MERGE_SHA`) o redesplegar inmediatamente el tag estable previo (`v1.6.0`).
    2. Ejecutar rollback `Down` de migraciones de configuración/esquema si aplicara y verificar restauración del servicio.
    3. Abrir expediente `HOTFIX-XXX` según `specs/SDD_FRAMEWORK.md §8.5` para causa raíz y regresión.

---

## 5. Aprobación Formal Gate 6 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA y comandos CLI tienen prohibido marcar esta casilla por su cuenta):
- [x] **Gate 6 Approved (Human Sign-off):** Alcance de la release, checklist CI/CD, análisis de riesgos, migraciones y plan de despliegue/rollback revisados y aprobados para integrar en main (Authorized by PO in chat on 2026-12-26T21:21:29+01:00).
