# Especificación Funcional: Decision Digest Anti-Fatiga (`./sdd gate-digest` Integrado en `sdd approve-gate`)

- **ID de la Feature**: `FWK-024-gate-digest`
- **RFC Asociado**: [`RFC-013`](../../rfcs/RFC-013-frictionless-adoption-and-gate-digest.md) (`Aceptado`)
- **Versión Objetivo**: `v1.7.0`
- **Estado**: `Approved` *(Gate 1 aprobado explícitamente por el Stakeholder Humano el `2026-12-27`)*
- **Analista Funcional (Ingeniería de Requisitos)**: `@functional-analyst`
- **Tech Lead**: `@orchestrator`
- **Sub-Gate 2V (Visual)**: `N/A` *(Herramienta CLI determinista offline y motor de validación de gobernanza sin pantallas gráficas `SCR-###`)*
- **Fecha de Creación**: 2026-12-27
- **Última Actualización**: 2026-12-27

---

## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)
> 👤 **Capa de Decisión Humana (Obligatoria en `01-spec.md` y en la presentación por pantalla del chat al pedir Sign-off de Gate 1):** Explica sin jerga interna ni siglas crípticas qué va a aprobar el Stakeholder / Product Owner.

### 🎯 Objetivo en una frase
Ofrecer un resumen ejecutivo automático, instantáneo y 100 % fiable (`./sdd gate-digest`) —que además se muestra y verifica solo al sellar puertas con `./sdd approve-gate`— para que puedas revisar en segundos qué hace un cambio en lenguaje sencillo, qué contratos toca, qué archivos exactos modificará y si queda algún riesgo pendiente antes de desbloquear el código.

### 📋 Qué se va a hacer, punto por punto (explicado sencillo)
1. **Nuevo comando `./sdd gate-digest` disponible en cualquier momento (antes o después de firmar):** Podrás ejecutar `./sdd gate-digest` sobre el trabajo activo (o sobre cualquier funcionalidad, cambio, arreglo de bug o mejora del framework) para ver una ficha clara de decisión en texto de consola, Markdown o JSON, sin conexión a internet y sin depender de ningún modelo de IA.
2. **Aprovechamiento directo de la capa en lenguaje sencillo de Gate 1 (`FWK-031`):** La ficha muestra arriba del todo el objetivo en una frase, la lista punto por punto de qué se va a hacer, qué cosas no se tocan y la explicación cotidiana (`En Sencillo`) de cada requisito, además de avisar cuántas pruebas de aceptación tiene y si queda alguna duda pendiente de responder. Si revisa un documento antiguo anterior a `v1.6.1` o un informe rápido de bug, sigue funcionando sin romperse mostrando un aviso informativo.
3. **Mapa claro de contratos técnicos, pantallas visuales y archivos exactos que se tocarán:** La ficha reúne en una sola vista los acuerdos técnicos clave de Gate 2 (incluyendo si hay pantallas visuales que requieran aprobación de diseño) y la lista exacta de archivos que las tareas de Gate 3 tienen permiso para tocar, indicando a qué zona del proyecto pertenecen.
4. **Freno automático de seguridad ante descuidos críticos al ejecutar `./sdd approve-gate`:** Cuando ejecutes `./sdd approve-gate` para sellar las puertas y permitir programar, la herramienta mostrará automáticamente esta ficha resumen y **bloqueará el sellado de forma segura** si detecta un peligro objetivo: dudas `AMB-###` aún abiertas, pantallas visuales sin su firma de diseño, tareas mal conectadas o que chocan en el mismo archivo en paralelo, o intentos de escribir en zonas antiguas congeladas en solo lectura (`legacy-readonly`).
5. **Protección contra trampas de formato, enlaces falsos y exceso de memoria:** El lector ignora textos metidos dentro de ejemplos de código o comentarios ocultos para que nada pueda simular firmas falsas, rechaza accesos por enlaces simbólicos peligrosos y mantiene el tamaño de instrucciones de `.agents/` muy por debajo del límite de `25,000` tokens y de `500` líneas por archivo Python.

### 🛡️ Qué NO se toca / Límites claros
- **Tu firma humana sigue siendo obligatoria e insustituible (`RN-SDD-HUMAN-GATE-OWNERSHIP`):** `./sdd gate-digest` solo resume y audita para ayudarte a decidir; jamás marca casillas `[x] Gate Approved` por ti ni permite programar sin sellos válidos.
- **No se alteran sellos SHA-256 existentes ni funcionalidades ya cerradas (`Done`):** Los hashes criptográficos actuales de `sdd approve-gate` / `sdd verify-gates` y todas las carpetas históricas terminadas permanecen 100 % compatibles e inmutables en solo lectura.
- **El carril rápido `/micro-change` (`MICRO-XXX`) no se construye en esta entrega:** Queda reservado para el siguiente trabajo independiente (`FWK-023`), que reutilizará el motor de análisis de archivos y riesgos creado aquí.

---

