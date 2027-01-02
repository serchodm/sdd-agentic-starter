# Especificación Funcional: Carril Ligero Basado en Riesgo (`/micro-change`, `MICRO-XXX`)

- **ID de la Feature**: `FWK-023-micro-change`
- **RFC Asociado**: [`RFC-013`](../../rfcs/RFC-013-frictionless-adoption-and-gate-digest.md) (`Aceptado`)
- **Versión Objetivo**: `v1.7.0`
- **Estado**: `Approved` *(Gate 1 aprobado explícitamente por el Stakeholder Humano el `2027-01-01`)*
- **Analista Funcional (Ingeniería de Requisitos)**: `@functional-analyst`
- **Tech Lead**: `@orchestrator`
- **Sub-Gate 2V (Visual)**: `N/A` *(Carril de gobernanza CLI, plantilla Markdown, skill de agente y guardias deterministas offline sin pantallas gráficas `SCR-###`)*
- **Fecha de Creación**: 2027-01-01
- **Última Actualización**: 2027-01-01

---

## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)
> 👤 **Capa de Decisión Humana (Obligatoria en `01-spec.md` y en la presentación por pantalla del chat al pedir Sign-off de Gate 1):** Explica sin jerga interna ni siglas crípticas qué va a aprobar el Stakeholder / Product Owner.

### 🎯 Objetivo en una frase
Incorporar un carril ligero y seguro (`/micro-change`, `MICRO-XXX`) que permita realizar micro-ajustes evolutivos de bajo riesgo (máximo `3` archivos y `80` líneas de cambio) con **un solo documento compacto, una única firma humana sellada con SHA-256 y pruebas obligatorias**, bloqueando automáticamente cualquier intento de tocar zonas críticas o superar ese tamaño.

### 📋 Qué se va a hacer, punto por punto (explicado sencillo)
1. **Un único documento compacto (`specs/micro/MICRO-XXX-<slug>.md`) en lugar de tres ficheros separados:** Para retoques evolutivos pequeños que no son bugs (textos, constantes locales, ajustes menores de formato o componentes acotados), una nueva plantilla `10-micro-change.template.md` y la skill `/micro-change` reúnen en una sola ficha el resumen en lenguaje sencillo (`§0`), de `1` a `3` requisitos claros, al menos un escenario de prueba, la lista cerrada de `1` a `3` archivos exactos permitidos (`ALLOWED_FILES`), el comando de verificación obligatoria y una única casilla de aprobación humana (`[ ] Micro-Gate Approved`).
2. **Sellado criptográfico y ficha *Decision Digest* integrados de serie:** Podrás activar el micro-cambio (`./sdd work-item set MICRO-XXX`), revisar su ficha resumen con `./sdd gate-digest` y sellar tu firma con `./sdd approve-gate`, que comprobará que no haya riesgos abiertos antes de emitir el sello SHA-256 y desbloquear la edición.
3. **Doble barrera automática de tamaño (`<= 3` archivos y `<= 80` líneas de diff):** Tanto el guardián en vivo antes de cada edición (`PreToolUse`) como la verificación continua (`./sdd ci-verify` y `./sdd healthcheck`) vigilan que solo se editen los archivos exactos declarados en `ALLOWED_FILES` y que la suma de líneas añadidas y borradas del cambio no pase de `80` líneas. Si el cambio intenta tocar un 4.º archivo o superar `80` líneas, se bloquea de inmediato pidiendo abrir una funcionalidad (`FEAT-XXX`) o petición de cambio (`CR-XXX`) completa.
4. **Prohibición automática sobre zonas críticas y sensibles:** El carril `MICRO-XXX` rechaza de forma automática cualquier archivo en el motor interno del framework (`.agents/`, `scripts/`, `.github/`, `.githooks/`, `specs/STACK.md`, contenedores/dependencias base), migraciones o esquemas de base de datos (`DDBB/`, `migrations/`, `*.sql`, `schema.prisma`, `alembic/`), zonas congeladas o marcadas críticas en el mapa del proyecto (`legacy-readonly` o `critical: true`) y rutas de seguridad, autenticación, criptografía, pagos o secretos (`auth`, `security`, `crypto`, `jwt`, `oauth`, `billing`, `secrets`).
5. **Trazabilidad completa, pruebas en verde e integración con Releases (`Gate 6`):** Ningún `MICRO-XXX` puede cerrarse sin ejecutar su comando de pruebas en verde y dejar constancia en `specs/BACKLOG.md` y `docs/traceability/TRACEABILITY-MATRIX.md`; además, una vez marcado `Done` queda protegido como histórico inmutable y se recoge automáticamente en `CHANGELOG.md` al preparar una release.

### 🛡️ Qué NO se toca / Límites claros
- **Cero atajos sobre tu firma humana ni sobre funcionalidades `Done` (`RN-SDD-HUMAN-GATE-OWNERSHIP` y `RN-SDD-IMMUTABLE-DONE`):** Ningún agente puede marcar `[x] Micro-Gate Approved` por su cuenta, ni editar código sin sello SHA-256 válido, ni modificar carpetas históricas `specs/features/FEAT-XXX-*/` ya terminadas.
- **No sustituye a `FEAT-XXX`, `CR-XXX` ni `BUG-XXX` fuera de su perímetro:** Cualquier cambio en seguridad, base de datos, infraestructura, zonas `legacy-readonly`/`critical` o con más de `3` archivos u `80` líneas sigue exigiendo obligatoriamente la tríada completa de 3 puertas.
- **Sin dependencias externas ni sobrecarga de contexto:** Todo funciona 100 % offline con la librería estándar de Python, manteniendo todos los archivos `.py` en `<= 500` líneas (`OVER_500=0`) y el presupuesto activo de `.agents/` muy por debajo de `25,000` tokens.

---

