#!/usr/bin/env python3
"""Risk-based lightweight Micro-Change (`/micro-change`, `MICRO-XXX`) engine (FWK-023 / RFC-013)."""
from __future__ import annotations
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
import difflib, json, pathlib, re, subprocess, sys
from pathlib import PurePosixPath, PureWindowsPath
from typing import TYPE_CHECKING, Literal
_REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [p for p in (str(_REPO_ROOT), str(_REPO_ROOT / "scripts"), str(_REPO_ROOT / ".agents" / "scripts")) if p not in sys.path]
if TYPE_CHECKING:
    from scripts.sdd_gate_digest import AmbiguityDigestItem, GateDigestReport, RequirementDigestItem
    from scripts.sdd_ownership import OwnershipMapConfig
from sdd_immutable_feature_guard import get_done_work_items, resolve_repo_relative_path  # noqa: E402
from sdd_stack_gate_guard import check_stack_gate, is_link_or_junction  # noqa: E402
from scripts.sdd_dag import _paths_overlap  # noqa: E402
from scripts.sdd_git_state import load_git_governance  # noqa: E402
from scripts.sdd_ownership import OwnershipError, detect_zone_overlaps, parse_ownership_map, resolve_path_zone  # noqa: E402
from scripts.sdd_pack_registry import StackConfigError, parse_yaml_subset  # noqa: E402
from scripts.sdd_stack_parser import _strip_html_comments_line  # noqa: E402
MICRO_MAX_FILES, MICRO_MAX_DIFF_LINES, MICRO_MIN_REQS, MICRO_MAX_REQS, MAX_SOURCE_LINES = 3, 80, 1, 3, 800
_CODE_EXTENSIONS, _CANCELLED = frozenset({".py", ".ts", ".tsx", ".js", ".jsx", ".glsl", ".sql"}), frozenset({"cancelled", "canceled", "rejected"})
SENSITIVE_MICRO_TOKENS: frozenset[str] = frozenset({"auth", "authn", "authz", "webauthn", "security", "crypto", "jwt", "oauth", "billing", "payment", "payments", "secret", "secrets"})
FORBIDDEN_MICRO_PREFIXES: tuple[str, ...] = (".agents", ".sdd", "scripts", ".githooks", ".github", "specs", "ddbb", "migrations", "alembic")
FORBIDDEN_MICRO_BASENAMES, FORBIDDEN_MICRO_SEGMENTS = frozenset({"pyproject.toml", "schema.prisma"}), frozenset({"migrations", "alembic", "ddbb"})
_TRIVIAL_PH = frozenset({"", "...", "..", "tbd", "todo", "fixme", "wip", "pending", "pendiente", "placeholder", "-", "—", "n/a", "na"})
_MICRO_ID_RE, _MICRO_FILE_NAME_RE = re.compile(r"^(MICRO-\d{3,4})(?:-[A-Za-z0-9._-]+)?$", re.I), re.compile(r"^(MICRO-\d{3,4})(?:-[A-Za-z0-9._-]+)?\.md$", re.I)
_MICRO_SPEC_REL_RE, _OPEN_FENCE_RE, _MICRO_YAML_INFO_RE = re.compile(r"^specs/micro/(MICRO-\d{3,4})(?:-[A-Za-z0-9._-]+)?\.md$", re.I), re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$"), re.compile(r"^yaml[ \t]+sdd:micro-change$", re.I)
_ANGLE_PH_RE, _BRACKET_PH_RE = re.compile(r"<(?![=\s]|https?://)[^<>\n]{1,160}>"), re.compile(r"(?<![A-Za-z0-9_])\[(?![xX ]\])(?!(?:RF|REQ|RN|CA|AMB|SRC|BUG|FEAT|CR|FWK|MICRO)-\d+\])(?:\.{2,}|[A-Za-zÁÉÍÓÚáéíóúñÑ¿¡<][^\[\]\n]{1,200})\](?!\()")
_SIGN_A_RE = re.compile(r"^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?Micro-Gate[ \t]+Approved(?:\*\*)?\b", re.I)
_SIGN_B_RE = re.compile(r"^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?(?:\*\*)?(?:Micro-Gate[ \t]+Sign-off|Sign-off(?:[ \t]+Micro-Gate)?|Estado|Status|Aprobaci[oó]n[^*:\n]*)(?:[ \t]*:[ \t]*\*\*|\*\*[ \t]*:|[ \t]*:)[ \t]*(?:`\[[xX]\][ \t]*(?:\*\*)?Micro-Gate[ \t]+Approved(?:\*\*)?[^`\n]*`[ \t]*$|(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?Micro-Gate[ \t]+Approved(?:\*\*)?\b)", re.I)
_APP_SRC_PREFIX_RE, _LOCK_PATH_RE, _WT_STATE_JSON_RE = re.compile(r"^(src|backend|frontend|DDBB|app|lib|api|web|services|packages|cmd|internal)(/|$)", re.I), re.compile(r"^\.agents/(?:worktree_states/)?[^/]*\.lock$", re.I), re.compile(r"^\.agents/worktree_states/[^/]+\.json$", re.I)
_BULLET_AF_RE = re.compile(r"^[ \t]*[-*+][ \t]+(?:\*\*|\*)?ALLOWED_FILES(?:\*\*|\*)?[ \t]*:[ \t]*(.*)$", re.I)
_BULLET_DOD_RE = re.compile(r"^[ \t]*[-*+][ \t]+(?:\*\*|\*)?(?:Comando[ \t]+de[ \t]+verificaci[oó]n[ \t]+DoD|DoD|dod_command)(?:\*\*|\*)?[ \t]*:[ \t]*(.+)$", re.I)
def _load_gate_digest(): from scripts import sdd_gate_digest; return sdd_gate_digest
def _load_gate_seal(): from scripts import sdd_gate_seal; return sdd_gate_seal
def _load_sdd_ci(): from scripts import sdd_ci; return sdd_ci
def _load_healthcheck(): import sdd_healthcheck; return sdd_healthcheck
class MicroChangeError(ValueError): """Fail-closed error raised on invalid MICRO-XXX path, schema, seal, critical zone, or diff budget."""
@dataclass(frozen=True)
class MicroChangeSpec:
    micro_id: str; full_id: str; rel_path: str; signed_off: bool; has_section_zero: bool; has_plain_column: bool; objective: str
    action_points: tuple[str, ...]; untouched_limits: tuple[str, ...]; requirements: tuple[RequirementDigestItem, ...]
    ambiguities: tuple[AmbiguityDigestItem, ...]; open_ambiguities: tuple[str, ...]; bdd_scenarios_count: int
    visual_gate_status: Literal["APPROVED", "NA", "PENDING", "NOT_REQUIRED"]; detected_screens: tuple[str, ...]
    raw_allowed_files: tuple[str, ...]; allowed_files: tuple[str, ...]; dod_command: str; parse_errors: tuple[str, ...]
@dataclass(frozen=True)
class MicroFileDiffStat:
    path: str; insertions: int; deletions: int
    @property
    def total_lines(self) -> int: return self.insertions + self.deletions
@dataclass(frozen=True)
class MicroDiffAudit:
    base_ref: str | None; payload_files: tuple[MicroFileDiffStat, ...]; unauthorized_files: tuple[str, ...]
    metadata_files: tuple[str, ...]; total_insertions: int; total_deletions: int; git_error: str | None = None
    @property
    def total_changed_lines(self) -> int: return self.total_insertions + self.total_deletions
    @property
    def payload_file_count(self) -> int: return len(self.payload_files)
@dataclass(frozen=True)
class MicroDriftState:
    open_micro_files: frozenset[str]; closed_micro_shas_by_file: dict[str, tuple[str, ...]]; covered_by_micro: dict[str, set[str]]
def _git(root: pathlib.Path, args: Sequence[str], *, timeout: int = 10) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=str(root), capture_output=True, text=True, encoding="utf-8", errors="replace", shell=False, timeout=timeout)
def _has_placeholder(raw_text: str) -> bool:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", raw_text)
    return _load_gate_digest()._clean_md(s).strip().lower() in _TRIVIAL_PH or bool(_ANGLE_PH_RE.search(s) or _BRACKET_PH_RE.search(s))
