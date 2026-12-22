#!/usr/bin/env python3
"""SDD Framework Bi-Directional Synchronizer (`sdd_sync.py`).

Synchronizes core framework artifacts between derived projects and an explicit
template repository (`--template-dir` / `SDD_TEMPLATE_DIR`) with fail-closed
conflict detection, `--dry-run` planning, symlink escape guards, retired-file
pruning on pull, and staging backup + transactional rollback.
"""

from __future__ import annotations

import argparse, filecmp, hashlib, json, os, pathlib, sys
from dataclasses import dataclass, replace

try:
    from scripts.sdd_sync_prune import (
        CONSUMER_PROTECTED_EXACT, CONSUMER_PROTECTED_PREFIXES, GENERATED_MARKER, GENERATED_PREVIEW_CHARS,
        LEGACY_CORE_AGENT_LF_HASHES, LEGACY_WORKFLOW_LF_HASHES, PROTECTED_PRUNE_TOP_DIRS, RETIRED_FRAMEWORK_PATHS,
        SYNC_STATE_REL_PATH, SddSyncError, SyncConfigError, SyncConflictError, SyncSecurityError,
        _is_reparse_or_symlink, _resolve_safe_member, _restore_sync_backups, apply_sync_transaction,
        build_refreshed_core_lock_bytes, compute_retired_prune_plan, is_consumer_protected,
        matches_legacy_core_agent_hash, sanitize_payload_bytes,
    )
except ImportError:
    from sdd_sync_prune import (
        CONSUMER_PROTECTED_EXACT, CONSUMER_PROTECTED_PREFIXES, GENERATED_MARKER, GENERATED_PREVIEW_CHARS,
        LEGACY_CORE_AGENT_LF_HASHES, LEGACY_WORKFLOW_LF_HASHES, PROTECTED_PRUNE_TOP_DIRS, RETIRED_FRAMEWORK_PATHS,
        SYNC_STATE_REL_PATH, SddSyncError, SyncConfigError, SyncConflictError, SyncSecurityError,
        _is_reparse_or_symlink, _resolve_safe_member, _restore_sync_backups, apply_sync_transaction,
        build_refreshed_core_lock_bytes, compute_retired_prune_plan, is_consumer_protected,
        matches_legacy_core_agent_hash, sanitize_payload_bytes,
    )

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError, ValueError) as exc:
        print(f"[WARN] No se pudo configurar salida UTF-8: {exc}", file=sys.stderr)

FRAMEWORK_PATHS = [
    ".sdd/catalog", ".agents/scripts", ".agents/contexts",
    ".agents/hooks.json", ".github/workflows", ".githooks", "scripts",
    "docs/standards", "specs/templates", "specs/SDD_FRAMEWORK.md",
]
CORE_AGENT_FILES = {
    ".agents/agents/orchestrator.md", ".agents/agents/functional-analyst.md",
    ".agents/agents/architect.md", ".agents/agents/qa-tester.md",
    ".agents/agents/documentator.md", ".agents/agents/devops.md",
}
CORE_RULE_PREFIXES = tuple(f".agents/rules/0{i}-" for i in range(8))
EXCLUDE_EXACT = {
    ".agents/ACTIVE_STATE.md", ".agents/active_work_item.json",
    ".agents/squad.lock.json", ".agents/.sdd-sync-state.json",
}
LOCK_REL_PATH = pathlib.Path(".agents") / "squad.lock.json"
TEMPLATE_DIR_ENV_VAR = "SDD_TEMPLATE_DIR"
IGNORED_WALK_DIRS = frozenset({".git", ".worktrees", ".venv", "venv", "node_modules", "__pycache__"})
_apply_sync_transaction = apply_sync_transaction


@dataclass(frozen=True)
class SyncPlan:
    """Computed synchronization plan and execution outcome."""

    direction: str
    source_root: pathlib.Path
    target_root: pathlib.Path
    added: tuple[str, ...]
    updated: tuple[str, ...]
    conflicts: tuple[str, ...]
    skipped: tuple[str, ...]
    removed: tuple[str, ...] = ()
    prune_conflicts: tuple[str, ...] = ()
    applied: bool = False
    dry_run: bool = False


def _normalize_rel_path(rel_path: str) -> str:
    return rel_path.replace("\\", "/").removeprefix("./")


