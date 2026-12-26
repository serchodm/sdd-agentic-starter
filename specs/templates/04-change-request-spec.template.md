# Change Request (CR): [Título del Cambio]

- **ID del Change Request**: [Ej. CR-004-avatar-engine-dual-representation]
- **Feature Base Afectada (Cardinalidad 1:1 — `RN-SDD-1-TO-1-CR`)**: [`FEAT-XXX`](../features/FEAT-XXX-slug/01-spec.md)
- **Estado**: [Draft | In Review | Approved | Done]
- **Responsables**: `@ai-architect` & `@orchestrator`
- **Fecha**: YYYY-MM-DD

> 🔒 **Recordatorio `RN-SDD-IMMUTABLE-DONE`:** La carpeta de la Feature original (`specs/features/FEAT-XXX-*/`) permanece **inmutable en modo lectura (Read-Only)**. Todo el alcance funcional, técnico y de tareas de esta evolución se gobierna desde este expediente `CR-XXX`.

---

## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)
> 👤 **Capa de Decisión Humana (Obligatoria en `01-spec.md` y en la presentación por pantalla del chat al pedir Sign-off de Gate 1):** Explica en lenguaje claro qué cambia respecto a la funcionalidad original, sin jerga interna ni siglas crípticas.

### 🎯 Objetivo en una frase
[Qué mejora o cambio concreto aporta este Change Request sobre `FEAT-XXX`, explicado en una sola frase clara.]

### 📋 Qué se va a hacer, punto por punto (explicado sencillo)
1. **[Cambio o capacidad nueva 1]**: [Explicación cotidiana de qué cambia para el usuario o el sistema.]
2. **[Cambio o ajuste 2]**: [Explicación clara punto por punto.]
3. **[Garantía de continuidad / respaldo]**: [Qué sigue funcionando igual o cómo se protege el sistema ante fallos.]

### 🛡️ Qué NO se toca / Límites claros
- **Feature base `FEAT-XXX` intacta (`RN-SDD-IMMUTABLE-DONE`)**: [La especificación original de `FEAT-XXX` permanece inmutable en solo lectura; qué flujos actuales no se ven afectados.]
- **[Fuera de alcance en este cambio]**: [Qué queda expresamente excluido de este CR.]

---

## 1. Motivo del Cambio y Resumen Ejecutivo
[Explicación de por qué evoluciona la Feature base (ej. sustitución de librería, nuevo contrato de eventos, rediseño visual) y qué valor aporta.]

---

## 2. Alcance Delta (Delta Scope)

### 🔄 Modificaciones Directas
- [Elemento que se modifica o rediseña respecto a la especificación base]

### ➕ Nuevos Elementos Incorporados
- [Nuevas capacidades, contratos o comportamientos que se agregan]

### 🚫 Elementos Obsoletos / Retirados (Zero Zombie Code)
- [Elementos, archivos o tipos que se deprecian o eliminan de la implementación anterior]

### 🔒 Invariantes que se Mantienen Intactas
- [Capacidades base que no deben verse alteradas ni sufrir regresiones]

---

## 3. Matriz Comparativa del Delta (`Antes en FEAT-XXX` vs. `Después en CR-XXX`)

| Dimensión / Contrato | Estado Original en `FEAT-XXX` (Baseline Inmutable) | Nuevo Estado en `CR-XXX` (Delta Propuesto) |
| :--- | :--- | :--- |
| **Motor / Librería** | [Ej. Shaders GLSL propios en `frontend/src/...`] | [Ej. Paquete cerrado `@paco/avatar-engine` V18.6.0] |
| **Contratos / Eventos** | [Ej. Estado interno en store] | [Ej. Adaptador hacia `avatar.*`] |
| **Código Obsoleto a Eliminar** | [Archivos antiguos en uso] | [Archivos antiguos eliminados al 100% en esta entrega] |

---

## 4. Historias de Usuario Delta y Criterios BDD (`Given-When-Then`)

### Historia Delta 1: [Título]
> **Como** [actor],  
> **Quiero** [nueva capacidad o comportamiento modificado],  
> **Para** [beneficio medible].

#### Escenario 1: [Nombre del Escenario]
- **Dado que** [precondición]
- **Cuando** [acción]
- **Entonces** [resultado verificable]

### 4.1. Requisitos Delta bajo Protocolo EARS
> ⚠️ **Obligatorio:** Todo requisito delta debe formularse siguiendo los patrones canónicos EARS ([`.agents/rules/03-ears-requirements.md`](file:///c:/Projects/sdd-agentic-starter/.agents/rules/03-ears-requirements.md)).

| ID Requisito | Fuente | Patrón EARS | Cláusula EARS (Sintaxis Formal Canónica) | En Sencillo (Qué significa en la práctica) | Componente Afectado |
|---|---|---|---|---|---|
| `RF-CR-01` | `SRC-CR-01` | `Ubiquitous` | `El sistema [Sistema] deberá [comportamiento delta permanente]` | [Explicación práctica: qué regla o comportamiento nuevo se aplica siempre tras el cambio.] | [Core / Dominio] |
| `RF-CR-02` | `SRC-CR-01` | `Event-driven` | `CUANDO [evento disparador], el sistema [Sistema] deberá [nueva respuesta]` | [Explicación práctica: qué ocurre ahora cuando el usuario o sistema realiza esta acción.] | [API / UI] |
| `RF-CR-03` | `SRC-CR-01` | `Unwanted` | `SI [condición anómala o error], ENTONCES el sistema [Sistema] deberá [respuesta fail-closed]` | [Explicación práctica: cómo responde de forma segura si algo falla en el nuevo flujo.] | [Error Handling] |

---

## 5. Aprobación Formal del Stakeholder (`RN-SDD-HUMAN-GATE-OWNERSHIP`)
- [ ] **Gate 1 Approved (Human Sign-off):** El alcance delta funcional y criterios BDD han sido validados.
- [ ] **Gate 2 Approved (Human Sign-off):** La arquitectura técnica delta y contratos han sido validados.
- [ ] **Gate 3 Approved (Human Sign-off):** El plan de tareas DAG y DoR han sido validados.