## 1. Resumen, Contexto y Claridad Epistémica (`morluto/rea`)
- **Problema y Valor de Negocio**: Con `FWK-031` (`v1.6.1`, claridad de doble capa en Gate 1) y `FWK-024` (`v1.7.0` P0, `./sdd gate-digest` integrado en `./sdd approve-gate`), la revisión de tríadas SDD es rápida y segura, pero los micro-ajustes evolutivos no defectuosos (copy, constantes locales, formateo menor de salida o pequeños ajustes de UI/lógica sin impacto arquitectónico) siguen exigiendo crear 3 documentos Markdown, firmar 3 puertas y emitir 3 sellos SHA-256. Completar el segundo pilar de `RFC-013` (`FWK-023`, `P1`) elimina esa fricción ceremonial mediante un carril único basado objetivamente en riesgo (`MICRO-XXX`), cerrando el alcance íntegro de la release `v1.7.0`.
- **Hechos Observados (Observations)**:
  1. Varios scripts donde `MICRO-XXX` debe integrarse están próximos al techo duro de `500` líneas: `.agents/scripts/sdd_healthcheck.py` (`498L`), `.agents/scripts/sdd_code_gate_guard.py` (`494L`), `scripts/sdd_ci.py` (`492L`), `scripts/sdd_ownership.py` (`499L`), `scripts/sdd_gate_digest.py` (`461L`), `scripts/sdd_release.py` (`459L`) y `scripts/sdd_gate_seal.py` (`453L`), mientras `scripts/sdd_cli.py` (`269L`), `scripts/sdd_sync.py` (`400L`) y `.agents/scripts/sdd_immutable_feature_guard.py` (`357L`) disponen de margen amplio.
  2. El presupuesto activo actual de `.agents/` (`.md`, `.json`, `.yaml`, `.yml` excluyendo `references/` y `worktree_states/`) es de `95,403 B` (`23,850.75 / 25,000` tokens), dejando `4,597 B` libres; `RFC-013 §4.4` asigna a `FWK-023` un incremento máximo de `<= 1,500 B` netos en `.agents/` (skill `.agents/skills/micro-change/SKILL.md` `<= 25L` y `<= 1,200 B`).
  3. Actualmente existen `28` Core Agent Skills en `.agents/skills/` (verificadas en `tests/test_sdd_governance.py` `493L`) y `109` Pack Skills (`137` totales); añadir `micro-change` eleva el inventario canónico a `29` Core Agent Skills (`138` totales).
  4. `scripts/sdd_sync.py` sincroniza automáticamente `scripts/`, `specs/templates/`, `specs/SDD_FRAMEWORK.md` y `.agents/skills/`, sin tocar `specs/micro/` en proyectos consumidores (preservación automática de artefactos del consumidor).
- **Restricciones Derivadas (Derivations)**:
  1. Toda la lógica específica del carril ligero (parseo y validación de `specs/micro/MICRO-XXX-<slug>.md`, clasificación de zonas prohibidas/sensibles, verificación de `ALLOWED_FILES` sin globs, cálculo de presupuesto `<= 3` archivos y `<= 80L` de diff git + edición prospectiva `PreToolUse`, adaptación a `GateDigestReport` y auditoría de cierre) debe encapsularse en un módulo dedicado `scripts/sdd_micro_change.py` (`<= 500L`, stdlib-only), conectándose con `sdd_code_gate_guard.py`, `sdd_healthcheck.py`, `sdd_ci.py`, `sdd_gate_seal.py`, `sdd_gate_digest.py`, `sdd_ownership.py`, `sdd_release.py`, `sdd_git_state.py` y `sdd_cli.py` mediante delegaciones mínimas que mantengan **todos** los `.py` en `<= 500L` (`OVER_500=0`).
  2. La batería de aceptación 100 % offline debe residir en un módulo nuevo `tests/test_sdd_micro_change.py` (`<= 500L`), actualizando en `tests/test_sdd_governance.py` (`<= 500L`) la aserción de inventario de `28` a `29` Core Skills.

---

## 1.1. Fuentes Registradas y Trazabilidad (`SRC-###`)

| ID Fuente | Tipología / Origen | Fecha | Notificado por | Descripción / Contenido Facilitado |
|---|---|---|---|---|
| `SRC-001` | Chat / Directriz PO + `RFC-013` | 2027-01-01 | Usuario (PO) | Decisión explícita en chat (*"la opcion 2 hacemos"*) de completar `FWK-023` antes de publicar `v1.7.0`, cerrando el Pilar 3 de `RFC-013` (`Aceptado`): carril `/micro-change` (`MICRO-XXX`, `specs/micro/MICRO-XXX-<slug>.md`, plantilla `10-micro-change.template.md`, skill `<= 25L`, `<= 3` archivos exactos, `<= 80L` diff, 1 firma humana + sello SHA-256, tests DoD obligatorios y exclusión estricta de zonas críticas). |
| `SRC-002` | Auditoría Empírica del Workspace (`post-FWK-024`) | 2027-01-01 | `@orchestrator` | Medición exacta de líneas en `sdd_healthcheck.py` (`498L`), `sdd_code_gate_guard.py` (`494L`), `sdd_ci.py` (`492L`), `sdd_ownership.py` (`499L`), `sdd_gate_digest.py` (`461L`), `sdd_gate_seal.py` (`453L`), `sdd_release.py` (`459L`), `sdd_cli.py` (`269L`), `test_sdd_governance.py` (`493L`) y presupuesto activo `.agents/` (`95,403 B` / `23,850.75` tokens). |

---

## 1.2. Registro de Ambigüedades y Cuestiones Pendientes (`AMB-###`)

