# Especificación Micro-Change: <Título del Micro-Cambio>

- **ID**: `MICRO-XXX-<slug>`
- **Rama**: `change/MICRO-XXX`
- **Estado**: `Draft`
- **Sub-Gate 2V**: `N/A`
- **Fecha de Creación**: YYYY-MM-DD
- **Última Actualización**: YYYY-MM-DD

---

## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo
> 👤 **Capa de Decisión Humana (Obligatoria en `specs/micro/MICRO-XXX-<slug>.md` y en el chat al solicitar `Micro-Gate Approved`):** Explica sin jerga interna qué cambia y qué permanece intacto (`<= 3` archivos exactos, `<= 80` líneas de diff, cero zonas críticas).

### 🎯 Objetivo en una frase
<Qué micro-ajuste evolutivo de bajo riesgo se realiza y qué valor directo aporta, explicado en una sola frase clara.>

### 📋 Qué se va a hacer, punto por punto
- <Ajuste concreto 1 explicado en lenguaje cotidiano.>
- <Verificación automatizada que garantiza cero regresiones.>

### 🛡️ Qué NO se toca
- <Contratos públicos, esquemas/migraciones DDL, seguridad/auth/pagos/secretos, infraestructura/arnés y cualquier archivo fuera de `allowed_files`.>

---

## 1. Fuentes y Ambigüedades (SRC-### / AMB-###)

### 1.1. Fuentes Registradas (`SRC-###`)

| ID Fuente | Tipología / Origen | Fecha | Notificado por | Descripción / Evidencia |
| :--- | :--- | :--- | :--- | :--- |
| `SRC-001` | Chat / Directriz PO | YYYY-MM-DD | Usuario (PO) | <Petición o evidencia del micro-ajuste solicitado> |

### 1.2. Registro de Ambigüedades (`AMB-###`)
> Aplicar *Stop-the-Line* (`RN-SDD-FAIL-CLOSED`) si alguna fila permanece en estado `Open` / `Pending` / `Abierta`.

| ID | Descripción de la Ambigüedad / Conflicto | Pregunta / Resolución | Estado |
| :--- | :--- | :--- | :--- |
| `AMB-001` | Sin ambigüedades abiertas en el perímetro del micro-cambio. | Alcance determinista acotado a `allowed_files`. | `N/A` |

---

## 2. Requisitos Atómicos EARS (1..3 cláusulas)
> Formular entre `1` y `3` requisitos canónicos EARS (`Ubiquitous`, `Event-driven`, `State-driven`, `Unwanted`, `Optional`) con su traducción práctica en `En Sencillo` sin marcadores pendientes.

| ID | Patrón EARS | Cláusula EARS | En Sencillo |
| :--- | :--- | :--- | :--- |
| `RF-001` | `Event-driven` | `CUANDO <evento disparador>, el sistema deberá <respuesta observable determinista>.` | <Explicación práctica en lenguaje sencillo de qué ocurre y cómo se comprueba.> |

---

## 3. Criterios de Aceptación (BDD / Given-When-Then)

```gherkin
Feature: <Capacidad o micro-ajuste acotado>
  Scenario: <Comportamiento verificable principal>
    Given <estado o precondición determinista>
    When <acción o estímulo ejecutado>
    Then <resultado observable verificado por el comando DoD>
```

---

## 4. Perímetro Cerrado (sdd:micro-change)
> Declarar entre `1` y `3` rutas POSIX exactas relativas a la raíz del repositorio (prohibidos comodines `*`, `?`, `[`, `{`, directorios, symlinks y zonas críticas/sensibles/DDL/`legacy-readonly`/`critical: true`) y un único comando determinista de verificación DoD.

```yaml sdd:micro-change
allowed_files:
  - "<src/ruta/archivo_exacto.ext>"
  - "<tests/ruta_test_exacto.ext>"
dod_command: "<comando determinista de verificacion DoD>"
```

---

## 5. Aprobación Formal Micro-Gate (RN-SDD-HUMAN-GATE-OWNERSHIP)
> ⚠️ **Exclusivo para el Stakeholder Humano** (Los agentes de IA tienen terminantemente prohibido marcar esta casilla por su cuenta; tras la firma humana, sellar con `uv run python scripts/sdd_cli.py approve-gate --embed-inline`):
- [ ] **Micro-Gate Approved (Human Sign-off):** El resumen en lenguaje sencillo (§0), los requisitos EARS con columna `En Sencillo`, los criterios BDD, el perímetro cerrado `allowed_files` (máximo 3 archivos exactos y 80 líneas de diff fuera de zonas críticas) y el comando DoD han sido revisados y autorizados.