def _validate_root_dir(raw_path: str | pathlib.Path, label: str) -> pathlib.Path:
    candidate = pathlib.Path(raw_path)
    if _is_reparse_or_symlink(candidate):
        raise SyncSecurityError(f"{label} must not be a symlink or reparse point: {candidate}")
    if not candidate.exists() or not candidate.is_dir():
        raise SyncConfigError(f"{label} does not exist or is not a directory: {candidate}")
    resolved = candidate.resolve()
    if _is_reparse_or_symlink(resolved):
        raise SyncSecurityError(f"Resolved {label} must not be a symlink or reparse point: {resolved}")
    return resolved


def resolve_template_root(
    template_arg: str | pathlib.Path | None = None, *, source_root: pathlib.Path | None = None
) -> pathlib.Path:
    """Resolve and validate template repository strictly from explicit arg or env."""
    raw = (str(template_arg).strip() if template_arg is not None else "") or os.environ.get(TEMPLATE_DIR_ENV_VAR, "").strip()
    if not raw:
        raise SyncConfigError(f"Missing template directory: pass --template-dir or set {TEMPLATE_DIR_ENV_VAR}.")
    resolved = _validate_root_dir(raw, "Template directory")
    if source_root is not None and resolved == _validate_root_dir(source_root, "Source directory"):
        raise SyncConfigError(f"Source and template directories must be distinct: {resolved}")
    return resolved


def load_managed_lock_paths(base_dir: pathlib.Path, *, strict: bool = False) -> set[str]:
    """Load relative file paths managed in `.agents/squad.lock.json['files']`."""
    lock_path = _resolve_safe_member(base_dir, LOCK_REL_PATH.as_posix())
    if not lock_path.exists():
        return set()
    def _invalid(msg: str, exc: BaseException | None = None) -> set[str]:
        if strict:
            raise SyncConfigError(msg) from exc
        print(f"[WARN] {msg}", file=sys.stderr)
        return set()
    if not lock_path.is_file():
        return _invalid(f"Invalid squad lock path '{lock_path}': expected a regular file.")
    try:
        payload = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return _invalid(f"Corrupt or unreadable squad lock file '{lock_path}': {exc}", exc)
    if not isinstance(payload, dict):
        return _invalid(f"Formato invalido en '{lock_path}': se esperaba objeto JSON.")
    if "files" not in payload:
        return set() if (payload.get("schema_version") == 1 or not strict) else _invalid(f"Formato invalido en '{lock_path}': falta el objeto 'files'.")
    files_entry = payload["files"]
    if not isinstance(files_entry, dict):
        return _invalid(f"Formato invalido en '{lock_path}': 'files' debe ser un objeto.")
    return {
        norm
        for key, meta in files_entry.items()
        if isinstance(key, str)
        and key.strip()
        and (norm := _normalize_rel_path(key))
        and not (norm in CORE_AGENT_FILES and isinstance(meta, dict) and meta.get("owner") == "core")
    }


def _infer_base_dir(rel_path: str, file_path: pathlib.Path) -> pathlib.Path | None:
    parts = pathlib.PurePosixPath(rel_path).parts
    if not parts or "." in parts or ".." in parts or len(file_path.parts) < len(parts):
        return None
    return file_path.parents[len(parts) - 1] if file_path.parts[-len(parts) :] == parts else None


def is_syncable_framework_file(
    rel_path: str, file_path: pathlib.Path, managed_lock_paths: set[str] | None = None
) -> bool:
    """Return True if `rel_path` belongs to core framework and is not generator-managed."""
    norm_rel = _normalize_rel_path(rel_path)
    if norm_rel in EXCLUDE_EXACT or is_consumer_protected(norm_rel):
        return False
    effective_lock = managed_lock_paths
    if effective_lock is None:
        inferred = _infer_base_dir(norm_rel, file_path)
        effective_lock = load_managed_lock_paths(inferred) if inferred is not None else set()
    if norm_rel in effective_lock:
        return False
    if file_path.exists() and file_path.is_file():
        try:
            with file_path.open("r", encoding="utf-8", errors="ignore") as handle:
                if GENERATED_MARKER in handle.read(GENERATED_PREVIEW_CHARS):
                    return False
        except OSError as exc:
            print(f"[WARN] No se pudo inspeccionar '{file_path}': {exc}", file=sys.stderr)
    return (
        any(norm_rel == b or norm_rel.startswith(f"{b}/") for b in FRAMEWORK_PATHS)
        or norm_rel in CORE_AGENT_FILES
        or any(norm_rel.startswith(p) for p in CORE_RULE_PREFIXES)
        or norm_rel.startswith(".agents/skills/")
    )