def _read_utf8_no_nul(path: pathlib.Path, label: str) -> tuple[bool, str]:
    try: raw = path.read_bytes()
    except OSError as exc: return False, f"Cannot read '{label}': {exc}"
    if b"\x00" in raw: return False, f"Binary file (null byte) forbidden in micro-change: '{label}'."
    try: return True, raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError as exc: return False, f"Non-UTF-8 file forbidden in micro-change '{label}': {exc}"
def _load_ownership_safe(repo_root: pathlib.Path) -> tuple[OwnershipMapConfig | None, str | None]:
    if is_link_or_junction(repo_root / "specs") or is_link_or_junction(sp := repo_root / "specs" / "STACK.md"): raise MicroChangeError("Refusing symlink or junction at specs/ or specs/STACK.md.")
    if not sp.exists(): return None, None
    try:
        if (cfg := parse_ownership_map(sp)) is not None: detect_zone_overlaps(cfg)
        return cfg, None
    except OwnershipError as exc: return None, str(exc)
def is_micro_work_item_id(raw_id: str | None) -> bool:
    return bool(isinstance(raw_id, str) and (c := raw_id.strip()) and ".." not in c and _MICRO_ID_RE.match(c))
def load_active_micro_state(repo_root: pathlib.Path) -> dict[str, object] | None:
    agents_dir, state_file = repo_root / ".agents", repo_root / ".agents" / "active_work_item.json"
    if is_link_or_junction(agents_dir) or is_link_or_junction(state_file): raise MicroChangeError("State path under '.agents/' cannot be a symlink or junction.")
    if not state_file.exists(): return None
    if not state_file.is_file(): raise MicroChangeError(".agents/active_work_item.json is not a regular file.")
    try: state = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc: raise MicroChangeError(f"Cannot parse .agents/active_work_item.json: {exc}") from exc
    if not isinstance(state, dict): raise MicroChangeError(".agents/active_work_item.json root must be a JSON object.")
    status, active_id, spec_dir = str(state.get("status") or "").strip().upper(), str(state.get("active_work_item_id") or "").strip(), str(state.get("spec_dir") or "").replace("\\", "/").lstrip("/").lower()
    return None if (status == "IDLE" or active_id.upper() == "IDLE" or (not active_id and not spec_dir.startswith("specs/micro/"))) else (state if (is_micro_work_item_id(active_id) or spec_dir.startswith("specs/micro/")) else None)
def is_micro_done_in_backlog(repo_root: pathlib.Path, micro_id: str, *, fail_if_missing: bool = False) -> bool:
    if not (m := re.match(r"^(MICRO-\d{3,4})(?:-|$)", (micro_id or "").strip(), re.I)): raise MicroChangeError(f"Invalid MICRO-XXX identifier: {micro_id!r}")
    try: return m.group(1).upper() in get_done_work_items(repo_root / "specs" / "BACKLOG.md", fail_if_missing=fail_if_missing)
    except (OSError, UnicodeDecodeError, ValueError) as exc: raise MicroChangeError(f"Cannot verify specs/BACKLOG.md: {exc}") from exc
def resolve_micro_spec_file(repo_root: pathlib.Path, raw_id: str, spec_path_raw: str | None = None) -> tuple[pathlib.Path, str]:
    try: repo_root = _load_gate_digest().resolve_safe_repo_root(repo_root, _REPO_ROOT)
    except ValueError as exc: raise MicroChangeError(str(exc)) from exc
    clean_id = (raw_id or "").strip() or (PurePosixPath(spec_path_raw.strip().replace("\\", "/")).stem if isinstance(spec_path_raw, str) and spec_path_raw.strip() else "")
    stem_q = clean_id[:-3] if clean_id.lower().endswith(".md") else clean_id
    if not is_micro_work_item_id(stem_q) or not (m := re.match(r"^(MICRO-\d{3,4})(?:-(.+))?$", stem_q, re.I)): raise MicroChangeError(f"Invalid MICRO work item ID '{raw_id}'.")
    cid, has_slug = m.group(1).upper(), bool(m.group(2))
    if is_link_or_junction(repo_root / "specs") or is_link_or_junction(micro_dir := repo_root / "specs" / "micro"): raise MicroChangeError("Refusing symlink or junction at specs/ or specs/micro/.")
    if spec_path_raw is not None:
        if not spec_path_raw.strip(): raise MicroChangeError("--spec-dir cannot be empty.")
        try: rel_spec = resolve_repo_relative_path(spec_path_raw.strip(), repo_root)
        except ValueError as exc: raise MicroChangeError(str(exc)) from exc
        pm, target = (_MICRO_SPEC_REL_RE.match(rel_spec) if ".." not in rel_spec else None), repo_root / rel_spec
        if not pm or pm.group(1).upper() != cid or (has_slug and target.stem.lower() != stem_q.lower()) or is_link_or_junction(target) or not target.is_file(): raise MicroChangeError(f"Invalid or missing micro spec file '{rel_spec}' for '{stem_q}'.")
        return target, rel_spec
    if not micro_dir.is_dir(): raise MicroChangeError(f"Could not locate micro spec file for '{stem_q}' (specs/micro/ missing).")
    id_re, matches = re.compile(rf"^{re.escape(cid)}(?:-[A-Za-z0-9._-]+)?$", re.I), []
    for entry in sorted(micro_dir.iterdir()):
        if is_link_or_junction(entry) or (entry.name.lower().startswith(cid.lower()) and entry.is_dir()): raise MicroChangeError(f"Invalid link or directory in specs/micro/: '{entry.name}'.")
        if entry.suffix.lower() == ".md" and ".." not in entry.name and ((entry.stem.lower() == stem_q.lower()) if has_slug else bool(id_re.match(entry.stem))):
            if not entry.is_file(): raise MicroChangeError(f"Micro spec '{entry.name}' is not a regular file.")
            matches.append(entry)
    if len(matches) != 1: raise MicroChangeError(f"Could not locate micro spec file for '{stem_q}'." if not matches else f"Ambiguous micro spec files for '{stem_q}'.")
    return matches[0], matches[0].relative_to(repo_root).as_posix()
def _has_normative_signoff(norm_text: str, *, reject_placeholders: bool) -> bool:
    return any("|" not in ln and not (reject_placeholders and _ANGLE_PH_RE.search(ln)) and (_SIGN_A_RE.search(re.sub(r"`+[^`\n]*`+", "", ln)) or _SIGN_B_RE.search(ln)) for ln in norm_text.split("\n"))
def is_micro_gate_signed_off(norm_text: str) -> bool:
    return _has_normative_signoff(_load_gate_digest().sanitize_markdown_normative(norm_text), reject_placeholders=True)
def _extract_micro_yaml_blocks(raw_text: str) -> tuple[list[str], bool]:
    blocks, cur, in_comment, fchar, flen, in_target = [], [], False, "", 0, False
    for line in raw_text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if fchar:
            if re.match(rf"^[ \t]*{re.escape(fchar)}{{{flen},}}[ \t]*$", line):
                if in_target: blocks.append("\n".join(cur))
                fchar, flen, in_target, cur = "", 0, False, []
            elif in_target: cur.append(line)
        else:
            cleaned, in_comment = _strip_html_comments_line(line, in_comment)
            if (m := _OPEN_FENCE_RE.match(cleaned)) and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                fchar, flen, in_target, cur = m.group(1)[0], len(m.group(1)), bool(_MICRO_YAML_INFO_RE.match(m.group(2).strip())), []
    return blocks, in_target
def _parse_bullet_fallback(norm: str) -> tuple[list[str], str]:
    af_list, dod_cmd, collecting = [], "", False
    for line in norm.split("\n"):
        if m_af := _BULLET_AF_RE.match(line):
            if inline := m_af.group(1).strip():
                inner = inline[1:-1] if (inline.startswith("[") and inline.endswith("]") and ("," in inline or "/" in inline)) else inline
                af_list.extend(t.strip().strip("`'\"") for t in inner.split(",") if t.strip()); collecting = False
            else: collecting = True
        elif m_dod := _BULLET_DOD_RE.match(line):
            collecting, rd = False, m_dod.group(1).strip()
            dod_cmd = rd[1:-1].strip() if len(rd) >= 2 and rd[0] == rd[-1] and rd[0] in ("`", '"', "'") else rd
        elif collecting and re.match(r"^[ \t]{2,}[-*+][ \t]+(.+)$", line):
            if item := re.sub(r"^[ \t]*[-*+][ \t]+", "", line).strip().strip("`'\""): af_list.append(item)
        elif collecting and line.strip(): collecting = False
    return af_list, dod_cmd
