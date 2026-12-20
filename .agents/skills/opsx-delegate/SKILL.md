---
name: opsx-delegate
description: Delegates DoR-verified tasks from an approved FEAT-XXX, CR-XXX, or BUG-XXX to .agent-inbox/<agent>/ (preparing isolated worktrees when enabled). Do not use to implement tasks (use opsx-pickup).
---

# Skill: `opsx-delegate`

Used by `@orchestrator` to write a DoR-verified work order into `.agent-inbox/<agent>/`.

## Expected Parameters
- `$ARGUMENTS` = `<agent> <work-item-id>` (e.g. `/opsx-delegate back-engineer FEAT-001-scaffolding`).

## Execution Steps
1. **Resolve & Validate:**
   - Map `<spec-dir>` to `specs/features/<id>/`, `specs/changes/<id>/`, or `specs/bugs/<id>/`.
   - Verify `01-spec.md`, `02-tech-spec.md`, `03-tasks.md`, non-`Done` `FEAT-*` in `specs/BACKLOG.md` (`RN-SDD-IMMUTABLE-DONE`), and `uv run python scripts/sdd_cli.py verify-gates` (when `enforce_gate_seals` applies).
   - Worktree (optional): `uv run python scripts/sdd_git.py worktree-create --spec <work-item-id>`.
2. **Filter Tasks by Target Role:** Extract pending `- [ ]` tasks for the specialist in the active `specs/STACK.md` preset (`compact`: `back-engineer`, `front-engineer`, `qa-tester`, `devops`, `documentator`, `security-reviewer`; `granular`: `db-specialist`, `back-domain`, `back-infra`, `back-api`, `back-test`, `front-logic`, `front-ui`, `front-test`, plus active pack specialists).
3. **Enforce DoR:** Confirm exact file paths, unambiguous contracts from `02-tech-spec.md`, UI design refs (`SCR-XXX`, `MASTER@versión`) when applicable, and deterministic DoD command.
4. **Write Inbox Ticket:** Create `.agent-inbox/<agent>/<work-item-id>.md` with `<spec-dir>`, BDD context, atomic tasks, contracts, and DoD command, then notify completion.
