#!/usr/bin/env python3
"""Offline E2E tests for transactional retired-file pruning in `sdd_sync` / `sdd_sync_prune` (FWK-022)."""

from __future__ import annotations

from collections.abc import Callable
import contextlib, hashlib, io, json, os, pathlib, subprocess, sys, tempfile, unittest
from unittest import mock

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from scripts import sdd_sync, sdd_sync_prune  # noqa: E402

_LEGACY_CHECKPOINT_LF = (
    "---\ndescription: Guarda el estado de sesión en .agents/ACTIVE_STATE.md para handoff a un hilo limpio.\n---\n"
    "Protocolo `RN-SDD-AUTO-CHECKPOINT`:\n1. Detén ejecuciones o despachos en curso.\n"
    "2. Sobrescribe `.agents/ACTIVE_STATE.md` (máx. 25 líneas) con Work Item, Gate actual, siguiente tarea pendiente en `03-tasks.md`, modelo recomendado y máx. 4 rutas en `Mandatory Context Files`.\n"
    '3. Sin lecturas adicionales, responde:\n   "✅ **Handoff listo en `.agents/ACTIVE_STATE.md`**. Siguiente objetivo: [Target] | Modelo: [Tier]. Abre sesión nueva con `/continue` (o `/gate5`)."\n'
)
_LEGACY_CONTINUE_LF = (
    "---\ndescription: Retoma el trabajo activo en una sesión limpia leyendo únicamente ACTIVE_STATE.md y Mandatory Context Files.\n---\n"
    "Actúa como `@orchestrator` (`Turno 1/15 | Bloques 0/2`):\n1. Lee `.agents/ACTIVE_STATE.md`.\n"
    "2. Prohibido explorar el repo o cargar `.agents/rules/` completo; lee SOLO los archivos bajo `Mandatory Context Files`.\n"
    "3. Resume en 3 líneas Work Item, Gate y tarea inmediata, ejecuta el siguiente paso/bloque (sin reconfirmar Gates ya aprobados) y actualiza `.agents/ACTIVE_STATE.md` + semáforo al cerrar.\n"
)


def _write(path: pathlib.Path, content: str | bytes) -> pathlib.Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
    return path


def _sha256(data: str | bytes) -> str:
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def _make_dir_link(link_path: pathlib.Path, target: pathlib.Path) -> None:
    link_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.symlink(target, link_path, target_is_directory=True)
    except OSError:
        if os.name == "nt" and subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(link_path), str(target)], capture_output=True, text=True, check=False).returncode == 0:
            return
        raise


def _seed_v160_pair(base: pathlib.Path, suffix: str = "") -> tuple[pathlib.Path, pathlib.Path]:
    proj, tpl = base / f"proj{suffix}", base / f"tpl{suffix}"
    for root in (proj, tpl):
        _write(root / ".agents/skills/build-fix/SKILL.md", "# Build Fix v1\n")
        _write(root / "scripts/helper.py", "VERSION = 1\n")
    return proj, tpl


def _write_state(root: pathlib.Path, files: dict[str, str], direction: str = "pull") -> bytes:
    raw = (json.dumps({"schema_version": 1, "direction": direction, "files": files}, indent=2, sort_keys=True) + "\n").encode("utf-8")
    _write(root / ".agents/.sdd-sync-state.json", raw)
    return raw