def parse_micro_change_spec(repo_root: pathlib.Path, spec_file: pathlib.Path, rel_path: str) -> MicroChangeSpec:
    if is_link_or_junction(spec_file) or not spec_file.is_file() or not (m_id := re.match(r"^(MICRO-\d{3,4})(?:-|$)", spec_file.stem, re.I)): raise MicroChangeError(f"Invalid or non-regular micro spec '{rel_path}'.")
    try: raw_text = spec_file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc: raise MicroChangeError(f"Cannot read '{rel_path}': {exc}") from exc
    gd, hc = _load_gate_digest(), _load_healthcheck(); norm = gd.sanitize_markdown_normative(raw_text)
    s0_pair = next(((h, b) for h, b in gd._split_headings(norm, 2) if re.match(r"^0\.[ \t]+Resumen\s+Ejecutivo\s+y\s+Funcional\b", h, re.I)), None)
    raw_obj, raw_acts, objective, actions, untouched = "", [], "", (), ()
    for head, body in (gd._split_headings(s0_pair[1], 3) if s0_pair is not None else ()):
        low = gd._clean_md(head).lower()
        if "objetivo" in low and not raw_obj:
            raw_obj = next((c for ln in body.split("\n") if (s := ln.strip()) and not s.startswith(("#", ">", "---", "|", "<!--")) and not gd._CHECKBOX_LINE_RE.match(s) and gd._clean_md(c := re.sub(r"^(?:[-*+]|\d+\.)[ \t]+", "", s).strip())), ""); objective = gd._clean_md(raw_obj)
        elif any(k in low for k in ("qué se va a hacer", "que se va a hacer", "qué cambia", "que cambia")) and not raw_acts:
            raw_acts = [m.group(1).strip() for ln in body.split("\n") if (m := gd._BULLET_LINE_RE.match(ln)) and gd._clean_md(m.group(1))][:8]; actions = tuple(dict.fromkeys(gd._clean_md(a) for a in raw_acts if gd._clean_md(a)))
        elif any(k in low for k in ("no se toca", "límites", "limites")) and not untouched: untouched = gd._extract_bullets(body, 6)
    has_s0 = bool(s0_pair is not None and objective and not _has_placeholder(raw_obj) and actions and raw_acts and all(not _has_placeholder(a) for a in raw_acts))
    parse_errors, found_plain, all_plain_ok, reqs, ambs, lines, in_ears, idx = [], False, True, [], [], norm.split("\n"), False, {}
    for i, line in enumerate(lines):
        if not (cells := hc._split_markdown_row(line)): in_ears, idx = False, {}; continue
        if hc._is_separator_row(cells): continue
        if i + 1 < len(lines) and hc._is_separator_row(hc._split_markdown_row(lines[i + 1])):
            nh = [gd._clean_md(c).lower() for c in cells]
            if any(k in h for h in nh for k in ("cláusula ears", "clausula ears", "patrón ears", "patron ears")):
                pi = next((k for k, h in enumerate(nh) if any(w in h for w in ("patrón", "patron", "pattern"))), -1)
                idx = {"id": next((k for k, h in enumerate(nh) if "id" in h), 0), "pat": pi, "ears": next((k for k, h in enumerate(nh) if "cláusula" in h or "clausula" in h or ("ears" in h and k != pi)), -1), "plain": next((k for k, h in enumerate(nh) if "en sencillo" in h), -1), "comp": next((k for k, h in enumerate(nh) if "component" in h), -1)}
                in_ears, found_plain = True, found_plain or (idx["plain"] >= 0)
            else: in_ears = False
        elif gd._AMB_ID_RE.fullmatch(fc := gd._clean_md(cells[0])):
            raw_st, st = (cells[-1] if len(cells) > 1 else ""), gd._clean_md(cells[-1] if len(cells) > 1 else "")
            ambs.append(gd.AmbiguityDigestItem(fc.upper(), st or "Open", bool(_ANGLE_PH_RE.search(raw_st) or _BRACKET_PH_RE.search(raw_st)) or re.sub(r"\s+", " ", st).lower() not in gd._CLOSED_AMB_STATUSES, gd._clean_md(cells[1]) if len(cells) > 1 else ""))
        elif in_ears and idx.get("id", 0) < len(cells) and (rid := gd._clean_md(raw_id := cells[idx["id"]])) and rid.lower() not in {"(vacío)", "vacio", "vacío", "-", "n/a"}:
            re_c, rp_c = (cells[idx["ears"]] if 0 <= idx["ears"] < len(cells) else ""), (cells[idx["plain"]] if 0 <= idx["plain"] < len(cells) else "")
            ears, plain = gd._clean_md(re_c), gd._clean_md(rp_c)
            if not (idx["plain"] >= 0 and plain and not _has_placeholder(rp_c)): all_plain_ok = False
            if re.search(r"(?:XXX|###)", rid, re.I) or _has_placeholder(raw_id) or not ears or _has_placeholder(re_c): parse_errors.append(f"EARS: Invalid or placeholder requirement row '{rid}'.")
            else: reqs.append(gd.RequirementDigestItem(rid, gd._clean_md(cells[idx["pat"]]) if 0 <= idx["pat"] < len(cells) else "", ears, plain, gd._clean_md(cells[idx["comp"]]) if 0 <= idx["comp"] < len(cells) else ""))
    gh = gd.sanitize_markdown_normative(raw_text, keep_gherkin_fences=True)
    bdd = len(re.findall(r"^#{3,6}[ \t]+(?:Escenario|Scenario)\b", gh, re.I | re.M)) + len(re.findall(r"^[ \t]*(?:Escenario|Esquema\s+del\s+escenario|Scenario(?:\s+Outline)?)[ \t]*:", gh, re.I | re.M))
    if bdd == 0 and all(re.search(p, gh, re.I) for p in (r"\b(?:Dado|Given)\b", r"\b(?:Cuando|When)\b", r"\b(?:Entonces|Then)\b")): bdd = 1
    screens = tuple(sorted({m.upper() for m in gd._SCR_ID_RE.findall(norm)}))
    vstat: Literal["APPROVED", "NA", "PENDING", "NOT_REQUIRED"] = "APPROVED" if (gd._VISUAL_APP_A_RE.search(norm) or gd._VISUAL_APP_B_RE.search(norm)) else ("PENDING" if bool(gd._VISUAL_UNCHECKED_RE.search(norm)) and screens else ("NA" if gd._has_visual_na(norm) else ("PENDING" if screens else "NOT_REQUIRED")))
    yaml_blocks, unclosed_yaml = _extract_micro_yaml_blocks(raw_text); raw_af, dod_cmd = [], ""
    if unclosed_yaml or len(yaml_blocks) > 1: parse_errors.append("YAML sdd:micro-change: Unclosed or duplicate fenced YAML block.")
    elif len(yaml_blocks) == 1:
        try: ydata = parse_yaml_subset(yaml_blocks[0])
        except StackConfigError as exc: parse_errors.append(f"YAML sdd:micro-change: {exc}"); ydata = {}
        if unknown := sorted(set(ydata) - {"allowed_files", "dod_command"}): parse_errors.append(f"YAML sdd:micro-change: Unknown key(s): {', '.join(unknown)}.")
        y_af, y_dod = ydata.get("allowed_files"), ydata.get("dod_command")
        if "allowed_files" in ydata and not isinstance(y_af, list): parse_errors.append("YAML sdd:micro-change: 'allowed_files' must be a YAML list.")
        elif isinstance(y_af, list):
            for e in y_af: raw_af.append(e.strip()) if isinstance(e, str) else parse_errors.append(f"ALLOWED_FILES: Path entry must be a string, got {e!r}.")
        if "dod_command" in ydata and y_dod is not None and not isinstance(y_dod, str): parse_errors.append("YAML sdd:micro-change: 'dod_command' must be a string.")
        elif isinstance(y_dod, str): dod_cmd = y_dod.strip()
    else: raw_af, dod_cmd = _parse_bullet_fallback(norm)
    valid_af, seen_low = [], set()
    if not (1 <= len(raw_af) <= MICRO_MAX_FILES): parse_errors.append(f"ALLOWED_FILES: Expected 1..{MICRO_MAX_FILES} exact file paths, got {len(raw_af)}.")
    for re_p in raw_af:
        if not re_p or any(ch in re_p for ch in "*?[]{}") or _has_placeholder(re_p) or "\x00" in re_p or re_p.startswith(("/", "\\")) or re_p.endswith(("/", "\\")) or PurePosixPath(re_p.replace("\\", "/")).is_absolute() or PureWindowsPath(re_p).is_absolute() or bool(PureWindowsPath(re_p).drive) or any(s in (".", "..") for s in PurePosixPath(re_p.replace("\\", "/")).parts): parse_errors.append(f"ALLOWED_FILES: Invalid, wildcard, placeholder, or traversal path '{re_p}' (RN-2301).")
        else:
            try: naf = resolve_repo_relative_path(re_p, repo_root)
            except ValueError as exc: parse_errors.append(f"ALLOWED_FILES: {exc}"); continue
            dp = repo_root / naf
            if is_link_or_junction(dp) or (dp.exists() and dp.is_dir()) or naf.lower() in seen_low: parse_errors.append(f"ALLOWED_FILES: Symlink, directory, or duplicate forbidden: '{naf}'.")
            else: seen_low.add(naf.lower()); valid_af.append(naf)
    if not dod_cmd or _has_placeholder(dod_cmd): parse_errors.append("DoD command: Missing or placeholder dod_command (RN-2304).")
    else:
        try: _load_sdd_ci().split_safe_chained_command(dod_cmd)
        except ValueError as exc: parse_errors.append(f"DoD command: {exc}")
    return MicroChangeSpec(m_id.group(1).upper(), spec_file.stem, rel_path, is_micro_gate_signed_off(norm), has_s0, bool(found_plain and all_plain_ok), objective, actions, untouched, tuple(reqs), tuple(ambs), tuple(a.amb_id for a in ambs if a.is_open), bdd, vstat, screens, tuple(raw_af), tuple(valid_af), dod_cmd, tuple(parse_errors))