| ID | Descripción de la Ambigüedad / Conflicto | Requisitos Afectados | Pregunta Directa para el PO | Impacto Funcional | Estado |
|---|---|---|---|---|---|
| `AMB-001` | Cómputo de los artefactos de metadatos SDD del propio ciclo (`specs/micro/MICRO-XXX-<slug>.md`, `specs/BACKLOG.md`, `docs/traceability/TRACEABILITY-MATRIX.md` y `.agents/{active_work_item.json,ACTIVE_STATE.md}`) frente al presupuesto `<= 3` archivos y `<= 80L` de diff. | `RF-2303`, `RF-2305` | N/A — Resuelto por coherencia directa con `RFC-013 §2.3`: el presupuesto `1..3` archivos y `insertions + deletions <= 80` líneas aplica exclusivamente al payload de código/tests declarado en `ALLOWED_FILES`; los metadatos obligatorios del propio expediente (`specs/micro/MICRO-XXX-<slug>.md`, `specs/BACKLOG.md`, `docs/traceability/TRACEABILITY-MATRIX.md` y punteros `.agents/`) están permitidos como trazabilidad SDD, mientras que cualquier otro archivo modificado fuera de `ALLOWED_FILES` se bloquea *fail-closed* (`UNAUTHORIZED_MICRO_FILE`). | Permite documentar y trazar el `MICRO-XXX` sin consumir el presupuesto de código ni abrir huecos a archivos no declarados. | `Resolved` |
| `AMB-002` | Criterio determinista para detectar patrones sensibles (`auth`, `security`, `crypto`, `jwt`, `oauth`, `billing`, `secrets`) sin falsos positivos léxicos sobre palabras no relacionadas (p. ej. `author.ts`) y soporte de `critical: true` en `sdd:ownership-map`. | `RF-2304` | N/A — Resuelto en `RFC-013 §2.3`: tokenización determinista de segmentos de ruta y nombres de archivo por separadores (`/`, `_`, `-`, `.` y transiciones `camelCase`) contra el conjunto cerrado de tokens sensibles (`auth`, `authn`, `authz`, `security`, `crypto`, `jwt`, `oauth`, `billing`, `payment`, `payments`, `secret`, `secrets`), además de prefijos/patrones exactos de arnés/infra/DDL y zonas `governance: legacy-readonly` o `critical: true` en `sdd:ownership-map`. | Bloqueo 100 % predecible de rutas sensibles sin falsos positivos accidentales. | `Resolved` |
| `AMB-003` | Representación de un expediente de archivo único (`specs/micro/MICRO-XXX-<slug>.md`) en `.agents/active_work_item.json`, sellos SHA-256 (`sdd approve-gate`), `sdd gate-digest` y ramas Git (`sdd_git`). | `RF-2301`, `RF-2302`, `RF-2307` | N/A — Resuelto en `RFC-013 §2.3`: `spec_dir` almacena la ruta POSIX relativa del expediente `specs/micro/MICRO-XXX-<slug>.md`, el sello SHA-256 se registra en `gate_seals["micro"]` (y comentario inline `<!-- sdd:gate-seal gate=micro sha256=... -->`) activando `micro_gate_approved: true` y `approved_by_human: true`, `gate-digest` expone `work_item_kind: "MICRO"`, y `sdd_git` resuelve ramas `MICRO-XXX` con `prefix_change` (`change/MICRO-XXX`). | Integración uniforme de extremo a extremo con `work-item`, `gate-digest`, `approve-gate`, `verify-gates`, `ci-verify` y `release`. | `Resolved` |

---

## 2. Historias de Usuario y Casos de Uso

### Historia 1 (`US-2301`): Ejecución Ágil y Gobernada de un Micro-Cambio de Bajo Riesgo (`/micro-change`)
> **Como** desarrollador o Tech Lead que necesita aplicar un micro-ajuste evolutivo acotado (`<= 3` archivos, `<= 80` líneas) fuera de zonas críticas,
> **Quiero** formalizarlo en un único documento `specs/micro/MICRO-XXX-<slug>.md` con resumen sencillo (`§0`), `1..3` requisitos EARS/`En Sencillo`, lista cerrada `ALLOWED_FILES`, comando de tests DoD y una sola firma humana sellada con `./sdd approve-gate`,
> **Para que** pueda entregar mejoras pequeñas sin la sobrecarga de 3 documentos/firmas manteniendo trazabilidad criptográfica y pruebas verificadas.

### Historia 2 (`US-2302`): Contención Automática *Fail-Closed* ante Escalada de Tamaño o Zonas Críticas
> **Como** responsable de arquitectura y seguridad del repositorio,
> **Quiero** que `sdd approve-gate`, el hook `PreToolUse` (`sdd_code_gate_guard.py`), `sdd healthcheck` y `sdd ci-verify` bloqueen automáticamente cualquier `MICRO-XXX` que intente tocar zonas críticas (arnés, migraciones SQL/DDL, `legacy-readonly`, `critical: true`, auth/crypto/billing/secrets), archivos fuera de `ALLOWED_FILES` o superar `3` archivos u `80` líneas de diff,
> **Para que** el carril ligero jamás pueda utilizarse como atajo para introducir cambios de riesgo o *scope creep* sin pasar por `FEAT-XXX` / `CR-XXX`.

### Historia 3 (`US-2303`): Visibilidad en *Decision Digest*, Trazabilidad 0DD Ligera y `CHANGELOG.md` (`Gate 6`)
> **Como** Stakeholder Humano o Release Manager,
> **Quiero** inspeccionar cualquier `MICRO-XXX` con `./sdd gate-digest`, impedir auto-aprobaciones de `[x] Micro-Gate Approved` por agentes, bloquear `MICRO-XXX` ya cerrados (`Done`) frente a reediciones y ver los micro-cambios completados reflejados en `specs/BACKLOG.md`, `TRACEABILITY-MATRIX.md` y `CHANGELOG.md`,
> **Para que** la auditoría y las releases `Gate 6` conserven el estándar Zero Documentation Debt (0DD) sin cambios fantasma.

---

## 3. Alcance (Scope)

