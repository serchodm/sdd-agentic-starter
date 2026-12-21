# Especificación Funcional: Gate 1 Dual-Layer Clarity — Resumen Ejecutivo y Funcional Sencillo Integrado en `01-spec.md` y en la Presentación de Sign-off

- **ID de la Feature**: `FWK-031-gate1-dual-layer-clarity`
- **RFC Asociado**: [`RFC-017`](../../rfcs/RFC-017-gate1-dual-layer-clarity.md) (`Aceptado`)
- **Versión Objetivo**: `v1.6.1`
- **Estado**: `Approved` *(Gate 1 aprobado por el Stakeholder Humano el `2026-12-21`)*
- **Analista Funcional (Ingeniería de Requisitos)**: `@functional-analyst`
- **Tech Lead**: `@orchestrator`
- **Sub-Gate 2V (Visual)**: `N/A` *(Mejora normativa, de plantillas Markdown, prompts de agentes y tests offline sin pantallas `SCR-###`)*
- **Fecha de Creación**: 2026-12-21
- **Última Actualización**: 2026-12-21

---

## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)

### 🎯 Objetivo en una frase
Hacer que cualquier persona (Product Owner, negocio o desarrollador) entienda de un vistazo, punto por punto y sin jerga técnica qué va a aprobar en **Gate 1** —tanto leyendo el principio de `01-spec.md` como leyendo el mensaje del agente en el chat—, manteniendo intacto el 100 % de la precisión técnica formal (EARS y pruebas BDD) para los agentes constructores y auditores.

### 📋 Qué se va a hacer, punto por punto (explicado sencillo)
1. **Portada en lenguaje sencillo al inicio de cada `01-spec.md` (Features nuevas y Change Requests):** Tanto la plantilla de nuevas funcionalidades (`01-functional-spec.template.md`) como la de cambios sobre funcionalidades existentes (`04-change-request-spec.template.md`) empezarán con un bloque obligatorio `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)` dividido en tres partes directas: `🎯 Objetivo en una frase`, `📋 Qué se va a hacer, punto por punto (explicado sencillo)` y `🛡️ Qué NO se toca / Límites claros`.
2. **Traducción práctica fila por fila junto a cada requisito formal EARS:** En la tabla de requisitos de `01-spec.md` (y en la nueva tabla alineada de requisitos delta EARS para Change Requests), cada requisito `RF-###` tendrá al lado de su frase formal EARS una columna obligatoria llamada **`En Sencillo (Qué significa en la práctica)`** que explica en palabras cotidianas qué hace realmente esa regla.
3. **Presentación clara obligatoria en el chat al pedir tu firma de Gate 1:** Las instrucciones de `@functional-analyst`, `@orchestrator` y las reglas de Gate 1 obligarán a que, cada vez que el agente te pida aprobar Gate 1 en el chat, te muestre en pantalla ese resumen claro punto por punto (`🎯 Objetivo en una frase` + `📋 Qué se va a hacer, punto por punto` + `🛡️ Qué NO se toca` + enlace a `01-spec.md`), en vez de soltar un bloque críptico lleno de siglas o rutas internas de ficheros.
4. **Manual oficial del framework actualizado:** El documento maestro `specs/SDD_FRAMEWORK.md` recogerá oficialmente este estándar de **Doble Capa en Gate 1** (capa ejecutiva sencilla para la decisión humana + capa formal EARS/BDD para la ingeniería sin ambigüedades), y en Gate 5 se actualizará la documentación viva en español e inglés y la matriz de trazabilidad.
5. **Pruebas automáticas offline anti-regresión:** Se añadirá una batería de tests automáticos (100 % offline, sin red) que comprobará siempre en CI que ambas plantillas, los agentes y las reglas conservan estas secciones sencillas, la columna `En Sencillo` y el límite estricto de presupuesto de contexto.

### 🛡️ Qué NO se toca / Límites claros
- **No se elimina ni recorta ningún control técnico actual de `01-spec.md`:** Siguen siendo 100 % obligatorios las fuentes (`SRC-###`), dudas bloqueantes (`AMB-###`), cláusulas formales EARS, reglas de negocio (`RN-###`), ejemplos reales (*Example Mapping*), métricas numéricas (*Planguage*), escenarios de prueba BDD (`Given-When-Then`), análisis Pre-Mortem y las casillas de firma humana (`RN-SDD-HUMAN-GATE-OWNERSHIP`).
- **No se rompe ningún expediente `Done` histórico ni proyectos derivados:** Las features, CRs y `FWK-001`..`FWK-022` ya terminados permanecen intactos en modo solo lectura (`RN-SDD-IMMUTABLE-DONE`), y `sdd sync` propagará las nuevas plantillas y reglas limpiamente sin romper sellos SHA-256 (`sdd_gate_seal.py`) ni `sdd_healthcheck.py`.
- **No se infla el consumo de tokens de `.agents/` ni se superan las 500 líneas en Python:** Las reglas dentro de `.agents/` serán quirúrgicas (2–5 líneas por fichero, manteniendo `.agents/` muy por debajo de `25,000` tokens) y ningún archivo `.py` superará las `500` líneas.