## 1. Resumen, Contexto y Claridad Epistémica (`morluto/rea`)
- **Problema y Valor de Negocio**: Aunque `FWK-031` (`v1.6.1`) incorporó en `01-spec.md` el resumen `§0` y la columna `En Sencillo`, la revisión humana previa al sellado criptográfico (`./sdd approve-gate`) sigue exigiendo inspeccionar por separado `01-*`, `02-*`, `03-tasks.md` y `specs/STACK.md`. Carecer de un agregador determinista que sintetice requisitos sencillos, contratos, *write-set* consolidado y alertas de riesgo provoca fatiga de revisión multi-gate y no impide en `approve-gate` errores semánticos como sellar un expediente con ambigüedades `AMB-###` en estado `Open` o con pantallas `SCR-###` sin `[x] Gate 2 Visual Sign-off`.
- **Hechos Observados (Observations)**:
  1. `scripts/sdd_gate_seal.py` (`414L`) valida `[x] Gate 1..3 Approved` fuera de comentarios/fences, calcula sellos SHA-256 y sincroniza `.agents/active_work_item.json` y `.agents/ACTIVE_STATE.md`, pero dispone únicamente de `86` líneas de margen antes del límite duro `<= 500L`.
  2. `scripts/sdd_cli.py` (`266L`) despacha `approve-gate` y `verify-gates` hacia `sdd_gate_seal.py` y cuenta con margen amplio (`234L`) para registrar `gate-digest`.
  3. `scripts/sdd_dag.py` (`486L`) ya parsea `03-tasks.md` (`parse_tasks_markdown`, `build_and_validate_dag`, `DagTask.target_paths`) y detecta ciclos y colisiones de *write-set* intra-ola (`DagWriteSetCollisionError`).
  4. `scripts/sdd_ownership.py` (`499L`) y `scripts/sdd_drift.py` (`468L`) ya exponen `parse_ownership_map`, `resolve_path_zone` e `inspect_ownership_path` para clasificar rutas en zonas `governed` o `legacy-readonly`.
  5. El presupuesto activo actual de `.agents/` (`.md`, `.json`, `.yaml`, `.yml` sin `references/`) mide `95,132 B` (`23,783.0 / 25,000` tokens; margen disponible: `4,868 B`), y `tests/test_sdd_governance.py` mide `493L`.
- **Restricciones Derivadas (Derivations)**:
  1. Todo el motor de extracción, cruce con DAG/Ownership, evaluación de riesgos y formateo (`text`/`markdown`/`json`) debe residir en un módulo nuevo `scripts/sdd_gate_digest.py` (`<= 500L`), integrándose en `scripts/sdd_gate_seal.py` mediante una llamada delgada (`<= 35L`) que mantenga ambos ficheros bajo `500` líneas (`OVER_500=0`).
  2. Las actualizaciones normativas en `.agents/` deben limitarse a `<= 500 B` netos (por ejemplo, una nota quirúrgica en `.agents/rules/01-sdd-lifecycle.md` sin inflar `CORE_AGENT_FILES`, dejando la documentación extensa en `specs/SDD_FRAMEWORK.md` y `docs/`).
  3. La batería de pruebas unitarias y de integración CLI debe alojarse en un módulo dedicado `tests/test_sdd_gate_digest.py` (`<= 500L`) 100 % offline.

---

## 1.1. Fuentes Registradas y Trazabilidad (`SRC-###`)

| ID Fuente | Tipología / Origen | Fecha | Notificado por | Descripción / Contenido Facilitado |
|---|---|---|---|---|
| `SRC-001` | Chat / Directriz PO + `RFC-013` | 2026-12-27 | Usuario (PO) | Inicio de `FWK-024` (`P0`, `v1.7.0`) y aprobación explícita de `RFC-013` (*"Ok"*): Decision Digest Anti-Fatiga `./sdd gate-digest` integrado *fail-closed* en `sdd approve-gate`, consumiendo la doble capa `§0`/`En Sencillo` de `FWK-031`, contratos, *write-set* y riesgos, 100 % offline/determinista, `<= 500L` por `.py` y `.agents/` `< 25k` tokens. |
| `SRC-002` | Auditoría Empírica del Workspace (`v1.6.1`) | 2026-12-27 | `@orchestrator` | Inspección de `scripts/sdd_gate_seal.py` (`414L`), `scripts/sdd_cli.py` (`266L`), `scripts/sdd_dag.py` (`486L`), `scripts/sdd_ownership.py` (`499L`), `scripts/sdd_drift.py` (`468L`), `specs/templates/{01..05}*.md`, `tests/test_sdd_gate1_clarity.py` (`215L`) y presupuesto `.agents/` (`95,132 B` / `23,783.0` tokens). |

---

## 1.2. Registro de Ambigüedades y Cuestiones Pendientes (`AMB-###`)