### ✅ Dentro del Alcance (In-Scope)
- Plantilla `specs/templates/10-micro-change.template.md` (`0` bytes en `.agents/`) para expedientes de archivo único `specs/micro/MICRO-XXX-<slug>.md` (`§0` sencillo, `1..3` cláusulas EARS + `En Sencillo`, `>= 1` escenario BDD, `ALLOWED_FILES` `1..3` rutas exactas sin comodines, comando DoD determinista y `- [ ] **Micro-Gate Approved (Human Sign-off)**`).
- Core Agent Skill `.agents/skills/micro-change/SKILL.md` (`<= 25L`, `< 1,200 B`, frontmatter `< 220` caracteres) documentando el flujo `/micro-change`.
- Nuevo motor determinista offline `scripts/sdd_micro_change.py` (`<= 500L`, stdlib-only) e integración con:
  - `scripts/sdd_cli.py` (`./sdd work-item set MICRO-XXX`),
  - `scripts/sdd_gate_digest.py` (`./sdd gate-digest` para `MICRO-XXX`),
  - `scripts/sdd_gate_seal.py` (`./sdd approve-gate` y `./sdd verify-gates` con `gate_seals["micro"]` e inline `gate=micro`),
  - `scripts/sdd_ownership.py` (atributo opcional `critical: bool = False` en `OwnershipZone`),
  - `.agents/scripts/sdd_code_gate_guard.py` (anti-autoaprobación de `Micro-Gate Approved`, validación de `ALLOWED_FILES`, exclusión de zonas críticas y presupuesto prospectivo `<= 3` archivos / `<= 80L` diff),
  - `.agents/scripts/sdd_immutable_feature_guard.py` y `.agents/scripts/sdd_healthcheck.py` (validación estructural/anti-inyección de `specs/micro/`, huérfanos en `specs/BACKLOG.md` e inmutabilidad de `MICRO-XXX` en estado `Done`),
  - `scripts/sdd_ci.py` (verificación CI de sellos, `ALLOWED_FILES`, zonas críticas y diff `<= 3` archivos / `<= 80L`),
  - `scripts/sdd_git_state.py` y `scripts/sdd_release.py` (prefijo `change/MICRO-XXX`, bloqueo de `MICRO-XXX` abiertos en `Gate 6` e inclusión en `CHANGELOG.md`).
- Actualización normativa en `specs/SDD_FRAMEWORK.md`, suite offline `tests/test_sdd_micro_change.py` (`<= 500L`), ajuste de inventario `29` Core Skills en `tests/test_sdd_governance.py` (`<= 500L`) y cierre bilingüe Gate 5 0DD (incluyendo cierre de `RFC-013` a `Implementado / Done`).

### 🚫 Fuera del Alcance (Out-of-Scope)
- Permitir `MICRO-XXX` sobre archivos del arnés SDD (`.agents/`, `scripts/`), migraciones DDL, infraestructura/contenedores, zonas `legacy-readonly`/`critical: true` o módulos sensibles (`auth`, `security`, `crypto`, `jwt`, `oauth`, `billing`, `secrets`).
- Uso de comodines (`*`, `?`, `[`, `**`) en `ALLOWED_FILES` o ampliación por encima de `3` archivos u `80` líneas de diff.
- Ejecución automática de colas pre-selladas (`/autopilot` / `FWK-029`, planificado para `v1.8.0`).

---