---

## 1. Resumen, Contexto y Claridad Epistémica (`morluto/rea`)
- **Problema y Valor de Negocio**: Actualmente `01-spec.md` optimiza la precisión contractual para agentes downstream (`@architect`, `@qa-tester`), pero carece de una capa ejecutiva y funcional en lenguaje llano al inicio del documento, de una explicación práctica junto a cada cláusula EARS y de un formato obligatorio de presentación humana en el chat al pedir el sign-off de Gate 1. Incorporar el estándar **Gate 1 Dual-Layer Clarity** elimina la fatiga de revisión y el riesgo de *rubber-stamping* para el Stakeholder/PO sin sacrificar ni un ápice del rigor formal EARS + BDD, además de preparar la estructura semántica que consumirá `FWK-024` (`./sdd gate-digest`).
- **Hechos Observados (Observations)**:
  1. `specs/templates/01-functional-spec.template.md` (`142L`) inicia directamente en `## 1. Resumen, Contexto y Claridad Epistémica` y su tabla EARS (`§4`, línea 68) tiene 5 columnas (`ID Requisito`, `Fuente`, `Patrón EARS`, `Cláusula EARS (Sintaxis Formal Canónica)`, `Componente Afectado`).
  2. `specs/templates/04-change-request-spec.template.md` (`61L`) inicia en `## 1. Motivo del Cambio y Resumen Ejecutivo`, carece de tabla EARS delta explícita en `§4`, y `tests/test_sdd_terminology_unification.py:305-314` valida la presencia literal de las cabeceras `## 2. Alcance Delta (Delta Scope)`, `## 3. Matriz Comparativa del Delta`, `## 4. Historias de Usuario Delta y Criterios BDD` y `## 5. Aprobación Formal del Stakeholder`.
  3. El presupuesto activo actual de `.agents/` (`53` ficheros sin `references/`) mide `93,979 B` (`23,494.8 / 25,000` tokens; margen disponible: `6,021 B`).
  4. `scripts/sdd_sync.py` ya incluye en su alcance de sincronización `specs/templates`, `specs/SDD_FRAMEWORK.md`, `.agents/agents/{orchestrator,functional-analyst}.md` y `.agents/rules/0{0..7}-*`.
  5. `tests/test_sdd_governance.py` cuenta actualmente con `493` líneas (a solo `7` líneas del límite duro de `500` líneas verificado en CI).
- **Restricciones Derivadas (Derivations)**:
  1. Usar el prefijo `## 0.` para el nuevo bloque inicial en ambas plantillas (`01` y `04`) e integrar la tabla EARS delta de `04` como subapartado `### 4.1.` dentro de `## 4.` preserva al 100 % las cabeceras `## 1.`..`## 8.` y `## 1.`..`## 5.` exigidas por las suites existentes.
  2. Las ediciones normativas en `.agents/agents/{functional-analyst,orchestrator}.md` y `.agents/rules/{01-sdd-lifecycle,03-ears-requirements}.md` deben acotarse a `<= 1,500 B` netos totales (`2–5` líneas quirúrgicas por archivo) para preservar `> 4,500 B` de margen bajo el techo de `100,000 B` (`25,000` tokens).
  3. Dado que `tests/test_sdd_governance.py` está en `493/500` líneas, los nuevos tests unitarios offline de gobernanza de Gate 1 deben alojarse en un módulo dedicado `tests/test_sdd_gate1_clarity.py` (`<= 500L`) descubierto automáticamente por `unittest discover -s tests`, garantizando `OVER_500=0`.

---

## 1.1. Fuentes Registradas y Trazabilidad (`SRC-###`)