def classify_forbidden_micro_target(rel_posix: str, ownership_cfg: OwnershipMapConfig | None = None) -> str | None:
    norm = (rel_posix or "").strip().replace("\\", "/").lstrip("/")
    if not norm or "\x00" in norm or ".." in PurePosixPath(norm).parts: return "Unsafe or empty target path"
    low, pp = norm.lower(), PurePosixPath(norm.lower())
    if (bname := pp.name) in FORBIDDEN_MICRO_BASENAMES: return f"Forbidden protected manifest '{bname}'"
    if any(low == pref or low.startswith(f"{pref}/") for pref in FORBIDDEN_MICRO_PREFIXES): return f"Forbidden harness/governance/DDL prefix in '{norm}'"
    if bname.startswith(("dockerfile", "containerfile")) or bname.endswith(".dockerfile") or re.search(r"compose.*\.ya?ml$", bname): return f"Forbidden container/compose infrastructure file '{bname}'"
    if low.endswith(".sql") or any(seg in FORBIDDEN_MICRO_SEGMENTS for seg in pp.parts): return f"Forbidden DDL/migration path '{norm}'"
    for z in (ownership_cfg.zones if ownership_cfg is not None else ()):
        if any(_paths_overlap(norm, zg) for zg in z.paths) and (z.governance == "legacy-readonly" or z.critical is True):
            return f"Forbidden ownership zone '{z.id}' ({'governance: legacy-readonly' if z.governance == 'legacy-readonly' else 'critical: true'})"
    d1, d2 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", norm)), re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", re.sub(r"([A-Z]{2,})([A-Z][a-z])", r"\1_\2", norm))
    return f"Forbidden sensitive token(s) in path ({', '.join(hit)})" if (hit := sorted({tok.lower() for d in (d1, d2) for pat in (r"[^a-zA-Z0-9]+", r"[^a-zA-Z]+") for tok in re.split(pat, d) if tok} & SENSITIVE_MICRO_TOKENS)) else None
def compute_prospective_file_text(repo_root: pathlib.Path, rel_posix: str, tool_name: str, tool_input: Mapping[str, object]) -> tuple[bool, str]:
    if (tname := (tool_name or "").strip().lower()) not in {"write_file", "edit_file"}: return False, "Unsupported tool for prospective micro diff simulation"
    try: safe_rel = resolve_repo_relative_path(rel_posix, repo_root)
    except ValueError as exc: return False, str(exc)
    target_file = repo_root / safe_rel
    if is_link_or_junction(target_file) or (target_file.exists() and not target_file.is_file()): return False, f"Invalid or symlinked target '{safe_rel}'."
    ok_r, existing = _read_utf8_no_nul(target_file, safe_rel) if target_file.exists() else (True, "")
    if not ok_r: return False, existing
    if tname == "write_file":
        c_raw = tool_input.get("Content") if "Content" in tool_input else tool_input.get("content", ""); content = "" if c_raw is None else c_raw
        return (False, "Invalid or binary Content in write_file.") if (not isinstance(content, str) or "\x00" in content) else (True, (existing + content.replace("\r\n", "\n").replace("\r", "\n")) if bool(tool_input.get("Append") or tool_input.get("append")) else content.replace("\r\n", "\n").replace("\r", "\n"))
    if not target_file.exists(): return False, f"Cannot edit non-existent file '{safe_rel}'."
    edits_raw = tool_input.get("Edits") if "Edits" in tool_input else tool_input.get("edits")
    if edits_raw is not None and (not isinstance(edits_raw, list) or not edits_raw): return False, "edit_file Edits must be a non-empty list."
    spans: list[tuple[int, int, str]] = []
    for item in (edits_raw if edits_raw is not None else [tool_input]):
        if not isinstance(item, Mapping): return False, "Each entry in edit_file Edits must be a mapping."
        tgt, rep = (item.get("Target") if "Target" in item else (item.get("target") if "target" in item else item.get("old_string"))), (item.get("Replacement") if "Replacement" in item else (item.get("replacement") if "replacement" in item else item.get("new_string")))
        if not isinstance(tgt, str) or not tgt or not isinstance(rep, str) or "\x00" in tgt or "\x00" in rep: return False, "Invalid Target or Replacement in edit_file."
        tgt_n, rep_n = tgt.replace("\r\n", "\n").replace("\r", "\n"), rep.replace("\r\n", "\n").replace("\r", "\n")
        pos, matched = 0, False
        while (idx := existing.find(tgt_n, pos)) != -1: spans.append((idx, idx + len(tgt_n), rep_n)); pos, matched = idx + len(tgt_n), True
        if not matched: return False, f"edit_file Target not found in '{safe_rel}'."
    spans.sort(key=lambda s: (s[0], s[1]))
    if any(spans[k - 1][1] > spans[k][0] for k in range(1, len(spans))): return False, "Overlapping edits in edit_file Edits are forbidden."
    parts, cur = [], 0
    for s0, s1, sr in spans: parts.extend((existing[cur:s0], sr)); cur = s1
    return True, "".join([*parts, existing[cur:]])
