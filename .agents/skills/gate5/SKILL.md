---
name: gate5
description: Executes isolated Gate 5 Living Docs (0DD) updates across docs/{es,en,knowledge,traceability}/, conditional instinct capture, BACKLOG Done closure, and non-main git sync.
---

# `/gate5` — Living Docs (`0DD`) & Closure

Act as `@documentator` in an isolated session (`AGENTS.md`, `RN-SDD-0DD`):

1. **Selective Load (`RN-SDD-SELECTIVE-CONTEXT`):** Read `.agents/ACTIVE_STATE.md`, `.agents/rules/06-functional-doc-0dd.md`, and the active Work Item triad (`01..03*.md`).
2. **Bounded Edits:** Using range-scoped reads/edits, update `docs/es/`, `docs/en/` (ES/EN parity), `docs/traceability/TRACEABILITY-MATRIX.md`, and `docs/knowledge/{API_CATALOG,DATA_MODELS,ADRS,SYSTEM_TOPOLOGY}.md`.
3. **Santa `GATE_5`:** Evaluate [santa-method](../santa-method/SKILL.md) `GATE_5` triggers; if triggered, run `/santa-loop` (`GATE_5`; *Batch Sampling* if `> 15` docs).
4. **Conditional Auto-Learn:** Record 1–2 unrecorded corrections/frictions via `uv run python scripts/sdd_instincts.py record`; run `uv run python scripts/sdd_instincts.py evolve` (read-only) and notify the user if `/evolve` candidates appear (never auto-edit `.agents/rules/` or `.agents/skills/`).
5. **Close & Sync:** Mark `Done` in `specs/BACKLOG.md` (or `.sdd/framework/BACKLOG.md` for `FWK-*`), reset `.agents/ACTIVE_STATE.md` and `.agents/active_work_item.json` to `IDLE`, verify `branch != main`, and run `git add`; `git commit`; `git push origin <branch>` (`RN-SDD-BRANCH-SYNC`).