| ID Fuente | Tipología / Origen | Fecha | Notificado por | Descripción / Contenido Facilitado |
|---|---|---|---|---|
| `SRC-001` | Chat / Directriz PO | 2026-12-21 | Usuario (PO) | Solicitud formal de registro en backlog (con repriorización de pendientes) y desarrollo SDD completo de `FWK-031` (*Gate 1 Dual-Layer Clarity*): bloque `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo` con 3 subapartados en plantillas `01` y `04`, columna `En Sencillo` junto a `Cláusula EARS`, protocolo obligatorio de presentación en pantalla al solicitar sign-off de Gate 1 en `@orchestrator`/`@functional-analyst`/reglas Gate 1, actualización de `specs/SDD_FRAMEWORK.md` + 0DD y tests unitarios offline respetando `< 25k` tokens en `.agents/`, `sdd_sync.py` y `<= 500L` por `.py`. |
| `SRC-002` | Auditoría del Workspace (`v1.6.0`) | 2026-12-21 | `@orchestrator` | Verificación empírica de `specs/templates/{01,04}*.md`, `.agents/` (`93,979 B` / `23,494.8` tokens), `scripts/sdd_sync.py`, `tests/test_sdd_terminology_unification.py` (`L301-322`), `tests/test_sdd_ui_design.py` (`L445-447`) y `tests/test_sdd_governance.py` (`493L`). |

---

## 1.2. Registro de Ambigüedades y Cuestiones Pendientes (`AMB-###`)

| ID | Descripción de la Ambigüedad / Conflicto | Requisitos Afectados | Pregunta Directa para el PO | Impacto Funcional | Estado |
|---|---|---|---|---|---|
| `AMB-001` | `tests/test_sdd_governance.py` mide `493` líneas (margen de `7L` bajo el límite `<= 500L`), y la directriz `SRC-001` indica *"en `tests/test_sdd_governance.py` (o suite correspondiente)"* exigiendo a la vez `<= 500L` (`OVER_500=0`). | `RF-3105`, `RF-3106` | N/A — Resuelto por la propia cláusula *"o suite correspondiente"* de `SRC-001`: se crea la suite dedicada `tests/test_sdd_gate1_clarity.py` (`<= 500L`) ejecutada por `unittest discover -s tests` y `./sdd ci-verify`. | Ninguno (cumple `OVER_500=0` y cobertura offline completa). | `Resolved` |
| `AMB-002` | `specs/templates/04-change-request-spec.template.md` tiene sus cabeceras `## 2.`..`## 5.` verificadas literalmente por `test_sdd_terminology_unification.py`. | `RF-3101`, `RF-3102` | N/A — Resuelto insertando el resumen inicial como `## 0.` antes de `## 1.` y la tabla de requisitos delta EARS + `En Sencillo` como `### 4.1. Requisitos Delta bajo Protocolo EARS` dentro de `## 4.`. | Cero regresiones en tests existentes y paridad total entre `FEAT-XXX` y `CR-XXX`. | `Resolved` |

---

## 2. Historias de Usuario y Casos de Uso

### Historia 1 (`US-3101`): Aprobación Informada y Sin Jerga en Gate 1 para el Stakeholder / PO
> **Como** Stakeholder o Product Owner que revisa una Feature (`FEAT-XXX`), un Change Request (`CR-XXX`) o una mejora de framework (`FWK-XXX`) en Gate 1,
> **Quiero** leer tanto en el chat como al inicio de `01-spec.md` un resumen ejecutivo y funcional en lenguaje sencillo punto por punto (objetivo en una frase, qué se va a hacer y qué no se toca) junto con una columna `En Sencillo` al lado de cada requisito formal EARS,
> **Para que** pueda comprender exactamente qué estoy autorizando al firmar `[x] Gate 1 Approved (Human Sign-off)` sin depender de descifrar siglas o rutas internas.

### Historia 2 (`US-3102`): Preservación Íntegra del Rigor Contractual EARS + BDD para Agentes de Ingeniería
> **Como** `@architect` y `@qa-tester` consumidores de `01-spec.md` en Gates 2, 3 y 4,
> **Quiero** que la incorporación de la capa en lenguaje sencillo mantenga intactas todas las secciones formales (`SRC-###`, `AMB-###`, cláusulas canónicas EARS, `RN-###`, Example Mapping, Planguage, escenarios BDD `Given-When-Then` y Pre-Mortem),
> **Para que** el diseño técnico y las pruebas automatizadas conserven el 100 % de determinismo y trazabilidad verificable.

### Historia 3 (`US-3103`): Gobernanza Automatizada Offline y Sincronización Transparente a Proyectos Derivados
> **Como** mantenedor de `sdd-agentic-starter` y de proyectos derivados vía `sdd sync`,
> **Quiero** que la doble capa de Gate 1 esté respaldada por `specs/SDD_FRAMEWORK.md`, tests unitarios 100 % offline en CI y sincronización directa mediante `scripts/sdd_sync.py` dentro del presupuesto `< 25k` tokens de `.agents/`,
> **Para que** todos los proyectos adopten el estándar sin regresiones ni sobrecoste de contexto.

---

## 3. Alcance (Scope)