def _run_pull(proj: pathlib.Path, tpl: pathlib.Path, **kwargs: bool) -> tuple[sdd_sync.SyncPlan, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        plan = sdd_sync.pull_from_template(proj, tpl, **kwargs)
    return plan, buf.getvalue()


class TestSddSyncPrune(unittest.TestCase):
    """CA-2207, CA-2208, STRIDE T/R/I/D: two-source prune, fail-closed guards, and rollback."""

    def test_pull_prunes_via_prior_state_and_legacy_hashes_lf_crlf_sanitized(self) -> None:
        self.assertEqual(len(sdd_sync_prune.LEGACY_WORKFLOW_LF_HASHES), 15)
        self.assertEqual(sum(len(v) for v in sdd_sync_prune.LEGACY_WORKFLOW_LF_HASHES.values()), 40)
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            proj, tpl = _seed_v160_pair(base, "_state")
            _write(proj / ".agents/workflows/retired-by-state.md", b"# Old WF\r\nline 2\r\n")
            _write(proj / ".agents/skills/retired-skill/SKILL.md", "# Old Skill\n")
            _write_state(proj, {
                ".agents/skills/build-fix/SKILL.md": _sha256("# Build Fix v1\n"), "scripts/helper.py": _sha256("VERSION = 1\n"),
                ".agents/workflows/retired-by-state.md": _sha256("# Old WF\nline 2\n"),
                ".agents/skills/retired-skill/SKILL.md": _sha256("# Old Skill\n"), "scripts/already_gone.py": _sha256("# missing\n"),
            })
            plan, out = _run_pull(proj, tpl)
            self.assertTrue(plan.applied)
            self.assertEqual((plan.added, plan.updated, plan.prune_conflicts, plan.conflicts), ((), (), (), ()))
            self.assertEqual(plan.removed, (".agents/skills/retired-skill/SKILL.md", ".agents/workflows/retired-by-state.md"))
            for token in ("- [REMOVE] .agents/workflows/retired-by-state.md", "- [REMOVE] .agents/skills/retired-skill/SKILL.md", "remove=2"):
                self.assertIn(token, out)
            self.assertFalse((proj / ".agents/workflows").exists() or (proj / ".agents/skills/retired-skill").exists())
            self.assertTrue((proj / ".agents").is_dir())
            state_files = json.loads((proj / ".agents/.sdd-sync-state.json").read_text(encoding="utf-8"))["files"]
            self.assertEqual(set(state_files), {".agents/skills/build-fix/SKILL.md", "scripts/helper.py"})
            # Without .sdd-sync-state.json: LEGACY_WORKFLOW_LF_HASHES matches LF, CRLF, and P.A.C.O./@jarvis.
            proj2, tpl2 = _seed_v160_pair(base, "_legacy")
            _write(proj2 / ".agents/workflows/checkpoint.md", _LEGACY_CHECKPOINT_LF.encode("utf-8"))
            _write(proj2 / ".agents/workflows/continue.md", _LEGACY_CONTINUE_LF.replace("@orchestrator", "@jarvis").replace("\n", "\r\n").encode("utf-8"))
            _write(proj2 / ".agents/workflows/paco-legacy.md", b"P.A.C.O. / PACO by @jarvis\r\n")
            paco_entry = {".agents/workflows/paco-legacy.md": frozenset({_sha256("Project / Project by @orchestrator\n")})}
            with mock.patch.dict(sdd_sync_prune.LEGACY_WORKFLOW_LF_HASHES, paco_entry):
                plan2, _ = _run_pull(proj2, tpl2)
            self.assertEqual((plan2.applied, plan2.removed), (True, (".agents/workflows/checkpoint.md", ".agents/workflows/continue.md", ".agents/workflows/paco-legacy.md")))
            self.assertTrue((proj2 / ".agents").is_dir() and not (proj2 / ".agents/workflows").exists())

    def test_dry_run_plans_removals_and_conflicts_with_zero_disk_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj, tpl = _seed_v160_pair(pathlib.Path(tmp))
            edited = _LEGACY_CONTINUE_LF + "# local divergence\n"
            _write(proj / ".agents/workflows/checkpoint.md", _LEGACY_CHECKPOINT_LF)
            _write(proj / ".agents/workflows/continue.md", edited)
            _write(tpl / ".agents/skills/new-skill/SKILL.md", "# New\n")
            plan, out = _run_pull(proj, tpl, dry_run=True)
            self.assertEqual((plan.dry_run, plan.applied, plan.added, plan.removed), (True, False, (".agents/skills/new-skill/SKILL.md",), (".agents/workflows/checkpoint.md",)))
            self.assertEqual((plan.prune_conflicts, plan.conflicts), ((".agents/workflows/continue.md",), (".agents/workflows/continue.md",)))
            for token in ("[DRY-RUN]", "- [REMOVE] .agents/workflows/checkpoint.md", "! [CONFLICT] .agents/workflows/continue.md (retired upstream / local divergence)", "remove=1 conflict=1"):
                self.assertIn(token, out)
            self.assertEqual((proj / ".agents/workflows/checkpoint.md").read_text(encoding="utf-8"), _LEGACY_CHECKPOINT_LF)
            self.assertEqual((proj / ".agents/workflows/continue.md").read_text(encoding="utf-8"), edited)
            self.assertFalse((proj / ".agents/skills/new-skill/SKILL.md").exists() or (proj / ".agents/.sdd-sync-state.json").exists())

    def test_modified_retired_file_conflicts_without_force_and_removes_with_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            proj, tpl = _seed_v160_pair(base, "_conflict")
            _write(proj / ".agents/workflows/checkpoint.md", _LEGACY_CHECKPOINT_LF)
            _write(proj / ".agents/workflows/continue.md", "# local modified workflow\n")
            _write(proj / "scripts/helper.py", "VERSION = 999\n")
            _write(tpl / "scripts/helper.py", "VERSION = 2\n")

            buf_fail = io.StringIO()
            with contextlib.redirect_stdout(buf_fail), self.assertRaises(sdd_sync.SyncConflictError):
                sdd_sync.pull_from_template(proj, tpl, force=False)
            for token in ("retired upstream / local divergence", "manual divergence / unexpected diff"):
                self.assertIn(token, buf_fail.getvalue())
            self.assertTrue((proj / ".agents/workflows/checkpoint.md").is_file())
            self.assertEqual((proj / ".agents/workflows/continue.md").read_text(encoding="utf-8"), "# local modified workflow\n")
            self.assertEqual((proj / "scripts/helper.py").read_text(encoding="utf-8"), "VERSION = 999\n")
            self.assertFalse((proj / ".agents/.sdd-sync-state.json").exists())

            plan, out_force = _run_pull(proj, tpl, force=True)
            self.assertEqual((plan.applied, plan.removed, plan.prune_conflicts), (True, (".agents/workflows/checkpoint.md",), (".agents/workflows/continue.md",)))
            self.assertEqual(plan.conflicts, (".agents/workflows/continue.md", "scripts/helper.py"))
            for token in ("forced removal", "forced overwrite"):
                self.assertIn(token, out_force)
            self.assertTrue((proj / ".agents").is_dir() and not (proj / ".agents/workflows").exists())
            self.assertEqual((proj / "scripts/helper.py").read_text(encoding="utf-8"), "VERSION = 2\n")
            # Directory at retired path must conflict and fail-closed even with --force.
            proj2, tpl2 = _seed_v160_pair(base, "_dir_retired")
            (proj2 / ".agents/workflows/checkpoint.md").mkdir(parents=True)
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(sdd_sync.SyncConflictError):
                    sdd_sync.pull_from_template(proj2, tpl2, force=False)
                with self.assertRaises(IsADirectoryError):
                    sdd_sync.pull_from_template(proj2, tpl2, force=True)
            self.assertTrue((proj2 / ".agents/workflows/checkpoint.md").is_dir())

    def test_zero_false_positives_for_consumer_protected_generated_and_lock_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj, tpl = _seed_v160_pair(pathlib.Path(tmp))
            lock_json = json.dumps({
                "schema_version": 2, "active_packs": ["capability-ui-design"],
                "files": {".agents/skills/ui-ux-pro-max/scripts/search.py": "aa", ".agents/skills/ui-ux-pro-max/data/styles.csv": "bb"},
            })
            untracked = {".agents/skills/my-skill/SKILL.md", ".agents/workflows/custom.md", "scripts/local_tool.py"}
            protected = {
                ".agents/skills/my-skill/SKILL.md": "# Consumer skill\n", ".agents/workflows/custom.md": "# Consumer workflow\n",
                "scripts/local_tool.py": "LOCAL = True\n", ".agents/ACTIVE_STATE.md": "# Active state\n",
                ".agents/active_work_item.json": '{"active_work_item": "FEAT-1"}\n', ".agents/instincts.json": '{"instincts": []}\n',
                ".agents/squad.lock.json": lock_json, ".agents/.state.lock": "", ".agents/.active_state_md.lock": "",
                ".agents/overrides/local.md": "# Override\n", ".agents/worktree_states/wt-1.json": "{}\n",
                ".agents/pack-rules/py.md": "# Pack rule\n", ".agent-inbox/qa-tester/T-01.md": "# Ticket\n",
                "scripts/__pycache__/local.pyc": "PYC",
                ".agents/skills/gen-skill/SKILL.md": f"<!-- {sdd_sync_prune.GENERATED_MARKER} -->\n# Gen\n",
                ".agents/skills/ui-ux-pro-max/scripts/search.py": "def search(): return 1\n",
                ".agents/skills/ui-ux-pro-max/data/styles.csv": "name,hex\nbrand,#112233\n",
            }
            for rel, body in protected.items():
                _write(proj / rel, body)
            _write(proj / ".agents/workflows/checkpoint.md", _LEGACY_CHECKPOINT_LF)
            _write_state(proj, {rel: _sha256(body) for rel, body in protected.items() if rel not in untracked})
            plan, _ = _run_pull(proj, tpl, force=True)
            self.assertTrue(plan.applied)
            self.assertEqual(plan.removed, (".agents/workflows/checkpoint.md",))
            self.assertEqual((plan.prune_conflicts, plan.conflicts), ((), ()))
            self.assertFalse((proj / ".agents/workflows/checkpoint.md").exists())
            self.assertTrue((proj / ".agents/workflows").is_dir())
            for rel, body in protected.items():
                self.assertEqual((proj / rel).read_text(encoding="utf-8"), body, f"Protected file mutated: {rel}")

    def test_push_never_prunes_and_never_reexports_retired_workflows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj, tpl = _seed_v160_pair(pathlib.Path(tmp))
            _write(proj / ".agents/skills/build-fix/SKILL.md", "# Build Fix v2\n")
            _write(proj / ".agents/workflows/continue.md", _LEGACY_CONTINUE_LF)
            _write(proj / ".agents/workflows/custom.md", "# Custom WF\n")
            _write(tpl / ".agents/workflows/checkpoint.md", _LEGACY_CHECKPOINT_LF)
            _write(tpl / "scripts/template_only.py", "TPL_ONLY = True\n")
            _write_state(tpl, {"scripts/template_only.py": _sha256("TPL_ONLY = True\n")}, direction="push")
            with contextlib.redirect_stdout(io.StringIO()):
                plan = sdd_sync.push_to_template(proj, tpl, force=True)
            self.assertTrue(plan.applied)
            self.assertEqual((plan.removed, plan.prune_conflicts), ((), ()))
            self.assertEqual((tpl / ".agents/skills/build-fix/SKILL.md").read_text(encoding="utf-8"), "# Build Fix v2\n")
            self.assertTrue((tpl / ".agents/workflows/checkpoint.md").is_file())
            self.assertTrue((tpl / "scripts/template_only.py").is_file())
            self.assertFalse((tpl / ".agents/workflows/continue.md").exists())
            self.assertFalse((tpl / ".agents/workflows/custom.md").exists())

    def test_corrupt_squad_lock_strict_fails_closed_in_pull_and_push(self) -> None:
        bad_payloads = ("{not-json", "[]", json.dumps({"schema_version": 2}), json.dumps({"schema_version": 2, "files": []}))
        with tempfile.TemporaryDirectory() as tmp:
            proj, tpl = _seed_v160_pair(pathlib.Path(tmp))
            for payload in bad_payloads:
                _write(proj / ".agents/squad.lock.json", payload)
                for fn in (sdd_sync.pull_from_template, sdd_sync.push_to_template):
                    with self.assertRaises(sdd_sync.SyncConfigError):
                        fn(proj, tpl)
            (proj / ".agents/squad.lock.json").unlink()
            _write(tpl / ".agents/squad.lock.json", "{corrupt-tpl-lock")
            for fn in (sdd_sync.pull_from_template, sdd_sync.push_to_template):
                with self.assertRaises(sdd_sync.SyncConfigError):
                    fn(proj, tpl)
            (tpl / ".agents/squad.lock.json").unlink()
            (proj / ".agents/squad.lock.json").mkdir()
            for fn in (sdd_sync.pull_from_template, sdd_sync.push_to_template):
                with self.assertRaises(sdd_sync.SyncConfigError):
                    fn(proj, tpl)
            (proj / ".agents/squad.lock.json").rmdir()
            _write(proj / ".agents/squad.lock.json", json.dumps({"schema_version": 1}))
            self.assertTrue(_run_pull(proj, tpl)[0].applied)

    def test_traversal_and_symlink_or_junction_injection_raise_security_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            outside = _write(base / "outside/checkpoint.md", _LEGACY_CHECKPOINT_LF).parent
            escape_file = _write(base / "escape.md", "KEEP_ME\n")
            proj, tpl = _seed_v160_pair(base, "_trav")
            for bad_rel in ("../escape.md", "/abs/path.md", "a\\b.md", "C:evil.md", ".agents/../escape.md"):
                _write_state(proj, {bad_rel: _sha256("KEEP_ME\n")})
                with self.assertRaises(sdd_sync.SyncSecurityError):
                    sdd_sync.pull_from_template(proj, tpl)
            self.assertEqual(escape_file.read_text(encoding="utf-8"), "KEEP_ME\n")
            proj2, tpl2 = _seed_v160_pair(base, "_link")
            _make_dir_link(proj2 / ".agents/workflows", outside)
            with self.assertRaises(sdd_sync.SyncSecurityError):
                sdd_sync.pull_from_template(proj2, tpl2)
            self.assertEqual((outside / "checkpoint.md").read_text(encoding="utf-8"), _LEGACY_CHECKPOINT_LF)
            proj3, tpl3 = _seed_v160_pair(base, "_lock_link")
            _make_dir_link(proj3 / ".agents/squad.lock.json", outside)
            with self.assertRaises(sdd_sync.SyncSecurityError):
                sdd_sync.pull_from_template(proj3, tpl3)

    def test_mid_unlink_and_mid_rmdir_failures_rollback_byte_for_byte(self) -> None:
        a_bytes, b_bytes = b"RETIRED-A\r\n", b"RETIRED-B\n"
        cases = (("unlink", ".agents/workflows/a.md", ".agents/workflows/b.md"), ("rmdir", ".agents/workflows/sub1/a.md", ".agents/workflows/sub2/b.md"))
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            for method_name, rel_a, rel_b in cases:
                proj, tpl = _seed_v160_pair(base, f"_{method_name}")
                _write(tpl / ".agents/skills/build-fix/SKILL.md", "# Build Fix v2\n")
                _write(tpl / ".agents/skills/brand-new/SKILL.md", "# Brand New\n")
                _write(proj / rel_a, a_bytes)
                _write(proj / rel_b, b_bytes)
                orig_state = _write_state(proj, {
                    ".agents/skills/build-fix/SKILL.md": _sha256("# Build Fix v1\n"), "scripts/helper.py": _sha256("VERSION = 1\n"),
                    rel_a: _sha256(a_bytes), rel_b: _sha256(b_bytes),
                })
                real_op: Callable[..., None] = getattr(pathlib.Path, method_name)
                calls = {"n": 0}

                def flaky_op(self_path: pathlib.Path, *args: object, _op: Callable[..., None] = real_op, _c: dict[str, int] = calls, **kwargs: object) -> None:
                    _c["n"] += 1
                    if _c["n"] == 2:
                        raise OSError(f"Simulated mid-{method_name} failure")
                    _op(self_path, *args, **kwargs)

                with mock.patch.object(pathlib.Path, method_name, autospec=True, side_effect=flaky_op), contextlib.redirect_stdout(io.StringIO()), self.assertRaises(OSError) as ctx:
                    sdd_sync.pull_from_template(proj, tpl)
                self.assertIn(f"Simulated mid-{method_name} failure", str(ctx.exception))
                self.assertGreaterEqual(calls["n"], 2)
                self.assertEqual((proj / ".agents/skills/build-fix/SKILL.md").read_bytes(), b"# Build Fix v1\n")
                self.assertFalse((proj / ".agents/skills/brand-new").exists())
                self.assertTrue((proj / rel_a).parent.is_dir() and (proj / rel_b).parent.is_dir())
                self.assertEqual(((proj / rel_a).read_bytes(), (proj / rel_b).read_bytes()), (a_bytes, b_bytes))
                self.assertEqual((proj / ".agents/.sdd-sync-state.json").read_bytes(), orig_state)


if __name__ == "__main__":
    unittest.main()