def _could_contain_framework_files(rel_dir: str) -> bool:
    if rel_dir in {".agents", ".sdd", ".github", "docs", "specs"} or rel_dir.startswith((".agents/agents", ".agents/rules", ".agents/skills")):
        return True
    return any(rel_dir == b or rel_dir.startswith(f"{b}/") for b in (*FRAMEWORK_PATHS, *RETIRED_FRAMEWORK_PATHS) if b != "specs/SDD_FRAMEWORK.md")


def get_all_framework_files(base_dir: pathlib.Path) -> set[str]:
    """Collect all syncable framework-relative paths under `base_dir` safely."""
    base_resolved = _validate_root_dir(base_dir, "Workspace directory")
    managed_lock_paths = load_managed_lock_paths(base_resolved, strict=True)
    files: set[str] = set()
    for root, dirnames, filenames in os.walk(base_resolved, followlinks=False):
        root_path = pathlib.Path(root)
        kept_dirs: list[str] = []
        for dname in sorted(dirnames):
            if dname in IGNORED_WALK_DIRS:
                continue
            dir_full = root_path / dname
            rel_dir = dir_full.relative_to(base_resolved).as_posix()
            if _could_contain_framework_files(rel_dir) and _is_reparse_or_symlink(dir_full):
                raise SyncSecurityError(f"Symlink/reparse point directory not permitted: {rel_dir}")
            if not _is_reparse_or_symlink(dir_full):
                kept_dirs.append(dname)
        dirnames[:] = kept_dirs
        for fname in sorted(filenames):
            full_path = root_path / fname
            rel = full_path.relative_to(base_resolved).as_posix()
            if is_syncable_framework_file(rel, full_path, managed_lock_paths=managed_lock_paths):
                _resolve_safe_member(base_resolved, rel)
                files.add(rel)
    return files


def _load_sync_state(target_root: pathlib.Path) -> dict[str, str]:
    state_path = _resolve_safe_member(target_root, SYNC_STATE_REL_PATH.as_posix())
    if not state_path.exists():
        return {}
    try:
        payload = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SyncConfigError(f"Corrupt sync state file '{state_path}': {exc}") from exc
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise SyncConfigError(f"Invalid sync state schema in '{state_path}'.")
    files = payload.get("files")
    if not isinstance(files, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in files.items()):
        raise SyncConfigError(f"Invalid 'files' mapping in sync state '{state_path}'.")
    return dict(files)


def _prepare_payload(src_file: pathlib.Path, *, sanitize: bool) -> bytes:
    content = src_file.read_bytes()
    return sanitize_payload_bytes(content) if sanitize else content


def _compute_sync_plan(
    direction: str, producer_root: pathlib.Path, consumer_root: pathlib.Path, *, sanitize: bool, dry_run: bool
) -> tuple[SyncPlan, dict[str, bytes], dict[str, str]]:
    src_files = get_all_framework_files(producer_root)
    prior_state = _load_sync_state(consumer_root)
    consumer_managed_lock_paths = load_managed_lock_paths(consumer_root, strict=True)
    added, updated, conflicts, skipped = [], [], [], []
    payloads: dict[str, bytes] = {}
    desired_hashes: dict[str, str] = {}
    for rel in sorted(src_files):
        src_file, dst_file = _resolve_safe_member(producer_root, rel), _resolve_safe_member(consumer_root, rel)
        new_bytes = _prepare_payload(src_file, sanitize=sanitize)
        payloads[rel] = new_bytes
        desired_hashes[rel] = hashlib.sha256(new_bytes).hexdigest()
        if not dst_file.exists():
            added.append(rel)
        elif not dst_file.is_file():
            conflicts.append(rel)
        else:
            dst_bytes = dst_file.read_bytes()
            if dst_bytes == new_bytes:
                skipped.append(rel)
            elif prior_state.get(rel) == hashlib.sha256(dst_bytes).hexdigest() or (
                rel not in prior_state and rel in CORE_AGENT_FILES and matches_legacy_core_agent_hash(rel, dst_bytes)
            ):
                updated.append(rel)
            else:
                conflicts.append(rel)
    removed, prune_conflicts = (
        compute_retired_prune_plan(consumer_root, src_files, prior_state, consumer_managed_lock_paths)
        if direction == "pull" else ([], [])
    )
    if prune_conflicts:
        conflicts = sorted([*conflicts, *prune_conflicts])
    plan = SyncPlan(
        direction=direction, source_root=producer_root, target_root=consumer_root,
        added=tuple(added), updated=tuple(updated), conflicts=tuple(conflicts), skipped=tuple(skipped),
        removed=tuple(removed), prune_conflicts=tuple(prune_conflicts), applied=False, dry_run=dry_run,
    )
    return plan, payloads, desired_hashes