def audit_micro_diff_budget(repo_root: pathlib.Path, spec: MicroChangeSpec, *, state: Mapping[str, object] | None = None, prospective_override: tuple[str, str] | None = None) -> MicroDiffAudit:
    inside = _git(repo_root, ["rev-parse", "--is-inside-work-tree"])
    head_sha = hr.stdout.strip() if inside.returncode == 0 and (hr := _git(repo_root, ["rev-parse", "--verify", "--quiet", "HEAD^{commit}"])).returncode == 0 else ""
    if inside.returncode != 0 or inside.stdout.strip().lower() != "true" or not head_sha: return MicroDiffAudit(None, (), (), (), 0, 0, git_error="Valid Git repository with HEAD commit is required for MICRO-XXX diff audit")
    curr_branch = br.stdout.strip() if (br := _git(repo_root, ["branch", "--show-current"])).returncode == 0 else ""
    try: gov_b = load_git_governance(repo_root / "specs" / "STACK.md", root_dir=repo_root).get("branches", {})
    except (OSError, RuntimeError, ValueError, UnicodeDecodeError) as exc: return MicroDiffAudit(None, (), (), (), 0, 0, git_error=f"Cannot load git_governance from specs/STACK.md: {exc}")
    integ, prod = str(gov_b.get("integration") or "develop").strip() or "develop", str(gov_b.get("production") or "main").strip() or "main"
    base_names, git_meta = {integ, prod, "develop", "main", "master"}, (state.get("git") if isinstance(state, Mapping) else None)
    bh = str(git_meta.get("base_branch") or "").strip() if isinstance(git_meta, Mapping) else ""; bh = "" if (bh.startswith("-") or not re.match(r"^[A-Za-z0-9_./-]+$", bh)) else bh
    cands = list(dict.fromkeys(c for c in (*((bh, *(() if bh.startswith("origin/") else (f"origin/{bh}",))) if bh else ()), integ, f"origin/{integ}", "develop", "origin/develop", prod, f"origin/{prod}", "main", "origin/main", "master", "origin/master") if c))
    is_topic, base_ref_used, base_sha = bool(curr_branch and curr_branch not in base_names), None, None
    for cand in (cands if is_topic else ([f"origin/{curr_branch}"] if curr_branch else cands)):
        if cand != curr_branch and (r := _git(repo_root, ["rev-parse", "--verify", "--quiet", f"{cand}^{{commit}}"])).returncode == 0 and r.stdout.strip():
            if (mb := _git(repo_root, ["merge-base", cand, "HEAD"])).returncode == 0 and (mbs := mb.stdout.strip()) and (is_topic or mbs != head_sha or (curr_branch and cand == f"origin/{curr_branch}")):
                base_ref_used, base_sha = cand, mbs; break
    if base_sha is None: return MicroDiffAudit(None, (), (), (), 0, 0, git_error="Cannot resolve base branch ref for MICRO topic branch" if is_topic else "MICRO-XXX must run on a topic branch (change/MICRO-XXX) or have origin/<base> ref")
    d_res, s_res = _git(repo_root, ["diff", "--name-only", "--no-renames", base_sha]), _git(repo_root, ["status", "--porcelain", "-uall"])
    if d_res.returncode != 0 or s_res.returncode != 0: return MicroDiffAudit(base_ref_used, (), (), (), 0, 0, git_error="Git diff/status failed during MICRO-XXX budget audit")
    touched = {ln.strip().replace("\\", "/").lstrip("/") for ln in d_res.stdout.splitlines() if ln.strip()} | ({prospective_override[0].replace("\\", "/").lstrip("/")} if prospective_override else set())
    for ln in s_res.stdout.splitlines():
        for side in ((ln[3:].split(" -> ") if " -> " in ln[3:] else (ln[3:],)) if len(ln) >= 4 else ()):
            if cp := side.strip().strip('"').replace("\\", "/").lstrip("/"): touched.add(cp)
    exempt = {spec.rel_path.lower(), "specs/backlog.md", "docs/traceability/traceability-matrix.md", ".agents/active_work_item.json", ".agents/active_state.md"}
    allowed_set, meta_files, unauth_files, payload_stats, tot_ins, tot_del = set(spec.allowed_files), [], [], [], 0, 0
    for p in sorted(touched):
        if p and not _LOCK_PATH_RE.match(p): (meta_files if (p.lower() in exempt or _WT_STATE_JSON_RE.match(p)) else unauth_files if p not in allowed_set else []).append(p)
    for af in spec.allowed_files:
        base_exists, base_lines = _git(repo_root, ["cat-file", "-e", f"{base_sha}:{af}"]).returncode == 0, []
        if base_exists:
            if (sh := _git(repo_root, ["show", f"{base_sha}:{af}"])).returncode != 0 or "\x00" in sh.stdout: return MicroDiffAudit(base_ref_used, (), (), (), 0, 0, git_error=f"Invalid or binary base blob for '{af}'")
            base_lines = sh.stdout.splitlines()
        if prospective_override is not None and prospective_override[0] == af:
            if "\x00" in prospective_override[1]: return MicroDiffAudit(base_ref_used, (), (), (), 0, 0, git_error=f"Binary prospective text forbidden for '{af}'")
            curr_exists, curr_lines = True, prospective_override[1].splitlines()
        else:
            dp = repo_root / af
            if is_link_or_junction(dp) or (dp.exists() and not dp.is_file()): return MicroDiffAudit(base_ref_used, (), (), (), 0, 0, git_error=f"Symlink or non-regular file forbidden for '{af}'")
            ok_c, c_txt = _read_utf8_no_nul(dp, af) if dp.exists() else (True, "")
            if not ok_c: return MicroDiffAudit(base_ref_used, (), (), (), 0, 0, git_error=c_txt)
            curr_exists, curr_lines = dp.exists(), (c_txt.splitlines() if dp.exists() else [])
        ops = difflib.SequenceMatcher(None, base_lines, curr_lines, autojunk=False).get_opcodes()
        ins, dels = sum(j2 - j1 for t, _, _, j1, j2 in ops if t in ("replace", "insert")), sum(i2 - i1 for t, i1, i2, _, _ in ops if t in ("replace", "delete"))
        if ins > 0 or dels > 0 or af in touched or (base_exists != curr_exists): payload_stats.append(MicroFileDiffStat(af, ins, dels)); tot_ins += ins; tot_del += dels
    return MicroDiffAudit(base_ref_used, tuple(payload_stats), tuple(unauth_files), tuple(meta_files), tot_ins, tot_del, None)