### ✅ Dentro del Alcance (In-Scope)
- Repriorización integral de los items pendientes en `.sdd/framework/BACKLOG.md` incorporando `RFC-017` y `FWK-031` (`P0`, `v1.6.1`).
- Incorporación del bloque obligatorio `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)` con sus 3 subapartados canónicos en `specs/templates/01-functional-spec.template.md` y `specs/templates/04-change-request-spec.template.md`.
- Incorporación de la columna obligatoria `En Sencillo (Qué significa en la práctica)` inmediatamente contigua a `Cláusula EARS (Sintaxis Formal Canónica)` en la tabla EARS de `01-functional-spec.template.md` (`§4`) y en la tabla EARS delta de `04-change-request-spec.template.md` (`§4.1`).
- Actualización quirúrgica (`2–5` líneas) de `.agents/agents/functional-analyst.md`, `.agents/agents/orchestrator.md`, `.agents/rules/01-sdd-lifecycle.md` y `.agents/rules/03-ears-requirements.md` instaurando la obligatoriedad de redactar la doble capa en `01-spec.md` y de presentar en pantalla en el chat el resumen en lenguaje sencillo punto por punto al solicitar `[x] Gate 1 Approved (Human Sign-off)`.
- Actualización de `specs/SDD_FRAMEWORK.md` (`§4 Gate 1` y `§7.3` CR Gate 1), suite de tests unitarios offline `tests/test_sdd_gate1_clarity.py` (`<= 500L`) y cierre documental bilingüe Gate 5 0DD (`docs/es/`, `docs/en/`, `docs/knowledge/`, `docs/traceability/TRACEABILITY-MATRIX.md`).

### 🚫 Fuera del Alcance (Out-of-Scope)
- Reescribir o modificar retrospectivamente especificaciones históricas `Done` (`FWK-001`..`FWK-022`, `FEAT-*` o `CR-*` cerrados), protegidas por `RN-SDD-IMMUTABLE-DONE`.
- Implementar el comando CLI `./sdd gate-digest` (alcance propio de `FWK-024` bajo `RFC-013` en `v1.7.0`, que se apoyará en esta estructura).
- Modificar plantillas de artefactos que no corresponden a `01-spec.md` de Features/CRs (`00-stack`, `02-technical-spec`, `03-tasks`, `06-spike`, `08-release`, `09-epic`).

---

