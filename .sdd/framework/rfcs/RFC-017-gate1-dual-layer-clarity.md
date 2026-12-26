# RFC-017: Gate 1 Dual-Layer Clarity — Resumen Ejecutivo y Funcional en Lenguaje Sencillo Integrado en `01-spec.md` y en la Presentación de Sign-off (`v1.6.1`)

- **ID:** `RFC-017`
- **Versión objetivo:** `v1.6.1` *(SemVer PATCH/MINOR de gobernanza — 100% retrocompatible con proyectos `v1.x`, `sdd_sync.py`, `sdd_healthcheck.py` y `sdd_gate_seal.py`)*
- **Estado:** `Implementado / Done` *(Aprobado explícitamente por el Stakeholder Humano en chat el `2026-12-21` — `RN-SDD-HUMAN-GATE-OWNERSHIP`)*
- **Rama base:** `develop` (`feat/fwk-031-gate1-dual-layer-clarity`)
- **Work Item asociado:** [`FWK-031-gate1-dual-layer-clarity`](../work-items/FWK-031-gate1-dual-layer-clarity/01-spec.md)
- **Antecedentes:** [`RFC-002`](RFC-002-gate-terminology-unification.md) (`FWK-004`), [`RFC-003`](RFC-003-audit-remediation-and-hardening.md) (`FWK-007`), [`RFC-011`](RFC-011-gate-seal-state-sync.md) (`FWK-021`), [`RFC-012`](RFC-012-antigravity-skills-and-swarm-continue.md) (`FWK-022`)

---

## 1. Motivación y Análisis Crítico

En el flujo actual de **Gate 1 (`01-spec.md`)** del framework `sdd-agentic-starter`, la especificación funcional garantiza alta precisión determinista para `@architect`, `@qa-tester` y los auditores automáticos mediante trazabilidad de fuentes (`SRC-###`), registro de ambigüedades (`AMB-###`), cláusulas canónicas EARS (`RF-###`), reglas de negocio (`RN-###`), Example Mapping, métricas Planguage, escenarios BDD (`Given-When-Then`) y análisis Pre-Mortem.

Sin embargo, en la interacción real con el Stakeholder Humano o Product Owner (PO) durante la revisión y aprobación de Gate 1 (`[x] Gate 1 Approved (Human Sign-off)`), existen dos brechas de comprensión y experiencia:

1. **Fricción Cognitiva en `01-spec.md` (Features y Change Requests):** El documento arranca directamente con bloques formales y tablas normativas EARS sin una portada ejecutiva y funcional en lenguaje llano ni una traducción práctica fila a fila junto a cada cláusula EARS, elevando el riesgo de *rubber-stamping* involuntario (`inst-anti-rubber-stamp`).
2. **Presentaciones de Sign-off Crípticas en el Chat:** Al solicitar la firma de Gate 1 en pantalla, los agentes tienden a mostrar resúmenes comprimidos llenos de rutas internas de archivos, acrónimos (`SRC`, `EARS-UBI`, `CA-###`) o jerga de implementación en lugar de explicar punto por punto, en lenguaje cotidiano, qué se va a hacer y qué queda intacto.

Además, estandarizar esta **Doble Capa en Gate 1** constituye el cimiento estructural directo para el futuro **`FWK-024` (`./sdd gate-digest`)** previsto en `v1.7.0` (`RFC-013`), por lo que `FWK-031` se prioriza como entrega `P0` inmediata (`v1.6.1`).

---

## 2. Decisiones de Diseño Propuestas

### 2.1. Pilar 1 — Sección Inicial `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)` en Plantillas `01` y `04`
- Actualizar `specs/templates/01-functional-spec.template.md` y `specs/templates/04-change-request-spec.template.md` insertando antes de `## 1.` (preservando intacta la numeración `## 1.`..`## 8.` y `## 1.`..`## 5.` para retrocompatibilidad total con suites existentes como `test_sdd_terminology_unification.py`) el bloque obligatorio:
  - `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)`
    - `### 🎯 Objetivo en una frase`: qué necesidad resuelve y qué valor aporta sin tecnicismos internos.
    - `### 📋 Qué se va a hacer, punto por punto (explicado sencillo)`: lista numerada punto por punto en lenguaje cotidiano de cada comportamiento funcional, interacción y garantía de seguridad/respaldo.
    - `### 🛡️ Qué NO se toca / Límites claros`: lista clara de qué módulos/comportamientos existentes permanecen intactos y qué queda fuera de alcance.

### 2.2. Pilar 2 — Columna `En Sencillo (Qué significa en la práctica)` Integrada en Tablas EARS (`01` y `04`)
- En `specs/templates/01-functional-spec.template.md` (`§4`) y en `specs/templates/04-change-request-spec.template.md` (incorporando `### 4.1. Requisitos Delta bajo Protocolo EARS` dentro de `## 4. Historias de Usuario Delta y Criterios BDD` para alinear `CR-XXX` con EARS sin alterar cabeceras `## 2..5`):
  - Añadir la columna obligatoria **`En Sencillo (Qué significa en la práctica)`** inmediatamente al lado derecho de **`Cláusula EARS (Sintaxis Formal Canónica)`**.
  - Cada fila `RF-###` mantiene su patrón y sintaxis canónica EARS intactos junto con su explicación directa para humanos.

