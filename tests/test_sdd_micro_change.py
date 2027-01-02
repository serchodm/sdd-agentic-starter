#!/usr/bin/env python3
"""Offline unit & CLI/Hook integration test suite for FWK-023 Micro-Change (CA-2301..CA-2306)."""
from __future__ import annotations

import ast, contextlib, hashlib, io, json, os, pathlib, shutil, subprocess, sys, tempfile, time, unittest
from collections.abc import Callable, Mapping
from unittest import mock

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
for _p in (str(ROOT_DIR), str(ROOT_DIR / "scripts"), str(ROOT_DIR / ".agents" / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import sdd_code_gate_guard, sdd_healthcheck, sdd_immutable_feature_guard  # noqa: E402
from scripts import (  # noqa: E402
    sdd_agent_generator, sdd_ci, sdd_cli, sdd_drift, sdd_gate_digest,
    sdd_gate_seal, sdd_git_state, sdd_micro_change, sdd_ownership, sdd_release, sdd_sync,
)

_GIT_ENV = {**os.environ, "GIT_AUTHOR_NAME": "QA", "GIT_AUTHOR_EMAIL": "qa@example.com", "GIT_COMMITTER_NAME": "QA", "GIT_COMMITTER_EMAIL": "qa@example.com"}
_STACK_VALID = (
    "# Stack\n- [x] Gate S0 Approved\n\n```yaml sdd:stack-config\nstack_approved: true\npreset: compact\npacks: []\n```\n"
    "```yaml\ngit_governance:\n  provider: github\n  branches:\n    production: main\n    integration: develop\n    prefix_change: change/\n```\n"
    "```yaml sdd:ownership-map\nunowned_policy: fail-closed\nzones:\n"
    "  - id: app-core\n    owner: back-engineer\n    paths: [\"src/app/**\", \"src/blog/**\"]\n    governance: governed\n"
    "  - id: ui-core\n    owner: front-engineer\n    paths: [\"src/ui/**\"]\n    governance: governed\n"
    "  - id: legacy-core\n    owner: back-engineer\n    paths: [\"app/legacy/**\"]\n    governance: legacy-readonly\n"
    "  - id: critical-engine\n    owner: back-engineer\n    paths: [\"src/critical_core/**\"]\n    governance: governed\n    critical: true\n"
    "  - id: qa-tests\n    owner: qa-tester\n    paths: [\"tests/**\"]\n    governance: governed\n```\n"
)
_BACKLOG_BASE = "# Project Backlog\n\n## Features\n| ID | Título | Estado |\n| :--- | :--- | :--- |\n| `FEAT-001` | Baseline Core | `Done` |\n\n## ⚡ Historial de Micro-Changes (MICRO)\n| ID MICRO | Título / Alcance | Rama | Estado |\n| :--- | :--- | :--- | :--- |\n"


def _write(path: pathlib.Path, content: str | bytes) -> pathlib.Path:
    path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content); return path


def _git(cwd: pathlib.Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-c", "core.quotePath=false", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args], cwd=str(cwd), env=_GIT_ENV, capture_output=True, text=True, encoding="utf-8", shell=False, check=check)


def _run_cli_fn(fn: Callable[[list[str]], int], argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        return int(fn(argv)), out.getvalue(), err.getvalue()


def _instantiate_micro_spec(
    *, micro_id: str = "MICRO-001", slug: str = "copy-tweak", allowed_files: tuple[str, ...] = ("src/app/banner.py", "tests/test_banner.py"),
    dod: str = "uv run python -m unittest tests/test_banner.py -v", signed: bool = True,
    objective: str = "Actualizar saludo del banner sin alterar contratos públicos.",
    action_1: str = "Ajustar constante de saludo en el componente de banner.",
    plain_1: str = "El banner muestra el texto actualizado al renderizar.", amb_status: str = "N/A",
) -> str:
    tpl = (ROOT_DIR / "specs" / "templates" / "10-micro-change.template.md").read_text(encoding="utf-8")
    full_id, af_yaml = (f"{micro_id}-{slug}" if slug else micro_id), ("\n".join(f'  - "{p}"' for p in allowed_files) if allowed_files else "  []")
    for old_s, new_s in (
        ("<Título del Micro-Cambio>", "Ajuste de Copy en Banner"), ("MICRO-XXX-<slug>", full_id), ("change/MICRO-XXX", f"change/{micro_id}"), ("YYYY-MM-DD", "2027-01-02"),
        ("<Qué micro-ajuste evolutivo de bajo riesgo se realiza y qué valor directo aporta, explicado en una sola frase clara.>", objective),
        ("<Ajuste concreto 1 explicado en lenguaje cotidiano.>", action_1), ("<Verificación automatizada que garantiza cero regresiones.>", "Ejecutar suite unitaria del banner."),
        ("<Contratos públicos, esquemas/migraciones DDL, seguridad/auth/pagos/secretos, infraestructura/arnés y cualquier archivo fuera de `allowed_files`.>", "Contratos públicos, DDL y seguridad."),
        ("<Petición o evidencia del micro-ajuste solicitado>", "Petición directa del PO."),
        ("| `AMB-001` | Sin ambigüedades abiertas en el perímetro del micro-cambio. | Alcance determinista acotado a `allowed_files`. | `N/A` |",
         f"| `AMB-001` | Sin ambigüedades abiertas en el perímetro del micro-cambio. | Alcance determinista acotado a `allowed_files`. | `{amb_status}` |"),
        ("`CUANDO <evento disparador>, el sistema deberá <respuesta observable determinista>.`", "`CUANDO se renderiza el banner principal, el sistema deberá mostrar el saludo actualizado.`"),
        ("<Explicación práctica en lenguaje sencillo de qué ocurre y cómo se comprueba.>", plain_1),
        ("<Capacidad o micro-ajuste acotado>", "Saludo del banner"), ("<Comportamiento verificable principal>", "Renderizado del nuevo copy"),
        ("<estado o precondición determinista>", "el módulo de banner cargado"), ("<acción o estímulo ejecutado>", "se solicita el texto"),
        ("<resultado observable verificado por el comando DoD>", "devuelve el nuevo saludo"),
        ('  - "<src/ruta/archivo_exacto.ext>"\n  - "<tests/ruta_test_exacto.ext>"', af_yaml), ('"<comando determinista de verificacion DoD>"', f'"{dod}"'),
    ):
        tpl = tpl.replace(old_s, new_s)
    return tpl.replace("- [ ] **Micro-Gate Approved", "- [x] **Micro-Gate Approved", 1) if signed else tpl


def _init_gitflow_repo(base: pathlib.Path, *, stack_md: str = _STACK_VALID) -> tuple[pathlib.Path, str, str]:
    repo = base / "repo"
    repo.mkdir(parents=True, exist_ok=True)
    _git(repo, "init", "-b", "main"); _git(repo, "config", "user.name", "QA"); _git(repo, "config", "user.email", "qa@example.com")
    _write(repo / "specs" / "STACK.md", stack_md); _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE)
    for fn, body in (("01-spec.md", "# FEAT-001: Base\n- [x] Gate 1 Approved\nTexto base.\n"), ("02-tech-spec.md", "# Tech\n- [x] Gate 2 Approved\nContrato.\n"), ("03-tasks.md", "# Tasks\n- [x] Gate 3 Approved\n- [x] `T-01` [`@back-engineer`]: Base\n")):
        _write(repo / "specs" / "features" / "FEAT-001-base" / fn, body)
    _write(repo / ".agents" / "scripts" / "noop_hook.py", "print('{\"decision\": \"allow\"}')\n")
    _write(repo / ".agents" / "hooks.json", json.dumps({"hooks": {"PreToolUse": [{"hooks": [{"command": "python .agents/scripts/noop_hook.py"}]}]}}, indent=2) + "\n")
    for kdoc in ("ADRS.md", "API_CATALOG.md", "DATA_MODELS.md", "SYSTEM_TOPOLOGY.md"):
        _write(repo / "docs" / "knowledge" / kdoc, f"# {kdoc}\nDocumented.\n")
    _write(repo / "docs" / "es" / "index.md", "# Guía\nViva.\n"); _write(repo / "docs" / "en" / "index.md", "# Guide\nLiving.\n")
    _write(repo / "docs" / "traceability" / "TRACEABILITY-MATRIX.md", "# Matrix\n| ID | Code | Tests |\n| :--- | :--- | :--- |\n| `FEAT-001` | `src/app/helper.py`, `src/app/banner.py` | `tests/test_banner.py` |\n")
    _write(repo / "src" / "app" / "banner.py", "".join(f"LINE_{i} = 'main_{i}'\n" for i in range(45)))
    _write(repo / "src" / "app" / "helper.py", "def helper() -> str:\n    return 'ok'\n")
    _write(repo / "tests" / "test_banner.py", "def test_ok() -> None:\n    assert True\n")
    _git(repo, "add", "."); _git(repo, "commit", "-m", "chore: initial main baseline"); _git(repo, "tag", "-a", "v1.0.0", "-m", "Release v1.0.0")
    main_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()
    _git(repo, "checkout", "-b", "develop")
    _write(repo / "src" / "app" / "banner.py", "".join(f"LINE_{i} = 'dev_{i}'\n" for i in range(45)))
    _write(repo / "tests" / "test_dev_only.py", "".join(f"DEV_{i} = {i}\n" for i in range(50)))
    _git(repo, "add", "."); _git(repo, "commit", "-m", "feat: advance develop ahead of main (FEAT-001)")
    dev_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()
    _git(repo, "checkout", "-b", "change/MICRO-001")
    return repo, main_sha, dev_sha


def _run_code_guard(repo: pathlib.Path, rel_path: str, tool_name: str, tool_args: Mapping[str, str | bool | list[dict[str, str]]]) -> dict[str, str]:
    payload, buf = {"tool_name": tool_name, "tool_input": {"Path": str(repo / rel_path), **tool_args}}, io.StringIO()
    with mock.patch.object(sdd_code_gate_guard, "get_repo_root", return_value=repo), mock.patch.object(sdd_code_gate_guard, "read_hook_payload", return_value=payload), contextlib.redirect_stdout(buf):
        if (rc := sdd_code_gate_guard.main()) != 0:
            raise AssertionError(f"Expected hook rc=0, got {rc}")
    return json.loads(buf.getvalue().strip())


def _run_immutable_guard(repo: pathlib.Path, rel_path: str) -> dict[str, str]:
    payload, buf = {"tool_name": "write_file", "tool_input": {"Path": str(repo / rel_path), "Content": "# mutated\n"}}, io.StringIO()
    with mock.patch.object(sdd_immutable_feature_guard, "get_repo_root", return_value=repo), mock.patch.object(sdd_immutable_feature_guard, "read_hook_payload", return_value=payload), contextlib.redirect_stdout(buf):
        if (rc := sdd_immutable_feature_guard.main()) != 0:
            raise AssertionError(f"Expected immutable hook rc=0, got {rc}")
    return json.loads(buf.getvalue().strip())


def _make_dir_link(link: pathlib.Path, target: pathlib.Path) -> bool:
    try:
        os.symlink(target, link, target_is_directory=True); return True
    except OSError:
        return os.name == "nt" and subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True, text=True, shell=False).returncode == 0


class TestSddMicroChange(unittest.TestCase):
    """Offline unit and CLI/Hook integration coverage for FWK-023 (CA-2301..CA-2306)."""

    def test_ca2301_micro_happy_path_gitflow_new_branch_seal_guard_and_clear_idle(self) -> None:
        mc_ast = ast.parse((ROOT_DIR / "scripts" / "sdd_micro_change.py").read_text(encoding="utf-8"))
        top_imports = {a.name for n in mc_ast.body if isinstance(n, (ast.Import, ast.ImportFrom)) for a in ([ast.alias(name=n.module or "")] if isinstance(n, ast.ImportFrom) else n.names)}
        for forbidden in ("scripts.sdd_gate_digest", "sdd_gate_digest", "scripts.sdd_gate_seal", "sdd_gate_seal", "scripts.sdd_ci", "sdd_ci", "sdd_healthcheck"):
            self.assertNotIn(forbidden, top_imports)
        py_env = {**os.environ, "PYTHONPATH": os.pathsep.join((str(ROOT_DIR), str(ROOT_DIR / "scripts"), str(ROOT_DIR / ".agents" / "scripts")))}
        for order in ("import scripts.sdd_micro_change, scripts.sdd_gate_digest, scripts.sdd_gate_seal, scripts.sdd_ci, sdd_healthcheck", "import sdd_healthcheck, scripts.sdd_gate_digest, scripts.sdd_micro_change"):
            res_imp = subprocess.run([sys.executable, "-c", order], cwd=str(ROOT_DIR), env=py_env, capture_output=True, text=True, shell=False)
            self.assertEqual(res_imp.returncode, 0, res_imp.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            repo, main_sha, dev_sha = _init_gitflow_repo(pathlib.Path(tmp))
            self.assertTrue(_git(repo, "rev-parse", "HEAD").stdout.strip() == dev_sha and dev_sha != main_sha)
            _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE + "| `MICRO-001` | Copy tweak | `change/MICRO-001` | `In Progress` |\n")
            spec_file = _write(repo / "specs" / "micro" / "MICRO-001-copy-tweak.md", _instantiate_micro_spec(signed=True))
            self.assertEqual(_run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])[0], 0)
            state = json.loads((repo / ".agents" / "active_work_item.json").read_text(encoding="utf-8"))
            self.assertEqual((state["active_work_item_id"], state["spec_dir"], state["status"]), ("MICRO-001-copy-tweak", "specs/micro/MICRO-001-copy-tweak.md", "PENDING_APPROVAL"))
            self.assertFalse(str(state["active_work_item_id"]).endswith(".md") or state["micro_gate_approved"] or state["approved_by_human"])
            self.assertEqual(_run_code_guard(repo, "src/app/banner.py", "write_file", {"Content": "X = 1\n"})["decision"], "deny")
            for fmt, marker in (("json", '"work_item_kind": "MICRO"'), ("text", "Seals: MICRO=UNSEALED"), ("markdown", "Seals: MICRO=UNSEALED")):
                rc_d, out_d, err_d = _run_cli_fn(sdd_gate_digest.main, ["--repo-root", str(repo), "--format", fmt])
                self.assertTrue(rc_d == 0 and marker in out_d, err_d)
                if fmt == "json":
                    dj = json.loads(out_d)
                    self.assertEqual((dj["blocker_count"], dj["overall_readiness"], dj["target_gates"], dj["seal_status"]), (0, "READY_TO_SEAL", [1, 2, 3], {"micro": "UNSEALED", "1": "UNSEALED", "2": "EXEMPT", "3": "EXEMPT"}))
            diff0 = sdd_micro_change.audit_micro_diff_budget(repo, sdd_micro_change.parse_micro_change_spec(repo, spec_file, "specs/micro/MICRO-001-copy-tweak.md"), state=state)
            self.assertEqual((diff0.base_ref, diff0.total_changed_lines, diff0.unauthorized_files, diff0.git_error), ("develop", 0, (), None))
            unsealed_ok, unsealed_msg = sdd_gate_seal.verify_work_item_gate_seals(repo, state={**state, "enforce_gate_seals": False}, spec_dir=spec_file, require_seals=False)
            self.assertTrue(not unsealed_ok and "Missing SHA-256 seal for Micro-Gate" in unsealed_msg)
            rc_ap, out_ap, err_ap = _run_cli_fn(sdd_gate_seal.main, ["--approve", "--embed-inline", "--repo-root", str(repo)])
            self.assertTrue(rc_ap == 0 and "<!-- sdd:gate-seal gate=micro sha256=" in spec_file.read_text(encoding="utf-8"), out_ap + err_ap)
            sealed = json.loads((repo / ".agents" / "active_work_item.json").read_text(encoding="utf-8"))
            self.assertEqual((sealed["status"], sealed["micro_gate_approved"], sealed["approved_by_human"], set(sealed["gate_seals"])), ("IN_PROGRESS", True, True, {"micro"}))
            self.assertFalse(sealed["gate_1_approved"] or sealed["gate_2_approved"] or sealed["gate_3_approved"])
            new_banner = (repo / "src" / "app" / "banner.py").read_text(encoding="utf-8").replace("LINE_0 = 'dev_0'", "LINE_0 = 'hello_micro'", 1)
            self.assertEqual(_run_code_guard(repo, "src/app/banner.py", "write_file", {"Content": new_banner})["decision"], "allow")
            self.assertEqual(_run_code_guard(repo, "tests/test_banner.py", "write_file", {"Content": "def test_ok() -> None:\n    assert 'hello_micro'\n"})["decision"], "allow")
            self.assertEqual(_run_cli_fn(sdd_gate_seal.main, ["--verify", "--repo-root", str(repo)])[0], 0)
            for clear_argv in (["clear", "--repo-root", str(repo)], ["set", "IDLE", "--repo-root", str(repo)]):
                _run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])
                self.assertEqual(_run_cli_fn(sdd_cli.cmd_work_item, clear_argv)[0], 0)
                idle_st = json.loads((repo / ".agents" / "active_work_item.json").read_text(encoding="utf-8"))
                self.assertEqual((idle_st["active_work_item_id"], idle_st["spec_dir"], idle_st["status"], idle_st["gate_seals"]), (None, None, "IDLE", {}))
                self.assertTrue(not idle_st["micro_gate_approved"] and not idle_st["approved_by_human"] and sdd_micro_change.load_active_micro_state(repo) is None)
                self.assertIn("IDLE", (repo / ".agents" / "ACTIVE_STATE.md").read_text(encoding="utf-8"))
            self.assertEqual(_run_cli_fn(sdd_cli.cmd_work_item, ["set", "IDLE", "--spec-dir", "specs/micro/MICRO-001-copy-tweak.md", "--repo-root", str(repo)])[0], 1)

    def test_ca2302_critical_zones_digit_tokens_wildcards_full_repo_guard_and_ownership_critical(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            with self.assertRaises(sdd_ownership.OwnershipError):
                sdd_ownership.parse_ownership_map(_write(base / "bad_STACK.md", _STACK_VALID.replace("critical: true", 'critical: "yes"')))
            repo, _, _ = _init_gitflow_repo(base)
            own_cfg = sdd_ownership.parse_ownership_map(repo / "specs" / "STACK.md")
            self.assertIsNotNone(own_cfg)
            _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE + "| `MICRO-001` | Guard test | `change/MICRO-001` | `In Progress` |\n")
            spec_file = repo / "specs" / "micro" / "MICRO-001-copy-tweak.md"

            base_ok = _instantiate_micro_spec()
            invalid_specs = (
                ("wildcard", "MICRO_ALLOWED_FILES_INVALID", _instantiate_micro_spec(allowed_files=("src/app/*.py",))),
                ("four_files", "MICRO_ALLOWED_FILES_INVALID", _instantiate_micro_spec(allowed_files=("src/app/a.py", "src/app/b.py", "src/app/c.py", "src/app/d.py"))),
                ("placeholder_s0", "LEGACY_SINGLE_LAYER_SPEC", _instantiate_micro_spec(objective="<Pendiente de definir>")),
                ("empty_s0_action", "LEGACY_SINGLE_LAYER_SPEC", _instantiate_micro_spec(action_1="...")),
                ("placeholder_plain", "LEGACY_SINGLE_LAYER_SPEC", _instantiate_micro_spec(plain_1="[Explicación pendiente]")),
                ("missing_plain_col", "LEGACY_SINGLE_LAYER_SPEC", base_ok.replace("| ID | Patrón EARS | Cláusula EARS | En Sencillo |", "| ID | Patrón EARS | Cláusula EARS | Extra |")),
                ("open_amb", "OPEN_AMBIGUITIES", _instantiate_micro_spec(amb_status="Open")),
                ("zero_reqs", "MICRO_REQUIREMENTS_COUNT_INVALID", base_ok.replace("| `RF-001` |", "| `(vacío)` |")),
                ("no_bdd", "MICRO_BDD_MISSING", base_ok.split("## 3. Criterios")[0] + "## 4. Perímetro" + base_ok.split("## 4. Perímetro", 1)[1]),
                ("unapproved_2v", "UNAPPROVED_VISUAL_GATE", base_ok.replace("- **Sub-Gate 2V**: `N/A`", "- [ ] Gate 2 Visual Sign-off\nPantalla `SCR-001`.")),
                ("bad_yaml", "MICRO_SPEC_PARSE_ERROR", base_ok.replace("dod_command:", "extra_key: 1\ndod_command:")),
                ("unsafe_dod", "MICRO_DOD_INVALID", _instantiate_micro_spec(dod="pytest; echo bad")),
                ("bad_seal", "MALFORMED_GATE_SEAL", base_ok + "\n<!-- sdd:gate-seal gate=micro sha256=not-hex -->\n"),
            )
            for label, exp_code, bad_md in invalid_specs:
                _write(spec_file, bad_md); _run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])
                rc_ap, out_ap, err_ap = _run_cli_fn(sdd_gate_seal.main, ["--approve", "--repo-root", str(repo)])
                self.assertTrue(rc_ap == 1 and exp_code in (out_ap + err_ap), f"{label}: {out_ap}{err_ap}")
                forced = {"active_work_item_id": "MICRO-001-copy-tweak", "spec_dir": "specs/micro/MICRO-001-copy-tweak.md", "status": "IN_PROGRESS",
                          "micro_gate_approved": True, "approved_by_human": True, "enforce_gate_seals": True, "gate_seals": {"micro": sdd_gate_seal.compute_gate_doc_sha256(bad_md)}}
                _write(repo / ".agents" / "active_work_item.json", json.dumps(forced) + "\n")
                self.assertEqual(_run_code_guard(repo, "src/app/banner.py", "write_file", {"Content": "X = 1\n"})["decision"], "deny")

            forbidden_targets = (
                "specs/STACK.md", "Dockerfile", "app.dockerfile", "podman-compose.yml", "packages/sub/pyproject.toml",
                ".github/workflows/ci.yml", ".agents/skills/x/SKILL.md", ".agents/active_work_item.json", "config/secrets.json",
                "migrations/001.sql", "packages/db/schema.prisma", "app/legacy/old_service.py", "src/critical_core/engine.py",
                "src/oauth2/client.py", "src/OAuth2Client.ts", "src/auth0/callback.ts", "src/jwt2/key.py", "src/webauthn/passkey.ts", "src/billing/charge.py",
            )
            for fpath in forbidden_targets:
                self.assertIsNotNone(sdd_micro_change.classify_forbidden_micro_target(fpath, own_cfg), fpath)
                _write(spec_file, _instantiate_micro_spec(allowed_files=(fpath,))); _run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])
                rc_ap, out_ap, err_ap = _run_cli_fn(sdd_gate_seal.main, ["--approve", "--repo-root", str(repo)])
                self.assertTrue(rc_ap == 1 and "MICRO_CRITICAL_ZONE_FORBIDDEN" in (out_ap + err_ap), fpath)

            _write(spec_file, _instantiate_micro_spec(allowed_files=("src/blog/author_bio.py", "src/ui/authority_badge.tsx")))
            _run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])
            self.assertEqual(_run_cli_fn(sdd_gate_seal.main, ["--approve", "--embed-inline", "--repo-root", str(repo)])[0], 0)
            for ok_path in ("src/blog/author_bio.py", "src/ui/authority_badge.tsx"):
                self.assertTrue(sdd_micro_change.classify_forbidden_micro_target(ok_path, own_cfg) is None and _run_code_guard(repo, ok_path, "write_file", {"Content": "export const ok = 1;\n"})["decision"] == "allow")
            cross_micro = _run_code_guard(repo, "specs/micro/MICRO-002.md", "write_file", {"Content": _instantiate_micro_spec(micro_id="MICRO-002", slug="", signed=False)})
            self.assertTrue(cross_micro["decision"] == "deny" and "forbids editing" in cross_micro["reason"])
            for fpath in forbidden_targets:
                self.assertEqual(_run_code_guard(repo, fpath, "write_file", {"Content": "# blocked\n"})["decision"], "deny", fpath)
            backlog_saved = (repo / "specs" / "BACKLOG.md").read_text(encoding="utf-8"); (repo / "specs" / "BACKLOG.md").unlink()
            res_no_bl = _run_code_guard(repo, "src/blog/author_bio.py", "write_file", {"Content": "X = 1\n"})
            self.assertTrue(res_no_bl["decision"] == "deny" and "BACKLOG.md" in res_no_bl["reason"]); _write(repo / "specs" / "BACKLOG.md", backlog_saved)
            _write(repo / "specs" / "STACK.md", _STACK_VALID.replace("critical: true", 'critical: "yes"'))
            self.assertIn("OWNERSHIP_MAP_INVALID", {b.code for b in sdd_gate_digest.build_gate_digest(repo, "MICRO-001").blockers})
            self.assertEqual(_run_code_guard(repo, "src/blog/author_bio.py", "write_file", {"Content": "X = 1\n"})["decision"], "deny")

    def test_ca2303_prospective_and_git_diff_budget_80_lines_3_files_and_metadata_exemption(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            for sub, init_git in (("no_git", False), ("empty_git", True)):
                d = base / sub; d.mkdir(parents=True)
                if init_git:
                    _git(d, "init", "-b", "main")
                _write(d / "specs" / "STACK.md", _STACK_VALID); sf = _write(d / "specs" / "micro" / "MICRO-001-x.md", _instantiate_micro_spec())
                self.assertIsNotNone(sdd_micro_change.audit_micro_diff_budget(d, sdd_micro_change.parse_micro_change_spec(d, sf, "specs/micro/MICRO-001-x.md")).git_error)

            repo, _, _ = _init_gitflow_repo(base); _git(repo, "checkout", "develop")
            _write(repo / "src" / "app" / "f1.py", "".join(f"A{i} = {i}\n" for i in range(10)))
            _write(repo / "src" / "app" / "f2.py", "".join(f"B{i} = {i}\n" for i in range(5)))
            _write(repo / "tests" / "test_f.py", "T0 = 0\nT1 = 1\nT2 = 2\nT3 = 3\n")
            _git(repo, "add", "."); _git(repo, "commit", "-m", "chore: seed f1 f2 test_f on develop")
            _git(repo, "branch", "-f", "change/MICRO-001", "develop"); _git(repo, "checkout", "change/MICRO-001")

            _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE + "| `MICRO-001` | Budget test | `change/MICRO-001` | `In Progress` |\n")
            spec_f = _write(repo / "specs" / "micro" / "MICRO-001-copy-tweak.md", _instantiate_micro_spec(allowed_files=("src/app/f1.py", "src/app/f2.py", "tests/test_f.py")))
            _run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])
            self.assertEqual(_run_cli_fn(sdd_gate_seal.main, ["--approve", "--embed-inline", "--repo-root", str(repo)])[0], 0)
            spec = sdd_micro_change.parse_micro_change_spec(repo, spec_f, "specs/micro/MICRO-001-copy-tweak.md")
            state = json.loads((repo / ".agents" / "active_work_item.json").read_text(encoding="utf-8"))

            base_f1 = [f"A{i} = {i}\n" for i in range(10)]
            for text_ov, exp_pair in (("".join([*base_f1, "N1 = 1\n", "N2 = 2\n", "N3 = 3\n"]), (3, 0)), ("".join(base_f1[4:]), (0, 4)), ("".join(["R1 = 1\n", "R2 = 2\n", "R3 = 3\n", "R4 = 4\n", "R5 = 5\n", *base_f1[2:]]), (5, 2))):
                au = sdd_micro_change.audit_micro_diff_budget(repo, spec, state=state, prospective_override=("src/app/f1.py", text_ov))
                self.assertEqual((au.total_insertions, au.total_deletions), exp_pair)

            unauth_hook = _run_code_guard(repo, "src/app/helper.py", "write_file", {"Content": "X = 1\n"})
            self.assertTrue(unauth_hook["decision"] == "deny" and "UNAUTHORIZED_MICRO_FILE" in unauth_hook["reason"])
            _git(repo, "mv", "src/app/helper.py", "src/app/helper_renamed.py")
            ren_audit = sdd_micro_change.audit_micro_diff_budget(repo, spec, state=state)
            self.assertTrue({"src/app/helper.py", "src/app/helper_renamed.py"}.issubset(set(ren_audit.unauthorized_files)))
            self.assertEqual(_run_code_guard(repo, "src/app/f1.py", "write_file", {"Content": "".join(base_f1)})["decision"], "deny")
            _git(repo, "mv", "src/app/helper_renamed.py", "src/app/helper.py")

            f1_w, f1_app = "".join([*base_f1, *(f"W{i} = {i}\n" for i in range(40))]), "".join(f"AP{i} = {i}\n" for i in range(10))
            self.assertEqual(_run_code_guard(repo, "src/app/f1.py", "write_file", {"Content": f1_w})["decision"], "allow"); _write(repo / "src" / "app" / "f1.py", f1_w)
            self.assertEqual(_run_code_guard(repo, "src/app/f1.py", "write_file", {"Content": f1_app, "Append": True})["decision"], "allow"); _write(repo / "src" / "app" / "f1.py", f1_w + f1_app)
            f2_rep = "".join(f"NB{i} = {i}\n" for i in range(11)).rstrip("\n")
            self.assertEqual(_run_code_guard(repo, "src/app/f2.py", "edit_file", {"Target": "B0 = 0", "Replacement": f2_rep})["decision"], "allow")
            _write(repo / "src" / "app" / "f2.py", (repo / "src" / "app" / "f2.py").read_text(encoding="utf-8").replace("B0 = 0", f2_rep, 1))
            edits_80 = [{"Target": "T0 = 0", "Replacement": "\n".join(f"NT{i} = {i}" for i in range(8))}, {"Target": "T3 = 3", "Replacement": "\n".join(f"MT{i} = {i}" for i in range(8))}]
            self.assertEqual(_run_code_guard(repo, "tests/test_f.py", "edit_file", {"Edits": edits_80})["decision"], "allow")
            ok_sim, txt_80 = sdd_micro_change.compute_prospective_file_text(repo, "tests/test_f.py", "edit_file", {"Edits": edits_80})
            self.assertTrue(ok_sim); _write(repo / "tests" / "test_f.py", txt_80)
            self.assertEqual(sdd_micro_change.audit_micro_diff_budget(repo, spec, state=state).total_changed_lines, 80)

            res_81 = _run_code_guard(repo, "src/app/f1.py", "write_file", {"Content": "EXTRA_81 = 1\n", "Append": True})
            self.assertTrue(res_81["decision"] == "deny" and "MICRO_BUDGET_EXCEEDED" in res_81["reason"])

            for m_rel in ("specs/BACKLOG.md", "docs/traceability/TRACEABILITY-MATRIX.md"):
                extra_txt = (repo / m_rel).read_text(encoding="utf-8") + "".join(f"<!-- meta {i} -->\n" for i in range(40))
                self.assertEqual(_run_code_guard(repo, m_rel, "write_file", {"Content": extra_txt})["decision"], "allow"); _write(repo / m_rel, extra_txt)
            meta_audit = sdd_micro_change.audit_micro_diff_budget(repo, spec, state=state)
            self.assertEqual((meta_audit.total_changed_lines, meta_audit.unauthorized_files), (80, ()))
            self.assertTrue({"specs/BACKLOG.md", "docs/traceability/TRACEABILITY-MATRIX.md", "specs/micro/MICRO-001-copy-tweak.md"}.issubset(set(meta_audit.metadata_files)))

            _git(repo, "stash", "-u"); _git(repo, "checkout", "develop")
            self.assertIsNotNone(sdd_micro_change.audit_micro_diff_budget(repo, spec, state=state).git_error)
            _git(repo, "checkout", "--orphan", "orphan-micro"); _write(repo / "README.md", "# Orphan\n"); _git(repo, "add", "README.md"); _git(repo, "commit", "-m", "chore: orphan root")
            _git(repo, "stash", "pop", check=False)
            self.assertIn("MICRO_GIT_BASE_UNRESOLVABLE", {b.code for b in sdd_micro_change.build_micro_gate_digest(repo, spec_f, "specs/micro/MICRO-001-copy-tweak.md", state=state).blockers})

    def test_ca2304_anti_self_approval_post_sign_lock_anti_spoofing_and_done_immutability(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _, _ = _init_gitflow_repo(pathlib.Path(tmp))
            _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE + "| `MICRO-001` | Lock test | `change/MICRO-001` | `In Progress` |\n")

            draft_md = _instantiate_micro_spec(micro_id="MICRO-002", slug="draft", signed=False)
            self.assertEqual(_run_code_guard(repo, "specs/micro/MICRO-002-draft.md", "write_file", {"Content": draft_md})["decision"], "allow")
            _write(repo / "specs" / "micro" / "MICRO-002-draft.md", draft_md)
            self_app_w = _run_code_guard(repo, "specs/micro/MICRO-002-draft.md", "write_file", {"Content": _instantiate_micro_spec(micro_id="MICRO-002", slug="draft", signed=True)})
            self_app_e = _run_code_guard(repo, "specs/micro/MICRO-002-draft.md", "edit_file", {"Target": "- [ ] **Micro-Gate Approved", "Replacement": "- [x] **Micro-Gate Approved"})
            self.assertTrue(self_app_w["decision"] == "deny" and self_app_e["decision"] == "deny" and "RN-SDD-HUMAN-GATE-OWNERSHIP" in self_app_e["reason"])
            (repo / "specs" / "micro" / "MICRO-002-draft.md").unlink()

            split_spoof = _instantiate_micro_spec(signed=False) + "\n- [<!<!-- -->-- -->x] **Micro-Gate Approved**\n"
            self.assertEqual(_run_code_guard(repo, "specs/micro/MICRO-001-copy-tweak.md", "write_file", {"Content": split_spoof})["decision"], "allow")
            spoof_extra = ("\n<!-- - [x] Micro-Gate Approved -->\n```markdown\n- [x] Micro-Gate Approved\n```\n| Campo | [x] Micro-Gate Approved |\n"
                           "- Ejemplo `[x] Micro-Gate Approved` en prosa.\n- [x] **Micro-Gate Approved** <firma pendiente>\n- [<!<!-- -->-- -->x] **Micro-Gate Approved**\n")
            spoof_f = _write(repo / "specs" / "micro" / "MICRO-001-copy-tweak.md", _instantiate_micro_spec(signed=False) + spoof_extra)
            self.assertFalse(sdd_micro_change.is_micro_gate_signed_off(sdd_gate_digest.sanitize_markdown_normative(spoof_f.read_text(encoding="utf-8"))))
            _run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])
            rep_sp = sdd_gate_digest.build_gate_digest(repo, "MICRO-001")
            self.assertEqual((rep_sp.gate_1.signed_off, rep_sp.overall_readiness), (False, "PENDING_SIGNATURES"))
            self.assertTrue(_run_cli_fn(sdd_gate_seal.main, ["--approve", "--repo-root", str(repo)])[0] == 1 and "lacks a valid" in sdd_gate_seal.verify_work_item_gate_seals(repo, require_seals=False)[1])

            _write(spoof_f, _instantiate_micro_spec(signed=True))
            self.assertEqual(_run_code_guard(repo, "specs/micro/MICRO-001-copy-tweak.md", "edit_file", {"Target": "Draft", "Replacement": "Approved"})["decision"], "deny")
            self.assertEqual(_run_cli_fn(sdd_gate_seal.main, ["--approve", "--embed-inline", "--repo-root", str(repo)])[0], 0)
            self.assertEqual(_run_code_guard(repo, "specs/micro/MICRO-001-copy-tweak.md", "edit_file", {"Target": "Draft", "Replacement": "Approved"})["decision"], "deny")
            _write(spoof_f, spoof_f.read_text(encoding="utf-8").replace("saludo actualizado", "saludo alterado", 1))
            ok_v, msg_v = sdd_gate_seal.verify_work_item_gate_seals(repo, require_seals=True)
            self.assertTrue(not ok_v and "Cryptographic Seal Violation" in msg_v and "TAMPERED_GATE_SEAL" in {b.code for b in sdd_gate_digest.build_gate_digest(repo, "MICRO-001").blockers})
            self.assertEqual(_run_code_guard(repo, "src/app/banner.py", "write_file", {"Content": "X = 1\n"})["decision"], "deny")
            self.assertEqual(_run_cli_fn(sdd_gate_seal.main, ["--approve", "--embed-inline", "--repo-root", str(repo)])[0], 0)
            _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE + "| `MICRO-001` | Lock test | `change/MICRO-001` | `Done` |\n")
            self.assertTrue("MICRO_ALREADY_DONE" in {b.code for b in sdd_gate_digest.build_gate_digest(repo, "MICRO-001").blockers} and _run_cli_fn(sdd_gate_seal.main, ["--approve", "--repo-root", str(repo)])[0] == 1)
            self.assertEqual(_run_code_guard(repo, "src/app/banner.py", "write_file", {"Content": "X = 1\n"})["decision"], "deny")
            _run_cli_fn(sdd_cli.cmd_work_item, ["clear", "--repo-root", str(repo)])
            self.assertEqual(_run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])[0], 1)
            self.assertEqual((_run_immutable_guard(repo, "specs/micro/MICRO-001-copy-tweak.md")["decision"], _run_code_guard(repo, "specs/micro/MICRO-001-copy-tweak.md", "write_file", {"Content": "# x\n"})["decision"]), ("deny", "deny"))
            _git(repo, "add", "specs/micro/MICRO-001-copy-tweak.md", "specs/BACKLOG.md", ".agents/ACTIVE_STATE.md", ".agents/active_work_item.json"); _git(repo, "commit", "-m", "feat: close MICRO-001 without matrix row yet")
            ci_st, ci_msg, _ = sdd_micro_change.run_micro_ci_check(repo)
            self.assertTrue(ci_st == "FAIL" and "TRACEABILITY-MATRIX.md" in ci_msg)
            _write(repo / "docs" / "traceability" / "TRACEABILITY-MATRIX.md", (repo / "docs" / "traceability" / "TRACEABILITY-MATRIX.md").read_text(encoding="utf-8") + "| `MICRO-001` | `src/app/banner.py` | `tests/test_banner.py` |\n")
            _git(repo, "add", "docs/traceability/TRACEABILITY-MATRIX.md"); _git(repo, "commit", "-m", "docs: trace MICRO-001 in matrix")
            self.assertEqual(sdd_micro_change.run_micro_ci_check(repo)[0], "PASS")
            _write(spoof_f, spoof_f.read_text(encoding="utf-8") + "\n<!-- dirty after done -->\n")
            errs_dirty = sdd_micro_change.check_micro_health(repo, repo / "specs", repo / "specs" / "BACKLOG.md")
            self.assertTrue(any("RN-SDD-IMMUTABLE-DONE Violation" in e and "uncommitted" in e for e in errs_dirty), errs_dirty)
            _git(repo, "add", "specs/micro/MICRO-001-copy-tweak.md"); _git(repo, "commit", "-m", "chore: illicit post-Done spec commit")
            errs_post = sdd_micro_change.check_micro_health(repo, repo / "specs", repo / "specs" / "BACKLOG.md")
            self.assertTrue(any("RN-SDD-IMMUTABLE-DONE Violation" in e and "modified after Done commit" in e for e in errs_post), errs_post)

    def test_ca2305_git_branch_bidirectional_health_drift_done_sha_and_release_gate6(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo, _, _ = _init_gitflow_repo(pathlib.Path(tmp))
            gov = sdd_git_state.load_git_governance(repo / "specs" / "STACK.md", root_dir=repo)
            self.assertEqual(sdd_git_state.resolve_branch_name("MICRO-001", gov), "change/MICRO-001")
            _write(repo / "specs" / "micro" / "MICRO-001-copy-tweak.md", _instantiate_micro_spec(signed=True))
            _write(repo / "specs" / "micro" / "MICRO-009.md", _instantiate_micro_spec(micro_id="MICRO-009", slug="", signed=True))
            self.assertEqual((sdd_git_state._discover_spec_dir(repo, "MICRO-001"), sdd_git_state._discover_spec_dir(repo, "MICRO-009")), ("specs/micro/MICRO-001-copy-tweak.md", "specs/micro/MICRO-009.md"))
            hc_unreg, ci_hc_unreg = sdd_micro_change.check_micro_health(repo, repo / "specs", repo / "specs" / "BACKLOG.md"), sdd_ci.check_healthcheck(repo)
            self.assertTrue(any("[Backlog Traceability Error]" in e and "MICRO-009" in e for e in hc_unreg) and ci_hc_unreg.status == "FAIL" and "Backlog Traceability Error" in ci_hc_unreg.detail)
            (repo / "specs" / "micro" / "MICRO-009.md").unlink()
            _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE + "| `MICRO-001` | Copy tweak | `change/MICRO-001` | `In Progress` |\n| `MICRO-088` | Ghost | `change/MICRO-088` | `In Progress` |\n")
            self.assertTrue(any("[SDD Backlog Orphan]" in e and "MICRO-088" in e for e in sdd_micro_change.check_micro_health(repo, repo / "specs", repo / "specs" / "BACKLOG.md")) and sdd_ci.check_healthcheck(repo).status == "FAIL")
            _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE + "| `MICRO-001` | Copy tweak | `change/MICRO-001` | `In Progress` |\n")
            _run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])
            self.assertEqual(_run_cli_fn(sdd_gate_seal.main, ["--approve", "--embed-inline", "--repo-root", str(repo)])[0], 0)
            updated_banner = (repo / "src" / "app" / "banner.py").read_text(encoding="utf-8").replace("LINE_0 = 'dev_0'", "LINE_0 = 'micro_001_v1'", 1)
            _write(repo / "src" / "app" / "banner.py", updated_banner)
            self.assertEqual(sdd_drift.run_drift_check(repo).status, "PASS")
            rel_blocked = sdd_release.run_release_preflight(repo, "1.1.0", stage="start", run_ci=False)
            self.assertTrue(rel_blocked.overall_status == "FAIL" and "MICRO-001" in next(c for c in rel_blocked.checks if c.name == "open_work_items").detail)

            _write(repo / "docs" / "traceability" / "TRACEABILITY-MATRIX.md", "# Matrix\n| ID | Code | Tests |\n| :--- | :--- | :--- |\n| `FEAT-001` | `src/app/helper.py` | `tests/test_banner.py` |\n| `MICRO-001` | `src/app/banner.py` | `tests/test_banner.py` |\n")
            _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE + "| `MICRO-001` | Banner greeting copy tweak | `change/MICRO-001` | `Done` |\n")
            _run_cli_fn(sdd_cli.cmd_work_item, ["clear", "--repo-root", str(repo)])
            for lock_f in (repo / ".agents").glob("*.lock"):
                lock_f.unlink(missing_ok=True)
            _git(repo, "add", "src/app/banner.py", "specs/micro/MICRO-001-copy-tweak.md", "specs/BACKLOG.md", "docs/traceability/TRACEABILITY-MATRIX.md", ".agents/active_work_item.json", ".agents/ACTIVE_STATE.md")
            _git(repo, "commit", "-m", "feat(banner): deliver greeting copy tweak (MICRO-001)")
            done_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()

            drift_clean = sdd_drift.run_drift_check(repo)
            self.assertEqual((drift_clean.status, drift_clean.findings), ("PASS", ()))

            _write(repo / "src" / "app" / "banner.py", updated_banner + "ROGUE_EDIT = True\n")
            drift_wt = sdd_drift.run_drift_check(repo)
            self.assertTrue(drift_wt.status == "FAIL" and any(f.kind == "UNLINKED_CODE_DRIFT" and f.path == "src/app/banner.py" and "MICRO-001" in f.feature_id for f in drift_wt.findings))
            _git(repo, "add", "src/app/banner.py"); _git(repo, "commit", "-m", "chore: unlinked edit after MICRO-001 Done")
            drift_post = sdd_drift.run_drift_check(repo)
            self.assertTrue(drift_post.status == "FAIL" and any(f.kind == "UNLINKED_CODE_DRIFT" and f.path == "src/app/banner.py" for f in drift_post.findings))
            _git(repo, "reset", "--hard", done_sha)
            self.assertEqual(sdd_drift.run_drift_check(repo).status, "PASS")

            prep = sdd_release.prepare_release(repo, "1.1.0", release_date="2027-01-02")
            cl_text = (repo / "CHANGELOG.md").read_text(encoding="utf-8")
            for tok in ("## [v1.1.0] - 2027-01-02", "### Changes", "- **MICRO-001**: Banner greeting copy tweak"):
                self.assertIn(tok, cl_text)
            approved_g6 = ("# Release Readiness: REL-v1.1.0 (v1.1.0)\n\n- **ID:** `REL-v1.1.0`\n- **Estado:** `Approved`\n\n"
                           "## 1. Alcance\n- `MICRO-001`: Banner greeting copy tweak\n\n## 2. Plan de Despliegue y Rollback\n"
                           "- Revertir merge commit en `main` y restaurar tag `v1.0.0`.\n\n## 3. Aprobación Gate 6\n- [x] **Gate 6 Approved (Human Sign-off):** Aprobado.\n")
            _write(pathlib.Path(prep["spec_path"]), approved_g6 + f"\n<!-- sdd:gate-seal gate=6 sha256={sdd_gate_seal.compute_gate_doc_sha256(approved_g6)} -->\n")
            for lock_f in (repo / ".agents").glob("*.lock"):
                lock_f.unlink(missing_ok=True)
            _git(repo, "add", "CHANGELOG.md", "specs/releases/REL-v1.1.0.md"); _git(repo, "commit", "-m", "chore(release): prepare REL-v1.1.0")
            rel_ok = sdd_release.run_release_preflight(repo, "1.1.0", stage="finish", run_ci=True)
            self.assertEqual(rel_ok.overall_status, "PASS", [(c.name, c.status, c.detail) for c in rel_ok.checks])

    def test_ca2306_symlinks_slas_token_budget_29_core_skills_modularity_and_sync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            repo, _, _ = _init_gitflow_repo(base)
            _write(repo / "specs" / "BACKLOG.md", _BACKLOG_BASE + "| `MICRO-001` | Perf & link | `change/MICRO-001` | `In Progress` |\n")
            spec_f = _write(repo / "specs" / "micro" / "MICRO-001-copy-tweak.md", _instantiate_micro_spec(signed=True))
            _run_cli_fn(sdd_cli.cmd_work_item, ["set", "MICRO-001", "--repo-root", str(repo)])
            self.assertEqual(_run_cli_fn(sdd_gate_seal.main, ["--approve", "--embed-inline", "--repo-root", str(repo)])[0], 0)
            state = json.loads((repo / ".agents" / "active_work_item.json").read_text(encoding="utf-8"))

            t0 = time.perf_counter()
            parsed = sdd_micro_change.parse_micro_change_spec(repo, spec_f, "specs/micro/MICRO-001-copy-tweak.md")
            diff_res = sdd_micro_change.audit_micro_diff_budget(repo, parsed, state=state)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            self.assertTrue(diff_res.git_error is None and elapsed_ms < 600.0, f"PERF-MICRO-23: {elapsed_ms:.1f} ms")

            repo_link = base / "repo_link"
            if _make_dir_link(repo_link, repo):
                with self.assertRaises(sdd_micro_change.MicroChangeError):
                    sdd_micro_change.resolve_micro_spec_file(repo_link, "MICRO-001")
                self.assertEqual(_run_cli_fn(sdd_gate_digest.main, ["--repo-root", str(repo_link), "--work-item", "MICRO-001"])[0], 1)

            ext_micro = base / "ext_micro"; ext_micro.mkdir(parents=True); shutil.rmtree(repo / "specs" / "micro")
            if _make_dir_link(repo / "specs" / "micro", ext_micro):
                with self.assertRaises(sdd_micro_change.MicroChangeError):
                    sdd_micro_change.resolve_micro_spec_file(repo, "MICRO-001")
                self.assertTrue(any("symlink or junction" in e.lower() for e in sdd_micro_change.check_micro_health(repo, repo / "specs", repo / "specs" / "BACKLOG.md")))
                self.assertEqual(sdd_micro_change.run_micro_ci_check(repo)[0], "FAIL")
                with self.assertRaises(sdd_micro_change.MicroChangeError):
                    sdd_micro_change.collect_micro_drift_state(repo, {})

            with mock.patch.object(sdd_micro_change, "is_link_or_junction", side_effect=lambda p: pathlib.Path(p).name == "active_work_item.json"):
                with self.assertRaises(sdd_micro_change.MicroChangeError):
                    sdd_micro_change.load_active_micro_state(repo)

            active_bytes = sum(p.stat().st_size for p in (ROOT_DIR / ".agents").rglob("*") if p.is_file() and "__pycache__" not in p.parts and "references" not in p.parts and "worktree_states" not in p.parts and p.suffix in {".md", ".json", ".yaml", ".yml"})
            self.assertLess(active_bytes, 100_000, f"CTX-AGENTS-23 exceeded: {active_bytes} B")
            mc_skill = ROOT_DIR / ".agents" / "skills" / "micro-change" / "SKILL.md"
            self.assertTrue(mc_skill.is_file() and len(mc_skill.read_text(encoding="utf-8").splitlines()) <= 25 and mc_skill.stat().st_size <= 1_200)
            core_skills = [p.name for p in (ROOT_DIR / ".agents" / "skills").iterdir() if p.is_dir() and not p.name.startswith(".")]
            self.assertTrue(len(core_skills) == 29 and "micro-change" in core_skills and sdd_agent_generator.verify_squad(repo_root=ROOT_DIR) == [])

            over_500 = [(py.relative_to(ROOT_DIR).as_posix(), len(py.read_text(encoding="utf-8").splitlines())) for folder in (ROOT_DIR / "scripts", ROOT_DIR / ".agents" / "scripts", ROOT_DIR / "tests") for py in sorted(folder.rglob("*.py")) if "__pycache__" not in py.parts and ".venv" not in py.parts and len(py.read_text(encoding="utf-8").splitlines()) > 500]
            self.assertEqual(over_500, [], f"OVER_500 violation: {over_500}")
            self.assertLessEqual(len((ROOT_DIR / "tests" / "test_sdd_micro_change.py").read_text(encoding="utf-8").splitlines()), 480)
            self.assertLessEqual(len((ROOT_DIR / "tests" / "test_sdd_governance.py").read_text(encoding="utf-8").splitlines()), 498)

            consumer = base / "consumer"; shutil.copytree(ROOT_DIR / ".sdd" / "catalog", consumer / ".sdd" / "catalog")
            _write(consumer / "specs" / "STACK.md", (ROOT_DIR / "specs" / "STACK.md").read_bytes())
            for rel in sorted(sdd_sync.CORE_AGENT_FILES):
                _write(consumer / rel, (ROOT_DIR / rel).read_bytes())
            with contextlib.redirect_stdout(io.StringIO()):
                sdd_agent_generator.materialize_squad(repo_root=consumer)
            consumer_micro, old_b = _write(consumer / "specs" / "micro" / "MICRO-042-local.md", "# Consumer Local MICRO-042\nPreserved.\n"), b"# prior baseline\n"
            _write(consumer / "specs" / "SDD_FRAMEWORK.md", old_b)
            _write(consumer / ".agents" / ".sdd-sync-state.json", json.dumps({"schema_version": 1, "direction": "pull", "files": {"specs/SDD_FRAMEWORK.md": hashlib.sha256(old_b).hexdigest()}}) + "\n")
            with contextlib.redirect_stdout(io.StringIO()):
                plan = sdd_sync.pull_from_template(consumer, ROOT_DIR)
            self.assertTrue(plan.applied and plan.conflicts == ())
            for synced_rel in ("scripts/sdd_micro_change.py", "specs/templates/10-micro-change.template.md", ".agents/skills/micro-change/SKILL.md"):
                self.assertTrue(synced_rel in plan.added and (consumer / synced_rel).read_bytes() == (ROOT_DIR / synced_rel).read_bytes())
            self.assertEqual(consumer_micro.read_text(encoding="utf-8"), "# Consumer Local MICRO-042\nPreserved.\n")


if __name__ == "__main__":
    unittest.main()