def build_micro_gate_digest(repo_root: pathlib.Path, spec_file: pathlib.Path, rel_spec: str, *, state: Mapping[str, object] | None = None, gates: Sequence[int] | None = None) -> GateDigestReport:
    gd, gs = _load_gate_digest(), _load_gate_seal()
    target_gates, requested_gates = (1, 2, 3), (tuple(sorted(set(gates))) if gates is not None else (1, 2, 3))
    try: raw_text, spec, (ownership_cfg, own_err) = spec_file.read_text(encoding="utf-8"), parse_micro_change_spec(repo_root, spec_file, rel_spec), _load_ownership_safe(repo_root)
    except (OSError, UnicodeDecodeError, MicroChangeError) as exc: raise gd.GateDigestError(str(exc)) from exc
    gate_seals_raw = state.get("gate_seals") if isinstance(state, Mapping) else None
    if gate_seals_raw is not None and not isinstance(gate_seals_raw, Mapping): raise gd.GateDigestError("'gate_seals' in active_work_item.json must be a JSON object.")
    st_seal = gs._normalize_seal_value(raw_st) if (raw_st := (gate_seals_raw.get("micro") if isinstance(gate_seals_raw, Mapping) else None)) is not None else None
    inline, risks = gs.extract_inline_gate_seal(raw_text, "micro"), []
    if inline == "INVALID" or st_seal == "INVALID":
        m_seal: Literal["SEALED", "STALE", "MALFORMED", "UNSEALED", "EXEMPT"] = "MALFORMED"; risks.append(gd.DigestRiskFlag("MALFORMED_GATE_SEAL", "BLOCKER", 1, f"Malformed gate=micro seal in '{spec_file.name}'."))
    elif (st_seal and inline and st_seal.lower() != inline.lower()) or ((expected := st_seal or inline) and expected.lower() != gs.compute_gate_doc_sha256(raw_text).lower()):
        m_seal = "STALE"; risks.append(gd.DigestRiskFlag("TAMPERED_GATE_SEAL", "BLOCKER", 1, f"Micro spec '{spec_file.name}' changed since last seal."))
    else: m_seal = "SEALED" if (st_seal or inline) else "UNSEALED"
    yaml_errs, af_errs, dod_errs = [e for e in spec.parse_errors if e.startswith("YAML ")], [e for e in spec.parse_errors if e.startswith("ALLOWED_FILES:")], [e for e in spec.parse_errors if e.startswith("DoD command:")]
    probe = list(dict.fromkeys([*spec.allowed_files, *(r for r in spec.raw_allowed_files if r and not any(c in r for c in "*?[{<>"))]))
    crit_hits, audit = [(p, w) for p in probe if (w := classify_forbidden_micro_target(p, ownership_cfg))], audit_micro_diff_budget(repo_root, spec, state=state)
    risks.extend(gd.DigestRiskFlag(code, "BLOCKER", g, msg) for cond, code, g, msg in (
        (is_micro_done_in_backlog(repo_root, spec.micro_id, fail_if_missing=False), "MICRO_ALREADY_DONE", 1, f"'{spec.micro_id}' is already marked Done in specs/BACKLOG.md."), (not (spec.has_section_zero and spec.has_plain_column), "LEGACY_SINGLE_LAYER_SPEC", 1, "MICRO-XXX requires non-placeholder §0 and 'En Sencillo' column."),
        (bool(spec.open_ambiguities), "OPEN_AMBIGUITIES", 1, f"Open ambiguities: {', '.join(spec.open_ambiguities)}."), (any(e.startswith("EARS:") for e in spec.parse_errors) or not (MICRO_MIN_REQS <= len(spec.requirements) <= MICRO_MAX_REQS), "MICRO_REQUIREMENTS_COUNT_INVALID", 1, f"Expected 1..3 valid EARS requirements, got {len(spec.requirements)}."),
        (spec.bdd_scenarios_count < 1, "MICRO_BDD_MISSING", 1, "MICRO-XXX requires >= 1 BDD scenario."), (spec.visual_gate_status == "PENDING", "UNAPPROVED_VISUAL_GATE", 2, f"Unapproved Sub-Gate 2V screens: {', '.join(spec.detected_screens)}."),
        (bool(yaml_errs), "MICRO_SPEC_PARSE_ERROR", 3, "; ".join(yaml_errs)), (bool(af_errs) or not (1 <= len(spec.raw_allowed_files) <= MICRO_MAX_FILES) or len(spec.allowed_files) != len(spec.raw_allowed_files), "MICRO_ALLOWED_FILES_INVALID", 3, "; ".join(af_errs) or "Invalid ALLOWED_FILES."),
        (bool(dod_errs), "MICRO_DOD_INVALID", 3, "; ".join(dod_errs)), (bool(own_err), "OWNERSHIP_MAP_INVALID", 3, own_err or ""), (bool(crit_hits), "MICRO_CRITICAL_ZONE_FORBIDDEN", 3, "; ".join(f"'{p}': {w}" for p, w in crit_hits)),
        (audit.git_error is not None, "MICRO_GIT_BASE_UNRESOLVABLE", 3, audit.git_error or ""), (audit.git_error is None and bool(audit.unauthorized_files), "UNAUTHORIZED_MICRO_FILE", 3, f"Modified file(s) outside ALLOWED_FILES: {', '.join(audit.unauthorized_files)}."),
        (audit.git_error is None and (audit.payload_file_count > MICRO_MAX_FILES or audit.total_changed_lines > MICRO_MAX_DIFF_LINES), "MICRO_BUDGET_EXCEEDED", 3, f"Diff budget exceeded: {audit.payload_file_count}/{MICRO_MAX_FILES} files, {audit.total_changed_lines}/{MICRO_MAX_DIFF_LINES} lines."),
    ) if cond)
    risks.append(gd.DigestRiskFlag("MICRO_FAST_TRACK_LANE", "INFO", 1, f"Micro-change lane ({rel_spec}: <= {MICRO_MAX_FILES} files, <= {MICRO_MAX_DIFF_LINES}L diff)."))
    write_set = []
    for p in spec.allowed_files:
        matched = [z for z in ownership_cfg.zones if any(_paths_overlap(p, zg) for zg in z.paths)] if ownership_cfg else []
        if leg := next((z for z in matched if z.governance == "legacy-readonly"), None): write_set.append(gd.WriteSetEntry(p, "legacy-readonly", leg.id, leg.owner))
        elif matched: best = (resolve_path_zone(ownership_cfg, p) if ownership_cfg else None) or matched[0]; write_set.append(gd.WriteSetEntry(p, "governed", best.id, best.owner))
        else: write_set.append(gd.WriteSetEntry(p, "harness" if gd._is_harness_path(p) else ("specs-docs" if gd._is_specs_or_docs_path(p) else "unowned"), None, None))
    dag_ok = not any(r.code in {"MICRO_SPEC_PARSE_ERROR", "MICRO_ALLOWED_FILES_INVALID", "MICRO_DOD_INVALID"} for r in risks)
    g1 = gd.Gate1Digest(True, rel_spec, spec.signed_off, spec.has_section_zero, spec.has_plain_column, False, False, spec.objective, spec.action_points, spec.untouched_limits, spec.requirements, spec.ambiguities, len(spec.open_ambiguities), spec.bdd_scenarios_count)
    g2 = gd.Gate2Digest(True, rel_spec, spec.signed_off, spec.visual_gate_status, spec.detected_screens, (f"Closed allowlist ({len(spec.allowed_files)}/{MICRO_MAX_FILES} files, <= {MICRO_MAX_DIFF_LINES}L diff)",), spec.allowed_files, ())
    g3 = gd.Gate3Digest(True, rel_spec, spec.signed_off, False, dag_ok, None if dag_ok else "Invalid sdd:micro-change perimeter", 1, 1, (("MICRO-1",),), tuple(dict.fromkeys(w.owner for w in write_set if w.owner)), (spec.dod_command,) if spec.dod_command else (), tuple(write_set))
    readiness: Literal["BLOCKED", "PENDING_SIGNATURES", "READY_TO_SEAL", "SEALED", "EXEMPT"] = "BLOCKED" if any(r.severity == "BLOCKER" and (r.gate is None or r.gate in requested_gates) for r in risks) else ("PENDING_SIGNATURES" if not spec.signed_off else ("SEALED" if m_seal == "SEALED" else "READY_TO_SEAL"))
    st_id = str(state.get("active_work_item_id") or "").strip() if isinstance(state, Mapping) else ""
    return gd.GateDigestReport(st_id if st_id.lower().startswith(spec.micro_id.lower()) else spec.full_id, "MICRO", rel_spec, target_gates, requested_gates, readiness, g1, g2, g3, tuple(risks), {"micro": m_seal, "1": m_seal, "2": "EXEMPT", "3": "EXEMPT"})
