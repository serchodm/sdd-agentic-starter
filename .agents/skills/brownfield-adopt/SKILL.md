---
name: brownfield-adopt
description: Adopts existing brownfield repositories non-destructively into SDD via sdd adopt, Gate S0 sign-off, AST repo-map, and @spec-miner. Do not use for greenfield stack setup (use sdd-bootstrap).
---

# Skill: `brownfield-adopt` (`sdd adopt` + `@spec-miner`)

Flujo no destructivo y *fail-closed* para incorporar proyectos existentes al ciclo SDD (`RN-SDD-SELECTIVE-CONTEXT`):

1. **Descubrimiento (`--dry-run` -> `--apply`):**
   Ejecutar `uv run python scripts/sdd_cli.py adopt --format text` para inspeccionar manifiestos, ecosistemas, zonas candidatas y comandos seguros filtrados. Revisar el plan y ejecutar `uv run python scripts/sdd_cli.py adopt --apply` (añadir `--with-repo-map` para extracto AST en `docs/knowledge/BROWNFIELD_INVENTORY.md`).
2. **Aprobación humana `Gate S0` y materialización:**
   Ajustar `specs/STACK.md`, obtener firma humana explícita de `Gate S0` (`RN-SDD-HUMAN-GATE-OWNERSHIP`; jamás autoaprobar) y materializar el escuadrón con `uv run python scripts/sdd_cli.py generate --materialize`.
3. **Extracción AST por bounded context:**
   Elegir un bounded context en `docs/knowledge/BROWNFIELD_INVENTORY.md` y generar su esqueleto simbólico con `uv run python scripts/sdd_cli.py repo-map <ruta-contexto>`.
4. **Minado inverso (`@spec-miner`):**
   Invocar a `@spec-miner` (`.sdd/catalog/specialists-optin/spec-miner.md`) con el `repo-map` para redactar `specs/features/FEAT-XXX-<slug>/01-spec.md` (`SRC-###`, `AMB-###`, EARS, BDD `Given-When-Then`) y `domains/<slug>/{overview,decisions}.md`, sin editar `src/` ni autoaprobar `Gate 1`.

**Skills complementarias:** `sdd-bootstrap` (setup greenfield), `sdd-execution-guardrails` (`uv run python` y sign-off).
