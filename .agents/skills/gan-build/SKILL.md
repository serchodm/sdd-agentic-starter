---
name: gan-build
description: Runs the iterative intra-block GAN-Style Harness loop (gan-planner -> gan-generator -> gan-evaluator, pass >=8.5/10) during Gate 4 construction. Do not use for Gate boundary certification (use santa-loop).
---

# `/gan-build` (*GAN-Style Harness*)

Intra-block Gate 4 loop (weighted 35/25/20/20 rubric in [gan-style-harness](../gan-style-harness/SKILL.md)):

1. **`gan-planner` (`@architect`/`@orchestrator`):** Lock block contract, `Write-Set`, and rubric scope from `02-tech-spec.md` & `03-tasks.md`.
2. **`gan-generator` (stack builders):** Implement modules and tests cleanly per `03-tasks.md`.
3. **`gan-evaluator` (`@gan-evaluator`/`@qa-tester`):** Run `specs/STACK.md §2.5` DoD commands and score cold: **`>= 8.5/10`** (all axes **`>= 7.0`**) -> **`PASS`**; else **`ITERATE`** with `file:line` findings.
4. **Gate Boundaries:** Use `/santa-loop` ([santa-method](../santa-method/SKILL.md)) for `PRE_GATE_2`/`GATE_4`/`GATE_5`; passing GAN never waives Santa triggers.
