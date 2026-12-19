---
name: checkpoint
description: Persists active Work Item, Gate, next DAG target, and <=4 Mandatory Context Files into .agents/ACTIVE_STATE.md for clean session handoff. Do not use to resume work (use continue or swarm-continue).
---

# Skill: `checkpoint` (`RN-SDD-AUTO-CHECKPOINT`)

Protocolo de pausa y relevo limpio de sesión (cero lecturas extra):

1. **Detener Despachos:** Pausar ejecuciones y despachos de subagentes en curso.
2. **Persistir Estado (`<= 25` líneas):** Sobrescribir `.agents/ACTIVE_STATE.md` con Work Item, rama, Gate actual, siguiente tarea en `03-tasks.md`, tier de modelo y `<= 4` `Mandatory Context Files`.
3. **Banner de Relevo:** Responder sin lecturas adicionales:
   `✅ **Handoff listo en .agents/ACTIVE_STATE.md**. Siguiente objetivo: [Target] | Modelo: [Tier]. Abre sesión nueva con /continue, /swarm-continue o /gate5.`

**Skill complementaria:** `strategic-compact`.
