---
name: swarm-continue
description: Resumes Session B (Gate 4 DAG waves or Gate 5 0DD) in one step from .agents/ACTIVE_STATE.md using Antigravity native swarm workers (workspace share/inherit) with invoke_subagent wave fallback.
---

# swarm-continue

1. **/swarm-continue [wave]:** Resume Session B (Gate 4 DAG/Gate 5 0DD) Turn 1; no Gate re-confirm or /swarm /continue.
2. **Context (RN-SDD-SELECTIVE-CONTEXT):** Read only .agents/ACTIVE_STATE.md, .agents/active_work_item.json, <=4 Mandatory Context Files (no bulk .agents/rules/*). Fail-closed abort if Current Gate=IDLE/PENDING_APPROVAL (RN-SDD-HUMAN-GATE-OWNERSHIP, RN-SDD-GATE2-CODE-LOCK).
3. **Pre-Flight (Gate 4):** `uv run python scripts/sdd_cli.py verify-gates` (skip REL-*) & `uv run python scripts/sdd_dag.py --plan <spec-dir>/03-tasks.md --format json`; Stop-the-Line on error/DagWriteSetCollisionError.
4. **Swarm:** When swarm is in tool declarations, you MUST invoke swarm, post_message, read_board, and swarm_wait directly as coordinator (never mix invoke_subagent into active swarm; never write src/ or tests/ per RN-SDD-ORCHESTRATOR-SUBAGENTS).
- If swarm_pane: read SKILL.md, update <appDataDir>/brain/<conversation-id>/.system_generated/swarm/plan.json (goal/tasks/threads).
- Turn 1: swarm{action:"title",...}; omit model; add narrator (swarm_narrator, no swarm_pane/asked) & monitor (swarm_monitor, 2+; never load them); end with open_board on its own line.
5. **Waves:**
- Authors (workspace:"share"): 1/parallel task (inherit: 1-task/Gate 5). Briefs: Write-Set (sdd:ownership-map); Gate 4 share-only ban outside it or <spec-dir>/01..03*.md, .agents/ACTIVE_STATE.md, .agents/active_work_item.json, .agents/worktree_states/**, .agents/.sdd-sync-state.json, specs/BACKLOG.md, .sdd/framework/BACKLOG.md (allows .agents/skills/**, squad.lock.json, Gate 5 inherit); 02-tech-spec.md (SCR-###/MASTER@version); STACK.md §2.5 DoD (uv run python, no && PS 5.1); commit & post @coordinator [done] <sha, DoD>.
- Land->kill: Check DoD, `git branch --show-current != main` (RN-SDD-BRANCH-SYNC), merge/cherry-pick, smoke, swarm{action:"kill"}.
- Verifiers (workspace:"inherit"): Read-only DoD, sdd-{spec-compliance,silent-failure,test-quality,security}-audit, verify_architecture_boundaries.py, sdd_healthcheck.py. GATE_4/GATE_5 santa-method: 2 fresh/round (santa-rev-b-r1, santa-rev-c-r1, santa-method/references/sdd-rubrics.md, DO NOT call read_board) -> NICE + NICE (max 3).
- Barrier: Every Gate 4 wave (incl. final pre-QA/ci-verify): mark [x] 03-tasks.md, re-seal `uv run python scripts/sdd_cli.py approve-gate` (--embed-inline if `<!-- sdd:gate-seal -->`), update ACTIVE_STATE.md, post [done] <summary> (no @) for monitor, emit RN-SDD-CONTEXT-SEMAPHORE (Red: Turn>=15|Blocks>=3).
6. **Fallback (no swarm):** opsx-delegate (.agent-inbox/<agent>/) + invoke_subagent waves (.worktrees/ via sdd_git.py worktree-create if parallel); same seals, DoD, santa-loop, ACTIVE_STATE.md, semaphore.
