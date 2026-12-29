#!/usr/bin/env python3
"""Offline unit & CLI integration test suite for FWK-024 Decision Digest (CA-2401..CA-2406)."""

from __future__ import annotations

import contextlib, hashlib, io, json, os, pathlib, shutil, subprocess, sys, tempfile, time, unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
for _p in (str(ROOT_DIR), str(ROOT_DIR / "scripts"), str(ROOT_DIR / ".agents" / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from scripts import sdd_agent_generator, sdd_gate_digest, sdd_gate_seal, sdd_sync  # noqa: E402

_STACK_VALID = (
    "# Stack\n- [x] Gate S0 Approved\n\n```yaml sdd:ownership-map\n"
    "unowned_policy: fail-closed\nzones:\n"
    "  - id: backend-billing\n    owner: back-engineer\n"
    "    paths: [\"src/billing/**\", \"app/billing/**\"]\n    dod: \"uv run python -m unittest\"\n    governance: governed\n"
    "  - id: legacy-billing\n    owner: back-engineer\n"
    "    paths: [\"app/legacy/**\"]\n    dod: \"uv run python -m unittest\"\n    governance: legacy-readonly\n```\n"
)


def _write(path: pathlib.Path, content: str | bytes) -> pathlib.Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
    return path


def _snapshot(root: pathlib.Path, *, ignore_locks: bool = False) -> dict[str, bytes]:
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file() and not (ignore_locks and p.suffix == ".lock")
    }


def _run_digest(args: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = sdd_gate_digest.main(args)
    return rc, out.getvalue(), err.getvalue()


def _run_approve(args: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = sdd_gate_seal.main(["--approve", *args])
    return rc, out.getvalue(), err.getvalue()


def _make_g1(*, signed: bool = True, amb_status: str = "Resolved", extra: str = "") -> str:
    box = "x" if signed else " "
    return (
        "# FEAT-020: Billing Digest\n\n"
        "## 0. Resumen Ejecutivo y Funcional en Lenguaje Sencillo\n\n"
        "### 🎯 Objetivo en una frase\nGenerar facturas deterministas sin modificar pagos heredados.\n\n"
        "### 📋 Qué se va a hacer, punto por punto\n- Validar impuestos locales antes de emitir.\n- Guardar resumen de auditoría.\n\n"
        "### 🛡️ Qué NO se toca / Límites claros\n- No se modifica la pasarela heredada `app/legacy/`.\n- No se envían correos reales.\n\n"
        "## 4. Requisitos EARS\n"
        "| ID | Patrón EARS | Cláusula EARS (Sintaxis Formal Canónica) | En Sencillo (Qué significa en la práctica) | Componente |\n"
        "| :--- | :--- | :--- | :--- | :--- |\n"
        "| `RF-001` | `EARS-EVT` | CUANDO llega un cobro, el sistema deberá emitir factura. | Cada cobro genera su factura exacta. | Billing |\n\n"
        "## 5. Ambigüedades\n| ID | Pregunta | Estado |\n| :--- | :--- | :--- |\n"
        f"| `AMB-001` | ¿Redondeo a dos decimales? | `{amb_status}` |\n\n"
        "## 6. Escenarios BDD\n### Escenario 1: Factura nominal\nDado un cobro válido, cuando se confirma, entonces se emite factura.\n\n"
        "```gherkin\nEscenario: Cobro con impuesto\n  Dado un importe neto de 100\n  CUANDO se aplica IVA\n  ENTONCES el total es 121\n```\n"
        f"{extra}\n- [{box}] **Gate 1 Approved (Human Sign-off):** Aprobado.\n"
    )


def _make_g2(*, signed: bool = True, visual_line: str = "- **Sub-Gate 2V (Visual):** `N/A` *(CLI sin pantallas)*", extra: str = "") -> str:
    box = "x" if signed else " "
    return (
        f"# Tech Spec FEAT-020\n\n{visual_line}\n\n"
        "## 0. Fronteras\n- **Fronteras Productoras:**\n  - `src/billing/service.py` produce facturas canónicas.\n"
        "- **Plan de Limpieza (Zero Zombie Code):**\n  - Eliminar helper temporal `billing_old_calc`.\n\n"
        "## 2. Contratos de API\n### 2.1. InvoiceResult DTO\nCampos inmutables para total e impuestos.\n"
        f"{extra}\n- [{box}] **Gate 2 Approved (Human Sign-off):** Aprobado.\n"
    )


def _make_g3(
    *, signed: bool = True, t1_paths: str = "`src/billing/service.py`", t2_paths: str = "`tests/test_billing.py`", t2_dep: str = "T-01"
) -> str:
    box = "x" if signed else " "
    dep = f"  - *Depende de*: {t2_dep}\n" if t2_dep else ""
    return (
        "# Tasks FEAT-020\n\n### Bloque A [PARALLEL: BLOCK_A]\n"
        f"- [ ] `T-01` [`@back-engineer`]: Implementar servicio de facturación\n  - *Archivos exactos*: {t1_paths}\n"
        "  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_billing.py`\n\n"
        f"- [ ] `T-02` [`@qa-tester`]: Añadir pruebas unitarias\n{dep}  - *Archivos exactos*: {t2_paths}\n"
        "  - *Comando de verificación DoD*: `uv run python -m unittest tests/test_billing.py -v`\n\n"
        f"- [{box}] **Gate 3 Approved (Human Sign-off):** Aprobado.\n"
    )


def _seed_repo(
    repo: pathlib.Path, work_item_id: str, *, bucket: str = "specs/features",
    g1: str | None = None, g2: str | None = None, g3: str | None = None,
    g1_name: str = "01-spec.md", g2_name: str = "02-tech-spec.md",
    stack_md: str | None = _STACK_VALID, active: bool = True,
) -> pathlib.Path:
    spec_dir = repo / bucket / work_item_id
    if stack_md is not None:
        _write(repo / "specs" / "STACK.md", stack_md)
    if g1 is not None:
        _write(spec_dir / g1_name, g1)
    if g2 is not None:
        _write(spec_dir / g2_name, g2)
    if g3 is not None:
        _write(spec_dir / "03-tasks.md", g3)
    if active:
        state = {
            "active_work_item_id": work_item_id, "spec_dir": f"{bucket}/{work_item_id}",
            "status": "PENDING_APPROVAL", "gate_1_approved": False, "gate_2_approved": False,
            "gate_3_approved": False, "approved_by_human": False, "enforce_gate_seals": True, "gate_seals": {},
        }
        _write(repo / ".agents" / "active_work_item.json", json.dumps(state, indent=2) + "\n")
    return spec_dir


def _make_link(link: pathlib.Path, target: pathlib.Path, *, is_dir: bool, broken: bool = False) -> bool:
    try:
        os.symlink(target, link, target_is_directory=is_dir)
        return True
    except OSError:
        if os.name != "nt":
            return False
        junc_target = link.parent / f"__tmp_junc_{link.name}" if broken else target
        if broken:
            junc_target.mkdir(parents=True, exist_ok=True)
        res = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(junc_target)], capture_output=True, text=True, shell=False)
        if broken and junc_target.exists():
            junc_target.rmdir()
        return res.returncode == 0


class TestSddGateDigest(unittest.TestCase):
    """Comprehensive offline tests for CA-2401..CA-2406 (FWK-024)."""

    def test_ca2401_dual_layer_digest_formats_gate_filter_and_pure_readonly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "repo"
            spec_dir = _seed_repo(repo, "FEAT-020-billing-digest", g1=_make_g1(signed=False), g2=_make_g2(signed=False), g3=_make_g3(signed=False))
            before = _snapshot(repo)
            proc = subprocess.run(
                [sys.executable, str(ROOT_DIR / "scripts" / "sdd_cli.py"), "gate-digest", "--repo-root", str(repo), "--work-item", "FEAT-020", "--format", "json"],
                capture_output=True, text=True, encoding="utf-8", shell=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertEqual(data["overall_readiness"], "PENDING_SIGNATURES")
            self.assertEqual((data["blockers"], data["warnings"], data["blocker_count"], data["warning_count"]), ([], [], 0, 0))
            self.assertTrue(data["gate_1"]["has_section_zero"] and data["gate_1"]["has_plain_column"])
            self.assertEqual((data["gate_1"]["open_ambiguities_count"], data["gate_1"]["bdd_scenarios_count"]), (0, 2))
            self.assertIn("facturas deterministas", data["gate_1"]["objective"])
            self.assertEqual(data["gate_1"]["requirements"][0]["plain_summary"], "Cada cobro genera su factura exacta.")
            self.assertEqual(data["gate_2"]["visual_gate_status"], "NA")
            self.assertTrue(data["gate_2"]["producing_boundaries"] and data["gate_2"]["key_contracts"] and data["gate_2"]["zero_zombie_plan"])
            self.assertTrue(data["gate_3"]["dag_valid"])
            self.assertEqual(data["gate_3"]["wave_count"], 2)
            ws = {e["path"]: e for e in data["gate_3"]["write_set"]}
            self.assertEqual((ws["src/billing/service.py"]["category"], ws["src/billing/service.py"]["zone_id"]), ("governed", "backend-billing"))

            for fmt, marker in (("text", "=== SDD Decision Digest:"), ("markdown", "# SDD Decision Digest:")):
                rc, out, _ = _run_digest(["--repo-root", str(repo), "--work-item", "FEAT-020", "--format", fmt])
                self.assertEqual(rc, 0)
                self.assertIn(marker, out)
                self.assertIn("Gate 1 (Functional)", out)
                self.assertIn("Gate 3 (Execution DAG & Write-Set)", out)

            for g, exp_hdr, excl_hdr in (
                ("1", "Gate 1 (Functional)", "Gate 2 (Technical & Visual)"),
                ("2", "Gate 2 (Technical & Visual)", "Gate 3 (Execution DAG & Write-Set)"),
                ("3", "Gate 3 (Execution DAG & Write-Set)", "Gate 1 (Functional)"),
            ):
                rc, out, _ = _run_digest(["--repo-root", str(repo), "--work-item", "FEAT-020", "--gate", g, "--format", "text"])
                self.assertEqual(rc, 0)
                self.assertIn(exp_hdr, out)
                self.assertNotIn(excl_hdr, out)
                rc_j, out_j, _ = _run_digest(["--repo-root", str(repo), "--work-item", "FEAT-020", "--gate", g, "--format", "json"])
                self.assertEqual((rc_j, json.loads(out_j)["requested_gates"]), (0, [int(g)]))

            self.assertEqual(_snapshot(repo), before, "RN-2401 violated: gate-digest mutated workspace")

            _write(spec_dir / "01-spec.md", _make_g1(signed=True))
            _write(spec_dir / "02-tech-spec.md", _make_g2(signed=True))
            _write(spec_dir / "03-tasks.md", _make_g3(signed=True))
            signed_snap = _snapshot(repo)
            rc_r, out_r, _ = _run_digest(["--repo-root", str(repo), "--work-item", "FEAT-020", "--require-clean", "--format", "json"])
            self.assertEqual((rc_r, json.loads(out_r)["overall_readiness"]), (0, "READY_TO_SEAL"))
            self.assertEqual(_snapshot(repo), signed_snap)

    def test_ca2402_backward_compat_legacy_spec_bug_hotfix_and_brownfield_baseline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "repo"
            # (a) Legacy pre-v1.6.1 spec + historical `- **Gate N Sign-off:**` markers.
            leg_g1 = (
                "# FEAT-005 Legacy\n\n## 1. Resumen\nFuncionalidad heredada.\n\n"
                "| ID | Patrón EARS | Cláusula EARS | Componente |\n| :--- | :--- | :--- | :--- |\n"
                "| `RF-501` | `EARS-UBI` | El sistema deberá responder 200 OK. | API |\n\n- **Gate 1 Sign-off:** [x] Gate 1 Approved\n"
            )
            leg_g2 = "# Tech Spec FEAT-005\n\n- **Visual Sign-off (Human):** `N/A`\n\n## 2. Contrato\nGET /health.\n\n- **Gate 2 Sign-off:** [x] Gate 2 Approved\n"
            leg_g3 = "# Tasks FEAT-005\n\n- [ ] `T-01` [`@back-engineer`]: Endpoint\n  - *Archivos a actualizar*: `src/billing/health.py`\n\n- **Gate 3 Sign-off:** [x] Gate 3 Approved\n"
            _seed_repo(repo, "FEAT-005-legacy", g1=leg_g1, g2=leg_g2, g3=leg_g3, active=False)

            rc_def, out_def, _ = _run_digest(["--repo-root", str(repo), "--work-item", "FEAT-005", "--require-clean", "--format", "json"])
            d_def = json.loads(out_def)
            self.assertEqual((rc_def, d_def["overall_readiness"], d_def["blockers"]), (0, "READY_TO_SEAL", []))
            self.assertTrue(all(d_def[f"gate_{g}"]["signed_off"] for g in (1, 2, 3)))
            self.assertEqual([r["severity"] for r in d_def["risks"] if r["code"] == "LEGACY_SINGLE_LAYER_SPEC"], ["INFO"])

            rc_str, out_str, _ = _run_digest(["--repo-root", str(repo), "--work-item", "FEAT-005", "--strict-dual-layer", "--format", "json"])
            d_str = json.loads(out_str)
            self.assertEqual((rc_str, d_str["overall_readiness"]), (1, "BLOCKED"))
            self.assertIn("LEGACY_SINGLE_LAYER_SPEC", {r["code"] for r in d_str["blockers"]})

            # (b) BUG-005 & HOTFIX-002 with fast-track templates & bold-colon DAG sublines.
            fix_g2 = (
                "# Fix Spec\n\n- **Sub-Gate 2V:** `N/A`\n\n"
                "## 1. Causa Raíz\n- Ubicación exacta: `src/billing/parser.py:42`.\n\n"
                "## 2. Diseño del Fix\n- Validar payload nulo antes de parsear.\n"
                "- **Riesgos / Seguridad / Migración:**\n  - Cero migraciones destructivas.\n\n"
                "## 3. Estrategia Test-First\n- Test rojo con payload None.\n\n- [x] **Gate 2 Approved (Human Sign-off):** OK.\n"
            )
            bug_g3 = (
                "# Fix Tasks\n\n"
                "- [ ] `T-01`: Parchear parser\n  - **Agente asignado:** `@back-engineer`\n  - **Dependencias:** Ninguna\n  - **ALLOWED_FILES:** `src/billing/parser.py`\n\n"
                "- [ ] `T-02`: Añadir regresión\n  - **Agente asignado:** `@qa-tester`\n  - **Dependencias:** `T-01`\n  - **ALLOWED_FILES:** `tests/test_parser.py`\n\n"
                "- [x] **Gate 3 Approved (Human Sign-off):** OK.\n"
            )
            for item_id in ("BUG-005-null-crash", "HOTFIX-002-auth-patch"):
                bug_g1 = f"# {item_id}\n\n## 1. Síntoma\nFallo al recibir null.\n\n- [x] **Gate 1 Approved (Human Sign-off):** OK.\n"
                _seed_repo(repo, item_id, bucket="specs/bugs", g1=bug_g1, g2=fix_g2, g3=bug_g3, g1_name="01-bug-report.md", g2_name="02-fix-spec.md", active=False)
                rc_b, out_b, _ = _run_digest(["--repo-root", str(repo), "--work-item", item_id, "--require-clean", "--format", "json"])
                db = json.loads(out_b)
                self.assertEqual(rc_b, 0)
                self.assertTrue(db["gate_1"]["is_bug_fast_track"])
                self.assertIn("FAST_TRACK_BUG_SPEC", {r["code"] for r in db["risks"]})
                self.assertTrue(db["gate_2"]["producing_boundaries"] and db["gate_2"]["key_contracts"] and db["gate_2"]["zero_zombie_plan"])
                self.assertEqual((db["gate_3"]["task_count"], db["gate_3"]["wave_count"], db["gate_3"]["specialists"]), (2, 2, ["back-engineer", "qa-tester"]))
                self.assertEqual({e["path"] for e in db["gate_3"]["write_set"]}, {"src/billing/parser.py", "tests/test_parser.py"})

            # (c) Brownfield-mined baseline: target_gates=(1, 2), exempt Gate 3.
            bf_g1 = "# FEAT-099 Brownfield\n- **Origin**: `brownfield-mined`\n\n## 1. Alcance\nMódulo existente.\n\n- [x] **Gate 1 Approved (Human Sign-off):** OK.\n"
            _seed_repo(repo, "FEAT-099-brownfield", g1=bf_g1, g2=_make_g2(signed=True), g3=None, active=False)
            rep_bf = sdd_gate_digest.build_gate_digest(repo, "FEAT-099")
            self.assertEqual(rep_bf.target_gates, (1, 2))
            self.assertTrue(rep_bf.gate_1.is_brownfield_baseline and rep_bf.gate_3.exempt_brownfield)
            self.assertEqual(rep_bf.seal_status["3"], "EXEMPT")
            rc_g3, out_g3, _ = _run_digest(["--repo-root", str(repo), "--work-item", "FEAT-099", "--gate", "3", "--format", "json"])
            self.assertEqual((rc_g3, json.loads(out_g3)["overall_readiness"]), (0, "EXEMPT"))

    def test_ca2403_approve_gate_blocks_fail_closed_without_mutation_on_all_blockers(self) -> None:
        overlap_stack = (
            "# Stack\n- [x] Gate S0 Approved\n\n```yaml sdd:ownership-map\nunowned_policy: fail-closed\nzones:\n"
            "  - id: z1\n    owner: back-engineer\n    paths: [\"src/app/**\"]\n    governance: governed\n"
            "  - id: z2\n    owner: front-engineer\n    paths: [\"src/app/sub/**\"]\n    governance: governed\n```\n"
        )
        legacy_docs_stack = (
            "# Stack\n- [x] Gate S0 Approved\n\n```yaml sdd:ownership-map\nunowned_policy: fail-closed\nzones:\n"
            "  - id: leg-docs\n    owner: architect\n    paths: [\"docs/legacy/**\"]\n    governance: legacy-readonly\n```\n"
        )
        cases = (
            ("open_amb", "OPEN_AMBIGUITIES", _make_g1(amb_status="Open"), _make_g2(), _make_g3(), _STACK_VALID, ()),
            ("visual_unchecked", "UNAPPROVED_VISUAL_GATE", _make_g1(), _make_g2(visual_line="- [ ] Gate 2 Visual Sign-off (Human)\nPantalla `SCR-001`."), _make_g3(), _STACK_VALID, ()),
            ("visual_template", "UNAPPROVED_VISUAL_GATE", _make_g1(), _make_g2(visual_line="- **Estado Sub-Gate 2V:** `N/A` | o evidencia visual\nPantalla `SCR-001`."), _make_g3(), _STACK_VALID, ()),
            ("dag_collision", "DAG_VALIDATION_ERROR", _make_g1(), _make_g2(), _make_g3(t1_paths="`src/billing/a.py`", t2_paths="`src/billing/a.py`", t2_dep=""), _STACK_VALID, ()),
            ("dag_traversal", "DAG_VALIDATION_ERROR", _make_g1(), _make_g2(), _make_g3(t1_paths="`../escape.py`"), _STACK_VALID, ()),
            ("ownership_overlap", "OWNERSHIP_MAP_INVALID", _make_g1(), _make_g2(), _make_g3(), overlap_stack, ()),
            ("legacy_broad_glob", "LEGACY_READONLY_TARGET", _make_g1(), _make_g2(), _make_g3(t1_paths="`app/**`"), _STACK_VALID, ()),
            ("legacy_under_docs", "LEGACY_READONLY_TARGET", _make_g1(), _make_g2(), _make_g3(t1_paths="`docs/legacy/manual.md`"), legacy_docs_stack, ()),
            ("malformed_inline_seal", "MALFORMED_GATE_SEAL", _make_g1(extra="\n<!-- sdd:gate-seal gate=1 sha256=not-hex -->\n"), _make_g2(), _make_g3(), _STACK_VALID, ("--embed-inline",)),
        )
        with tempfile.TemporaryDirectory() as tmp:
            for name, code, g1, g2, g3, stack_md, extra_flags in cases:
                with self.subTest(blocker=name):
                    repo = pathlib.Path(tmp) / name
                    _seed_repo(repo, "FEAT-020-blocked", g1=g1, g2=g2, g3=g3, stack_md=stack_md)
                    before = _snapshot(repo, ignore_locks=True)
                    for mode_flags in ((), ("--no-digest",)):
                        rc, out, err = _run_approve(["--repo-root", str(repo), *extra_flags, *mode_flags])
                        self.assertEqual(rc, 1, f"{name} ({mode_flags}) unexpectedly passed: {out}")
                        self.assertIn(code, out + err)
                        self.assertEqual(_snapshot(repo, ignore_locks=True), before, f"{name} mutated repo on blocker")

            ok_repo = pathlib.Path(tmp) / "tests_allowed"
            _seed_repo(ok_repo, "FEAT-020-tests-ok", g1=_make_g1(), g2=_make_g2(), g3=_make_g3(t1_paths="`tests/unit/`", t2_paths="`tests/**`"))
            rep_ok = sdd_gate_digest.build_gate_digest(ok_repo, "FEAT-020")
            self.assertEqual(rep_ok.blockers, ())
            self.assertNotIn("UNOWNED_WRITE_TARGET", {r.code for r in rep_ok.warnings})
            rc_ok, out_ok, _ = _run_approve(["--repo-root", str(ok_repo)])
            self.assertEqual(rc_ok, 0, out_ok)

    def test_ca2404_approve_gate_renders_digest_supports_no_digest_json_and_reseal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "repo"
            spec_dir = _seed_repo(repo, "FEAT-020-primary", g1=_make_g1(), g2=_make_g2(), g3=_make_g3())
            _seed_repo(repo, "FEAT-020-other", g1=_make_g1(), g2=_make_g2(), g3=_make_g3(), active=False)

            proc = subprocess.run(
                [sys.executable, str(ROOT_DIR / "scripts" / "sdd_cli.py"), "approve-gate", "--repo-root", str(repo), "--work-item", "FEAT-020", "--embed-inline"],
                capture_output=True, text=True, encoding="utf-8", shell=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("SDD Decision Digest: FEAT-020-primary", proc.stdout)
            self.assertIn("Readiness: SEALED", proc.stdout)
            self.assertIn("[OK] Sealed gates for active work item:", proc.stdout)
            state = json.loads((repo / ".agents" / "active_work_item.json").read_text(encoding="utf-8"))
            self.assertEqual((state["status"], state["approved_by_human"], set(state["gate_seals"].keys())), ("IN_PROGRESS", True, {"1", "2", "3"}))

            rc_j, out_j, _ = _run_approve(["--repo-root", str(repo), "--work-item", "FEAT-020", "--digest-format", "json"])
            self.assertEqual(rc_j, 0, out_j)
            payload = json.loads(out_j)
            self.assertEqual((payload["overall_readiness"], payload["blocker_count"], set(payload["sealed_gates"].keys())), ("SEALED", 0, {"1", "2", "3"}))

            rc_nd, out_nd, _ = _run_approve(["--repo-root", str(repo), "--work-item", "FEAT-020", "--no-digest"])
            self.assertEqual(rc_nd, 0, out_nd)
            self.assertNotIn("SDD Decision Digest:", out_nd)
            self.assertIn("[OK] Sealed gates for active work item:", out_nd)

            t_path = spec_dir / "03-tasks.md"
            t_path.write_text(t_path.read_text(encoding="utf-8").replace("- [ ] `T-01`", "- [x] `T-01`", 1), encoding="utf-8")
            rc_t, out_t, _ = _run_digest(["--repo-root", str(repo), "--require-clean", "--format", "json"])
            dt = json.loads(out_t)
            self.assertEqual((rc_t, dt["seal_status"]["3"]), (1, "STALE"))
            self.assertIn("TAMPERED_GATE_SEAL", {r["code"] for r in dt["blockers"]})

            rc_re, out_re, _ = _run_approve(["--repo-root", str(repo)])
            self.assertEqual(rc_re, 0, out_re)
            ok_v, msg_v = sdd_gate_seal.verify_work_item_gate_seals(repo, require_seals=True)
            self.assertTrue(ok_v, msg_v)
            rc_clean, out_clean, _ = _run_digest(["--repo-root", str(repo), "--require-clean", "--format", "json"])
            self.assertEqual((rc_clean, json.loads(out_clean)["overall_readiness"]), (0, "SEALED"))

    def test_ca2405_single_pass_anti_spoofing_directory_prefixes_and_symlink_rejection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            repo = base / "repo"
            spoof_g1 = (
                "# FEAT-021 Anti-Spoof\n\n<!-- ``` -->\n"
                "| ID | Pregunta | Estado |\n| :--- | :--- | :--- |\n| `AMB-001` | No ocultable | `Open` |\n<!-- ``` -->\n\n"
                "<!--\n- [x] Gate 1 Approved\n-->\n```markdown\n- [x] Gate 1 Approved\n```\n"
                "- `[x] Gate 1 Approved` mencionado en prosa sin etiqueta.\n"
                "| Campo | Valor |\n| :--- | :--- |\n| Sign-off | [x] Gate 1 Approved |\n"
            )
            spoof_g2 = (
                "# Tech Spec FEAT-021\n\nPantalla `SCR-001`.\n- `[x] Gate 2 Visual Sign-off` ejemplo en prosa.\n"
                "| Visual | [x] Gate 2 Visual Sign-off |\n| Gate 2 | [x] Gate 2 Approved |\n"
            )
            spec_dir = _seed_repo(repo, "FEAT-021-spoof", g1=spoof_g1, g2=spoof_g2, g3=_make_g3(t1_paths="`scripts/`", t2_paths="`.agents/`"))

            rep = sdd_gate_digest.build_gate_digest(repo, "FEAT-021")
            self.assertFalse(rep.gate_1.signed_off)
            self.assertEqual(rep.gate_1.open_ambiguities_count, 1)
            self.assertFalse(rep.gate_2.signed_off)
            self.assertEqual(rep.gate_2.visual_gate_status, "PENDING")
            self.assertTrue({"OPEN_AMBIGUITIES", "UNAPPROVED_VISUAL_GATE"}.issubset({r.code for r in rep.blockers}))
            for doc_name, gnum in (("01-spec.md", 1), ("02-tech-spec.md", 2)):
                with self.assertRaises(ValueError):
                    sdd_gate_seal._validate_approved_gate_doc(spec_dir / doc_name, gnum)

            ws_cats = {e.path: e.category for e in rep.gate_3.write_set}
            self.assertEqual((ws_cats["scripts"], ws_cats[".agents"]), ("harness", "harness"))
            h_flags = [r for r in rep.warnings if r.code == "HARNESS_OR_PROTECTED_TARGET"]
            self.assertEqual(len(h_flags), 1)
            self.assertTrue("scripts" in h_flags[0].detail and ".agents" in h_flags[0].detail)

            link_root = base / "repo_link"
            self.assertTrue(_make_link(link_root, repo, is_dir=True), "Failed to create symlink/junction for repo_root")
            rc_d, _, err_d = _run_digest(["--repo-root", str(link_root), "--work-item", "FEAT-021"])
            self.assertEqual(rc_d, 1)
            self.assertIn("symlink or junction", err_d.lower())
            rc_s, out_s, _ = _run_approve(["--repo-root", str(link_root)])
            self.assertEqual(rc_s, 1)
            self.assertIn("symlink or junction", out_s.lower())

            real_ext = base / "ext_spec"
            _write(real_ext / "01-spec.md", _make_g1())
            sym_spec = repo / "specs" / "features" / "FEAT-022-link"
            self.assertTrue(_make_link(sym_spec, real_ext, is_dir=True), "Failed to create symlink/junction for spec_dir")
            rc_sp, _, _ = _run_digest(["--repo-root", str(repo), "--work-item", "FEAT-022"])
            self.assertEqual(rc_sp, 1)

            broken_entry = spec_dir / "dangling_entry"
            self.assertTrue(_make_link(broken_entry, base / "nonexistent_target", is_dir=False, broken=True), "Failed to create broken link")
            rc_br, _, err_br = _run_digest(["--repo-root", str(repo), "--work-item", "FEAT-021"])
            self.assertEqual(rc_br, 1)
            self.assertIn("symlink or junction", err_br.lower())

    def test_ca2406_slas_static_and_active_token_budget_modularity_and_sdd_sync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            perf_repo = base / "perf_repo"
            filler = "\n".join(f"- Nota técnica determinista línea {i}." for i in range(460))
            _seed_repo(perf_repo, "FEAT-050-perf", g1=_make_g1(extra="\n" + filler), g2=_make_g2(extra="\n" + filler), g3=_make_g3() + "\n" + filler + "\n")
            t0 = time.perf_counter()
            rep = sdd_gate_digest.build_gate_digest(perf_repo, "FEAT-050")
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            self.assertEqual(rep.overall_readiness, "READY_TO_SEAL")
            self.assertLess(elapsed_ms, 500.0, f"PERF-DIGEST-24 exceeded: {elapsed_ms:.1f} ms")

            active_bytes = sum(
                p.stat().st_size for p in (ROOT_DIR / ".agents").rglob("*")
                if p.is_file() and "__pycache__" not in p.parts and "references" not in p.parts and p.suffix in {".md", ".json", ".yaml", ".yml"}
            )
            self.assertLess(active_bytes, 100_000, f"Active .agents/ exceeded 100KB ({active_bytes} B)")
            self.assertLess(active_bytes / 4.0, 25_000, f"Active .agents/ exceeded 25k tokens ({active_bytes / 4.0:.1f})")
            self.assertLessEqual((ROOT_DIR / ".agents" / "rules" / "01-sdd-lifecycle.md").stat().st_size, 2_076)
            self.assertEqual(sdd_agent_generator.verify_squad(repo_root=ROOT_DIR), [])

            over_500 = [
                (py.relative_to(ROOT_DIR).as_posix(), len(py.read_text(encoding="utf-8").splitlines()))
                for folder in (ROOT_DIR / "scripts", ROOT_DIR / ".agents" / "scripts", ROOT_DIR / "tests")
                for py in sorted(folder.rglob("*.py"))
                if "__pycache__" not in py.parts and ".venv" not in py.parts and len(py.read_text(encoding="utf-8").splitlines()) > 500
            ]
            self.assertEqual(over_500, [], f"Python files over 500 lines: {over_500}")

            consumer = base / "consumer"
            shutil.copytree(ROOT_DIR / ".sdd" / "catalog", consumer / ".sdd" / "catalog")
            _write(consumer / "specs" / "STACK.md", (ROOT_DIR / "specs" / "STACK.md").read_bytes())
            for rel in sorted(sdd_sync.CORE_AGENT_FILES):
                _write(consumer / rel, (ROOT_DIR / rel).read_bytes())
            with contextlib.redirect_stdout(io.StringIO()):
                sdd_agent_generator.materialize_squad(repo_root=consumer)
            sync_targets = (".agents/rules/01-sdd-lifecycle.md", "specs/SDD_FRAMEWORK.md", "scripts/sdd_gate_seal.py", "scripts/sdd_cli.py", "scripts/sdd_dag.py")
            prior_files = {}
            for rel in sync_targets:
                old_bytes = f"# v1.6.1 baseline for {rel}\n".encode("utf-8")
                _write(consumer / rel, old_bytes)
                prior_files[rel] = hashlib.sha256(old_bytes).hexdigest()
            _write(consumer / ".agents" / ".sdd-sync-state.json", json.dumps({"schema_version": 1, "direction": "pull", "files": prior_files}, indent=2, sort_keys=True) + "\n")
            with contextlib.redirect_stdout(io.StringIO()):
                plan = sdd_sync.pull_from_template(consumer, ROOT_DIR)
            self.assertTrue(plan.applied and plan.conflicts == ())
            self.assertIn("scripts/sdd_gate_digest.py", plan.added)
            for rel in ("scripts/sdd_gate_digest.py", *sync_targets):
                self.assertEqual((consumer / rel).read_bytes(), (ROOT_DIR / rel).read_bytes(), f"Synced mismatch: {rel}")
            self.assertEqual(sdd_agent_generator.verify_squad(repo_root=consumer), [])


if __name__ == "__main__":
    unittest.main()