def _print_sync_plan(plan: SyncPlan, *, force: bool) -> None:
    tag, prune_conflict_set = ("[DRY-RUN] " if plan.dry_run else ""), frozenset(plan.prune_conflicts)
    print(f"{tag}Plan ({plan.direction}): {plan.source_root} -> {plan.target_root}")
    for prefix, items in (("  + [ADD]", plan.added), ("  ~ [UPDATE]", plan.updated), ("  - [REMOVE]", plan.removed)):
        for rel in items:
            print(f"{prefix} {rel}")
    for rel in plan.conflicts:
        if rel in prune_conflict_set:
            reason = "forced removal" if force else "retired upstream / local divergence"
        else:
            reason = "forced overwrite" if force else "manual divergence / unexpected diff"
        print(f"  ! [CONFLICT] {rel} ({reason})")
    for rel in plan.skipped[:20]:
        print(f"  = [SKIP] {rel}")
    if len(plan.skipped) > 20:
        print(f"  = [SKIP] ... ({len(plan.skipped) - 20} additional identical file(s))")
    print(f"{tag}Summary: add={len(plan.added)} update={len(plan.updated)} remove={len(plan.removed)} conflict={len(plan.conflicts)} skip={len(plan.skipped)}")


def _execute_sync(
    direction: str, producer_root: pathlib.Path, consumer_root: pathlib.Path,
    *, sanitize: bool, dry_run: bool, force: bool,
) -> SyncPlan:
    producer = _validate_root_dir(producer_root, "Source directory")
    consumer = _validate_root_dir(consumer_root, "Destination directory")
    if producer == consumer:
        raise SyncConfigError(f"Source and destination directories must be distinct: {producer}")
    plan, payloads, desired_hashes = _compute_sync_plan(direction, producer, consumer, sanitize=sanitize, dry_run=dry_run)
    _print_sync_plan(plan, force=force)
    if dry_run:
        return plan
    if plan.conflicts and not force:
        raise SyncConflictError(
            f"Aborted {direction}: destination conflict(s) detected ({', '.join(plan.conflicts)}). "
            "Re-run with --force / --allow-overwrite to overwrite or remove conflicted paths."
        )
    prune_conflict_set = frozenset(plan.prune_conflicts)
    write_targets = sorted(
        [*plan.added, *plan.updated, *(c for c in plan.conflicts if c not in prune_conflict_set)]
        if force else [*plan.added, *plan.updated]
    )
    writes = [(rel, payloads[rel]) for rel in write_targets]
    lock_bytes = build_refreshed_core_lock_bytes(consumer, writes, frozenset(CORE_AGENT_FILES))
    tx_writes = [*writes, (LOCK_REL_PATH.as_posix(), lock_bytes)] if lock_bytes is not None else writes
    removals = sorted([*plan.removed, *(plan.prune_conflicts if force else ())])
    state_bytes = (json.dumps({"schema_version": 1, "direction": direction, "files": desired_hashes}, indent=2, sort_keys=True) + "\n").encode("utf-8")
    existing_state = consumer / SYNC_STATE_REL_PATH
    state_to_write = None if (existing_state.is_file() and existing_state.read_bytes() == state_bytes) else state_bytes
    apply_sync_transaction(consumer, tx_writes, state_to_write, removals)
    print(f"\n[OK] Sincronizacion '{direction}' completada: {len(writes)} fichero(s) aplicados, {len(removals)} fichero(s) retirados.")
    return replace(plan, applied=True, dry_run=False)


