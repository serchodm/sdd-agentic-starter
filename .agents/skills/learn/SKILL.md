---
name: learn
description: Extracts atomic session lessons (user preferences, technical corrections, project invariants) and persists them to .agents/instincts.json via sdd_instincts.py. Do not use for cluster promotion (use evolve).
---

# `/learn` — Atomic Instinct Capture

Captures session lessons into `.agents/instincts.json` (decay/similarity rules in [continuous-learning-v2](../continuous-learning-v2/SKILL.md)):

1. **Detect Signal:** Spot `user_preference`, `self_lesson` (technical correction), `project` invariant, or `skill_refinement`.
2. **Formulate:** Set `trigger`, `action`, `confidence` (`0.30–0.95`), and `scope` (`agent`/`project`/`global`).
3. **Persist:** `uv run python scripts/sdd_instincts.py record --trigger "<cond>" --action "<rule>" --confidence 0.70 --scope project --category self_lesson`.
4. **Verify:** Run `uv run python scripts/sdd_instincts.py list` (use `/evolve` to promote clusters `>= 0.75`).
