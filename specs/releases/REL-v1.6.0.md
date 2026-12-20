# Release Readiness (Gate 6): `REL-v1.6.0`

> **Uso obligatorio:** Generar en `specs/releases/REL-v1.6.0.md` mediante `./sdd release prepare --version 1.6.0` conforme a `specs/SDD_FRAMEWORK.md §4 (Gate 6)`. Debe permanecer no vacío, con plan de despliegue/rollback completo y sin autoaprobación para superar `./sdd release verify --version 1.6.0 --stage finish` y `.agents/scripts/sdd_healthcheck.py`.

- **ID:** `REL-v1.6.0`
- **Versión SemVer:** `v1.6.0`
- **Tag previo:** `v1.5.1`
- **Fecha objetivo:** `2026-12-20`
- **Rama de release:** `release/v1.6.0` (PR hacia `main` y backport a `develop` según `RN-SDD-BRANCH-SYNC`)
- **Estado del Documento:** `Approved`

---

## 1. Alcance y Work Items `Done`
- **Resumen ejecutivo de la release:** Entrega MINOR (`FWK-022` / `RFC-012`, `v1.6.0`) que unifica todos los procedimientos operativos Core y de Packs bajo **Agent Skills** nativas de Antigravity (`.agents/skills/<slug>/SKILL.md`, `28` Core Skills + `109` Pack Skills = `137` skills totales, descripciones `< 220c` en 3.ª persona, cero `.agents/workflows/` y cero `*.bak`), incorpora la skill core `/swarm-continue` para reanudar Sesión B en un paso con `swarm` nativo (`workspace: "share"`/`"inherit"`, protección de sellos criptográficos, aislamiento `DO NOT call read_board` en revisores Santa) con fallback limpio a `invoke_subagent`, y extrae el motor de poda transaccional `scripts/sdd_sync_prune.py` (`245L`) + `scripts/sdd_sync.py` (`387L`) con verificación de procedencia dual (*fail-closed* vía `LEGACY_WORKFLOW_LF_HASHES`, clasificación `- [REMOVE]` / `! [CONFLICT]` / `--force`, poda de directorios vacíos y rollback byte a byte). Suite offline ampliada a `193/193` tests en verde (`OVER_500=0`) con doble veredicto `NICE + NICE` en `Santa GATE_4` y `Santa GATE_5`, documentación viva bilingüe 0DD y `ADR-016`.
- **Work Items incluidos (estado `Done` en `BACKLOG.md`):**
- `FWK-022` (framework, `done`): Unificación Skills-First en Antigravity (28 Core + 109 Pack Skills), /swarm-continue y Poda Transaccional en sdd sync (v1.6.0)
- **CHANGELOG sincronizado:** Sección `## [v1.6.0] - 2026-12-20` generada y verificada en `CHANGELOG.md`.

---

## 2. Checklist Automático de Calidad y Seguridad
- [x] Cero work items abiertos (`In Progress`, `In Review`, `Blocked` en backlog o `.agents/active_work_item.json` distinto de `IDLE`/`REL-v1.6.0`).
- [x] `./sdd ci-verify` ejecutado en verde (`PASS`, `193` tests offline + `OVER_500=0` + presupuestos de tokens `.agents/` `< 25.000` y `references/` `< 15.000`).
- [x] `.agents/scripts/sdd_healthcheck.py` y `verify_architecture_boundaries.py` ejecutados en verde.
- [x] `CHANGELOG.md` actualizado de forma determinista con la versión `v1.6.0`.
- [x] Cero secretos expuestos, árbol de trabajo limpio y sin commits directos a `main`.

---

## 3. Riesgos, Breaking Changes y Migraciones
- **Breaking changes y deprecaciones:** Retirada definitiva de la carpeta heredada `.agents/workflows/` y del esquema `workflows` en `pack.json` de los 25 packs del catálogo, sustituidos por `.agents/skills/<slug>/SKILL.md` (`28` Core Skills + `109` Pack Skills, sin colisiones de slug y sin ficheros `*.bak`). Los usuarios continúan invocando los mismos comandos slash (`/continue`, `/swarm-continue`, `/gate5`, `/gate6-release`, `/santa-loop`, etc.) ahora resueltos como Agent Skills nativas.
- **Migraciones de datos / configuración / entorno:** N/A para datos persistentes ni variables de entorno. En proyectos derivados que actualicen desde `v1.5.x` a `v1.6.0` mediante `./sdd sync`: el motor transaccional `scripts/sdd_sync_prune.py` compara automáticamente cada fichero heredado en `.agents/workflows/` contra `LEGACY_WORKFLOW_LF_HASHES` (procedencia dual), elimina de forma segura los no modificados (`- [REMOVE]` + poda de directorios vacíos), protege *fail-closed* cualquier workflow personalizado por el usuario marcándolo como `! [CONFLICT]` (requiere revisión o `--force`), y ejecuta rollback byte a byte si ocurre cualquier error durante la sincronización. Para revertir (`Down`), restaurar el tag `v1.5.1` o ejecutar `git checkout v1.5.1 -- .agents/`.
- **Matriz de riesgos y mitigación:**

