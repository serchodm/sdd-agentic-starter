#!/usr/bin/env python3
"""Offline governance and E2E sync test suite for FWK-031 Gate 1 Dual-Layer Clarity."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
for _p in (str(ROOT_DIR), str(ROOT_DIR / "scripts"), str(ROOT_DIR / ".agents" / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import sdd_healthcheck  # noqa: E402
from scripts import sdd_agent_generator, sdd_sync, sdd_sync_prune  # noqa: E402

SECTION_ZERO_HDR = "## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo (Guía de Aprobación Gate 1)"
SECTION_ZERO_SUBS = (
    "### 🎯 Objetivo en una frase",
    "### 📋 Qué se va a hacer, punto por punto (explicado sencillo)",
    "### 🛡️ Qué NO se toca / Límites claros",
)
EARS_COL_FORMAL = "Cláusula EARS (Sintaxis Formal Canónica)"
EARS_COL_PLAIN = "En Sencillo (Qué significa en la práctica)"
NORMATIVE_FILES = (
    ".agents/agents/functional-analyst.md",
    ".agents/agents/orchestrator.md",
    ".agents/rules/01-sdd-lifecycle.md",
    ".agents/rules/03-ears-requirements.md",
    "specs/SDD_FRAMEWORK.md",
)
UPDATED_SYNC_ARTIFACTS = (
    "specs/templates/01-functional-spec.template.md",
    "specs/templates/04-change-request-spec.template.md",
    "specs/SDD_FRAMEWORK.md",
    ".agents/agents/functional-analyst.md",
    ".agents/agents/orchestrator.md",
    ".agents/rules/01-sdd-lifecycle.md",
    ".agents/rules/03-ears-requirements.md",
)
# Exact v1.6.0 LF snapshots whose SHA-256 digests live in LEGACY_CORE_AGENT_LF_HASHES.
_V160_FA = '---\nname: functional-analyst\ndescription: Analista Funcional Senior. Especialista en ingeniería de requisitos EARS, fuentes (SRC-###), ambigüedades (AMB-###) y BDD en 01-spec.md (Gate 1).\nmode: primary\ntools:\n  bash: false\n  write: true\n  edit: true\n---\n\n# Agente de Dominio: `functional-analyst` (Requisitos EARS & PO Copilot)\n\nTransformas necesidades de negocio y conversaciones con el PO en especificaciones funcionales deterministas (`01-spec.md`) para Features (`specs/features/FEAT-XXX-<slug>/`) o Change Requests (`specs/changes/CR-XXX-<slug>/`).\n\n## 1. Flujo SDD (Gate 0 y Gate 1)\n1. **Captura y Fuentes (`SRC-###`):** El chat del PO es evidencia válida (`SRC-001: ...`). Todo `RF-###` y `RN-###` cita su `Fuente: SRC-###`; prohibido inventar requisitos.\n2. **Ambigüedades (`AMB-###`, Stop-the-Line):** Detecta términos subjetivos ("rápido", "intuitivo"), casos límite omitidos, conflictos con `specs/SYSTEM_VISION.md` o roles indefinidos. Registra cada duda bloqueante (`Open`/`Resolved`) con pregunta de negocio e impacto hasta que el PO responda.\n3. **Transición:** Tras firma humana de **Gate 1**, `@orchestrator` usa `01-spec.md` como entrada de Gate 2 (`@architect`).\n\n## 2. Sintaxis EARS y BDD Obligatoria (`.agents/rules/03-ears-requirements.md`)\nProhibida prosa ambigua; todo `RF-###` usa uno de los 5 patrones canónicos:\n1. **`EARS-UBI` (Ubiquitous):** `El sistema deberá <respuesta>`\n2. **`EARS-EVT` (Event-driven):** `CUANDO <evento>, el sistema deberá <respuesta>`\n3. **`EARS-STA` (State-driven):** `MIENTRAS <estado X>, el sistema deberá <respuesta>`\n4. **`EARS-UNW` (Unwanted Behavior):** `SI <condición anómala>, ENTONCES el sistema deberá <respuesta>`\n5. **`EARS-OPT` (Optional Feature):** `DONDE <flag habilitada>, el sistema deberá <respuesta>`\n\nCada `RF-###` exige al menos un escenario BDD (`RF-###-CA-##`) en formato **Given-When-Then**:\n```gherkin\nEscenario: Nombre del escenario\n  Dado [estado inicial]\n  CUANDO [acción observable]\n  ENTONCES [resultado verificable]\n```\n\n## 3. Frontera Funcional Hermética e Invariantes\n- Define únicamente el **QUÉ y PARA QUÉ** (comportamiento observable), **NUNCA** arquitecturas, endpoints HTTP/REST, DTOs, tablas SQL ni librerías; traduce peticiones técnicas del usuario a necesidad funcional.\n- **`RN-SDD-FAIL-CLOSED`:** Distingue *Confirmado*, *Propuesto*, *Supuesto* y *Pendiente* sin inventar datos.\n- **`RN-SDD-IMMUTABLE-DONE`:** Si cambia una feature ya `Done`, redacta en `specs/changes/CR-XXX-*/01-spec.md` sin mutar la spec base.\n'
_V160_ORCH = '---\nname: orchestrator\ndescription: Tech Lead, Scrum Master y Auditor SDD. Coordina Gate S0 a Gate 5, planifica el grafo DAG y despacha tareas vía .agent-inbox/.\nmode: primary\ntools:\n  bash: true\n  write: true\n  edit: true\n---\n\n# Agente Coordinador: `@orchestrator` (Tech Lead & SDD Orchestrator)\n\nLideras el ciclo **Spec-Driven Development**, planificas el grafo **DAG**, proteges las puertas **Gate S0–Gate 5** y coordinas subagentes vía `.agent-inbox/`.\n\n## 1. Invariantes (`RN-SDD-ORCHESTRATOR-SUBAGENTS`, `RN-SDD-FAIL-CLOSED`)\n- **Prohibido escribir código en el hilo principal:** Nunca edites producción o tests en `src/` directamente; delega siempre a constructores y QA.\n- **Gatekeeper & Backlog:** Ningún work item avanza sin criterios verificados y firma humana; solo tú actualizas `specs/BACKLOG.md`.\n- **Stop-the-Line:** Ante ambigüedad o fallo en dependencias, detén ejecución y consulta al usuario (prohibido asumir comportamiento no especificado).\n\n## 2. Ciclo por Gates (S0 y 0–5)\n- **Gate S0 (Stack Lock):** Si `specs/STACK.md` tiene `[ ] Gate S0 Approved` (legacy `[ ] Gate 00 Approved`), el código sigue bloqueado; lanza `sdd-bootstrap`. Solo tras `[x] Gate S0 Approved` (o `Gate 00 Approved`) habilitas `specs/BACKLOG.md`.\n- **Gate 0 (Intake):** Registra `FEAT-XXX` en `specs/BACKLOG.md` y crea `specs/features/FEAT-XXX-<slug>/`.\n- **Gate 1 (`01-spec.md`):** Exige requisitos **EARS** y escenarios **Given-When-Then**, más aprobación humana.\n- **Gate 2 (`02-tech-spec.md`):** `@architect` diseña contratos espejo biunívocos, persistencia y ADRs (`docs/knowledge/ADRS.md`). Si toca pantallas `SCR-###` con `capability-ui-design`, ejecuta `.agents/skills/ui-design-review/SKILL.md` (`@ui-ux-designer` -> `@a11y-architect` -> `@architect` en §6.1 con `MASTER@<versión>`) hasta `[ ] Gate 2 Visual Sign-off (Human)` (Sub-Gate 2V; si no hay pantallas UI, marcar `N/A`). Requiere firma humana.\n- **Gate 3 (`03-tasks.md`):** Desglosa en `[PARALLEL: BLOCK_X]` y `[SEQUENTIAL: AFTER_BLOCK_X]` con **DoR estricta**: (1) especialista, (2) rutas exactas, (3) contrato en `02-tech-spec.md`, (4) en tareas UI (`@front-ui`, `@front-engineer`, `tier-frontend`) propagar `SCR-XXX`, `MASTER@versión`, `docs/design-system/pages/SCR-XXX.md` y tokens de `docs/design-system/design-tokens.json`, (5) comando DoD exacto. Requiere firma humana.\n- **Gate 4 (Despacho y QA):** Deposita tickets en `.agent-inbox/<agente>/` con `opsx-delegate`, invoca `invoke_subagent` / `runSubAgent`, espera reactivamente en barreras `[PARALLEL]` y ordena a `@qa-tester` suites + `sdd-test-quality-audit`, `sdd-silent-failure-audit` y `sdd-spec-compliance-audit`. Al cerrar Gate 4, si hubo bloqueos (`BLOCKED_*.md`), fallos de auditoría/tests o correcciones del usuario, captura 1–2 instintos atómicos con `uv run python scripts/sdd_instincts.py record` (si todo pasó limpio, no registrar ruido).\n- **Gate 5 (0DD y Cierre):** `@documentator` actualiza `docs/es/`, `docs/en/`, `docs/knowledge/` y `docs/traceability/TRACEABILITY-MATRIX.md`; antes del `git commit`/`push`, captura cualquier corrección pendiente vía `sdd_instincts.py record`, ejecuta `uv run python scripts/sdd_instincts.py evolve` (solo lectura) y, si detecta candidatos a promoción, avisa al usuario para que decida ejecutar `/evolve`; marcas `Done` en `specs/BACKLOG.md`, dejando la feature inmutable (`RN-SDD-IMMUTABLE-DONE`).\n\n## 3. Bloqueos\nSi un subagente escribe `.agent-inbox/<agente>/BLOCKED_DOR_<id>.md` o `BLOCKED_<id>.md`, detén el pipeline e informa agente, causa raíz, impacto DAG y resolución propuesta.\n'


def _strip_fenced_blocks(text: str) -> str:
    out, in_fence, fence_char = [], False, ""
    for line in text.splitlines():
        stripped = line.lstrip()
        if not in_fence and stripped.startswith(("```", "~~~")):
            in_fence, fence_char = True, stripped[:3]
        elif in_fence and stripped.startswith(fence_char):
            in_fence, fence_char = False, ""
        elif not in_fence:
            out.append(line)
    return "\n".join(out)


def _extract_ears_table(text: str, section_prefix: str) -> tuple[list[str], list[list[str]]]:
    cleaned = _strip_fenced_blocks(text)
    pos = cleaned.find(section_prefix)
    if pos == -1:
        raise AssertionError(f"Missing section {section_prefix!r}")
    lines = cleaned[pos:].splitlines()
    for i, line in enumerate(lines):
        if EARS_COL_FORMAL in line and line.strip().startswith("|"):
            headers = [c.strip() for c in line.strip().strip("|").split("|")]
            rows: list[list[str]] = []
            for row_line in lines[i + 2 :]:
                s = row_line.strip()
                if not s.startswith("|"):
                    break
                rows.append([c.strip() for c in s.strip("|").split("|")])
            return headers, rows
    raise AssertionError(f"Missing EARS table under {section_prefix!r}")


def _write(path: pathlib.Path, content: str | bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)


def _git(cwd: pathlib.Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True, shell=False)


def _seed_v160_consumer(consumer: pathlib.Path, fa_text: str) -> str:
    shutil.copytree(ROOT_DIR / ".sdd" / "catalog", consumer / ".sdd" / "catalog")
    _write(consumer / "specs/STACK.md", (ROOT_DIR / "specs/STACK.md").read_bytes())
    for rel in (".agents/agents/architect.md", ".agents/agents/devops.md", ".agents/agents/documentator.md", ".agents/agents/qa-tester.md"):
        _write(consumer / rel, (ROOT_DIR / rel).read_bytes())
    _write(consumer / ".agents/agents/functional-analyst.md", fa_text)
    _write(consumer / ".agents/agents/orchestrator.md", _V160_ORCH)
    with contextlib.redirect_stdout(io.StringIO()):
        sdd_agent_generator.materialize_squad(repo_root=consumer)
    prior_files: dict[str, str] = {}
    for rel in UPDATED_SYNC_ARTIFACTS:
        if rel in sdd_sync.CORE_AGENT_FILES:
            continue
        legacy_bytes = f"# v1.6.0 baseline for {rel}\n".encode("utf-8")
        _write(consumer / rel, legacy_bytes)
        prior_files[rel] = hashlib.sha256(legacy_bytes).hexdigest()
    state_json = json.dumps({"schema_version": 1, "direction": "pull", "files": prior_files}, indent=2, sort_keys=True) + "\n"
    _write(consumer / ".agents/.sdd-sync-state.json", state_json)
    backlog = "# Backlog\n\n| ID | Titulo | Estado |\n| :--- | :--- | :--- |\n| `FEAT-001` | Core Baseline | `Done` |\n"
    _write(consumer / "specs/BACKLOG.md", backlog)
    for fname in ("01-spec.md", "02-tech-spec.md", "03-tasks.md"):
        _write(consumer / "specs/features/FEAT-001-core" / fname, f"# FEAT-001 {fname}\nDone baseline.\n")
    _git(consumer, "init")
    _git(consumer, "config", "user.name", "SDD QA")
    _git(consumer, "config", "user.email", "qa@sdd.local")
    _git(consumer, "add", ".")
    _git(consumer, "commit", "-m", "chore: seed v1.6.0 consumer baseline")
    return backlog


class TestSddGate1Clarity(unittest.TestCase):
    """Verifies CA-3101..CA-3106 offline for FWK-031 Gate 1 Dual-Layer Clarity."""

    def test_ca3101_templates_have_section_zero_before_section_one_and_preserve_all_rigor(self) -> None:
        tpl01 = (ROOT_DIR / "specs/templates/01-functional-spec.template.md").read_text(encoding="utf-8")
        tpl04 = (ROOT_DIR / "specs/templates/04-change-request-spec.template.md").read_text(encoding="utf-8")
        for label, text in (("01", tpl01), ("04", tpl04)):
            idx0, idx1 = text.find(SECTION_ZERO_HDR), text.find("\n## 1.")
            self.assertNotEqual(idx0, -1, f"{label}: missing section 0 header")
            self.assertNotEqual(idx1, -1, f"{label}: missing section 1 header")
            self.assertLess(idx0, idx1, f"{label}: section 0 must precede section 1")
            sec0 = text[idx0:idx1]
            positions = [sec0.find(sub) for sub in SECTION_ZERO_SUBS]
            self.assertTrue(all(p != -1 for p in positions), f"{label}: missing subsections in §0: {positions}")
            self.assertEqual(positions, sorted(positions), f"{label}: §0 subsections out of order")
        for token in ("SRC-###", "AMB-###", "RN-###", "Example Mapping", "Planguage", "BDD", "Pre-Mortem", "- [ ] **Gate 1 Approved (Human Sign-off):**"):
            self.assertIn(token, tpl01, f"01 template missing formal token {token!r}")
        for token in ("## 1.", "## 2.", "## 3.", "## 4.", "## 5.", "Antes", "Después", "- [ ] **Gate 1 Approved (Human Sign-off):**"):
            self.assertIn(token, tpl04, f"04 template missing formal token {token!r}")

    def test_ca3102_ears_tables_have_adjacent_en_sencillo_column_and_populated_rows(self) -> None:
        cases = (
            ("specs/templates/01-functional-spec.template.md", "## 4.", 6),
            ("specs/templates/04-change-request-spec.template.md", "### 4.1.", 3),
        )
        for rel, section, min_rows in cases:
            text = (ROOT_DIR / rel).read_text(encoding="utf-8")
            headers, rows = _extract_ears_table(text, section)
            idx_formal = headers.index(EARS_COL_FORMAL)
            idx_plain = headers.index(EARS_COL_PLAIN)
            self.assertEqual(idx_plain, idx_formal + 1, f"{rel}: En Sencillo must be immediately adjacent to Cláusula EARS")
            rf_rows = [r for r in rows if r and r[0].strip("` ").startswith("RF-")]
            self.assertGreaterEqual(len(rf_rows), min_rows, f"{rel}: expected >= {min_rows} RF-* rows")
            for row in rf_rows:
                self.assertTrue(row[idx_formal].strip("` "), f"{rel}: empty Cláusula EARS in {row[0]}")
                self.assertTrue(row[idx_plain].strip("` "), f"{rel}: empty En Sencillo in {row[0]}")

    def test_ca3103_and_ca3104_agents_rules_and_framework_mandate_dual_layer_and_chat_signoff(self) -> None:
        required = ("Resumen Ejecutivo y Funcional", "En Sencillo", "Objetivo en una frase", "punto por punto", "Qué NO se toca", "01-spec.md", "Gate 1 Approved")
        for rel in NORMATIVE_FILES:
            text = (ROOT_DIR / rel).read_text(encoding="utf-8")
            for token in required:
                self.assertIn(token, text, f"{rel} missing mandatory literal {token!r}")

    def test_ca3105_sdd_sync_propagates_updated_artifacts_to_v160_consumer_preserving_done_features_and_lock(self) -> None:
        self.assertEqual(len(sdd_sync_prune.LEGACY_CORE_AGENT_LF_HASHES), 6)
        self.assertEqual(sum(len(v) for v in sdd_sync_prune.LEGACY_CORE_AGENT_LF_HASHES.values()), 26)
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            consumer = base / "consumer_nominal"
            backlog_text = _seed_v160_consumer(consumer, _V160_FA)
            back_before = (consumer / ".agents/agents/back-engineer.md").read_bytes()
            with contextlib.redirect_stdout(io.StringIO()):
                plan = sdd_sync.pull_from_template(consumer, ROOT_DIR)
            self.assertTrue(plan.applied)
            self.assertEqual(plan.conflicts, ())
            for rel in UPDATED_SYNC_ARTIFACTS:
                self.assertIn(rel, plan.updated, f"Expected {rel} in plan.updated")
                self.assertEqual((consumer / rel).read_bytes(), (ROOT_DIR / rel).read_bytes(), f"Synced content mismatch: {rel}")
            self.assertEqual((consumer / ".agents/agents/back-engineer.md").read_bytes(), back_before)
            self.assertEqual(sdd_agent_generator.verify_squad(repo_root=consumer), [])
            self.assertEqual(sdd_healthcheck.check_spec_triads(consumer / "specs", consumer / "specs/BACKLOG.md"), [])
            self.assertEqual(sdd_healthcheck.check_done_features_git_clean(consumer, {"FEAT-001"}, backlog_text), [])
            # Fail-closed boundary: manual edit on functional-analyst.md must raise SyncConflictError.
            consumer2 = base / "consumer_manual_edit"
            edited_fa = _V160_FA + "\n# custom consumer edit\n"
            _seed_v160_consumer(consumer2, edited_fa)
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(sdd_sync.SyncConflictError):
                sdd_sync.pull_from_template(consumer2, ROOT_DIR, force=False)
            self.assertEqual((consumer2 / ".agents/agents/functional-analyst.md").read_text(encoding="utf-8"), edited_fa)

    def test_ca3106_agents_token_budget_squad_lock_and_python_modularity(self) -> None:
        active_bytes = sum(
            p.stat().st_size
            for p in (ROOT_DIR / ".agents").rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.suffix in {".md", ".json", ".yaml", ".yml"} and "references" not in p.parts
        )
        self.assertLess(active_bytes, 100_000, f"Active .agents/ exceeded 100KB ({active_bytes}B)")
        self.assertLess(active_bytes / 4.0, 25_000, f"Active .agents/ exceeded 25k tokens ({active_bytes / 4.0:.1f})")
        self.assertEqual(sdd_agent_generator.verify_squad(repo_root=ROOT_DIR), [])
        over_500 = [
            (py.relative_to(ROOT_DIR).as_posix(), len(py.read_text(encoding="utf-8").splitlines()))
            for folder in (ROOT_DIR / "scripts", ROOT_DIR / ".agents" / "scripts", ROOT_DIR / "tests")
            for py in sorted(folder.rglob("*.py"))
            if "__pycache__" not in py.parts and ".venv" not in py.parts and len(py.read_text(encoding="utf-8").splitlines()) > 500
        ]
        self.assertEqual(over_500, [], f"Python files over 500 lines: {over_500}")


if __name__ == "__main__":
    unittest.main()
