---
name: santa-loop
description: Executes dual isolated adversarial verification (Checking It Twice) at PRE_GATE_2, GATE_4, or GATE_5 until unanimous NICE+NICE verdict (max 3 rounds). Do not use before Layer 1 deterministic checks pass.
---

# `/santa-loop` (*Santa Method* Loop)

Executable wrapper over [santa-method](../santa-method/SKILL.md) (triggers and invariants live there):

1. **Layer 1 Green First (Gate 4):** Confirm `specs/STACK.md §2.5` DoD, `uv run python .agents/scripts/verify_architecture_boundaries.py`, and `uv run python .agents/scripts/sdd_healthcheck.py` pass before invoking Santa.
2. **Build *The List*:** Select boundary (`PRE_GATE_2`, `GATE_4`, or `GATE_5`) and binary rubric in [sdd-rubrics.md](../santa-method/references/sdd-rubrics.md) (*Chunked Santa* / *Batch Sampling* if over threshold).
3. **Check It Twice (Parallel, 0 Shared Context):** Launch fresh read-only **Reviewer B** & **Reviewer C** with identical inputs, rubric, and JSON schema from [reviewer-prompt.md](../santa-method/references/reviewer-prompt.md) (in native `swarm`: `DO NOT call read_board`, round-suffixed names).
4. **Verdict Gate (Max 3 Rounds):**
   - **`NICE + NICE`** (0 `critical_issues`, 0 `upstream_spec_conflicts`) -> certify boundary.
   - **Any `NAUGHTY`:** If `upstream_spec_conflicts` touch `01-spec.md`, halt and escalate to human (never auto-edit `01-spec.md`). Else deduplicate `critical_issues`, apply strict fix (*only* flagged issues), re-verify Layer 1 if code changed, and relaunch **2 fresh reviewers** (after round 3 or Red Semaphore, save state in `.agents/ACTIVE_STATE.md` and escalate).