| Riesgo | Impacto / Probabilidad | Mitigación preventiva |
| :--- | :--- | :--- |
| Pérdida accidental de workflows personalizados en proyectos derivados durante `./sdd sync` | Alto / Bajo | Verificación *fail-closed* por hash LF (`LEGACY_WORKFLOW_LF_HASHES`) en `scripts/sdd_sync_prune.py`: los ficheros alterados se marcan como `! [CONFLICT]` sin borrarse y todo fallo dispara rollback byte a byte (cubierto por `tests/test_sdd_sync_prune.py`). |
| Contaminación de contexto o sesgo en revisiones Santa al operar en modo `/swarm-continue` | Medio / Bajo | Directiva explícita `DO NOT call read_board` para revisores Santa en `.agents/skills/swarm-continue/SKILL.md` + fallback limpio a `invoke_subagent` si no hay sesión swarm nativa activa. |
| Colisión de slugs o desbordamiento de presupuesto de tokens tras unificar 137 skills | Medio / Bajo | Validación determinista en `sdd_healthcheck.py`, `sdd_agent_generator.py --verify` y `ci-verify` (`193/193` tests offline, descripciones `< 220c`, `0` colisiones de slug y `OVER_500=0`). |
| Desincronización entre `main` y `develop` tras el merge de la PR de release | Medio / Bajo | Flujo PR-first hacia `main` con `.github/workflows/release.yml` (etiquetado `v1.6.0`, GitHub Release *Latest* y back-merge automático a `develop`). |

---

## 4. Plan de Despliegue y Rollback
- **Secuencia de despliegue:**
  1. Verificar rama `release/v1.6.0` actualizada y checks CI/CD en verde (`./sdd release verify --version 1.6.0 --stage finish`).
  2. Ejecutar `./sdd git release-finish --version 1.6.0` para abrir Pull Request hacia `main` (`RN-SDD-BRANCH-SYNC`).
  3. Tras aprobación y merge de la PR en `main`, `.github/workflows/release.yml` crea el tag `v1.6.0`, publica la GitHub Release como *Latest* e intenta el back-merge a `develop`.
- **Verificación post-despliegue (Smoke Test):**
  - Ejecutar `uv run python scripts/sdd_cli.py ci-verify --mode framework --format text` y `uv run python scripts/sdd_agent_generator.py --verify` en `main` tras el merge, confirmando `PASS` (`193/193` tests), `0` ficheros en `.agents/workflows/`, la presencia del tag `v1.6.0`, la GitHub Release *Latest* y la sección `## [v1.6.0] - 2026-12-20` en `CHANGELOG.md`.
- **Plan de Rollback (Reversión Determinista):**
  - **Criterio de activación:** Fallo crítico S1 en validación post-despliegue, degradación grave o regresión de seguridad.
  - **Procedimiento de reversión:**
    1. Detener la promoción del artefacto y revertir el commit de merge en `main` mediante Pull Request de reversión (`git revert -m 1 MERGE_SHA`) o redesplegar inmediatamente el tag estable previo (`v1.5.1`).
    2. Ejecutar rollback `Down` de migraciones de configuración/esquema si aplicara y verificar restauración del servicio.
    3. Abrir expediente `HOTFIX-XXX` según `specs/SDD_FRAMEWORK.md §8.5` para causa raíz y regresión.

---

## 5. Aprobación Formal Gate 6 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA y comandos CLI tienen prohibido marcar esta casilla por su cuenta):
- [x] **Gate 6 Approved (Human Sign-off):** Alcance de la release, checklist CI/CD, análisis de riesgos, migraciones y plan de despliegue/rollback revisados y aprobados para integrar en main (Authorized by PO in chat on 2026-12-20T12:00:05+01:00).