## 4. Requisitos del Sistema bajo Protocolo EARS (Easy Approach to Requirements Syntax)
> ⚠️ **Obligatorio**: Todo requisito se formula con uno de los patrones canónicos EARS ([`.agents/rules/03-ears-requirements.md`](file:///c:/Projects/sdd-agentic-starter/.agents/rules/03-ears-requirements.md)) acompañado de su traducción práctica en `En Sencillo`.

| ID Requisito | Fuente | Patrón EARS | Cláusula EARS (Sintaxis Formal Canónica) | En Sencillo (Qué significa en la práctica) | Componente Afectado |
|---|---|---|---|---|---|
| `RF-2301` | `SRC-001`, `AMB-003` | `Ubiquitous` | `El sistema SDD deberá soportar expedientes de carril ligero en un único artefacto Markdown "specs/micro/MICRO-XXX-<slug>.md" (basado en "specs/templates/10-micro-change.template.md" y guiado por la skill ".agents/skills/micro-change/SKILL.md") que contenga el resumen sencillo "§0", entre 1 y 3 requisitos EARS con columna "En Sencillo", al menos 1 escenario BDD, una lista cerrada "ALLOWED_FILES" de 1 a 3 rutas exactas sin comodines, un comando DoD seguro obligatorio y la casilla única "[ ] Micro-Gate Approved (Human Sign-off)".` | Los micro-cambios se definen en una sola ficha clara bajo `specs/micro/` con resumen sencillo, hasta 3 requisitos, prueba obligatoria, hasta 3 archivos exactos y una única casilla de firma humana. | `specs/templates/10-micro-change.template.md`, `.agents/skills/micro-change/SKILL.md`, `scripts/sdd_micro_change.py` |
| `RF-2302` | `SRC-001`, `AMB-003` | `Event-driven` | `CUANDO el usuario active un expediente con "./sdd work-item set MICRO-XXX", consulte "./sdd gate-digest" o ejecute "./sdd approve-gate" / "./sdd verify-gates", el sistema SDD deberá activar el expediente en "PENDING_APPROVAL" sin autoaprobarlo, generar su Decision Digest de 4 dimensiones ("work_item_kind: MICRO") y, tras verificar la firma humana "[x] Micro-Gate Approved" fuera de comentarios/fences y cero banderas "BLOCKER", sellarlo con SHA-256 en "gate_seals['micro']" (e inline "gate=micro") transicionando el estado a "IN_PROGRESS".` | Puedes activar cualquier `MICRO-XXX`, ver su ficha resumen con `gate-digest` y sellar tu firma humana con `approve-gate` igual que en una feature normal, pero en un solo paso. | `scripts/sdd_cli.py`, `scripts/sdd_gate_digest.py`, `scripts/sdd_gate_seal.py`, `scripts/sdd_micro_change.py` |
| `RF-2303` | `SRC-001`, `AMB-001` | `State-driven` | `MIENTRAS el work item activo sea un expediente "MICRO-XXX" sellado, el sistema SDD deberá permitir ediciones sobre rutas de código o tests únicamente si la ruta objetivo coincide exactamente con uno de los 1..3 ficheros declarados en "ALLOWED_FILES" y el diff acumulado de payload frente a la rama base (incluyendo la edición prospectiva en curso) se mantiene en "<= 3" archivos y "<= 80" líneas modificadas ("insertions + deletions <= 80").` | Mientras trabajas en un `MICRO-XXX`, el sistema solo deja tocar los archivos exactos que autorizaste en `ALLOWED_FILES` y vigila en cada edición que el cambio total no pase de 3 archivos ni de 80 líneas. | `.agents/scripts/sdd_code_gate_guard.py`, `scripts/sdd_micro_change.py`, `scripts/sdd_ci.py` |
| `RF-2304` | `SRC-001`, `AMB-002` | `Unwanted` | `SI un expediente "MICRO-XXX" declara en "ALLOWED_FILES" o intenta modificar rutas del arnés/gobernanza/infra (".agents/**", ".sdd/**", "scripts/**", ".githooks/**", ".github/**", "specs/**", "pyproject.toml", "*compose*.yml", "Dockerfile*"), migraciones o esquemas DDL ("DDBB/**", "migrations/**", "*.sql", "schema.prisma", "alembic/**"), zonas "governance: legacy-readonly" o "critical: true" en "sdd:ownership-map", o rutas con tokens sensibles ("auth", "authn", "authz", "security", "crypto", "jwt", "oauth", "billing", "payment", "payments", "secret", "secrets"), ENTONCES el sistema SDD deberá bloquear fail-closed tanto "./sdd approve-gate" como el hook PreToolUse y "./sdd ci-verify" exigiendo promoción a "FEAT-XXX" o "CR-XXX".` | Si alguien intenta usar un micro-cambio para tocar el motor SDD, bases de datos, Docker, zonas antiguas/críticas o módulos de login, seguridad, pagos o secretos, el sistema lo rechaza en seco y exige abrir un expediente completo. | `scripts/sdd_micro_change.py`, `scripts/sdd_ownership.py`, `.agents/scripts/sdd_code_gate_guard.py`, `scripts/sdd_ci.py` |
| `RF-2305` | `SRC-001`, `AMB-001` | `Unwanted` | `SI durante un expediente "MICRO-XXX" el diff frente a la rama base o una edición en curso supera 3 archivos de payload, excede 80 líneas modificadas ("insertions + deletions > 80"), modifica cualquier archivo ajeno a "ALLOWED_FILES" y a los metadatos de trazabilidad permitidos ("specs/micro/MICRO-XXX-*.md", "specs/BACKLOG.md", "docs/traceability/TRACEABILITY-MATRIX.md", ".agents/*"), o carece de comando DoD seguro / requisitos válidos (1..3 cláusulas EARS y >= 1 BDD), ENTONCES el sistema SDD deberá rechazar fail-closed la operación con código de bloqueo explícito.` | En cuanto el cambio intenta crecer a 81 líneas, tocar un archivo fuera de la lista permitida o saltarse el comando de tests, el guardián frena la edición o falla la validación indicando que debe promoverse a `FEAT-XXX` o `CR-XXX`. | `scripts/sdd_micro_change.py`, `.agents/scripts/sdd_code_gate_guard.py`, `.agents/scripts/sdd_healthcheck.py`, `scripts/sdd_ci.py` |
| `RF-2306` | `SRC-001` | `Unwanted` | `SI una herramienta de agente intenta escribir o marcar "[x] Micro-Gate Approved" en "specs/micro/MICRO-*.md" sin que estuviera previamente firmado, o intenta modificar/reactivar un expediente "MICRO-XXX" (o "FEAT-XXX") ya registrado como "Done" en "specs/BACKLOG.md", ENTONCES el sistema SDD deberá denegar fail-closed la operación preservando "RN-SDD-HUMAN-GATE-OWNERSHIP" y "RN-SDD-IMMUTABLE-DONE".` | Ningún agente de IA puede auto-firmarse la casilla `Micro-Gate Approved` ni reescribir a posteriori un micro-cambio o feature que ya esté cerrado como `Done`. | `.agents/scripts/sdd_code_gate_guard.py`, `.agents/scripts/sdd_immutable_feature_guard.py`, `.agents/scripts/sdd_healthcheck.py` |
| `RF-2307` | `SRC-001`, `AMB-003` | `Event-driven` | `CUANDO se ejecuten "./sdd healthcheck", "./sdd ci-verify", "./sdd git" o "./sdd release" en un repositorio con expedientes "MICRO-XXX", el sistema SDD deberá resolver ramas "change/MICRO-XXX", verificar ausencia de prompt-injection y registro en "specs/BACKLOG.md", bloquear "Gate 6" si existe algún "MICRO-XXX" abierto e incluir los "MICRO-XXX" en estado "Done" dentro de "CHANGELOG.md".` | El resto de herramientas del framework (`git`, `healthcheck`, `ci-verify` y `release`) reconocen los `MICRO-XXX` de principio a fin: crean su rama, impiden sacar una release si queda alguno a medias y los listan en el `CHANGELOG.md`. | `.agents/scripts/sdd_healthcheck.py`, `scripts/sdd_ci.py`, `scripts/sdd_git_state.py`, `scripts/sdd_release.py` |
| `RF-2308` | `SRC-001`, `SRC-002` | `Ubiquitous` | `El sistema SDD deberá implementar todo el soporte de "FWK-023" de forma 100 % offline con la librería estándar de Python 3.12+, rechazando symlinks/junctions y escapes de ruta, manteniendo el 100 % de archivos ".py" en "<= 500" líneas ("OVER_500=0"), el contexto activo de ".agents/" por debajo de "25,000" tokens (delta neto "<= 1,500 B") y la sincronización limpia en "./sdd sync".` | Todo se construye sin librerías externas ni red, bloqueando enlaces trucados, respetando el límite de 500 líneas por archivo Python y de 25.000 tokens en `.agents/`, y sincronizándose limpiamente a proyectos derivados. | `scripts/sdd_micro_change.py`, `.agents/skills/micro-change/SKILL.md`, `tests/test_sdd_micro_change.py`, `tests/test_sdd_governance.py` |

---

## 4.1. Reglas de Negocio Vinculantes (`RN-###`)
1. **RN-2301 Lista Cerrada `ALLOWED_FILES` Sin Comodines (*Exact File Allowlist*)**: `ALLOWED_FILES` en `specs/micro/MICRO-XXX-<slug>.md` debe contener entre `1` y `3` rutas POSIX relativas a `repo_root` normalizadas, sin comodines (`*`, `?`, `[`, `**`), sin escapes `..`, sin symlinks/junctions y sin directorios genéricos.
2. **RN-2302 Presupuesto Duro `<= 3` Archivos y `<= 80` Líneas (*Hard Micro-Diff Ceiling*)**: El presupuesto `insertions + deletions <= 80` líneas y `<= 3` archivos se evalúa sobre el diff real frente al `merge-base` de la rama de integración (`develop` / `base_branch`) incluyendo cambios en árbol de trabajo no comiteados (y la edición prospectiva en `PreToolUse`). Solo se excluyen del cómputo de `80L` los metadatos propios del ciclo SDD (`specs/micro/MICRO-XXX-<slug>.md`, `specs/BACKLOG.md`, `docs/traceability/TRACEABILITY-MATRIX.md` y `.agents/{active_work_item.json,ACTIVE_STATE.md,worktree_states/*}`); cualquier otro fichero modificado fuera de `ALLOWED_FILES` dispara bloqueo `UNAUTHORIZED_MICRO_FILE`.
3. **RN-2303 Exclusión Innegociable de Zonas Críticas (*Zero Critical-Zone Shortcuts*)**: Ningún `MICRO-XXX` puede incluir en `ALLOWED_FILES` ni modificar rutas del arnés/gobernanza/infra, migraciones DDL/SQL/schemas, zonas `legacy-readonly` o `critical: true` en `sdd:ownership-map`, ni rutas con tokens sensibles de autenticación, seguridad, criptografía, pagos o secretos.
4. **RN-2304 Cardinalidad Funcional Acotada y DoD Seguro**: Un `MICRO-XXX` contiene exactamente `1..3` requisitos EARS con columna `En Sencillo`, `0` ambigüedades `AMB-###` abiertas, `>= 1` escenario BDD y `1` comando de verificación DoD no vacío validado sin metacaracteres de inyección (`split_safe_chained_command`).
5. **RN-2305 Autoridad Humana e Inmutabilidad Post-Cierre**: La casilla `[x] Micro-Gate Approved (Human Sign-off)` solo puede marcarla el humano (bloqueada frente a escritura por herramientas de IA en `PreToolUse` y sanitizada contra comentarios/fences), exige sello SHA-256 vía `./sdd approve-gate` antes de editar código, y una vez que `MICRO-XXX` pasa a `Done` en `specs/BACKLOG.md` su fichero `specs/micro/MICRO-XXX-<slug>.md` queda inmutable en solo lectura.
6. **RN-2306 Economía Estricta de Contexto y Modularidad (`OVER_500=0`)**: `.agents/skills/micro-change/SKILL.md` no superará `25` líneas ni `1,200 B` (delta total en `.agents/` `<= 1,500 B`, total activo `< 97,000 B` / `< 24,250` tokens), y todos los ficheros `.py` del repositorio permanecerán en `<= 500` líneas.

---

## 4.2. Example Mapping (Datos Concretos de Entrada / Salida)

| Regla Asociada | Caso de Ejemplo | Datos de Entrada (Input Real) | Estado / Precondición | Salida Esperada (Output Verificable) |
|---|---|---|---|---|
| `RN-2301` / `RF-2302` | Sellado válido de un micro-cambio de UI/copy + test | `specs/micro/MICRO-001-header-copy.md` con `§0`, `RF-001` (`En Sencillo`), `1` escenario BDD, `ALLOWED_FILES: [src/ui/Header.tsx, tests/ui/Header.test.tsx]`, `DoD: uv run pytest tests/ui/test_header.py -q` y `[x] Micro-Gate Approved` | `Gate S0` aprobado en `specs/STACK.md`; `MICRO-001` activo en `PENDING_APPROVAL` | `./sdd approve-gate --embed-inline` devuelve código `0`, imprime el *Decision Digest* (`MICRO`), incrusta `<!-- sdd:gate-seal gate=micro sha256=... -->` y actualiza `active_work_item.json` a `IN_PROGRESS` con `gate_seals["micro"]`. |
| `RN-2303` / `RF-2304` | Intento de usar `MICRO-XXX` sobre ruta de autenticación o migración SQL | `ALLOWED_FILES: [src/auth/jwt_guard.py]` o `[migrations/004_add_idx.sql]` en `MICRO-002` con `[x] Micro-Gate Approved` | `MICRO-002` activo en `PENDING_APPROVAL` | `./sdd approve-gate` aborta con código `1` y bandera `BLOCKER` `MICRO_CRITICAL_ZONE_FORBIDDEN`, sin sellar ni pasar a `IN_PROGRESS`. |
| `RN-2302` / `RF-2303` | Edición en `PreToolUse` que excede `80` líneas o toca un archivo no declarado | Hook `write_file` sobre `src/ui/Footer.tsx` (no listado en `ALLOWED_FILES`) o sobre `src/ui/Header.tsx` añadiendo `85` líneas respecto a `develop` | `MICRO-001` sellado en `IN_PROGRESS` | `sdd_code_gate_guard.py` devuelve `{"decision": "deny", "reason": "..."}` citando `UNAUTHORIZED_MICRO_FILE` o exceso del techo `<= 80` líneas y solicitando promoción a `FEAT-XXX`/`CR-XXX`. |
| `RN-2305` / `RF-2306` | Intento de auto-aprobación por agente en `specs/micro/MICRO-003.md` | Hook `edit_file` reemplazando `- [ ] **Micro-Gate Approved` por `- [x] **Micro-Gate Approved` | `MICRO-003` en borrador | `sdd_code_gate_guard.py` devuelve `{"decision": "deny"}` por violación de `RN-SDD-HUMAN-GATE-OWNERSHIP`. |

---

## 4.3. Requisitos No Funcionales y SLAs Cuantitativos (Planguage)

- **Tag**: `PERF-MICRO-23`
  - **Ambition**: Validación instantánea de expedientes `MICRO-XXX` y de su presupuesto de diff tanto en CLI como en el hook `PreToolUse`.
  - **Scale**: Milisegundos wall-clock (`ms`) para parsear, auditar zonas críticas y verificar presupuesto sobre un `MICRO-XXX`.
  - **Meter**: Medición cronometrada en `tests/test_sdd_micro_change.py` (`time.perf_counter()`).
  - **Baseline**: `N/A` (capacidad nueva; `sdd_gate_digest` actual `< 150 ms`).
  - **Target**: `< 150 ms` para validación estática/digest y `< 300 ms` con inspección `git diff` local.
  - **Constraint**: `< 600 ms` máximo admisible en entornos CI estándar (100 % offline, `0` llamadas de red).

- **Tag**: `CTX-AGENTS-23`
  - **Ambition**: Incorporar la skill `/micro-change` manteniendo un colchón holgado bajo el presupuesto activo de `25,000` tokens (`100,000 B`) en `.agents/`.
  - **Scale**: Bytes totales (`bytes / 4.0` tokens) de ficheros `.md/.json/.yaml/.yml` activos en `.agents/` (excluyendo `references/` y `worktree_states/`).
  - **Meter**: Test automatizado en `tests/test_sdd_governance.py` y `tests/test_sdd_micro_change.py`.
  - **Baseline**: `95,403 B` (`23,850.75` tokens tras `FWK-024`).
  - **Target**: `<= 96,600 B` (`<= 24,150` tokens; `.agents/skills/micro-change/SKILL.md <= 1,200 B` y `<= 25L`).
  - **Constraint**: `< 100,000 B` (`< 25,000` tokens; delta neto `<= +1,500 B` según `RFC-013 §4.4`).

- **Tag**: `MOD-PY-23`
  - **Ambition**: Preservar modularidad estricta sin desbordar ninguno de los módulos cercanos a `500L` (`sdd_healthcheck.py`, `sdd_code_gate_guard.py`, `sdd_ci.py`, `sdd_ownership.py`).
  - **Scale**: Líneas por archivo `.py` en `scripts/`, `.agents/scripts/` y `tests/`.
  - **Meter**: Auditoría automática en `tests/test_sdd_sync_and_modularity.py` y `tests/test_sdd_micro_change.py`.
  - **Baseline**: `55` archivos `.py` con máximo `499` líneas (`OVER_500 = 0`).
  - **Target**: `scripts/sdd_micro_change.py <= 470L`, `tests/test_sdd_micro_change.py <= 470L` y `0` archivos `.py > 500L`.
  - **Constraint**: `<= 500` líneas en el 100 % de archivos `.py` (`OVER_500 == 0`).

---

## 5. Criterios de Aceptación (BDD / Given-When-Then)

### Escenario 1 (`CA-2301`): Flujo completo feliz de `MICRO-XXX` (`work-item set` -> `gate-digest` -> `approve-gate` -> edición permitida -> `verify-gates`)
- **Dado que** un proyecto con `Gate S0` aprobado registra `MICRO-001` en `specs/BACKLOG.md` (`In Progress`) y crea `specs/micro/MICRO-001-copy-tweak.md` con `§0`, `2` requisitos EARS + `En Sencillo`, `1` escenario BDD, `ALLOWED_FILES` con `2` archivos (`src/app/banner.py`, `tests/test_banner.py`), comando DoD seguro y `[x] Micro-Gate Approved (Human Sign-off)`
- **Cuando** se ejecutan `./sdd work-item set MICRO-001`, `./sdd gate-digest --format json`, `./sdd approve-gate --embed-inline`, el hook `PreToolUse` sobre `src/app/banner.py` (`+12 / -4` líneas) y `./sdd verify-gates`
- **Entonces** `gate-digest` reporta `work_item_kind: "MICRO"` con `0` bloqueadores, `approve-gate` sella `gate_seals["micro"]` y pasa a `IN_PROGRESS`, `sdd_code_gate_guard.py` devuelve `"allow"` para los archivos listados en `ALLOWED_FILES` y `verify-gates` retorna `OK` (código `0`).

### Escenario 2 (`CA-2302`): Bloqueo *fail-closed* de zonas críticas, sensibles, `legacy-readonly`, `critical: true` y comodines en `ALLOWED_FILES`
- **Dado que** un expediente `MICRO-XXX` incluye en `ALLOWED_FILES` un comodín (`src/**/*.py`), más de `3` archivos, una ruta del arnés (`.agents/...`, `scripts/...`, `Dockerfile`), una migración/DDL (`migrations/001.sql`, `schema.prisma`), una zona `legacy-readonly` o `critical: true` de `sdd:ownership-map`, o una ruta sensible (`src/auth/login.py`, `src/billing/charge.py`, `src/crypto/hash.py`)
- **Cuando** se invoca `./sdd gate-digest --require-clean`, `./sdd approve-gate` o `sdd_code_gate_guard.py`
- **Entonces** el sistema rechaza *fail-closed* la operación con código `1` (o `"deny"` en el hook) reportando la bandera `BLOCKER` exacta y sin emitir sello SHA-256
- **Y** rutas no sensibles con prefijos léxicos similares (p. ej. `src/blog/author_bio.py`) no sufren falsos bloqueos.

### Escenario 3 (`CA-2303`): Enforzamiento duro de `ALLOWED_FILES` (`<= 3` archivos) y presupuesto `<= 80` líneas de diff en `PreToolUse` y `ci-verify`
- **Dado que** `MICRO-001` está sellado con `ALLOWED_FILES: [src/app/banner.py, tests/test_banner.py]`
- **Cuando** (a) un agente intenta editar un archivo no listado (`src/app/other.py`), o (b) intenta aplicar una edición en `src/app/banner.py` que eleva el diff acumulado frente a la rama base a `81` líneas (`insertions + deletions = 81`), o (c) el diff en rama ya supera `80` líneas al ejecutar `./sdd ci-verify`
- **Entonces** `sdd_code_gate_guard.py` devuelve `"deny"` en (a) y (b), y `./sdd ci-verify` devuelve `FAIL` (código `1`) en (c), exigiendo promover el cambio a `FEAT-XXX` o `CR-XXX`
- **Y** las actualizaciones de trazabilidad en `specs/micro/MICRO-001-copy-tweak.md`, `specs/BACKLOG.md` y `docs/traceability/TRACEABILITY-MATRIX.md` no consumen el presupuesto de `80` líneas de payload (`AMB-001`).

### Escenario 4 (`CA-2304`): Protección anti-autoaprobación de `Micro-Gate Approved`, anti-spoofing e inmutabilidad `Done`
- **Dado que** un agente invoca `write_file` o `edit_file` intentando introducir `[x] Micro-Gate Approved` en `specs/micro/MICRO-002.md`, o intenta editar `specs/micro/MICRO-001-copy-tweak.md` una vez que `MICRO-001` figura como `Done` en `specs/BACKLOG.md`, o coloca `[x] Micro-Gate Approved` dentro de un bloque ```` ```markdown ```` / comentario HTML
- **Cuando** se ejecutan los hooks `PreToolUse`, `./sdd approve-gate` y `./sdd healthcheck`
- **Entonces** la autoaprobación y la mutación post-`Done` son denegadas *fail-closed*, y los marcadores dentro de bloques no normativos son ignorados por completo.

### Escenario 5 (`CA-2305`): Integración con `sdd git`, `sdd healthcheck` y `sdd release` (`Gate 6` + `CHANGELOG.md`)
- **Dado que** existen expedientes `MICRO-XXX` en el repositorio
- **Cuando** se resuelven ramas en `sdd_git` (`change/MICRO-XXX`), se audita `sdd_healthcheck` y se ejecuta `./sdd release`
- **Entonces** un `MICRO-XXX` en estado `In Progress` bloquea el preflight de `Gate 6`, mientras que un `MICRO-XXX` en estado `Done` supera `healthcheck` y aparece determinísticamente en la sección de cambios de `CHANGELOG.md`.

### Escenario 6 (`CA-2306`): Seguridad anti-symlink/traversal, presupuestos (`OVER_500=0`, `< 25k` tokens, `29` Core Skills), `sdd sync` y `ci-verify` en `PASS`
- **Dado que** `FWK-023` está implementado junto con `specs/templates/10-micro-change.template.md`, `.agents/skills/micro-change/SKILL.md` y `tests/test_sdd_micro_change.py`
- **Cuando** se ejecutan la suite completa `unittest discover`, una sincronización `sdd_sync.pull_from_template` (verificando que `10-micro-change.template.md`, `sdd_micro_change.py` y `micro-change/SKILL.md` se propagan sin tocar `specs/micro/` del consumidor) y `./sdd ci-verify --mode framework`
- **Entonces** el 100 % de tests offline pasan, `.agents/` permanece `< 100,000 B` (`< 25,000` tokens, delta `<= 1,500 B`), `0` archivos `.py` superan `500` líneas y `ci-verify` finaliza en `PASS`.

---

## 6. Pre-Mortem Inverso (Anticipación de Puntos Ciegos y Fallos)

1. **Escenario de Fallo Catastrófico 1**: Inyectar código de validación `MICRO-XXX` directamente en `.agents/scripts/sdd_healthcheck.py` (`498L`), `.agents/scripts/sdd_code_gate_guard.py` (`494L`), `scripts/sdd_ownership.py` (`499L`) o `scripts/sdd_ci.py` (`492L`) supera el límite de `500` líneas y rompe la suite de modularidad en CI.
   - **Causa Oculta**: Margen residual de solo `1` a `8` líneas en esos cuatro módulos críticos.
   - **Mitigación Preventiva en Gate 1**: Concentrar toda la lógica de `MICRO-XXX` en `scripts/sdd_micro_change.py` (`<= 470L`) y realizar delegaciones de `2..4` líneas (compactando líneas equivalentes donde sea necesario) para garantizar `OVER_500=0`.
2. **Escenario de Fallo Catastrófico 2**: El contador de `<= 3` archivos y `<= 80` líneas contabiliza por error las `~65` líneas del propio documento `specs/micro/MICRO-XXX-<slug>.md` y las filas añadidas en `specs/BACKLOG.md` y `TRACEABILITY-MATRIX.md`, haciendo imposible implementar código + tests reales dentro de un `MICRO-XXX`.
   - **Causa Oculta**: Medir `git diff` bruto de toda la rama sin separar los metadatos obligatorios de gobernanza SDD del payload de producto/tests.
   - **Mitigación Preventiva en Gate 1**: Fijar `AMB-001` y `RN-2302`: medir el presupuesto `<= 3` archivos y `<= 80L` sobre `ALLOWED_FILES`, permitiendo únicamente el conjunto cerrado de metadatos SDD del expediente activo y bloqueando cualquier otro archivo como `UNAUTHORIZED_MICRO_FILE`.
3. **Escenario de Fallo Catastrófico 3**: Añadir `.agents/skills/micro-change/SKILL.md` rompe `test_fwk020_core_security_audit_and_l4_upgrades` porque `tests/test_sdd_governance.py` (`493L`) comprueba el número exacto de Core Skills (`28`).
   - **Causa Oculta**: Invariante de inventario exacto de Core Skills introducido en `FWK-022`.
   - **Mitigación Preventiva en Gate 1**: Incluir explícitamente en el alcance actualizar el inventario esperado a `29` Core Skills (`138` skills totales) en `tests/test_sdd_governance.py` (manteniéndolo `<= 500L`) y en la documentación viva 0DD en Gate 5.

---

## 7. Incógnitas y Decisiones Pendientes (`NOT_ENOUGH_INFO` — Tarjetas Rojas / Stop-the-Line)
- *(Sin incógnitas abiertas: todas las decisiones funcionales y reglas de frontera están acordadas en `RFC-013 §2.3` y formalizadas en `AMB-001`..`AMB-003`).*

---

## 8. Aprobación Formal Gate 1 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA tienen prohibido marcar esta casilla por su cuenta):
- [x] **Gate 1 Approved (Human Sign-off):** El Resumen Ejecutivo y Funcional en Lenguaje Sencillo (`§0`), el alcance funcional, los requisitos EARS + columna `En Sencillo` (`RF-2301`..`RF-2308`), reglas de negocio (`RN-2301`..`RN-2306`), ejemplos concretos, métricas Planguage y criterios BDD (`CA-2301`..`CA-2306`) han sido revisados y validados *(Autorizado por el Stakeholder Humano el `2027-01-01` — "Aprobado")*.

<!-- sdd:gate-seal gate=1 sha256=b914d877a4723c7529d06a0684116bb388864b82e2ba6281da18177ac3270d62 -->
