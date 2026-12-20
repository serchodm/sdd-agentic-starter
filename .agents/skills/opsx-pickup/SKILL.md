---
name: opsx-pickup
description: Picks up a pending ticket from .agent-inbox/<agent>/, audits DoR and Ownership Map boundaries fail-closed, implements in the active worktree, and verifies DoD. Do not use to dispatch tasks (use opsx-delegate).
---

# Skill: `opsx-pickup`

Specialist pickup for `.agent-inbox/{agent-name}/<work-item-id>.md` (optional `$ARGUMENTS` = `[<agent> <work-item-id>]`).

## Execution Steps
1. **Locate & Bind:** Open `.agent-inbox/{agent-name}/<work-item-id>.md` (`FEAT-*`, `CR-*`, `BUG-*`), resolve `<spec-dir>`, and verify active worktree/zone in `.agents/active_work_item.json` (+ `.agents/worktree_states/<wt_id>.json` if isolated).
2. **Mandatory DoR Audit (Fail-Closed):** Verify exact file paths, unambiguous contracts, 100% `sdd:ownership-map` boundary fit, executable DoD command, and non-`Done` `FEAT-*` (`RN-SDD-IMMUTABLE-DONE`). If any check fails, stop and write `.agent-inbox/{agent-name}/BLOCKED_DOR_{work-item-id}.md`.
3. **Implement:** Write code strictly within your permitted `sdd:ownership-map` zone/worktree.
4. **Validate DoD:** Run your assigned verification command (max 3 self-correction attempts). On spec contradiction, write `BLOCKED_{work-item-id}.md` and stop.
5. **Close Task:** Mark completed tasks `[x]` in `<spec-dir>/03-tasks.md`, delete the inbox ticket, and report to `@orchestrator`.
