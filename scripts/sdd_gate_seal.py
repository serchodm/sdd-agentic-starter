#!/usr/bin/env python3
"""
SDD Cryptographic Gate Seal Manager & Verifier (RF-1001).
Computes, embeds, and verifies SHA-256 digests for approved Gate 1..3 specification
artifacts (`01-*`, `02-*`, `03-tasks.md`) to prevent silent post-approval tampering.
"""

from __future__ import annotations

import argparse, hashlib, json, pathlib, re, sys
from typing import Sequence

_REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
for _p in (str(_REPO_ROOT), str(_REPO_ROOT / ".agents" / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from scripts.sdd_git_state import GitRunner, acquire_file_lock, atomic_write_text, sanitize_worktree_id, sync_active_state_md  # noqa: E402
from sdd_immutable_feature_guard import resolve_repo_relative_path  # noqa: E402
from sdd_stack_gate_guard import is_link_or_junction  # noqa: E402


def _load_gate_digest():
    """Lazy-load sdd_gate_digest to avoid circular imports with sdd_healthcheck."""
    try: from scripts import sdd_gate_digest
    except ImportError: import sdd_gate_digest
    return sdd_gate_digest


def _load_micro_change():
    try: from scripts import sdd_micro_change
    except ImportError: import sdd_micro_change
    return sdd_micro_change

_ALLOWED_SPEC_BUCKETS = ("specs/features", "specs/changes", "specs/bugs", ".sdd/framework/work-items")
_PROMOTABLE_STATUSES = (None, "", "IDLE", "PENDING_APPROVAL")
_SEAL_LINE_RE = re.compile(r"^\s*<!--\s*sdd:gate-seal\b.*?-->\s*$", re.IGNORECASE)
_SEAL_ANY_TAG_RE = re.compile(r"<!--\s*sdd:gate-seal\b.*?-->", re.IGNORECASE | re.DOTALL)
_SEAL_VALID_TAG_RE = re.compile(
    r"^\s*<!--\s*sdd:gate-seal(?:\s+gate=(\d+|micro))?\s+sha256[=:](?:sha256:)?([0-9a-fA-F]{64})\s*-->\s*$",
    re.IGNORECASE,
)
_SHA256_PREFIX_RE = re.compile(r"^sha256:[0-9a-f]{64}$", re.IGNORECASE)
_SHA256_RAW_RE = re.compile(r"^[0-9a-f]{64}$", re.IGNORECASE)
_BROWNFIELD_ORIGIN_RE = re.compile(
    r"^(?:[-*]\s+)?(?:\*\*)?(?:Origin|Origen)(?:\*\*)?\s*:\s*`?brownfield-mined`?\s*$",
    re.IGNORECASE | re.MULTILINE,
)


def compute_gate_doc_sha256(text: str) -> str:
    """Compute canonical SHA-256 digest (`sha256:<64hex>`) excluding inline gate-seal tags."""
    cleaned = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    lines = [line for line in cleaned.split("\n") if not _SEAL_LINE_RE.match(line)]
    normalized = "\n".join(lines).rstrip() + "\n"
    return "sha256:" + hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _strip_fences_and_inline_code(text: str) -> str:
    out_lines, in_fence, fence_char, fence_len = [], False, "", 0
    for line in text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if in_fence:
            if re.match(rf"^[ \t]*{re.escape(fence_char)}{{{fence_len},}}[ \t]*$", line):
                in_fence = False
            continue
        m = re.match(r"^[ \t]*(`{3,}|~{3,})", line)
        if m:
            in_fence, fence_char, fence_len = True, m.group(1)[0], len(m.group(1))
            continue
        out_lines.append(re.sub(r"`+[^`\n]*`+", "", line))
    return "\n".join(out_lines)


def extract_inline_gate_seal(text: str, gate_num: int | str | None = None) -> str | None:
    """Extract `sha256:<64hex>` from inline `<!-- sdd:gate-seal ... -->`, or `'INVALID'` if malformed."""
    norm = _strip_fences_and_inline_code(text)
    raw_tags, seal_lines = _SEAL_ANY_TAG_RE.findall(norm), [ln for ln in norm.split("\n") if re.search(r"<!--\s*sdd:gate-seal\b", ln, re.I)]
    if not raw_tags and not seal_lines: return None
    if len(raw_tags) != len(seal_lines): return "INVALID"
    found, want = None, (str(gate_num).lower() if gate_num is not None else None)
    for line in seal_lines:
        if not (match := _SEAL_VALID_TAG_RE.match(line)): return "INVALID"
        tag_gate, hex_digest = match.group(1), match.group(2).lower()
        if (want == "micro" and (tag_gate is None or tag_gate.lower() != "micro")) or (want is not None and tag_gate is not None and tag_gate.lower() != want):
            return "INVALID"
        candidate = f"sha256:{hex_digest}"
        if found is not None and found != candidate: return "INVALID"
        found = candidate
    return found


def _find_spec_doc(spec_dir: pathlib.Path, preferred_names: tuple[str, ...], glob_pattern: str | None = None) -> pathlib.Path | None:
    for name in preferred_names:
        if (spec_dir / name).exists(): return spec_dir / name
    return next(iter(sorted(p for p in spec_dir.glob(glob_pattern) if p.exists())), None) if glob_pattern else None


def find_work_item_gate_files(spec_dir: pathlib.Path) -> dict[int, pathlib.Path | None]:
    """Return mapping of Gate 1, 2, 3 numbers to their resolved markdown artifact paths."""
    return {1: _find_spec_doc(spec_dir, ("01-spec.md", "01-bug-report.md"), "01-*.md"), 2: _find_spec_doc(spec_dir, ("02-tech-spec.md", "02-fix-spec.md"), "02-*.md"), 3: _find_spec_doc(spec_dir, ("03-tasks.md",))}


def _resolve_spec_dir(repo_root: pathlib.Path, state: dict) -> tuple[pathlib.Path | None, str]:
    raw_id = str(state.get("active_work_item_id") or "").strip()
    spec_dir_raw = state.get("spec_dir")
    mc = _load_micro_change()
    if mc.is_micro_work_item_id(raw_id) or (
        isinstance(spec_dir_raw, str) and spec_dir_raw.strip().replace("\\", "/").lstrip("/").lower().startswith("specs/micro/")
    ):
        try:
            return mc.resolve_micro_spec_file(repo_root, raw_id, spec_dir_raw.strip() if isinstance(spec_dir_raw, str) and spec_dir_raw.strip() else None)
        except ValueError as exc:
            return None, f"SDD Gate Cryptographic Seal Violation: {exc}"
    if isinstance(spec_dir_raw, str) and spec_dir_raw.strip():
        try:
            rel_spec = resolve_repo_relative_path(spec_dir_raw.strip(), repo_root)
        except ValueError as exc:
            return None, f"SDD Gate Cryptographic Seal Violation: Unsafe spec_dir '{spec_dir_raw}': {exc}"
        spec_dir = repo_root / rel_spec
        if is_link_or_junction(spec_dir) or not spec_dir.is_dir():
            return None, f"SDD Gate Cryptographic Seal Violation: spec_dir '{rel_spec}' is not a valid directory."
        return spec_dir, rel_spec

    raw_id = str(state.get("active_work_item_id") or "").strip()
    canonical_match = re.match(r"^((?:FEAT|CR|BUG|HOTFIX|FWK)-\d{3,4})", raw_id, re.IGNORECASE)
    if not canonical_match:
        return None, "SDD Gate Cryptographic Seal Violation: Cannot resolve spec_dir without active_work_item_id."
    canonical_id = canonical_match.group(1).upper()
    id_folder_re = re.compile(rf"^{re.escape(canonical_id)}(?:-|$)", re.IGNORECASE)
    for bucket in _ALLOWED_SPEC_BUCKETS:
        bucket_path = repo_root / bucket
        if bucket_path.is_dir() and not is_link_or_junction(bucket_path):
            for entry in sorted(bucket_path.iterdir()):
                if entry.is_dir() and not is_link_or_junction(entry) and id_folder_re.match(entry.name):
                    return entry, entry.relative_to(repo_root).as_posix()
    return None, f"SDD Gate Cryptographic Seal Violation: Could not locate spec_dir for '{canonical_id}'."


def _normalize_seal_value(raw_val: object) -> str | None:
    if not isinstance(raw_val, str) or not raw_val.strip():
        return None
    val = raw_val.strip().lower()
    if _SHA256_RAW_RE.match(val):
        return f"sha256:{val}"
    return val if _SHA256_PREFIX_RE.match(val) else "INVALID"


def is_brownfield_mined_baseline(spec_dir: pathlib.Path) -> bool:
    """Return True if `01-spec.md` is a regular file declaring `Origin: brownfield-mined`."""
    spec_doc = spec_dir / "01-spec.md"
    if is_link_or_junction(spec_dir) or not spec_dir.is_dir() or is_link_or_junction(spec_doc) or not spec_doc.is_file():
        return False
    try:
        cleaned = _load_gate_digest().sanitize_markdown_normative(spec_doc.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return False
    return bool(_BROWNFIELD_ORIGIN_RE.search(cleaned))


def validate_brownfield_baseline_docs(spec_dir: pathlib.Path, rel_dir: str) -> list[str]:
    """Validate brownfield-mined baseline (`01-spec.md` and `02-tech-spec.md`) with Gate 1 & Gate 2 sign-offs."""
    if is_link_or_junction(spec_dir) or not spec_dir.is_dir():
        return [f"[SDD Brownfield Baseline] '{rel_dir}' is missing or a symlink/junction."]
    errors: list[str] = []
    for gate_num, fname in ((1, "01-spec.md"), (2, "02-tech-spec.md")):
        try:
            _validate_approved_gate_doc(spec_dir / fname, gate_num)
        except (ValueError, OSError, UnicodeDecodeError) as exc:
            errors.append(f"[SDD Brownfield Baseline] '{rel_dir}': {exc}")
    return errors


def _resolve_target_gates(
    spec_dir: pathlib.Path, state: dict, gate_seals: dict, gate_files: dict[int, pathlib.Path | None]
) -> tuple[int, ...]:
    has_g3 = gate_seals.get("3") is not None or gate_seals.get(3) is not None or state.get("gate_3_sha256") is not None
    tasks = spec_dir / "03-tasks.md"
    if is_brownfield_mined_baseline(spec_dir) and gate_files.get(3) is None and not is_link_or_junction(tasks) and not tasks.exists() and not has_g3:
        return (1, 2)
    return (1, 2, 3)


def verify_work_item_gate_seals(
    repo_root: pathlib.Path, state: dict | None = None, spec_dir: pathlib.Path | None = None, *, require_seals: bool = False,
) -> tuple[bool, str]:
    """Verify Gate 1..3 (or Micro-Gate) SHA-256 seals against state and/or inline markers in fail-closed mode."""
    try: repo_root = _load_gate_digest().resolve_safe_repo_root(repo_root, _REPO_ROOT)
    except ValueError as exc: return False, f"SDD Gate Cryptographic Seal Violation: {exc}"
    if state is None:
        agents_dir, state_file = repo_root / ".agents", repo_root / ".agents" / "active_work_item.json"
        if is_link_or_junction(agents_dir) or is_link_or_junction(state_file) or not state_file.is_file():
            return False, "SDD Gate Cryptographic Seal Violation: Missing or invalid .agents/active_work_item.json."
        try: loaded = json.loads(state_file.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            return False, f"SDD Gate Cryptographic Seal Violation: Cannot parse .agents/active_work_item.json ({exc})."
        if not isinstance(loaded, dict): return False, "SDD Gate Cryptographic Seal Violation: .agents/active_work_item.json must be a JSON object."
        state = loaded

    if spec_dir is None:
        spec_dir, err_msg = _resolve_spec_dir(repo_root, state)
        if spec_dir is None: return False, err_msg
    elif is_link_or_junction(spec_dir) or not (spec_dir.is_dir() or spec_dir.is_file()):
        return False, f"SDD Gate Cryptographic Seal Violation: Invalid spec_dir '{spec_dir}'."
    if spec_dir.is_file():
        try: rel_micro = resolve_repo_relative_path(str(spec_dir), repo_root)
        except ValueError as exc: return False, f"SDD Gate Cryptographic Seal Violation: {exc}"
        if not re.match(r"^specs/micro/(MICRO-\d{3,4})(?:-[A-Za-z0-9._-]+)?\.md$", rel_micro, re.I):
            return False, f"SDD Gate Cryptographic Seal Violation: Invalid micro spec '{rel_micro}'."

    gate_seals_raw = state.get("gate_seals")
    if gate_seals_raw is not None and not isinstance(gate_seals_raw, dict):
        return False, "SDD Gate Cryptographic Seal Violation: 'gate_seals' in active_work_item.json must be a JSON object."
    gate_seals: dict = gate_seals_raw if isinstance(gate_seals_raw, dict) else {}
    if spec_dir.is_file():
        try: raw_text = spec_dir.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc: return False, f"SDD Gate Cryptographic Seal Violation: Cannot read '{spec_dir.name}' ({exc})."
        if not _load_micro_change().is_micro_gate_signed_off(_load_gate_digest().sanitize_markdown_normative(raw_text)):
            return False, f"SDD Gate Cryptographic Seal Violation: '{spec_dir.name}' lacks a valid '[x] Micro-Gate Approved' sign-off marker."
        if (inline_seal := extract_inline_gate_seal(raw_text, "micro")) == "INVALID":
            return False, f"SDD Gate Cryptographic Seal Violation: Malformed inline sdd:gate-seal in '{spec_dir.name}'."
        state_seal = _normalize_seal_value(gate_seals["micro"]) if "micro" in gate_seals and gate_seals["micro"] is not None else None
        if state_seal == "INVALID":
            return False, f"SDD Gate Cryptographic Seal Violation: Invalid SHA-256 seal format for Micro-Gate ('{spec_dir.name}')."
        if state_seal and inline_seal and state_seal.lower() != inline_seal.lower():
            return False, f"SDD Gate Cryptographic Seal Violation: Micro-Gate state seal and inline seal mismatch for '{spec_dir.name}'."
        if (expected := state_seal or inline_seal) is None:
            return False, f"SDD Gate Cryptographic Seal Violation: Missing SHA-256 seal for Micro-Gate ('{spec_dir.name}'). Run 'sdd approve-gate' to seal."
        if (actual := compute_gate_doc_sha256(raw_text)).lower() != expected.lower():
            return False, f"SDD Gate Cryptographic Seal Violation: Micro-Gate artifact '{spec_dir.name}' was modified after approval (expected {expected.lower()}, got {actual.lower()}). Re-approve with 'sdd approve-gate'."
        return True, "OK"

    has_state_seals = bool(gate_seals) or any(state.get(f"gate_{g}_sha256") is not None for g in (1, 2, 3))
    must_enforce = bool(require_seals or state.get("enforce_gate_seals") is True or has_state_seals)

    gate_files = find_work_item_gate_files(spec_dir)
    target_gates = _resolve_target_gates(spec_dir, state, gate_seals, gate_files)
    if target_gates == (1, 2) and (errs := validate_brownfield_baseline_docs(spec_dir, spec_dir.name)):
        return False, f"SDD Gate Cryptographic Seal Violation: {errs[0]}"
    for g in target_gates:
        doc_path = gate_files.get(g)
        if doc_path is None or is_link_or_junction(doc_path) or not doc_path.is_file():
            return False, f"SDD Gate Cryptographic Seal Violation: Missing Gate {g} artifact in '{spec_dir.name}'."
        try:
            raw_text = doc_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            return False, f"SDD Gate Cryptographic Seal Violation: Cannot read '{doc_path.name}' ({exc})."

        inline_seal = extract_inline_gate_seal(raw_text, g)
        if inline_seal == "INVALID":
            return False, f"SDD Gate Cryptographic Seal Violation: Malformed inline sdd:gate-seal in '{doc_path.name}'."

        raw_state_entry = gate_seals.get(str(g)) if str(g) in gate_seals else gate_seals.get(g, state.get(f"gate_{g}_sha256"))
        state_seal = _normalize_seal_value(raw_state_entry) if raw_state_entry is not None else None
        if state_seal == "INVALID":
            return False, f"SDD Gate Cryptographic Seal Violation: Invalid SHA-256 seal format for Gate {g} ('{doc_path.name}')."
        if state_seal and inline_seal and state_seal.lower() != inline_seal.lower():
            return False, f"SDD Gate Cryptographic Seal Violation: Gate {g} state seal and inline seal mismatch for '{doc_path.name}'."

        expected = state_seal or inline_seal
        if expected is None:
            if must_enforce:
                return False, f"SDD Gate Cryptographic Seal Violation: Missing SHA-256 seal for Gate {g} ('{doc_path.name}'). Run 'sdd approve-gate' to seal approved gates."
            continue

        actual = compute_gate_doc_sha256(raw_text)
        if actual.lower() != expected.lower():
            return False, f"SDD Gate Cryptographic Seal Violation: Gate {g} artifact '{doc_path.name}' was modified after approval (expected {expected.lower()}, got {actual.lower()}). Re-approve with 'sdd approve-gate'."
    return True, "OK"


def _validate_approved_gate_doc(doc_path: pathlib.Path, gate_num: int) -> str:
    if is_link_or_junction(doc_path) or not doc_path.is_file():
        raise ValueError(f"Gate {gate_num} file '{doc_path}' is missing or a symlink/junction.")
    gd = _load_gate_digest()
    raw_text = doc_path.read_text(encoding="utf-8")
    cleaned = gd.sanitize_markdown_normative(raw_text)
    if not gd.is_gate_signed_off(cleaned, gate_num):
        raise ValueError(f"'{doc_path.name}' lacks a valid '[x] Gate {gate_num} Approved' sign-off marker.")
    marker_re = re.compile(rf"\[[xX]\]\s*(?:\*\*)?Gate\s+{gate_num}\s+Approved(?:\*\*)?", re.IGNORECASE)
    body_only = re.sub(rf"^.*{marker_re.pattern}.*$", "", cleaned, flags=re.MULTILINE)
    meaningful = re.sub(r"[\s#*\-_`>:|.\[\]()]+", "", body_only)
    if len(cleaned.strip()) < 20 or len(meaningful) < 8:
        raise ValueError(f"'{doc_path.name}' lacks substantive specification content.")
    return raw_text


def _apply_micro_seal_state_updates(payload: dict, new_seals: dict[str, str]) -> bool:
    payload["gate_seals"], payload["enforce_gate_seals"] = dict(new_seals), True
    payload["micro_gate_approved"], payload["approved_by_human"] = True, True
    if payload.get("status") in _PROMOTABLE_STATUSES:
        payload["status"] = "IN_PROGRESS"
    if isinstance(git_map := payload.get("git"), dict) and git_map.get("status") in _PROMOTABLE_STATUSES:
        git_map["status"] = "IN_PROGRESS"
    return True


def _apply_seal_state_updates(payload: dict, new_seals: dict[str, str], target_gates: Sequence[int], *, force_triad: bool | None = None) -> bool:
    payload["gate_seals"], payload["enforce_gate_seals"], gates_map = dict(new_seals), True, payload.get("gates")
    for g in target_gates:
        payload[f"gate_{g}_approved"] = True
        if isinstance(gates_map, dict):
            gates_map[str(g)] = True
    seals_ok = all(_normalize_seal_value(new_seals.get(str(g))) not in (None, "INVALID") and payload.get(f"gate_{g}_approved") is True for g in (1, 2, 3))
    gates_ok = not isinstance(gates_map, dict) or all(gates_map.get(str(g)) is True for g in (1, 2, 3))
    triad_complete = (seals_ok and gates_ok) if force_triad is None else force_triad
    if triad_complete:
        payload["approved_by_human"] = True
        if payload.get("status") in _PROMOTABLE_STATUSES:
            payload["status"] = "IN_PROGRESS"
        if isinstance(git_map := payload.get("git"), dict) and git_map.get("status") in _PROMOTABLE_STATUSES:
            git_map["status"] = "IN_PROGRESS"
    return triad_complete


def _sync_approved_markdown(
    agents_dir: pathlib.Path, repo_root: pathlib.Path, common_root: pathlib.Path, *,
    is_wt: bool, active_id: str, branch_str: str, status_str: str, rel_spec: str,
) -> None:
    md_file = agents_dir / "ACTIVE_STATE.md"
    if is_link_or_junction(md_file) or is_link_or_junction(agents_dir / ".active_state_md.lock"):
        raise ValueError(".agents/ACTIVE_STATE.md (or its lock) cannot be a symlink or junction.")
    c_agents = common_root / ".agents"
    if is_wt and any(is_link_or_junction(p) for p in (c_agents, c_agents / "ACTIVE_STATE.md", c_agents / ".active_state_md.lock")):
        raise ValueError("Common root .agents/ACTIVE_STATE.md (or its lock) cannot be a symlink or junction.")
    if not md_file.is_file():
        return
    try:
        sync_active_state_md(active_id, branch_str, status_str, wt_path=repo_root if is_wt else None, root_dir=common_root if is_wt else repo_root, spec_dir=rel_spec)
    except (OSError, ValueError, RuntimeError):
        with acquire_file_lock(agents_dir / ".active_state_md.lock"):
            if is_link_or_junction(md_file):
                raise ValueError(".agents/ACTIVE_STATE.md cannot be a symlink or junction.") from None
            updated = re.sub(r"^(- \*\*Current Gate:\*\*).*$", lambda m: f"{m.group(1)} `{status_str}`", md_file.read_text(encoding="utf-8"), flags=re.MULTILINE)
            atomic_write_text(md_file, updated)


def seal_work_item_gates(
    repo_root: pathlib.Path, work_item_id: str | None = None, *, gates: Sequence[int] = (1, 2, 3),
    embed_inline: bool = False, strict_dual_layer: bool = False,
) -> dict[str, str]:
    """Compute and persist SHA-256 seals and approval flags for Gates 1..3 in active_work_item.json."""
    gd = _load_gate_digest()
    repo_root = gd.resolve_safe_repo_root(repo_root, _REPO_ROOT)
    agents_dir, state_file = repo_root / ".agents", repo_root / ".agents" / "active_work_item.json"
    if is_link_or_junction(agents_dir):
        raise ValueError(".agents directory cannot be a symlink or junction.")
    if is_link_or_junction(state_file) or not state_file.is_file():
        raise ValueError("Missing or invalid .agents/active_work_item.json.")

    with acquire_file_lock(agents_dir / ".state.lock"):
        if is_link_or_junction(agents_dir) or is_link_or_junction(state_file) or not state_file.is_file():
            raise ValueError("Missing or invalid .agents/active_work_item.json.")
        state = json.loads(state_file.read_text(encoding="utf-8"))
        if not isinstance(state, dict):
            raise ValueError(".agents/active_work_item.json root must be a JSON object.")
        active_id = str(state.get("active_work_item_id") or "").strip()
        if work_item_id and not active_id.upper().startswith(work_item_id.strip().upper()):
            raise ValueError(f"Requested work_item_id '{work_item_id}' does not match active '{active_id}'.")
        spec_dir, rel_spec = _resolve_spec_dir(repo_root, state)
        if spec_dir is None:
            raise ValueError(rel_spec)
        is_micro = spec_dir.is_file()
        if is_micro:
            mc = _load_micro_change()
            m_id = re.match(r"^(MICRO-\d{3,4})", spec_dir.stem, re.I)
            if not m_id or mc.is_micro_done_in_backlog(repo_root, m_id.group(1).upper(), fail_if_missing=True):
                raise ValueError(f"SDD Immutability Lock: '{spec_dir.stem}' is already marked 'Done' in specs/BACKLOG.md.")
            raw_text = spec_dir.read_text(encoding="utf-8")
            if not mc.is_micro_gate_signed_off(gd.sanitize_markdown_normative(raw_text)):
                raise ValueError(f"'{spec_dir.name}' lacks a valid '[x] Micro-Gate Approved' sign-off marker.")
            digest_report = gd.build_gate_digest(repo_root, active_id or spec_dir.stem, gates=(1, 2, 3), strict_dual_layer=strict_dual_layer, _spec_dir=(spec_dir, rel_spec), _state=state)
            gd.assert_no_digest_blockers(digest_report, gates=(1, 2, 3), ignore_codes=("TAMPERED_GATE_SEAL",))
            digest = compute_gate_doc_sha256(raw_text)
            new_seals, target_gates = {"micro": digest}, (1, 2, 3)
            prev_in = extract_inline_gate_seal(raw_text, "micro")
            if embed_inline or (prev_in not in (None, "INVALID") and prev_in.lower() != digest.lower()):
                kept = [ln for ln in raw_text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n") if not _SEAL_LINE_RE.match(ln)]
                spec_dir.write_text("\n".join(kept).rstrip() + f"\n\n<!-- sdd:gate-seal gate=micro sha256={digest.split(':', 1)[1]} -->\n", encoding="utf-8")
            triad_complete = _apply_micro_seal_state_updates(state, new_seals)
            atomic_write_text(state_file, json.dumps(state, indent=2, ensure_ascii=False) + "\n")
        else:
            gate_files, existing_raw = find_work_item_gate_files(spec_dir), state.get("gate_seals")
            if existing_raw is not None and not isinstance(existing_raw, dict):
                raise ValueError("'gate_seals' in active_work_item.json must be a JSON object.")
            existing_seals = existing_raw if isinstance(existing_raw, dict) else {}
            new_seals = {str(k): str(v) for k, v in existing_seals.items() if v is not None}
            req_gates = tuple(gates)
            target_gates = _resolve_target_gates(spec_dir, state, existing_seals, gate_files) if req_gates == (1, 2, 3) else req_gates
            if req_gates == (1, 2, 3) and target_gates == (1, 2) and (errs := validate_brownfield_baseline_docs(spec_dir, spec_dir.name)):
                raise ValueError(errs[0])
            inline_updates: list[tuple[pathlib.Path, str]] = []
            for g in target_gates:
                if (doc_path := gate_files.get(g)) is None:
                    raise ValueError(f"Missing Gate {g} artifact in '{spec_dir}'.")
                raw_text = _validate_approved_gate_doc(doc_path, g)
                digest = compute_gate_doc_sha256(raw_text)
                new_seals[str(g)] = digest
                prev_inline = extract_inline_gate_seal(raw_text, g)
                if embed_inline or (prev_inline not in (None, "INVALID") and prev_inline.lower() != digest.lower()):
                    kept = [line for line in raw_text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n") if not _SEAL_LINE_RE.match(line)]
                    inline_updates.append((doc_path, "\n".join(kept).rstrip() + f"\n\n<!-- sdd:gate-seal gate={g} sha256={digest.split(':', 1)[1]} -->\n"))
            digest_report = gd.build_gate_digest(repo_root, active_id or None, gates=target_gates, strict_dual_layer=strict_dual_layer, _spec_dir=(spec_dir, rel_spec), _state=state)
            gd.assert_no_digest_blockers(digest_report, gates=target_gates, ignore_codes=("TAMPERED_GATE_SEAL",))
            for doc_path, updated_doc in inline_updates:
                doc_path.write_text(updated_doc, encoding="utf-8")
            triad_complete = _apply_seal_state_updates(state, new_seals, target_gates)
            atomic_write_text(state_file, json.dumps(state, indent=2, ensure_ascii=False) + "\n")

    is_wt, common_root = False, repo_root
    try:
        if (is_wt := GitRunner.is_linked_worktree(repo_root)):
            common_root = GitRunner.get_common_repo_root(repo_root)
    except (OSError, RuntimeError, ValueError):
        is_wt, common_root = False, repo_root
    if is_wt:
        c_agents = common_root / ".agents"
        wt_reg = c_agents / "worktree_states" / f"{sanitize_worktree_id(repo_root.name)}.json"
        if any(is_link_or_junction(p) for p in (c_agents, wt_reg.parent, wt_reg)):
            raise ValueError("Worktree state registry path cannot be a symlink or junction.")
        if wt_reg.is_file():
            with acquire_file_lock(wt_reg.parent / ".state.lock"):
                if is_link_or_junction(wt_reg):
                    raise ValueError("Worktree state registry file cannot be a symlink or junction.")
                if wt_reg.is_file():
                    if not isinstance(wt_state := json.loads(wt_reg.read_text(encoding="utf-8")), dict):
                        raise ValueError(f"Worktree state '{wt_reg.name}' root must be a JSON object.")
                    if is_micro:
                        _apply_micro_seal_state_updates(wt_state, new_seals)
                    else:
                        _apply_seal_state_updates(wt_state, new_seals, (1, 2, 3) if triad_complete else target_gates, force_triad=triad_complete)
                    atomic_write_text(wt_reg, json.dumps(wt_state, indent=2, ensure_ascii=False) + "\n")

    if triad_complete:
        git_meta = state.get("git")
        branch_str = str(state.get("branch") or (git_meta.get("branch_name") if isinstance(git_meta, dict) else "") or "")
        _sync_approved_markdown(
            agents_dir, repo_root, common_root, is_wt=is_wt, active_id=active_id,
            branch_str=branch_str, status_str=str(state.get("status") or "IN_PROGRESS"), rel_spec=rel_spec,
        )
    return new_seals


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SDD Cryptographic SHA-256 Gate Seal Tool (RF-1001)")
    parser.add_argument("--repo-root", type=pathlib.Path, default=_REPO_ROOT, help="Repository root path.")
    parser.add_argument("--work-item", type=str, default=None, help="Optional work item ID assertion.")
    parser.add_argument("--approve", action="store_true", help="Compute and seal approved Gates 1..3.")
    parser.add_argument("--embed-inline", action="store_true", help="Also embed inline HTML gate-seal comments.")
    parser.add_argument("--verify", action="store_true", help="Verify cryptographic seals for Gates 1..3.")
    parser.add_argument("--no-digest", action="store_true", help="Suppress Decision Digest output (blockers remain enforced).")
    parser.add_argument("--strict-dual-layer", action="store_true", help="Escalate missing Gate 1 §0/En Sencillo to BLOCKER.")
    parser.add_argument("--digest-format", choices=("text", "markdown", "json"), default="text", help="Decision Digest format.")
    args = parser.parse_args(argv)
    gd = _load_gate_digest()
    try:
        repo_root = gd.resolve_safe_repo_root(args.repo_root, _REPO_ROOT)
    except ValueError as exc:
        print(f"[ERROR] {exc}")
        return 1

    if args.verify and not args.approve:
        ok, msg = verify_work_item_gate_seals(repo_root, require_seals=True)
        print(f"[OK] {msg}" if ok else f"[ERROR] {msg}")
        return 0 if ok else 1

    try:
        seals = seal_work_item_gates(
            repo_root, work_item_id=args.work_item, embed_inline=args.embed_inline, strict_dual_layer=args.strict_dual_layer
        )
        if args.verify:
            ok, msg = verify_work_item_gate_seals(repo_root, require_seals=True)
            if not ok:
                print(f"[ERROR] {msg}")
                return 1
        if not args.no_digest:
            post_report = gd.build_gate_digest(repo_root, None, strict_dual_layer=args.strict_dual_layer)
            if args.digest_format == "json":
                print(json.dumps({**post_report.to_dict(), "sealed_gates": seals}, indent=2, ensure_ascii=False))
                return 0
            print(gd.render_gate_digest(post_report, args.digest_format), end="")
        print(f"[OK] Sealed gates for active work item: {json.dumps(seals)}")
        return 0
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"[ERROR] {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
