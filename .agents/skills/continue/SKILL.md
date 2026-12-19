---
name: continue
description: Resumes the active SDD session cleanly via standard subagent waves by reading only .agents/ACTIVE_STATE.md and Mandatory Context Files. Do not use for native parallel board swarms (use swarm-continue).
---

# Skill: `continue` (Reanudación Estándar `@orchestrator`)

Actúa como `@orchestrator` (`Turn 1/15 | Blocks 0/2`, oleadas `invoke_subagent`):

1. **Carga Selectiva (`RN-SDD-SELECTIVE-CONTEXT`):** Lee **solo** `.agents/ACTIVE_STATE.md` y `Mandatory Context Files` (prohibido explorar el repo o cargar `.agents/rules/` completo).
2. **Pre-Flight Gate 4:** Ejecuta `uv run python scripts/sdd_cli.py verify-gates` antes de despachar código (parada *fail-closed* ante fallo).
3. **Ejecución:** Emite resumen de 3 líneas (Work Item, Gate, tarea inmediata) y despacha el siguiente bloque sin pedir re-confirmación de Gates ya firmados.
4. **Cierre:** Actualiza `.agents/ACTIVE_STATE.md` al terminar cada bloque y emite el pie `RN-SDD-CONTEXT-SEMAPHORE`.

**Skills complementarias:** `opsx-delegate`, `swarm-continue` (enjambre nativo).
