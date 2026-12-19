---
name: harness-audit
description: Audits SDD harness integrity across .agents/, .sdd/catalog/, squad.lock.json, skill slug collisions, architecture boundaries, and deterministic governance checks in read-only mode.
---

# `/harness-audit` — Read-Only Harness Audit

Execute strictly in **read-only** mode (never mutate files):

1. **Catalog & Squad:** Run `uv run python scripts/sdd_agent_generator.py --list`; `uv run python scripts/sdd_agent_generator.py --verify`; verify `.agents/squad.lock.json`, `.agents/agents/`, and `.agent-inbox/` match.
2. **Skills-First Layout & Collisions:** Confirm `0` skill slug collisions (`.agents/skills/` vs `.sdd/catalog/packs/*/skills/`), presence of `.agents/{rules,skills,contexts,hooks.json}`, and **absence** of retired `.agents/workflows/` (0 `.bak` files).
3. **Deterministic Checks:** Run `uv run python .agents/scripts/sdd_healthcheck.py`; `uv run python .agents/scripts/verify_architecture_boundaries.py`; `uv run python scripts/sdd_cli.py ci-verify`.
4. **Fail-Closed Report:** Report PASS/FAIL per check with exact failing paths or exit codes.