## 4. Requisitos del Sistema bajo Protocolo EARS (Easy Approach to Requirements Syntax)
> ⚠️ **Obligatorio para `@functional-analyst` y `@ai-architect`**: Todo requisito y regla de negocio debe formularse siguiendo uno de los patrones canónicos EARS ([`.agents/rules/03-ears-requirements.md`](file:///c:/Projects/sdd-agentic-starter/.agents/rules/03-ears-requirements.md)) acompañado de su explicación práctica en lenguaje sencillo.

| ID Requisito | Fuente | Patrón EARS | Cláusula EARS (Sintaxis Formal Canónica) | En Sencillo (Qué significa en la práctica) | Componente Afectado |
|---|---|---|---|---|---|
| `RF-3101` | `SRC-001` | `Ubiquitous` | `El sistema SDD deberá incluir al inicio de specs/templates/01-functional-spec.template.md y specs/templates/04-change-request-spec.template.md (antes de ## 1.) la sección obligatoria "## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)" compuesta por los tres subapartados "### 🎯 Objetivo en una frase", "### 📋 Qué se va a hacer, punto por punto (explicado sencillo)" y "### 🛡️ Qué NO se toca / Límites claros", preservando íntegras todas las secciones formales existentes.` | Toda especificación funcional nueva o de cambio empezará con una guía breve y sin tecnicismos que explique en una frase el objetivo, punto por punto qué se hará y qué cosas existentes no se tocan, sin borrar ninguna sección técnica posterior. | `specs/templates/01-*.md`, `specs/templates/04-*.md` |
| `RF-3102` | `SRC-001`, `SRC-002` | `Ubiquitous` | `El sistema SDD deberá incluir la columna obligatoria "En Sencillo (Qué significa en la práctica)" inmediatamente adyacente a "Cláusula EARS (Sintaxis Formal Canónica)" tanto en la tabla EARS (§4) de specs/templates/01-functional-spec.template.md como en la tabla de requisitos delta EARS (§4.1) de specs/templates/04-change-request-spec.template.md.` | En la tabla de requisitos, cada regla formal escrita en formato técnico EARS llevará justo al lado una casilla explicando en lenguaje cotidiano qué significa en la vida real. | `specs/templates/01-*.md`, `specs/templates/04-*.md` |
| `RF-3103` | `SRC-001` | `Event-driven` | `CUANDO @functional-analyst o @orchestrator redacten 01-spec.md y soliciten al usuario en el chat la firma "[x] Gate 1 Approved (Human Sign-off)", los contratos de .agents/agents/functional-analyst.md, .agents/agents/orchestrator.md, .agents/rules/01-sdd-lifecycle.md y .agents/rules/03-ears-requirements.md deberán exigir tanto completar la doble capa en 01-spec.md (§0 + columna En Sencillo) como mostrar en pantalla en el chat dicho Resumen Ejecutivo y Funcional punto por punto en lenguaje sencillo (🎯 Objetivo en una frase + 📋 Qué se va a hacer, punto por punto + 🛡️ Qué NO se toca + enlace a 01-spec.md).` | Cuando el agente termine `01-spec.md` y te pida aprobar Gate 1 en el chat, está obligado a enseñarte en pantalla el resumen claro punto por punto en lenguaje llano con el enlace al documento, en vez de un resumen críptico con rutas internas o siglas. | `.agents/agents/*.md`, `.agents/rules/01-*.md`, `.agents/rules/03-*.md` |
| `RF-3104` | `SRC-001` | `Ubiquitous` | `El documento metodológico specs/SDD_FRAMEWORK.md (§4 Gate 1 y §7.3 Change Requests) deberá formalizar el estándar de Doble Capa en Gate 1 (Capa Ejecutiva Sencilla para Decisión Humana + Capa Formal EARS/BDD para Ingeniería Determinista) junto con el protocolo obligatorio de presentación en pantalla para el Sign-off de Gate 1.` | El manual oficial del método SDD dejará documentado como regla permanente que Gate 1 tiene dos capas complementarias: una sencilla para que la persona decida con claridad y otra formal para que los agentes programen y prueben sin dudas. | `specs/SDD_FRAMEWORK.md`, `docs/{es,en,knowledge,traceability}/` |
| `RF-3105` | `SRC-001`, `SRC-002` | `Event-driven` | `CUANDO se ejecute la suite de pruebas offline (unittest discover -s tests / ./sdd ci-verify), el módulo tests/test_sdd_gate1_clarity.py deberá verificar de forma 100 % offline la presencia del bloque "## 0. Resumen Ejecutivo y Funcional", sus 3 subapartados ("Objetivo en una frase", "punto por punto", "Qué NO se toca") y la columna "En Sencillo" junto a "Cláusula EARS" en las plantillas 01 y 04, así como la directriz de doble capa y presentación en pantalla de Gate 1 en .agents/agents/{functional-analyst,orchestrator}.md, .agents/rules/{01-sdd-lifecycle,03-ears-requirements}.md y specs/SDD_FRAMEWORK.md.` | Un test automático sin conexión a internet vigilará en cada cambio que nadie borre por accidente el resumen sencillo, sus tres apartados, la columna `En Sencillo` ni la obligación de mostrarlo en el chat al pedir aprobación de Gate 1. | `tests/test_sdd_gate1_clarity.py` |
| `RF-3106` | `SRC-001`, `SRC-002` | `State-driven` | `MIENTRAS el repositorio sdd-agentic-starter opere en su configuración base, todas las modificaciones de FWK-031 deberán mantener el presupuesto activo de .agents/ estrictamente < 25,000 tokens (< 100,000 bytes), mantener todos los ficheros .py <= 500 líneas (OVER_500=0), preservar intacta la compatibilidad de sincronización con scripts/sdd_sync.py, sdd_healthcheck.py y sdd_gate_seal.py sin mutar expedientes Done, y superar ./sdd ci-verify en estado PASS.` | Todos estos cambios se harán con textos muy concisos en `.agents/` para no gastar memoria extra de los modelos, respetando el tope de 500 líneas por archivo Python, funcionando con `sdd sync` en otros proyectos y pasando todos los controles de calidad de CI. | `.agents/`, `scripts/sdd_sync.py`, `tests/` |

---

## 4.1. Reglas de Negocio Vinculantes (`RN-###`)
1. **RN-3101 Preservación Total de Rigor Formal (*Zero Rigor Loss*)**: Queda prohibido eliminar, vaciar o sustituir cualquiera de las secciones formales preexistentes en `01-functional-spec.template.md` (`§1`..`§8`: `SRC-###`, `AMB-###`, Historias, Scope, EARS, `RN-###`, Example Mapping, Planguage, BDD `Given-When-Then`, Pre-Mortem, `NOT_ENOUGH_INFO` y Sign-off humano) o en `04-change-request-spec.template.md` (`§1`..`§5`: Motivo, Delta Scope, Matriz Comparativa `Antes vs Después`, Historias Delta/BDD y Sign-offs Gate 1–3). La capa sencilla es estrictamente aditiva y complementaria.
2. **RN-3102 Prohibición de Jerga Críptica como Único Resumen de Sign-off en Gate 1**: En la presentación en pantalla del chat para solicitar `[x] Gate 1 Approved (Human Sign-off)`, el agente no podrá sustituir los tres bloques en lenguaje llano (`🎯 Objetivo en una frase`, `📋 Qué se va a hacer, punto por punto`, `🛡️ Qué NO se toca`) por listados crípticos de rutas internas o siglas sin explicar.
3. **RN-3103 Economía Quirúrgica en `.agents/` (`< 25k` Tokens)**: El detalle extenso de plantillas y metodología reside en `specs/templates/` y `specs/SDD_FRAMEWORK.md` (`0` impacto en el presupuesto `.agents/`), mientras que las adiciones dentro de `.agents/agents/` y `.agents/rules/` se limitan a `2–5` líneas concisas por fichero (`<= 1,500 B` netos en total).
4. **RN-3104 Adyacencia Estricta en Tablas EARS**: En toda tabla EARS de `01-spec.md` (`FEAT-XXX` y `CR-XXX`), la columna `En Sencillo (Qué significa en la práctica)` debe ubicarse inmediatamente a la derecha de `Cláusula EARS (Sintaxis Formal Canónica)` para garantizar lectura horizontal directa `Formal -> Sencillo`.

---

## 4.2. Example Mapping (Datos Concretos de Entrada / Salida)

| Regla Asociada | Caso de Ejemplo | Datos de Entrada (Input Real) | Estado / Precondición | Salida Esperada (Output Verificable) |
|---|---|---|---|---|
| `RN-3101` / `RN-3104` | Inspección de plantillas `01` y `04` | Lectura UTF-8 de `specs/templates/01-functional-spec.template.md` y `specs/templates/04-change-request-spec.template.md` | Repositorio con `FWK-031` aplicado | Ambas contienen `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo` antes de `## 1.`, los 3 subapartados (`Objetivo en una frase`, `punto por punto`, `Qué NO se toca`), la secuencia de cabeceras de tabla `\| Cláusula EARS (Sintaxis Formal Canónica) \| En Sencillo (Qué significa en la práctica) \|` y el 100 % de sus secciones previas (`test_sdd_terminology_unification.py` en `PASS`). |
| `RN-3102` | Solicitud de Sign-off de Gate 1 en chat | `@functional-analyst` / `@orchestrator` finaliza `specs/features/FEAT-010-pagos/01-spec.md` con `[ ] Gate 1 Approved` | Sesión A en Gate 1 pendiente de firma humana | El mensaje en pantalla muestra `🎯 Objetivo en una frase`, `📋 Qué se va a hacer, punto por punto`, `🛡️ Qué NO se toca / Límites claros` y enlace clicable a `01-spec.md`, dejando `[ ] Gate 1 Approved` sin marcar hasta confirmación explícita del usuario. |
| `RN-3103` | Sincronización hacia proyecto derivado y presupuesto `.agents/` | Ejecución de `pull_from_template(consumer, starter_root, dry_run=True)` y medición de bytes activos en `.agents/` | Proyecto consumidor `v1.6.0` | `SyncPlan` incluye las plantillas `01`/`04`, `SDD_FRAMEWORK.md`, `functional-analyst.md`, `orchestrator.md`, `01-sdd-lifecycle.md` y `03-ears-requirements.md`; bytes activos de `.agents/` `< 95,500 B` (`< 100,000 B` / `< 25,000` tokens). |

---

## 4.3. Requisitos No Funcionales y SLAs Cuantitativos (Planguage)

- **Tag**: `CTX-AGENTS-31`
  - **Ambition**: Mantener las directrices de agentes y reglas ultra-compactas dentro del presupuesto global de contexto activo de `.agents/`.
  - **Scale**: Bytes / tokens estimados (`bytes / 4.0`) sobre ficheros `.md/.json/.yaml/.yml` en `.agents/` excluyendo `references/`.
  - **Meter**: Test automatizado offline en `tests/test_sdd_gate1_clarity.py` y `sdd ci-verify --mode framework`.
  - **Baseline**: `93,979 B` (`23,494.8` tokens en `v1.6.0`).
  - **Target**: `<= 95,479 B` (`<= 23,870` tokens; delta neto `<= +1,500 B`).
  - **Constraint**: `< 100,000 B` (`< 25,000` tokens — fallo bloqueante en CI si se alcanza o supera).

- **Tag**: `MOD-PY-31`
  - **Ambition**: Preservar la modularidad estricta de todo el código y tests Python del starter.
  - **Scale**: Número de líneas por fichero `.py` en `scripts/`, `.agents/scripts/` y `tests/`.
  - **Meter**: `tests/test_sdd_sync_and_modularity.py` y `tests/test_sdd_gate1_clarity.py`.
  - **Baseline**: Máximo actual `499` líneas (`OVER_500 = 0` sobre `52` ficheros `.py`).
  - **Target**: `tests/test_sdd_gate1_clarity.py <= 220` líneas y `0` ficheros `> 500` líneas.
  - **Constraint**: `<= 500` líneas en todos los ficheros `.py` (`OVER_500 == 0`).

---

## 5. Criterios de Aceptación (BDD / Given-When-Then)

### Escenario 1 (`CA-3101`): Bloque `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo` presente antes de `## 1.` en ambas plantillas sin pérdida de rigor
- **Dado que** se inspeccionan `specs/templates/01-functional-spec.template.md` y `specs/templates/04-change-request-spec.template.md`
- **Cuando** se valida su estructura de encabezados Markdown en orden secuencial
- **Entonces** ambas plantillas contienen `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)` estrictamente antes de `## 1.`, incluyendo en orden `### 🎯 Objetivo en una frase`, `### 📋 Qué se va a hacer, punto por punto (explicado sencillo)` y `### 🛡️ Qué NO se toca / Límites claros`
- **Y** conservan intactas el 100 % de sus secciones formales previas (`SRC-###`, `AMB-###`, Historias, Scope/Delta Scope, Matriz Comparativa en `04`, `RN-###`, Example Mapping, Planguage, BDD `Given-When-Then`, Pre-Mortem y casillas `[ ] **Gate 1 Approved (Human Sign-off):**`).

### Escenario 2 (`CA-3102`): Columna `En Sencillo (Qué significa en la práctica)` adyacente a `Cláusula EARS` en plantillas `01` y `04`
- **Dado que** se analizan las tablas de requisitos EARS en `specs/templates/01-functional-spec.template.md` (`§4`) y `specs/templates/04-change-request-spec.template.md` (`§4.1`)
- **Cuando** se parsean las celdas de cabecera y las filas de ejemplo `RF-###` de cada tabla Markdown
- **Entonces** la columna `En Sencillo (Qué significa en la práctica)` aparece inmediatamente en el índice siguiente (`idx + 1`) a `Cláusula EARS (Sintaxis Formal Canónica)`
- **Y** todas las filas de ejemplo `RF-###` contienen tanto su cláusula formal canónica EARS como su explicación práctica no vacía en la columna `En Sencillo`.

### Escenario 3 (`CA-3103`): Directriz obligatoria de doble capa y presentación en pantalla de Gate 1 en agentes y reglas Core
- **Dado que** se leen `.agents/agents/functional-analyst.md`, `.agents/agents/orchestrator.md`, `.agents/rules/01-sdd-lifecycle.md` y `.agents/rules/03-ears-requirements.md`
- **Cuando** se auditan sus reglas normativas para Gate 1 (`01-spec.md`)
- **Entonces** `@functional-analyst` y `@orchestrator` exigen explícitamente generar `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo` y la columna `En Sencillo` en `01-spec.md` (`FEAT-XXX` y `CR-XXX`), y presentar en pantalla en el chat dicho resumen punto por punto (`Objetivo en una frase`, `punto por punto`, `Qué NO se toca` + enlace a `01-spec.md`) al pedir `[x] Gate 1 Approved (Human Sign-off)`
- **Y** siguen pasando sin regresiones las aserciones existentes sobre `orchestrator.md` en `tests/test_sdd_ui_design.py` y `tests/test_sdd_ownership_dag.py`.

### Escenario 4 (`CA-3104`): Formalización del estándar de Doble Capa en `specs/SDD_FRAMEWORK.md`
- **Dado que** se inspecciona `specs/SDD_FRAMEWORK.md` en `### Gate 1: Especificación Funcional (01-spec.md)` y `### 7.3. Expedientes Formales de Cambio (Change Requests - CR)`
- **Cuando** se verifica su contenido normativo
- **Entonces** documenta explícitamente la **Doble Capa en Gate 1** (capa ejecutiva y funcional en lenguaje sencillo `§0` + columna `En Sencillo`, junto a la capa formal EARS/BDD) y el protocolo obligatorio de presentación en pantalla al solicitar el sign-off humano de Gate 1.

### Escenario 5 (`CA-3105`): Sincronización limpia con `sdd_sync.py` hacia proyectos derivados sin romper sellos ni features `Done`
- **Dado que** se crea un workspace temporal simulando un proyecto derivado con una feature histórica `FEAT-001` en estado `Done` y se ejecuta `sdd_sync.pull_from_template(..., dry_run=False)` desde el repositorio starter actualizado
- **Cuando** concluye la sincronización y se ejecutan `sdd_healthcheck.check_spec_triads` y `check_done_features_git_clean`
- **Entonces** las plantillas `01` y `04`, `SDD_FRAMEWORK.md`, `functional-analyst.md`, `orchestrator.md`, `01-sdd-lifecycle.md` y `03-ears-requirements.md` se sincronizan al consumidor con `0` conflictos y `0` errores de healthcheck sobre `FEAT-001` (`Done`).

### Escenario 6 (`CA-3106`): Presupuesto `< 25k` tokens, modularidad `<= 500L` y `./sdd ci-verify` en `PASS`
- **Dado que** se han completado las actualizaciones de `FWK-031` y la nueva suite `tests/test_sdd_gate1_clarity.py`
- **Cuando** se ejecutan `uv run python -m unittest discover -s tests -v` y `uv run python scripts/sdd_cli.py ci-verify --mode framework`
- **Entonces** el tamaño activo de `.agents/` es `< 100,000 B` (`< 25,000` tokens), `0` ficheros `.py` superan `500` líneas (`OVER_500=0`), y la totalidad de los `13` checks de `ci-verify --mode framework` finalizan en `PASS`.

---

## 6. Pre-Mortem Inverso (Anticipación de Puntos Ciegos y Fallos)

1. **Escenario de Fallo Catastrófico 1**: Al añadir la tabla EARS delta y el bloque `## 0.` en `04-change-request-spec.template.md`, se renumeran las secciones `## 2.`..`## 5.` y se rompe `tests/test_sdd_terminology_unification.py` en CI.
   - **Causa Oculta**: `test_sdd_terminology_unification.py:305-314` verifica cadenas literales exactas `## 2. Alcance Delta (Delta Scope)`, `## 3. Matriz Comparativa del Delta`, `## 4. Historias de Usuario Delta y Criterios BDD` y `## 5. Aprobación Formal del Stakeholder`.
   - **Mitigación Preventiva en Gate 1**: Numerar el bloque inicial como `## 0.` e integrar la tabla EARS delta con columna `En Sencillo` como subapartado `### 4.1.` dentro de `## 4.`, preservando al 100 % las cabeceras `## 2.`..`## 5.`.
2. **Escenario de Fallo Catastrófico 2**: Añadir los nuevos tests directamente en `tests/test_sdd_governance.py` (`493L`) hace que supere las `500` líneas y falle la auditoría de modularidad (`MOD-PY-01`) en CI.
   - **Causa Oculta**: `tests/test_sdd_governance.py` solo dispone de `7` líneas libres antes del tope de `500` líneas.
   - **Mitigación Preventiva en Gate 1**: Alojar la nueva batería de gobernanza offline en `tests/test_sdd_gate1_clarity.py` (`<= 220L`), descubierta automáticamente por `unittest discover -s tests` y `sdd ci-verify`.
3. **Escenario de Fallo Catastrófico 3**: Extender demasiado los prompts en `.agents/agents/` y `.agents/rules/` consume el margen restante (`6,021 B`) del presupuesto `< 100,000 B` (`< 25k` tokens) de `.agents/`.
   - **Causa Oculta**: Duplicar ejemplos extensos dentro de archivos *always-on* o de agentes Core en vez de referenciar las plantillas de `specs/templates/`.
   - **Mitigación Preventiva en Gate 1**: Fijar por contrato (`RN-3103` y `CTX-AGENTS-31`) un delta neto máximo de `<= 1,500 B` en `.agents/` (`2–5` líneas quirúrgicas por archivo) verificado por test automatizado.

---

## 7. Incógnitas y Decisiones Pendientes (`NOT_ENOUGH_INFO` — Tarjetas Rojas / Stop-the-Line)
- *(Sin incógnitas abiertas: todos los requisitos y restricciones de `SRC-001` y `SRC-002` están determinados al 100 %).*

---

## 8. Aprobación Formal Gate 1 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA tienen prohibido marcar esta casilla por su cuenta):
- [x] **Gate 1 Approved (Human Sign-off):** El Resumen Ejecutivo y Funcional en Lenguaje Sencillo (`§0`), el alcance funcional, los requisitos EARS con su columna `En Sencillo` (`RF-3101`..`RF-3106`), ejemplos concretos, métricas Planguage y criterios BDD (`CA-3101`..`CA-3106`) han sido revisados y validados *(Autorizado por el Stakeholder Humano el `2026-12-21` — "Aprobado")*.

<!-- sdd:gate-seal gate=1 sha256=3dede3ddec02e6745a38e321db5bb92e313407b759664fc4452ca2c4777e5a1a -->