### 2.3. Pilar 3 — Protocolo Obligatorio de Presentación en Pantalla para Sign-off de Gate 1 (Ediciones Quirúrgicas en `.agents/`)
- Actualizar de forma ultra-concisa (`2–5` líneas por archivo, `< 1,200 B` netos totales en `.agents/`) `.agents/agents/functional-analyst.md`, `.agents/agents/orchestrator.md`, `.agents/rules/01-sdd-lifecycle.md` y `.agents/rules/03-ears-requirements.md`:
  1. Exigir en toda redacción de `01-spec.md` (`FEAT-XXX`, `CR-XXX`, `FWK-XXX`) tanto el cuerpo formal completo como el bloque `## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo` y la columna `En Sencillo` por cada `RF-###`.
  2. Exigir que, **al presentar Gate 1 en el chat para solicitar `[x] Gate 1 Approved (Human Sign-off)`**, el mensaje mostrado en pantalla al usuario sea dicho Resumen Ejecutivo y Funcional punto por punto en lenguaje sencillo (`🎯 Objetivo en una frase` + `📋 Qué se va a hacer, punto por punto` + `🛡️ Qué NO se toca / Límites claros` + enlace clicable a `01-spec.md`), prohibiendo usar volcados crípticos de rutas internas o siglas como único resumen de aprobación.

### 2.4. Pilar 4 — Estándar Metodológico (`SDD_FRAMEWORK.md`), Suite Offline (`<= 500L`) y Cierre 0DD
- Formalizar en `specs/SDD_FRAMEWORK.md` (`§4 Gate 1` y `§7.3` CR Gate 1) el estándar de **Doble Capa en Gate 1** (*Capa Ejecutiva Sencilla para Decisión Humana + Capa Formal EARS/BDD para Ingeniería Determinista* + protocolo de presentación en chat).
- Crear una suite de pruebas unitarias 100% offline `tests/test_sdd_gate1_clarity.py` (`<= 500L`, manteniendo `tests/test_sdd_governance.py` en `493L <= 500L` con `OVER_500=0`) que verifique determinísticamente ambas plantillas (`01` y `04`), las directrices en `.agents/agents/{functional-analyst,orchestrator}.md` y `.agents/rules/{01-sdd-lifecycle,03-ears-requirements}.md`, `specs/SDD_FRAMEWORK.md`, la sincronización en `sdd_sync.py` y el presupuesto `< 25k` tokens de `.agents/`.
- Completar en Gate 5 la actualización bilingüe 0DD (`docs/es/`, `docs/en/`), `docs/knowledge/` y `docs/traceability/TRACEABILITY-MATRIX.md`.

---

## 3. Descomposición en Work Items

| ID | Título | Prioridad | Depende de | Alcance |
| :--- | :--- | :---: | :---: | :--- |
| **`FWK-031`** | Gate 1 Dual-Layer Clarity — Resumen Ejecutivo y Funcional Sencillo Integrado en `01-spec.md` y en la Presentación de Sign-off (`v1.6.1`) | P0 | FWK-022 | Plantillas `01` y `04` (`§0` + columna `En Sencillo`), directrices compactas en `.agents/agents/` y `.agents/rules/`, formalización en `specs/SDD_FRAMEWORK.md`, suite offline `tests/test_sdd_gate1_clarity.py` (`<= 500L`), validación `./sdd ci-verify` y cierre bilingüe Gate 5 0DD. |

---

## 4. Restricciones Transversales e Invariantes

- **Cero Pérdida de Rigor Formal:** Ninguna sección existente de `01-functional-spec.template.md` ni `04-change-request-spec.template.md` se elimina ni degrada (`SRC-###`, `AMB-###`, EARS, `RN-###`, Example Mapping, Planguage, BDD `Given-When-Then`, Pre-Mortem y `RN-SDD-HUMAN-GATE-OWNERSHIP` intactos).
- **Presupuesto `.agents/` `< 25,000` Tokens (`< 100,000 B`):** Actualmente en `93,979 B` (`23,494.8` tokens; `6,021 B` de margen). Las adiciones en `.agents/` no superarán `1,500 B` (`~375` tokens), dejando `> 4,500 B` de margen libre.
- **Compatibilidad `sdd_sync.py` e Inmutabilidad:** Todos los artefactos modificados pertenecen ya a `FRAMEWORK_PATHS`, `CORE_AGENT_FILES` y `CORE_RULE_PREFIXES` de `scripts/sdd_sync.py`, garantizando propagación directa a proyectos derivados sin invalidar `sdd_healthcheck.py`, `sdd_gate_seal.py` ni expedientes `Done` (`RN-SDD-IMMUTABLE-DONE`).
- **Modularidad Python (`OVER_500=0`):** Todo fichero `.py` en `scripts/`, `.agents/scripts/` y `tests/` se mantiene estrictamente `<= 500` líneas.

## 5. Aprobación Formal del RFC (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
- [x] **RFC-017 Approved (Human Sign-off):** Propuesta arquitectónica y funcional revisada y autorizada por el Stakeholder Humano (`2026-12-21`, *"Aprobado"*).