def validate_micro_spec_tool_edit(repo_root: pathlib.Path, rel_posix: str, tool_name: str, tool_input: Mapping[str, object]) -> tuple[bool, str]:
    try: safe_rel = resolve_repo_relative_path(rel_posix, repo_root)
    except ValueError as exc: return False, f"SDD Micro-Change Guard (fail-closed): {exc}"
    if not (m := (_MICRO_SPEC_REL_RE.match(safe_rel) if ".." not in safe_rel else None)): return False, f"SDD Micro-Change Guard: Invalid micro spec path '{safe_rel}' (expected specs/micro/MICRO-XXX[-slug].md)."
    try:
        if is_micro_done_in_backlog(repo_root, m.group(1).upper(), fail_if_missing=False): return False, f"SDD Immutability Lock (RN-SDD-IMMUTABLE-DONE): '{m.group(1).upper()}' is marked 'Done' in specs/BACKLOG.md."
    except MicroChangeError as exc: return False, f"SDD Immutability Lock (fail-closed): {exc}"
    spec_path, gd = repo_root / safe_rel, _load_gate_digest()
    if is_link_or_junction(spec_path) or (spec_path.exists() and not spec_path.is_file()): return False, f"SDD Micro-Change Guard: Invalid or symlinked '{safe_rel}'."
    if spec_path.exists():
        try: existing_norm = gd.sanitize_markdown_normative(spec_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as exc: return False, f"SDD Micro-Change Guard: Cannot read '{safe_rel}': {exc}"
        if _has_normative_signoff(existing_norm, reject_placeholders=False): return False, f"SDD Human Gate Ownership (RN-SDD-HUMAN-GATE-OWNERSHIP): '{safe_rel}' is already signed off with '[x] Micro-Gate Approved' and locked against agent edits."
    ok_sim, prospective = compute_prospective_file_text(repo_root, safe_rel, tool_name, tool_input)
    if not ok_sim: return False, f"SDD Micro-Change Guard (fail-closed): {prospective}"
    return (False, "SDD Human Gate Ownership (RN-SDD-HUMAN-GATE-OWNERSHIP): Agents cannot self-approve '[x] Micro-Gate Approved' in specs/micro/.") if _has_normative_signoff(gd.sanitize_markdown_normative(prospective), reject_placeholders=False) else (True, "OK")
def validate_active_micro_repo_edit(repo_root: pathlib.Path, state: Mapping[str, object], rel_posix: str, tool_name: str, tool_input: Mapping[str, object]) -> tuple[bool, str]:
    try: safe_rel, (spec_file, active_rel_spec) = resolve_repo_relative_path(rel_posix, repo_root), resolve_micro_spec_file(repo_root, str(state.get("active_work_item_id") or ""), str(state.get("spec_dir") or "") or None)
    except (ValueError, MicroChangeError) as exc: return False, f"SDD Micro-Change Guard (fail-closed): {exc}"
    low = safe_rel.lower()
    if low.startswith("specs/micro/"): return (False, f"SDD Micro-Change Guard: Active '{spec_file.stem}' forbids editing '{safe_rel}'.") if low != active_rel_spec.lower() else validate_micro_spec_tool_edit(repo_root, safe_rel, tool_name, tool_input)
    if low in {"specs/backlog.md", "docs/traceability/traceability-matrix.md", ".agents/active_state.md"}: return (False, f"SDD Micro-Change Guard: Refusing symlink '{safe_rel}'.") if is_link_or_junction(repo_root / safe_rel) else (True, "OK")
    if low == ".agents/active_work_item.json" or low.startswith(".agents/worktree_states/"): return False, "SDD Micro-Change Guard: Direct edits to active state JSON are forbidden; use 'sdd work-item clear'."
    if not (stack_res := check_stack_gate(repo_root))[0]: return False, stack_res[1]
    try:
        spec, (ownership_cfg, own_err) = parse_micro_change_spec(repo_root, spec_file, active_rel_spec), _load_ownership_safe(repo_root)
        if is_micro_done_in_backlog(repo_root, spec.micro_id, fail_if_missing=True): return False, f"SDD Immutability Lock (RN-SDD-IMMUTABLE-DONE): '{spec.micro_id}' is already 'Done' in specs/BACKLOG.md."
    except MicroChangeError as exc: return False, f"SDD Micro-Change Guard (fail-closed): {exc}"
    if own_err: return False, f"SDD Micro-Change Guard [OWNERSHIP_MAP_INVALID]: {own_err}"
    if state.get("approved_by_human") is not True or state.get("micro_gate_approved") is not True: return False, "SDD Micro-Gate Lock: Active MICRO-XXX is not approved/sealed. Run 'sdd approve-gate'."
    if not (seal_res := _load_gate_seal().verify_work_item_gate_seals(repo_root, state=dict(state), spec_dir=spec_file, require_seals=True))[0]: return False, seal_res[1]
    if not spec.signed_off or not (spec.has_section_zero and spec.has_plain_column) or spec.open_ambiguities or not (MICRO_MIN_REQS <= len(spec.requirements) <= MICRO_MAX_REQS) or spec.bdd_scenarios_count < 1 or spec.visual_gate_status == "PENDING" or spec.parse_errors: return False, f"SDD Micro-Change Guard: '{active_rel_spec}' has unresolved specification/schema blockers."
    if hit_af := next(((af, w) for af in spec.allowed_files if (w := classify_forbidden_micro_target(af, ownership_cfg))), None): return False, f"SDD Micro-Change Guard [MICRO_CRITICAL_ZONE_FORBIDDEN]: '{hit_af[0]}': {hit_af[1]}. Promote to FEAT-XXX or CR-XXX."
    crit_target = classify_forbidden_micro_target(safe_rel, ownership_cfg)
    if safe_rel not in spec.allowed_files: return False, f"SDD Micro-Change Guard [UNAUTHORIZED_MICRO_FILE]: '{safe_rel}' is outside ALLOWED_FILES {list(spec.allowed_files)}.{f' [MICRO_CRITICAL_ZONE_FORBIDDEN: {crit_target}]' if crit_target else ''} Promote to FEAT-XXX or CR-XXX."
    if crit_target is not None: return False, f"SDD Micro-Change Guard [MICRO_CRITICAL_ZONE_FORBIDDEN]: '{safe_rel}': {crit_target}. Promote to FEAT-XXX or CR-XXX."
    ok_sim, prospective_text = compute_prospective_file_text(repo_root, safe_rel, tool_name, tool_input)
    if not ok_sim: return False, f"SDD Micro-Change Guard (fail-closed): {prospective_text}"
    ext, in_src = PurePosixPath(safe_rel).suffix.lower(), bool(_APP_SRC_PREFIX_RE.match(safe_rel) or (ownership_cfg and resolve_path_zone(ownership_cfg, safe_rel) is not None and not low.startswith(("tests/", "docs/", "specs/", ".agents/", "scripts/"))))
    if ext == ".md" and in_src: return False, f"Doc Sprawl Guard (RN-ECC-DOC-SPRAWL): Markdown files are forbidden inside source directories ({safe_rel})."
    if ext in _CODE_EXTENSIONS and in_src and len(prospective_text.splitlines()) > MAX_SOURCE_LINES: return False, f"Modularity Guard (RN-ECC-MAX-FILE-LINES): '{safe_rel}' exceeds {MAX_SOURCE_LINES} lines."
    audit = audit_micro_diff_budget(repo_root, spec, state=state, prospective_override=(safe_rel, prospective_text))
    if audit.git_error is not None: return False, f"SDD Micro-Change Guard [MICRO_GIT_BASE_UNRESOLVABLE]: {audit.git_error}"
    if audit.unauthorized_files: return False, f"SDD Micro-Change Guard [UNAUTHORIZED_MICRO_FILE]: Working tree modifies unauthorized file(s): {', '.join(audit.unauthorized_files)}. Promote to FEAT-XXX or CR-XXX."
    if audit.payload_file_count > MICRO_MAX_FILES or audit.total_changed_lines > MICRO_MAX_DIFF_LINES: return False, f"SDD Micro-Change Guard [MICRO_BUDGET_EXCEEDED]: Diff uses {audit.payload_file_count}/{MICRO_MAX_FILES} files and {audit.total_changed_lines}/{MICRO_MAX_DIFF_LINES} lines (+{audit.total_insertions}/-{audit.total_deletions}). Promote to FEAT-XXX or CR-XXX."
    return True, "OK"
def _resolve_micro_done_sha(repo_root: pathlib.Path, micro_id: str, done_states: frozenset[str], parse_fn) -> str | None:
    for extra in (("--no-merges",), ()):
        if (log_res := _git(repo_root, ["log", *extra, "--format=%H", "--", "specs/BACKLOG.md"])).returncode != 0: return None
        for sha in (ln.strip() for ln in log_res.stdout.splitlines() if ln.strip()):
            if (cur_bl := _git(repo_root, ["show", f"{sha}:specs/BACKLOG.md"])).returncode != 0 or parse_fn(cur_bl.stdout)[0].get(micro_id, "") not in done_states: continue
            if _git(repo_root, ["rev-parse", "--verify", "--quiet", f"{sha}^"]).returncode != 0 or (prev_bl := _git(repo_root, ["show", f"{sha}^:specs/BACKLOG.md"])).returncode != 0 or parse_fn(prev_bl.stdout)[0].get(micro_id, "") not in done_states: return sha
    return None
def check_micro_health(repo_root: pathlib.Path, specs_root: pathlib.Path, backlog_path: pathlib.Path, backlog_text: str | None = None) -> list[str]:
    hc, micro_dir = _load_healthcheck(), specs_root / "micro"
    if is_link_or_junction(specs_root) or is_link_or_junction(micro_dir) or is_link_or_junction(backlog_path): return ["[SDD Micro Health Error] Refusing symlink or junction under specs/."]
    statuses, _ = hc._parse_backlog_entries((backlog_path.read_text(encoding="utf-8", errors="ignore") if backlog_path.is_file() else "") if backlog_text is None else backlog_text)
    try: ownership_cfg, own_err = _load_ownership_safe(repo_root)
    except MicroChangeError as exc: return [f"[SDD Micro Health Error] {exc}"]
    errors, found = ([f"[SDD Micro Health Error] {own_err}"] if own_err else []), {}
    if micro_dir.exists() and not micro_dir.is_dir(): errors.append("[SDD Micro Health Error] 'specs/micro' must be a directory.")
    for entry in (sorted(micro_dir.iterdir()) if micro_dir.is_dir() else ()):
        rel_e = f"specs/micro/{entry.name}"
        if is_link_or_junction(entry) or not entry.is_file() or ".." in entry.name or not (m := _MICRO_FILE_NAME_RE.match(entry.name)): errors.append(f"[SDD Micro Health Error] Invalid or symlinked micro spec entry '{rel_e}'.")
        else:
            mid = m.group(1).upper(); found.setdefault(mid, []).append((entry, rel_e)); errors.extend(hc.check_prompt_injection_risks(entry, rel_e))
            if backlog_path.exists() and mid not in statuses: errors.append(f"[Backlog Traceability Error] Micro-change '{entry.name}' ({mid}) is not registered in specs/BACKLOG.md.")
    for mid, items in sorted(found.items()):
        if len(items) > 1: errors.append(f"[SDD Micro Health Error] Duplicate micro spec files for '{mid}'.")
        for fpath, rel_f in (items if statuses.get(mid, "") not in _CANCELLED else ()):
            spec = parse_micro_change_spec(repo_root, fpath, rel_f)
            if not (spec.has_section_zero and spec.has_plain_column): errors.append(f"[SDD Micro Health Error] '{rel_f}' lacks non-placeholder §0 or 'En Sencillo' column.")
            if not (MICRO_MIN_REQS <= len(spec.requirements) <= MICRO_MAX_REQS) or spec.bdd_scenarios_count < 1: errors.append(f"[SDD Micro Health Error] '{rel_f}' requires 1..3 EARS requirements and >= 1 BDD scenario.")
            errors.extend([*(f"[SDD Micro Health Error] '{rel_f}': {pe}" for pe in spec.parse_errors), *(f"[SDD Micro Health Error] '{rel_f}' targets forbidden zone '{af}': {w}" for af in spec.allowed_files if (w := classify_forbidden_micro_target(af, ownership_cfg)))])
    errors.extend(f"[SDD Backlog Orphan] '{iid}' is marked '{st}' in specs/BACKLOG.md but has no file under 'specs/micro/'." for iid, st in sorted(statuses.items()) if iid.startswith("MICRO-") and st in (hc.ACTIVE_WORK_STATES | hc.DONE_STATES) and iid not in found)
    if done_micros := [iid for iid, st in sorted(statuses.items()) if iid.startswith("MICRO-") and st in hc.DONE_STATES and iid in found]:
        if _git(repo_root, ["rev-parse", "--is-inside-work-tree"]).returncode != 0:
            if (repo_root / ".git").exists(): errors.append("[RN-SDD-IMMUTABLE-DONE Error] Unable to verify git immutability for Done MICRO items.")
        else:
            has_head = _git(repo_root, ["rev-parse", "--verify", "--quiet", "HEAD^{commit}"]).returncode == 0
            for mid in done_micros:
                for _fp, rel_f in found[mid]:
                    st_res = _git(repo_root, ["status", "--porcelain", "--", rel_f])
                    if st_res.returncode != 0: errors.append(f"[RN-SDD-IMMUTABLE-DONE Error] git status failed for '{rel_f}'.")
                    elif st_res.stdout.strip(): errors.append(f"[RN-SDD-IMMUTABLE-DONE Violation] Completed micro-change '{rel_f}' ({mid}) has uncommitted modifications.")
                    if has_head and (d_sha := _resolve_micro_done_sha(repo_root, mid, hc.DONE_STATES, hc._parse_backlog_entries)) and (df := _git(repo_root, ["diff", "--name-only", f"{d_sha}..HEAD", "--", rel_f])).returncode == 0 and df.stdout.strip(): errors.append(f"[RN-SDD-IMMUTABLE-DONE Violation] Completed micro-change '{rel_f}' ({mid}) was modified after Done commit {d_sha[:8]}.")
    return errors
def run_micro_ci_check(repo_root: pathlib.Path) -> tuple[str, str, dict[str, object]]:
    hc, gd, gs = _load_healthcheck(), _load_gate_digest(), _load_gate_seal()
    repo_root, active_state = gd.resolve_safe_repo_root(repo_root, _REPO_ROOT), load_active_micro_state(repo_root)
    specs_root, micro_dir, backlog_path = repo_root / "specs", repo_root / "specs" / "micro", repo_root / "specs" / "BACKLOG.md"
    if is_link_or_junction(specs_root) or is_link_or_junction(micro_dir) or is_link_or_junction(backlog_path): return "FAIL", "Refusing symlink or junction under specs/.", {}
    backlog_text = backlog_path.read_text(encoding="utf-8", errors="replace") if backlog_path.is_file() else ""
    micro_statuses = {k: v for k, v in hc._parse_backlog_entries(backlog_text)[0].items() if k.startswith("MICRO-")}
    if not (micro_dir.exists() and (not micro_dir.is_dir() or any(True for _ in micro_dir.iterdir()))) and not micro_statuses and active_state is None: return "SKIPPED_NO_APPLICABLE", "No MICRO-XXX specs or active micro session present.", {"micro_items": 0}
    errors = check_micro_health(repo_root, specs_root, backlog_path, backlog_text)
    if done_micros := sorted(k for k, v in micro_statuses.items() if v in hc.DONE_STATES):
        matrix_path = repo_root / "docs" / "traceability" / "TRACEABILITY-MATRIX.md"
        if is_link_or_junction(matrix_path) or not matrix_path.is_file(): errors.append("0DD Violation: Missing docs/traceability/TRACEABILITY-MATRIX.md for Done MICRO-XXX item(s).")
        elif untraced := [m for m in done_micros if not any(hc._split_markdown_row(ln) and re.search(rf"\b{re.escape(m)}\b", ln, re.I) for ln in gd.sanitize_markdown_normative(matrix_path.read_text(encoding="utf-8", errors="replace")).splitlines())]: errors.append(f"0DD Violation: Done MICRO-XXX missing row in TRACEABILITY-MATRIX.md: {', '.join(untraced)}.")
    active_targets, seen_active = [], set()
    if active_state is not None:
        aid = str(active_state.get("active_work_item_id") or "")
        active_targets.append((aid, str(active_state.get("spec_dir") or "") or None, active_state))
        if m_a := re.match(r"^(MICRO-\d{3,4})", aid.strip(), re.I): seen_active.add(m_a.group(1).upper())
    active_targets.extend((mid, None, {}) for mid, st in sorted(micro_statuses.items()) if st in hc.ACTIVE_WORK_STATES and mid not in seen_active)
    for raw_id, raw_sp, st_obj in active_targets:
        try: sf, rs = resolve_micro_spec_file(repo_root, raw_id, raw_sp)
        except MicroChangeError as exc: errors.append(str(exc)); continue
        if st_obj and (st_obj.get("approved_by_human") is not True or st_obj.get("micro_gate_approved") is not True): errors.append(f"Active micro-change '{sf.stem}' is not human-approved/sealed.")
        if not (s_res := gs.verify_work_item_gate_seals(repo_root, state=dict(st_obj), spec_dir=sf, require_seals=True))[0]: errors.append(s_res[1])
        errors.extend(f"[{b.code}] {b.detail}" for b in build_micro_gate_digest(repo_root, sf, rs, state=st_obj).blockers)
    return ("FAIL", "; ".join(errors), {"errors": errors}) if errors else ("PASS", f"Verified MICRO-XXX governance ({len(micro_statuses)} backlog item(s)).", {"micro_items": len(micro_statuses)})
def collect_micro_drift_state(repo_root: pathlib.Path, statuses: dict[str, str]) -> MicroDriftState:
    hc, micro_dir = _load_healthcheck(), repo_root / "specs" / "micro"
    if is_link_or_junction(micro_dir): raise MicroChangeError("Refusing symlink or junction spec dir: 'specs/micro'.")
    active_state = load_active_micro_state(repo_root)
    active_mid = ma.group(1).upper() if active_state is not None and (ma := re.match(r"^(MICRO-\d{3,4})", str(active_state.get("active_work_item_id") or "").strip(), re.I)) else None
    open_files, closed_shas, covered = set(), {}, {}
    for entry in (sorted(micro_dir.iterdir()) if micro_dir.is_dir() else ()):
        if is_link_or_junction(entry): raise MicroChangeError(f"Refusing symlink or junction micro spec: '{entry}'.")
        if not entry.is_file() or ".." in entry.name or not (m := _MICRO_FILE_NAME_RE.match(entry.name)): continue
        if (st := statuses.get(mid := m.group(1).upper(), "")) in _CANCELLED: continue
        spec = parse_micro_change_spec(repo_root, entry, f"specs/micro/{entry.name}")
        for af in spec.allowed_files: covered.setdefault(af, set()).add(mid)
        if st in hc.DONE_STATES:
            if d_sha := _resolve_micro_done_sha(repo_root, mid, hc.DONE_STATES, hc._parse_backlog_entries):
                for af in spec.allowed_files:
                    if d_sha not in closed_shas.setdefault(af, []): closed_shas[af].append(d_sha)
        elif st not in {"candidate", "backlog"} or mid == active_mid: open_files.update(spec.allowed_files)
    return MicroDriftState(frozenset(open_files), {k: tuple(v) for k, v in closed_shas.items()}, covered)