| ID | Descripción de la Ambigüedad / Conflicto | Requisitos Afectados | Pregunta Directa para el PO | Impacto Funcional | Estado |
|---|---|---|---|---|---|
| `AMB-001` | Comportamiento de `./sdd gate-digest` y `./sdd approve-gate` sobre expedientes pre-`v1.6.1` o `BUG-XXX`/`HOTFIX-XXX` que no contienen `## 0.` ni columna `En Sencillo`. | `RF-2402`, `RF-2405` | N/A — Resuelto y aprobado en `RFC-013 §2.1`: degradación elegante determinista con bandera `INFO` (`LEGACY_SINGLE_LAYER_SPEC` para `FEAT`/`CR`/`FWK` pre-`v1.6.1`, o `FAST_TRACK_BUG_SPEC` para `01-bug-report.md`), escalable a `BLOCKER` solo cuando se invoca explícitamente `--strict-dual-layer`. | Retrocompatibilidad 100 % con proyectos `v1.x` y flujo `/bug-fast-track`. | `Resolved` |
| `AMB-002` | Alcance de banderas `HARNESS_OR_PROTECTED_TARGET` cuando el propio repositorio es `sdd-agentic-starter` (`FWK-XXX`), donde tocar `scripts/` o `.agents/` es el propósito legítimo del expediente. | `RF-2403`, `RF-2404` | N/A — Resuelto en `RFC-013 §2.1`: para expedientes `FWK-XXX` (modo `framework`), las rutas en `scripts/` y `.agents/` se reportan como `INFO` (visibilidad de radio de impacto sin falso bloqueo); en expedientes de producto (`FEAT`/`CR`/`BUG`/`HOTFIX`), se reportan como `WARNING` de atención humana. | Cero falsos bloqueos al desarrollar el propio framework y máxima visibilidad en proyectos derivados. | `Resolved` |

---

## 2. Historias de Usuario y Casos de Uso

### Historia 1 (`US-2401`): Ficha Ejecutiva y Técnica Instantánea Pre-Firma y Post-Firma (`./sdd gate-digest`)
> **Como** Stakeholder Humano o Tech Lead que revisa un expediente SDD antes o después de firmar Gates 1..3,
> **Quiero** ejecutar `./sdd gate-digest` y obtener en consola, Markdown o JSON una síntesis determinista que una la capa sencilla de Gate 1 (`§0` + `En Sencillo`), los contratos/estado visual de Gate 2, el *write-set* consolidado de Gate 3 por zonas y cualquier alerta de riesgo,
> **Para que** pueda tomar decisiones de aprobación informadas en segundos sin fatiga de revisión ni *rubber-stamping*.

### Historia 2 (`US-2402`): Sellado Criptográfico con Freno *Fail-Closed* ante Riesgos Abiertos (`./sdd approve-gate`)
> **Como** aprobador que ejecuta `./sdd approve-gate` para sellar criptográficamente un expediente y habilitar la codificación en Gate 4,
> **Quiero** que `approve-gate` muestre automáticamente el *Decision Digest* y aborte *fail-closed* si quedan ambigüedades `AMB-###` abiertas, pantallas `SCR-###` sin sign-off visual, errores/colisiones en el DAG o escritura no autorizada en zonas `legacy-readonly`,
> **Para que** ningún expediente defectuoso o incompleto pueda quedar sellado ni desbloquear `sdd_code_gate_guard.py`.

### Historia 3 (`US-2403`): Salida JSON Estructurada Reutilizable por Carriles Futuros (`FWK-023` y `FWK-029`)
> **Como** mantenedor de herramientas SDD downstream (`./sdd ci-verify`, futuro `/micro-change` y futuro *SDD Autopilot*),
> **Quiero** consumir una salida JSON tipada y 100 % determinista desde `sdd gate-digest --format json` (y su API Python),
> **Para que** la clasificación de *write-set*, zonas de propiedad y riesgos sea una única fuente de verdad sin duplicar parsers Markdown.

---

## 3. Alcance (Scope)

### ✅ Dentro del Alcance (In-Scope)
- Nuevo motor determinista offline `scripts/sdd_gate_digest.py` (`<= 500L`, stdlib Python 3.12+) y registro del subcomando `gate-digest` en `scripts/sdd_cli.py` (`DISPATCH_MAP` + `print_help()`).
- Soporte multi-expediente (`FEAT-XXX`, `CR-XXX`, `BUG-XXX`, `HOTFIX-XXX`, `FWK-XXX` y baselines brownfield `Origin: brownfield-mined` de Gates `1..2`) con selección por work item activo o `--work-item <ID>`, filtro `--gate {1,2,3,all}` y formatos `--format {text,markdown,json}`.
- Extracción de las 4 dimensiones del *Decision Digest*: (1) `§0` + tabla EARS con columna `En Sencillo` + conteo `AMB-###` y escenarios BDD; (2) contratos/fronteras Gate 2 y estado `Sub-Gate 2V` (`SCR-###`); (3) olas DAG, especialistas, comandos DoD y *write-set* deduplicado cruzado con `sdd:ownership-map`; (4) banderas deterministas `BLOCKER` / `WARNING` / `INFO`.
- Integración *fail-closed* en `scripts/sdd_gate_seal.py` (`./sdd approve-gate`): bloqueo previo a cualquier mutación si existen banderas `BLOCKER` en las puertas objetivo e impresión automática del *Decision Digest* (con opción `--no-digest` solo visual).
- Documentación metodológica en `specs/SDD_FRAMEWORK.md`, nota quirúrgica (`<= 500 B`) en `.agents/rules/01-sdd-lifecycle.md`, batería de pruebas 100 % offline `tests/test_sdd_gate_digest.py` (`<= 500L`) y cierre bilingüe Gate 5 0DD (`docs/es/`, `docs/en/`, `docs/knowledge/`, `docs/traceability/TRACEABILITY-MATRIX.md`).