def compare_framework(source_root: pathlib.Path, template_root: pathlib.Path | None = None) -> None:
    """Compare syncable framework files between project root and template root."""
    src_dir = _validate_root_dir(source_root, "Source directory")
    tpl_dir = resolve_template_root(template_root, source_root=src_dir)
    src_files, tpl_files = get_all_framework_files(src_dir), get_all_framework_files(tpl_dir)
    identical, modified, only_src, only_tpl = [], [], [], []
    for rel in sorted(src_files | tpl_files):
        f_src, f_tpl = _resolve_safe_member(src_dir, rel), _resolve_safe_member(tpl_dir, rel)
        if f_src.exists() and f_tpl.exists():
            (identical if filecmp.cmp(f_src, f_tpl, shallow=False) else modified).append(rel)
        else:
            (only_src if f_src.exists() else only_tpl).append(rel)
    print("=== ESTADO DE SINCRONIZACION DEL FRAMEWORK SDD ===")
    print(f"Origen (Proyecto Actual): {src_dir}\nDestino (Plantilla SDD) : {tpl_dir}\n")
    for title, items, marker in (("[MODIFICADOS / DIVERGENTES]:", modified, "*"), ("[NUEVOS EN ESTE PROYECTO]:", only_src, "+"), ("[SOLO EN LA PLANTILLA]:", only_tpl, "-")):
        if items:
            print(title, *(f"  {marker} {i}" for i in items), "", sep="\n")
    if not modified and not only_src and not only_tpl:
        print("[OK] Todos los componentes del framework estan 100% sincronizados.\n")
    else:
        print(f"Total: {len(identical)} identicos, {len(modified)} modificados, {len(only_src)} solo en proyecto, {len(only_tpl)} solo en plantilla.\n")


def push_to_template(
    source_root: pathlib.Path, template_root: pathlib.Path | None = None, *, dry_run: bool = False, force: bool = False
) -> SyncPlan:
    """Export sanitized framework files from `source_root` to `template_root`."""
    src_dir = _validate_root_dir(source_root, "Source directory")
    tpl_dir = resolve_template_root(template_root, source_root=src_dir)
    return _execute_sync("push", src_dir, tpl_dir, sanitize=True, dry_run=dry_run, force=force)


def pull_from_template(
    source_root: pathlib.Path, template_root: pathlib.Path | None = None, *, dry_run: bool = False, force: bool = False
) -> SyncPlan:
    """Import framework files from `template_root` into `source_root` safely."""
    proj_dir = _validate_root_dir(source_root, "Project directory")
    tpl_dir = resolve_template_root(template_root, source_root=proj_dir)
    return _execute_sync("pull", tpl_dir, proj_dir, sanitize=False, dry_run=dry_run, force=force)


def _resolve_cli_template(args: argparse.Namespace, current_root: pathlib.Path, explicit: str | None) -> pathlib.Path:
    exp = explicit.strip() if isinstance(explicit, str) and explicit.strip() else None
    tdir = args.template_dir.strip() if isinstance(args.template_dir, str) and args.template_dir.strip() else None
    if exp and tdir and _validate_root_dir(exp, "Explicit template directory") != _validate_root_dir(tdir, "--template-dir"):
        raise SyncConfigError(f"Conflicting template paths supplied: {exp} != {tdir}")
    return resolve_template_root(exp or tdir, source_root=current_root)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for SDD framework synchronization."""
    parser = argparse.ArgumentParser(description="SDD Framework Bi-Directional Synchronizer")
    parser.add_argument("--template-dir", type=str, default=None, help=f"Ruta plantilla SDD (o env {TEMPLATE_DIR_ENV_VAR})")
    parser.add_argument("--dry-run", action="store_true", help="Previsualiza cambios y conflictos sin escribir en disco")
    parser.add_argument("--force", "--allow-overwrite", dest="force", action="store_true", help="Permite sobrescribir conflictos")
    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument("--status", action="store_true", help="Muestra divergencia y estado entre proyecto y plantilla")
    group.add_argument("--push-to-template", nargs="?", const="", default=None, metavar="PATH", help="Exporta mejoras a plantilla")
    group.add_argument("--pull-from-template", nargs="?", const="", default=None, metavar="PATH", help="Incorpora mejoras desde plantilla")
    args = parser.parse_args(argv)
    current_root = pathlib.Path(__file__).resolve().parents[1]
    try:
        if args.push_to_template is not None:
            push_to_template(current_root, _resolve_cli_template(args, current_root, args.push_to_template), dry_run=args.dry_run, force=args.force)
        elif args.pull_from_template is not None:
            pull_from_template(current_root, _resolve_cli_template(args, current_root, args.pull_from_template), dry_run=args.dry_run, force=args.force)
        else:
            compare_framework(current_root, _resolve_cli_template(args, current_root, None))
    except (SddSyncError, OSError) as exc:
        print(f"[ERROR SDD] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
