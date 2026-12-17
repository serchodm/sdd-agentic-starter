# Release Readiness (Gate 6): `REL-v1.5.1`

> **Uso obligatorio:** Generar en `specs/releases/REL-v1.5.1.md` mediante `./sdd release prepare --version 1.5.1` conforme a `specs/SDD_FRAMEWORK.md §4 (Gate 6)`. Debe permanecer no vacío, con plan de despliegue/rollback completo y sin autoaprobación para superar `./sdd release verify --version 1.5.1 --stage finish` y `.agents/scripts/sdd_healthcheck.py`.

- **ID:** `REL-v1.5.1`
- **Versión SemVer:** `v1.5.1`
- **Tag previo:** `v1.5.0`
- **Fecha objetivo:** `2026-12-17`
- **Rama de release:** `release/v1.5.1` (PR hacia `main` y backport a `develop` según `RN-SDD-BRANCH-SYNC`)
- **Estado del Documento:** `Approved`

---

## 1. Alcance y Work Items `Done`
- **Resumen ejecutivo de la release:** Entrega correctiva PATCH (`FWK-021` / `RFC-011`) en el motor de sellado criptográfico de puertas (`scripts/sdd_gate_seal.py`, `414L`): `./sdd approve-gate` ahora sincroniza de forma determinista y transaccional (bajo cerrojo `.state.lock` y escritura atómica) los indicadores booleanos `gate_1_approved`, `gate_2_approved` y `gate_3_approved` en `.agents/active_work_item.json`, promueve `approved_by_human: true` y `state: "IN_PROGRESS"` únicamente cuando la triada completa `(1, 2, 3)` está sellada con SHA-256 válido (preservando la invariante *fail-closed* en sellados parciales o baselines `Origin: brownfield-mined` con gates `(1, 2)`), y replica el estado hacia el registro del worktree vinculado (`worktree_states/<wt_id>.json`) y `.agents/ACTIVE_STATE.md`. Suite offline ampliada a `185/185` tests en verde (`17` módulos, `OVER_500=0`) con doble veredicto `NICE + NICE` en `Santa GATE_4` y `Santa GATE_5`.
- **Work Items incluidos (estado `Done` en `BACKLOG.md`):**
- `FWK-021` (framework, `done`): Sincronización de Flags Booleanos (gate_1..3_approved, approved_by_human) y Estado IN_PROGRESS en sdd approve-gate
- **CHANGELOG sincronizado:** Sección `## [v1.5.1] - 2026-12-17` generada y verificada en `CHANGELOG.md`.

---

## 2. Checklist Automático de Calidad y Seguridad
- [x] Cero work items abiertos (`In Progress`, `In Review`, `Blocked` en backlog o `.agents/active_work_item.json` distinto de `IDLE`/`REL-v1.5.1`).
- [x] `./sdd ci-verify` ejecutado en verde (`PASS`, `185` tests offline + `OVER_500=0` + presupuestos de tokens `.agents/` `< 25.000` y `references/` `< 15.000`).
- [x] `.agents/scripts/sdd_healthcheck.py` y `verify_architecture_boundaries.py` ejecutados en verde.
- [x] `CHANGELOG.md` actualizado de forma determinista con la versión `v1.5.1`.
- [x] Cero secretos expuestos, árbol de trabajo limpio y sin commits directos a `main`.

---

## 3. Riesgos, Breaking Changes y Migraciones
- **Breaking changes y deprecaciones:** Ninguno. Release PATCH `v1.5.1` 100% retrocompatible con proyectos derivados `v1.5.0`, `specs/STACK.md`, hooks `PreToolUse`, `./sdd` y los 25 packs del catálogo.
- **Migraciones de datos / configuración / entorno:** N/A para datos persistentes ni variables de entorno. En proyectos derivados que actualicen a `v1.5.1` mediante `./sdd sync`: `scripts/sdd_gate_seal.py` elimina la necesidad de ejecutar manualmente `./sdd work-item set --state IN_PROGRESS` tras sellar los Gates `(1, 2, 3)` con `./sdd approve-gate`; los expedientes con sellado parcial o baseline `Origin: brownfield-mined` `(1, 2)` conservan `approved_by_human: false` (*fail-closed*).
- **Matriz de riesgos y mitigación:**

| Riesgo | Impacto / Probabilidad | Mitigación preventiva |
| :--- | :--- | :--- |
| Promoción indebida de `approved_by_human` o `IN_PROGRESS` en sellados parciales o baselines brownfield `(1, 2)` | Alto / Bajo | Invariante *fail-closed* explícita en `scripts/sdd_gate_seal.py` cubierta por tests unitarios y de regresión en `tests/test_sdd_l5_perfection.py`. |
| Condición de carrera al actualizar `.agents/active_work_item.json` desde worktrees concurrentes | Medio / Bajo | Adquisición de cerrojo `.state.lock`, reemplazo atómico de fichero y sincronización simétrica en `worktree_states/<wt_id>.json`. |
| Desincronización entre `main` y `develop` tras el merge de la PR de release | Medio / Bajo | Flujo PR-first hacia `main` con `.github/workflows/release.yml` (etiquetado `v1.5.1`, GitHub Release *Latest* y back-merge automático a `develop`). |

---

## 4. Plan de Despliegue y Rollback
- **Secuencia de despliegue:**
  1. Verificar rama `release/v1.5.1` actualizada y checks CI/CD en verde (`./sdd release verify --version 1.5.1 --stage finish`).
  2. Ejecutar `./sdd git release-finish --version 1.5.1` para abrir Pull Request hacia `main` (`RN-SDD-BRANCH-SYNC`).
  3. Tras aprobación y merge de la PR en `main`, `.github/workflows/release.yml` crea el tag `v1.5.1`, publica la GitHub Release como *Latest* e intenta el back-merge a `develop`.
- **Verificación post-despliegue (Smoke Test):**
  - Ejecutar `uv run python scripts/sdd_cli.py ci-verify --mode framework --format text` y `uv run python scripts/sdd_agent_generator.py --verify` en `main` tras el merge, confirmando `PASS` (`185/185` tests), la presencia del tag `v1.5.1`, la GitHub Release *Latest* y la sección `## [v1.5.1] - 2026-12-17` en `CHANGELOG.md`.
- **Plan de Rollback (Reversión Determinista):**
  - **Criterio de activación:** Fallo crítico S1 en validación post-despliegue, degradación grave o regresión de seguridad.
  - **Procedimiento de reversión:**
    1. Detener la promoción del artefacto y revertir el commit de merge en `main` mediante Pull Request de reversión (`git revert -m 1 MERGE_SHA`) o redesplegar inmediatamente el tag estable previo (`v1.5.0`).
    2. Ejecutar rollback `Down` de migraciones de configuración/esquema si aplicara y verificar restauración del servicio.
    3. Abrir expediente `HOTFIX-XXX` según `specs/SDD_FRAMEWORK.md §8.5` para causa raíz y regresión.

---

## 5. Aprobación Formal Gate 6 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA y comandos CLI tienen prohibido marcar esta casilla por su cuenta):
- [x] **Gate 6 Approved (Human Sign-off):** Alcance de la release, checklist CI/CD, análisis de riesgos, migraciones y plan de despliegue/rollback revisados y aprobados para integrar en main (Authorized by PO in chat on 2026-12-17T09:09:57+01:00).