### 🚫 Fuera del Alcance (Out-of-Scope)
- Implementación del carril `/micro-change` (`MICRO-XXX`, plantilla `10-micro-change.template.md` y skill `micro-change`), que constituye el Work Item independiente `FWK-023` (`P1`).
- Uso de modelos LLM, APIs de red o librerías de terceros fuera de la librería estándar de Python 3.12+.
- Modificación de expedientes históricos en estado `Done` (`RN-SDD-IMMUTABLE-DONE`).

---

## 4. Requisitos del Sistema bajo Protocolo EARS (Easy Approach to Requirements Syntax)
> ⚠️ **Obligatorio**: Todo requisito se formula con uno de los patrones canónicos EARS ([`.agents/rules/03-ears-requirements.md`](file:///c:/Projects/sdd-agentic-starter/.agents/rules/03-ears-requirements.md)) acompañado de su traducción práctica en `En Sencillo`.

| ID Requisito | Fuente | Patrón EARS | Cláusula EARS (Sintaxis Formal Canónica) | En Sencillo (Qué significa en la práctica) | Componente Afectado |
|---|---|---|---|---|---|
| `RF-2401` | `SRC-001` | `Event-driven` | `CUANDO el usuario o un proceso invoque "./sdd gate-digest" indicando el work item activo o "--work-item <ID>", el sistema SDD deberá generar de forma 100 % offline y determinista un informe Decision Digest (en formato text, markdown o json y acotable por "--gate {1,2,3,all}") para expedientes FEAT-XXX, CR-XXX, BUG-XXX, HOTFIX-XXX, FWK-XXX y baselines brownfield (1..2), tanto antes como después de que existan firmas "[x] Gate N Approved".` | Puedes lanzar `./sdd gate-digest` en cualquier momento —incluso antes de firmar— sobre cualquier tipo de trabajo SDD y obtener al instante la ficha resumen en consola, Markdown o JSON sin internet ni IA. | `scripts/sdd_gate_digest.py`, `scripts/sdd_cli.py` |
| `RF-2402` | `SRC-001`, `AMB-001` | `Ubiquitous` | `El sistema SDD deberá extraer en la dimensión funcional (Gate 1) del Decision Digest los tres subapartados del bloque "## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo", las filas de requisitos EARS priorizando su columna "En Sencillo (Qué significa en la práctica)", el recuento de ambigüedades AMB-### (abiertas vs resueltas) y el total de escenarios BDD, degradando con aviso informativo "LEGACY_SINGLE_LAYER_SPEC" en specs pre-v1.6.1 o "FAST_TRACK_BUG_SPEC" en 01-bug-report.md.` | La ficha muestra directamente el objetivo en una frase, qué se hará, qué no se toca y la explicación sencilla de cada requisito (y si el documento es antiguo o es un reporte rápido de bug, extrae su resumen sin fallar y lo indica con una nota). | `scripts/sdd_gate_digest.py` |
| `RF-2403` | `SRC-001`, `SRC-002` | `Ubiquitous` | `El sistema SDD deberá sintetizar en las dimensiones técnica (Gate 2) y de ejecución (Gate 3) del Decision Digest los contratos/fronteras clave, la presencia de pantallas SCR-### junto al estado de Sub-Gate 2V ("[x] Gate 2 Visual Sign-off" o "N/A"), el resumen de olas DAG, especialistas y comandos DoD de 03-tasks.md, y el Write-Set deduplicado de archivos objetivo clasificado contra sdd:ownership-map (governed, legacy-readonly, unowned) y rutas del arnés.` | La ficha junta en un solo sitio los contratos técnicos, si hay pantallas visuales pendientes de validar, cuántas olas y agentes trabajarán y la lista exacta de archivos que tocarán agrupados por zona del proyecto. | `scripts/sdd_gate_digest.py` |
| `RF-2404` | `SRC-001`, `AMB-002` | `Unwanted` | `SI el análisis del expediente detecta alguna ambigüedad AMB-### en estado abierto ("OPEN_AMBIGUITIES"), pantallas SCR-### activas sin declaración N/A ni "[x] Gate 2 Visual Sign-off" ("UNAPPROVED_VISUAL_GATE"), errores estructurales o colisiones intra-ola en 03-tasks.md ("DAG_VALIDATION_ERROR") o escritura sobre una zona "legacy-readonly" ("LEGACY_READONLY_TARGET"), ENTONCES el sistema SDD deberá emitir la bandera correspondiente con severidad "BLOCKER" y abortar fail-closed "./sdd approve-gate" (así como devolver código 1 en "./sdd gate-digest --require-clean" o "--strict") sin modificar .agents/active_work_item.json ni los artefactos Markdown.` | Si queda alguna duda sin resolver, falta aprobar el diseño visual de una pantalla, el plan de tareas tiene errores/choques o intenta tocar código viejo bloqueado, el sistema enciende una alarma roja y prohíbe sellar las puertas sin tocar ningún archivo. | `scripts/sdd_gate_digest.py`, `scripts/sdd_gate_seal.py` |
| `RF-2405` | `SRC-001` | `Event-driven` | `CUANDO se ejecute "./sdd approve-gate" sobre un expediente con firmas humanas válidas y cero banderas "BLOCKER" en las puertas objetivo, el sistema SDD deberá renderizar automáticamente el Decision Digest consolidado antes de imprimir la confirmación de los sellos SHA-256.` | Cada vez que ejecutes `./sdd approve-gate` y todo esté en regla, verás en pantalla la ficha resumen completa justo antes de confirmarse el sellado criptográfico. | `scripts/sdd_gate_seal.py` |
| `RF-2406` | `SRC-001` | `Optional` | `DONDE el usuario invoque "./sdd approve-gate --no-digest" (o "--strict-dual-layer" en gate-digest / approve-gate), el sistema SDD deberá omitir únicamente la impresión visual de la ficha manteniendo intacto el bloqueo fail-closed ante cualquier bandera "BLOCKER" (o elevar "LEGACY_SINGLE_LAYER_SPEC" a "BLOCKER" cuando "--strict-dual-layer" esté activo).` | Si un script automatizado usa `--no-digest`, se ahorra el texto largo en pantalla pero todas las protecciones de bloqueo siguen activas; y si activas `--strict-dual-layer`, exige obligatoriamente que `01-spec.md` tenga la doble capa sencilla moderna. | `scripts/sdd_gate_seal.py`, `scripts/sdd_gate_digest.py` |
| `RF-2407` | `SRC-001`, `SRC-002` | `Unwanted` | `SI cualquier ruta de repositorio o expediente contiene symlinks, junctions, prefijos Win32 extendidos o escapes fuera de repo_root, o contiene firmas, pantallas SCR-### o tablas AMB-### dentro de comentarios HTML o bloques de código vallados, ENTONCES el sistema SDD deberá rechazar fail-closed la ruta insegura, ignorar el contenido no normativo y mantener en todo el repositorio .agents/ < 25,000 tokens (delta <= 500 B), todos los .py <= 500 líneas (OVER_500=0) y "./sdd ci-verify --mode framework" en PASS.` | El sistema bloquea rutas trucadas o enlaces falsos, ignora ejemplos de código para que no engañen al detector, no gasta apenas presupuesto de tokens en `.agents/` y mantiene todos los archivos Python por debajo de 500 líneas pasando CI al 100 %. | `scripts/sdd_gate_digest.py`, `.agents/rules/01-sdd-lifecycle.md`, `tests/test_sdd_gate_digest.py` |

---

## 4.1. Reglas de Negocio Vinculantes (`RN-###`)
1. **RN-2401 Inmutabilidad de Lectura en `gate-digest` (*Pure Read-Only Inspection*)**: La ejecución de `./sdd gate-digest` es estrictamente de solo lectura: jamás crea, modifica ni sella ficheros en `specs/`, `.sdd/` ni `.agents/`.
2. **RN-2402 Precedencia *Fail-Closed* en `approve-gate` (*Validate Before Mutate*)**: En `./sdd approve-gate`, la evaluación de riesgos `BLOCKER` del *Decision Digest* sobre `target_gates` debe ocurrir **antes** de escribir comentarios `<!-- sdd:gate-seal ... -->`, actualizar `.agents/active_work_item.json`, replicar en `worktree_states/` o sincronizar `.agents/ACTIVE_STATE.md`.
3. **RN-2403 Sanitización Anti-Spoofing Obligatoria**: Todo parseo de checkboxes `[x]`, identificadores `SCR-###`, filas `AMB-###` y cláusulas EARS debe operar sobre texto Markdown desprovisto de comentarios HTML (`<!-- ... -->`), bloques vallados (```` ``` ```` / `~~~`) y spans inline de código donde aplique, coherente con `strip_non_normative_markdown`.
4. **RN-2404 Sensibilidad Contextual de `Sub-Gate 2V`**: `UNAPPROVED_VISUAL_GATE` solo se dispara como `BLOCKER` cuando el expediente referencia al menos un identificador real `SCR-\d{3}` (distinto del placeholder literal `SCR-XXX` / `SCR-###`) fuera de bloques no normativos **y** no declara `Sub-Gate 2V` / `Gate 2 Visual Sign-off` como aprobado (`[x]`) ni explícitamente `N/A`.
5. **RN-2405 Economía Estricta de Contexto y Modularidad**: El incremento neto en `.agents/` no superará `500 B` (manteniendo el total activo `< 95,700 B` frente al techo de `100,000 B` / `25,000` tokens), y tanto `scripts/sdd_gate_digest.py` como `scripts/sdd_gate_seal.py`, `scripts/sdd_cli.py` y `tests/test_sdd_gate_digest.py` permanecerán en `<= 500` líneas.

---

## 4.2. Example Mapping (Datos Concretos de Entrada / Salida)

| Regla Asociada | Caso de Ejemplo | Datos de Entrada (Input Real) | Estado / Precondición | Salida Esperada (Output Verificable) |
|---|---|---|---|---|
| `RN-2401` | Pre-revisión en Sesión A antes de firmar | `./sdd gate-digest --work-item FWK-024 --format json` | `01-spec.md`, `02-tech-spec.md` y `03-tasks.md` redactados con `[ ] Gate 1..3 Approved` (`PENDING_APPROVAL`) | Código `0`; JSON con `overall_readiness: "PENDING_SIGNATURES"`, `gate_1.objective` extraído de `§0`, lista `requirements` con campo `plain_summary` desde columna `En Sencillo`, `write_set` ordenado y `blockers: []`; ningún fichero en disco modificado. |
| `RN-2402` | Bloqueo en `approve-gate` por ambigüedad `AMB-001` abierta | `./sdd approve-gate` sobre `FEAT-010` con `[x] Gate 1..3 Approved` pero fila `\| AMB-001 \| ... \| Open \|` en `01-spec.md` | `.agents/active_work_item.json` apuntando a `FEAT-010` en `PENDING_APPROVAL` | Código `1`; mensaje `[ERROR]` citando `OPEN_AMBIGUITIES (AMB-001)`; `.agents/active_work_item.json` conserva `approved_by_human: false`, `status: "PENDING_APPROVAL"` y `gate_seals: {}`. |
| `RN-2404` | Bloqueo por pantalla `SCR-001` sin sign-off visual | `./sdd approve-gate` sobre `FEAT-011` que referencia `SCR-001` en `02-tech-spec.md`, tiene `[x] Gate 2 Approved` pero `[ ] Gate 2 Visual Sign-off (Human)` (sin `N/A`) | `FEAT-011` activo con Gates 1..3 firmados pero Sub-Gate 2V sin aprobar | Código `1`; bandera `BLOCKER` `UNAPPROVED_VISUAL_GATE (SCR-001)` reportada y sellado abortado sin mutaciones. |
| `RN-2402` / `RF-2405` | Sellado limpio de triada completa | `./sdd approve-gate --embed-inline` sobre `FEAT-012` con doble capa completa, `AMB` resueltas, `Sub-Gate 2V: N/A` y DAG válido | `FEAT-012` con `[x] Gate 1..3 Approved` | Código `0`; imprime tarjeta *Decision Digest* con `§0`, requisitos `En Sencillo`, contratos, *write-set* y `Risks: 0 blockers`, seguida de `[OK] Sealed gates...`, pasando `active_work_item.json` a `IN_PROGRESS`. |

---

## 4.3. Requisitos No Funcionales y SLAs Cuantitativos (Planguage)

- **Tag**: `PERF-DIGEST-24`
  - **Ambition**: Generación instantánea del *Decision Digest* sin latencia perceptible durante revisiones interactivas o sellado CLI.
  - **Scale**: Milisegundos de tiempo de ejecución wall-clock (`ms`) para un expediente de 3 artefactos (`<= 1,500` líneas combinadas).
  - **Meter**: Medición cronometrada en test unitario offline `tests/test_sdd_gate_digest.py` (`time.perf_counter()`).
  - **Baseline**: `N/A` (capacidad nueva; `sdd approve-gate` actual `< 80 ms` en librería estándar).
  - **Target**: `< 150 ms` en ejecución en memoria / directorio temporal local.
  - **Constraint**: `< 500 ms` máximo admisible en entornos CI estándar (100 % offline, `0` sockets de red).

- **Tag**: `CTX-AGENTS-24`
  - **Ambition**: Conservar el presupuesto de contexto activo de `.agents/` holgadamente por debajo del techo de `25,000` tokens para dejar margen a `FWK-023` y releases posteriores.
  - **Scale**: Bytes totales (`bytes / 4.0` tokens) de ficheros `.md/.json/.yaml/.yml` en `.agents/` excluyendo `references/`.
  - **Meter**: Test automatizado en `tests/test_sdd_gate_digest.py` y `tests/test_sdd_gate1_clarity.py`.
  - **Baseline**: `95,132 B` (`23,783.0` tokens en `v1.6.1`).
  - **Target**: `<= 95,632 B` (`<= 23,908` tokens; delta neto `<= +500 B`).
  - **Constraint**: `< 100,000 B` (`< 25,000` tokens).

- **Tag**: `MOD-PY-24`
  - **Ambition**: Mantener modularidad estricta y legibilidad en todos los scripts y suites de pruebas del framework.
  - **Scale**: Líneas por archivo `.py` en `scripts/`, `.agents/scripts/` y `tests/`.
  - **Meter**: Auditoría automática en `tests/test_sdd_sync_and_modularity.py` y `tests/test_sdd_gate_digest.py`.
  - **Baseline**: `53` archivos `.py` con máximo `499` líneas (`OVER_500 = 0`).
  - **Target**: `scripts/sdd_gate_digest.py <= 460L`, `scripts/sdd_gate_seal.py <= 460L` y `tests/test_sdd_gate_digest.py <= 460L`.
  - **Constraint**: `<= 500` líneas en el 100 % de archivos `.py` (`OVER_500 == 0`).

---

## 5. Criterios de Aceptación (BDD / Given-When-Then)

### Escenario 1 (`CA-2401`): Extracción completa de Doble Capa (`§0` + `En Sencillo`), contratos y *write-set* en `text`, `markdown` y `json`
- **Dado que** existe un expediente SDD (`FEAT-XXX`, `CR-XXX` o `FWK-XXX`) con `01-spec.md` de doble capa (`§0` y columna `En Sencillo`), `02-tech-spec.md` y `03-tasks.md` válido
- **Cuando** se ejecuta `./sdd gate-digest --format json` (y sus variantes `text` y `markdown`) antes o después de marcar `[x] Gate 1..3 Approved`
- **Entonces** la salida incluye el objetivo en una frase, los puntos `Qué se va a hacer` y `Qué NO se toca`, cada `RF-###` con su resumen `En Sencillo`, el estado de `AMB-###` y escenarios BDD, el resumen de contratos y `Sub-Gate 2V`, las olas/especialistas/comandos DoD y el *write-set* deduplicado clasificado por zonas
- **Y** no se modifica ningún archivo del workspace (`RN-2401`).

### Escenario 2 (`CA-2402`): Retrocompatibilidad con specs pre-`v1.6.1`, `BUG-XXX`/`HOTFIX-XXX` y baselines brownfield `(1, 2)`
- **Dado que** se ejecuta `./sdd gate-digest` sobre (a) una spec legacy sin `## 0.` ni columna `En Sencillo`, (b) un expediente `BUG-XXX` / `HOTFIX-XXX` (`01-bug-report.md`, `02-fix-spec.md`, `03-tasks.md`), o (c) una baseline `Origin: brownfield-mined` con solo Gates `1` y `2`
- **Cuando** finaliza el análisis sin el flag `--strict-dual-layer`
- **Entonces** el comando termina con código `0`, extrae el resumen funcional y técnico disponible sin lanzar errores y añade únicamente la bandera `INFO` correspondiente (`LEGACY_SINGLE_LAYER_SPEC` o `FAST_TRACK_BUG_SPEC`)
- **Y** cuando se invoca con `--strict-dual-layer` sobre la spec legacy (caso a), eleva `LEGACY_SINGLE_LAYER_SPEC` a `BLOCKER` devolviendo código `1`.

### Escenario 3 (`CA-2403`): Bloqueo *fail-closed* en `approve-gate` ante `AMB-###` abiertas, `Sub-Gate 2V` sin aprobar, errores DAG o zonas `legacy-readonly`
- **Dado que** un expediente tiene marcados `[x] Gate 1..3 Approved`, pero presenta al menos una condición crítica: una fila `AMB-###` en estado `Open`, una pantalla `SCR-001` activa sin `[x] Gate 2 Visual Sign-off` ni `N/A`, una colisión de escritura intra-ola en `03-tasks.md`, o un archivo objetivo dentro de una zona `governance: legacy-readonly` en `specs/STACK.md`
- **Cuando** se ejecuta `./sdd approve-gate`
- **Entonces** el comando termina con código `1` informando el código exacto de `BLOCKER`
- **Y** `.agents/active_work_item.json`, `worktree_states/`, `.agents/ACTIVE_STATE.md` y los documentos Markdown del expediente permanecen intactos sin sellar (`RN-2402`).

### Escenario 4 (`CA-2404`): Emisión automática del *Decision Digest* al sellar en `./sdd approve-gate` y soporte `--no-digest`
- **Dado que** un expediente válido tiene `[x] Gate 1..3 Approved` y cero banderas `BLOCKER`
- **Cuando** se ejecuta `./sdd approve-gate`
- **Entonces** imprime por `stdout` el *Decision Digest* consolidado seguido de `[OK] Sealed gates...`, persiste los sellos SHA-256 y transiciona `active_work_item.json` y `ACTIVE_STATE.md` a `IN_PROGRESS`
- **Y** si se ejecuta `./sdd approve-gate --no-digest`, omite la tarjeta visual pero mantiene activas todas las comprobaciones `BLOCKER`.

### Escenario 5 (`CA-2405`): Resistencia anti-spoofing en comentarios/fences y rechazo de symlinks/traversal
- **Dado que** un documento incluye marcadores simulados (`[x] Gate 2 Visual Sign-off`, `SCR-099` o filas `AMB-###`) dentro de bloques ```` ```markdown ```` o comentarios HTML `<!-- ... -->`, o se apunta a un directorio/fichero mediante symlink o ruta fuera de `repo_root`
- **Cuando** se invoca `./sdd gate-digest` o `./sdd approve-gate`
- **Entonces** el parser ignora por completo el contenido dentro de comentarios y bloques vallados, y rechaza *fail-closed* con código `1` cualquier symlink, junction o escape de ruta.

### Escenario 6 (`CA-2406`): Cumplimiento de SLAs (`< 25k` tokens, `OVER_500=0`, `< 500 ms`), `sdd sync` y `ci-verify` en `PASS`
- **Dado que** `FWK-024` está implementado con su suite offline `tests/test_sdd_gate_digest.py`
- **Cuando** se ejecutan `uv run python -m unittest discover -s tests -v`, una prueba de sincronización `sdd_sync.pull_from_template` y `uv run python scripts/sdd_cli.py ci-verify --mode framework`
- **Entonces** todos los tests pasan 100 % offline, `.agents/` se mantiene `< 100,000 B` (`< 25,000` tokens con delta `<= 500 B`), `0` archivos `.py` superan `500` líneas, `sdd_gate_digest.py` se sincroniza limpiamente a proyectos derivados y los `13` checks de `ci-verify` finalizan en `PASS`.

---

## 6. Pre-Mortem Inverso (Anticipación de Puntos Ciegos y Fallos)

1. **Escenario de Fallo Catastrófico 1**: Añadir la lógica del *Decision Digest* directamente en `scripts/sdd_gate_seal.py` (`414L`) desborda el límite duro de `500` líneas y rompe `test_sdd_sync_and_modularity.py` en CI.
   - **Causa Oculta**: `sdd_gate_seal.py` solo tiene `86` líneas de margen disponible.
   - **Mitigación Preventiva en Gate 1**: Aislar todo el parser, agregador, evaluador de riesgos y renderizador en `scripts/sdd_gate_digest.py` (`<= 460L`) y consumirlo desde `sdd_gate_seal.py` mediante una interfaz mínima (`<= 35L`).
2. **Escenario de Fallo Catastrófico 2**: Un ejemplo o plantilla embebida en `02-tech-spec.md` menciona el placeholder genérico `SCR-XXX` o `SCR-###` y dispara por error un falso positivo `UNAPPROVED_VISUAL_GATE`, bloqueando features backend/CLI.
   - **Causa Oculta**: Regex ingenua `SCR-[A-Z0-9]+` que captura placeholders literales `SCR-XXX` o bloques vallados de ejemplo.
   - **Mitigación Preventiva en Gate 1**: Fijar `RN-2403` y `RN-2404`: filtrar primero comentarios HTML y bloques vallados, exigir patrón numérico real `SCR-\d{3}` y reconocer declaraciones explícitas `Sub-Gate 2V: N/A` / `N/A` en la sección visual o checkbox de Gate 2.
3. **Escenario de Fallo Catastrófico 3**: Al desarrollar futuros `FWK-XXX` del propio starter que legítimamente editan `scripts/*.py` o `.agents/rules/*.md`, una regla rígida sobre rutas del arnés bloquea `sdd approve-gate` en el propio repositorio framework.
   - **Causa Oculta**: No distinguir entre expedientes internos del framework (`FWK-XXX`) y features de aplicación (`FEAT-XXX` / `CR-XXX`).
   - **Mitigación Preventiva en Gate 1**: Formalizar en `AMB-002` y `RF-2404` que `HARNESS_OR_PROTECTED_TARGET` es informativo (`INFO` en `FWK-XXX`, `WARNING` en proyectos), reservando `BLOCKER` para defectos objetivos (`OPEN_AMBIGUITIES`, `UNAPPROVED_VISUAL_GATE`, `DAG_VALIDATION_ERROR`, `LEGACY_READONLY_TARGET`).

---

## 7. Incógnitas y Decisiones Pendientes (`NOT_ENOUGH_INFO` — Tarjetas Rojas / Stop-the-Line)
- *(Sin incógnitas abiertas: todas las decisiones funcionales y de frontera han quedado cerradas en `RFC-013` y `AMB-001`..`AMB-002`).*

---

## 8. Aprobación Formal Gate 1 (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA tienen prohibido marcar esta casilla por su cuenta):
- [x] **Gate 1 Approved (Human Sign-off):** El Resumen Ejecutivo y Funcional en Lenguaje Sencillo (`§0`), el alcance funcional, los requisitos EARS + columna `En Sencillo` (`RF-2401`..`RF-2407`), reglas de negocio (`RN-2401`..`RN-2405`), ejemplos concretos, métricas Planguage y criterios BDD (`CA-2401`..`CA-2406`) han sido revisados y validados *(Autorizado por el Stakeholder Humano el `2026-12-27` — "Aprobado")*.

<!-- sdd:gate-seal gate=1 sha256=6b4b86068142c2230a75c63f168ff6dfe2a7d9ba9d6ad1058cd0ba102814a3c5 -->
