---
name: evolve
description: Clusters high-confidence (>=0.75) atomic instincts from .agents/instincts.json via sdd_instincts.py and proposes human-reviewed promotions to skills or rules. Do not use to record single lessons (use learn).
---

# Skill: `evolve` (Promoción de Instintos Atómicos)

Runbook determinista para evolucionar `.agents/instincts.json`:

1. **Inventariar:** Ejecutar `uv run python scripts/sdd_instincts.py list` y `uv run python scripts/sdd_instincts.py evolve` (`@conversation-analyzer` opcional si está activo).
2. **Agrupar:** Detectar clústeres convergentes por dominio/`trigger` con `confidence >= 0.75`.
3. **Proponer Promoción (Revisión Humana):** Procedimientos repetibles -> `.agents/skills/<slug>/SKILL.md`; invariantes obligatorias -> `.agents/rules/` (siempre con aprobación humana).
4. **Podar Duplicados:** Consolidar entradas redundantes preservando alta señal y bajo consumo de contexto.

**Skill complementaria:** `continuous-learning-v2` (teoría de confianza y decaimiento temporal).
