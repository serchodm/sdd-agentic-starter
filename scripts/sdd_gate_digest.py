#!/usr/bin/env python3
"""SDD Decision Digest Engine & CLI (`sdd_gate_digest.py`, FWK-024 / RFC-013)."""
from __future__ import annotations

import argparse, json, pathlib, re, sys
from collections.abc import Collection, Sequence
from dataclasses import asdict, dataclass
from typing import Literal

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

_REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [p for p in (str(_REPO_ROOT), str(_REPO_ROOT / "scripts"), str(_REPO_ROOT / ".agents" / "scripts")) if p not in sys.path]

from sdd_immutable_feature_guard import resolve_repo_relative_path, strip_win32_extended_prefix  # noqa: E402
from sdd_stack_gate_guard import is_link_or_junction  # noqa: E402
from scripts import sdd_cli, sdd_gate_seal  # noqa: E402
from scripts.sdd_dag import DagError, _paths_overlap, build_and_validate_dag, parse_tasks_text  # noqa: E402
from scripts.sdd_ownership import OwnershipError, OwnershipMapConfig, derive_candidate_roots, detect_zone_overlaps, parse_ownership_map, resolve_path_zone  # noqa: E402
from scripts.sdd_stack_parser import _strip_html_comments_line  # noqa: E402
from sdd_healthcheck import _is_separator_row, _split_markdown_row  # noqa: E402

WorkItemKind = Literal["FEAT", "CR", "BUG", "HOTFIX", "FWK", "MICRO"]
VisualGateStatus = Literal["APPROVED", "NA", "PENDING", "NOT_REQUIRED"]
WriteSetCategory = Literal["governed", "legacy-readonly", "unowned", "harness", "specs-docs"]
RiskSeverity = Literal["BLOCKER", "WARNING", "INFO"]
SealState = Literal["SEALED", "STALE", "MALFORMED", "UNSEALED", "EXEMPT"]
ReadinessStatus = Literal["BLOCKED", "PENDING_SIGNATURES", "READY_TO_SEAL", "SEALED", "EXEMPT"]
DigestFormat = Literal["text", "markdown", "json"]

_OPEN_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")
_WORK_ITEM_KIND_RE = re.compile(r"^(FEAT|CR|BUG|HOTFIX|FWK|MICRO)-\d{3,4}(?:-|$)", re.I)


def _load_micro_change():
    from scripts import sdd_micro_change
    return sdd_micro_change
_SEC_ZERO_RE = re.compile(r"^##[ \t]+0\.[ \t]+Resumen[ \t]+Ejecutivo[ \t]+y[ \t]+Funcional\b", re.I | re.M)
_AMB_ID_RE, _SCR_ID_RE = re.compile(r"^AMB-\d{3,4}$", re.I), re.compile(r"\bSCR-\d{3,4}\b", re.I)
_CLOSED_AMB_STATUSES = frozenset({"resolved", "resuelta", "resuelto", "closed", "cerrada", "cerrado", "n/a", "na", "none"})
_VISUAL_APP_A_RE = re.compile(r"^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?(?:Gate[ \t]+2[ \t]+)?Visual[ \t]+Sign-off(?:\*\*)?\b", re.I | re.M)
_VISUAL_APP_B_RE = re.compile(r"^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?(?:\*\*)?[^*:\n]*(?:Visual[ \t]+Sign-off|Sub-Gate[ \t]*2V)[^*:\n]*(?:[ \t]*:[ \t]*\*\*|\*\*[ \t]*:|[ \t]*:)[ \t]*`?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?(?:Gate[ \t]+2[ \t]+)?Visual[ \t]+Sign-off(?:\*\*)?\b", re.I | re.M)
_VISUAL_UNCHECKED_RE = re.compile(r"^[ \t]*(?:>[ \t]*)?[-*+][ \t]*\[[ \t]\][ \t]*(?:\*\*)?(?:Gate[ \t]+2[ \t]+)?Visual[ \t]+Sign-off\b", re.I | re.M)
_VISUAL_NA_RE = re.compile(
    r"^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?(?:\*\*)?(?:Estado[ \t]+Sub-Gate[ \t]*2V|Requiere[ \t]+Sub-Gate[ \t]*2V(?:[ \t]*\(UI\))?|"
    r"Sub-Gate[ \t]*2V(?:[ \t]*\([^)\n]*\))?|(?:Gate[ \t]+2[ \t]+)?Visual[ \t]+Sign-off(?:[ \t]*\(Human\))?)"
    r"(?:[ \t]*:[ \t]*\*\*|\*\*[ \t]*:|[ \t]*:)[ \t]*(?:\*\*)?[ \t]*`?(?:N/?A|No(?:[ \t]*\(N/?A\))?)`?(?:\*\*)?(?:[ \t]*(?:\([^|\n]*\)|\*[^|\n]*\*))?[ \t]*[.;]?[ \t]*$",
    re.I,
)
_BULLET_LINE_RE = re.compile(r"^[ \t]*(?:[-*+]|\d+\.)[ \t]+(.+)$")
_META_BULLET_RE = re.compile(r"^[ \t]*[-*+][ \t]+(?:\*\*[^*]+:?\*\*:?|\*[^*]+:?\*:?|[A-Za-zÁÉÍÓÚáéíóúñÑ /]+:)[ \t]*")
_CHECKBOX_LINE_RE = re.compile(r"^[ \t]*(?:>[ \t]*)?[-*+][ \t]*\[[ xX~>!]\]")

class GateDigestError(ValueError):
    """Fail-closed error raised on unsafe paths, symlinks/junctions, missing work items, or digest blockers."""

@dataclass(frozen=True)
class RequirementDigestItem:
    req_id: str; pattern: str; formal_ears: str; plain_summary: str; component: str
@dataclass(frozen=True)
class AmbiguityDigestItem:
    amb_id: str; status: str; is_open: bool; summary: str
@dataclass(frozen=True)
class Gate1Digest:
    present: bool; doc_path: str | None; signed_off: bool; has_section_zero: bool; has_plain_column: bool
    is_bug_fast_track: bool; is_brownfield_baseline: bool; objective: str; action_points: tuple[str, ...]
    untouched_limits: tuple[str, ...]; requirements: tuple[RequirementDigestItem, ...]
    ambiguities: tuple[AmbiguityDigestItem, ...]; open_ambiguities_count: int; bdd_scenarios_count: int
@dataclass(frozen=True)
class Gate2Digest:
    present: bool; doc_path: str | None; signed_off: bool; visual_gate_status: VisualGateStatus
    detected_screens: tuple[str, ...]; producing_boundaries: tuple[str, ...]
    key_contracts: tuple[str, ...]; zero_zombie_plan: tuple[str, ...]
@dataclass(frozen=True)
class WriteSetEntry:
    path: str; category: WriteSetCategory; zone_id: str | None; owner: str | None
@dataclass(frozen=True)
class Gate3Digest:
    present: bool; doc_path: str | None; signed_off: bool; exempt_brownfield: bool; dag_valid: bool
    dag_error: str | None; task_count: int; wave_count: int; waves: tuple[tuple[str, ...], ...]
    specialists: tuple[str, ...]; dod_commands: tuple[str, ...]; write_set: tuple[WriteSetEntry, ...]
@dataclass(frozen=True)
class DigestRiskFlag:
    code: str; severity: RiskSeverity; gate: int | None; detail: str
@dataclass(frozen=True)
class GateDigestReport:
    work_item_id: str; work_item_kind: WorkItemKind; spec_dir: str; target_gates: tuple[int, ...]
    requested_gates: tuple[int, ...]; overall_readiness: ReadinessStatus; gate_1: Gate1Digest
    gate_2: Gate2Digest; gate_3: Gate3Digest; risks: tuple[DigestRiskFlag, ...]; seal_status: dict[str, SealState]
    def _in_scope(self, flag: DigestRiskFlag) -> bool:
        return flag.gate is None or flag.gate in self.requested_gates
    @property
    def blockers(self) -> tuple[DigestRiskFlag, ...]:
        return tuple(r for r in self.risks if r.severity == "BLOCKER" and self._in_scope(r))
    @property
    def warnings(self) -> tuple[DigestRiskFlag, ...]:
        return tuple(r for r in self.risks if r.severity == "WARNING" and self._in_scope(r))
    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload.update({"blockers": [asdict(r) for r in self.blockers], "warnings": [asdict(r) for r in self.warnings],
                        "blocker_count": len(self.blockers), "warning_count": len(self.warnings)})
        return payload

def resolve_safe_repo_root(raw_root: pathlib.Path | str | None, default_root: pathlib.Path) -> pathlib.Path:
    """Validate and normalize repository root fail-closed against symlinks, junctions, and missing dirs."""
    raw_str = str(default_root if raw_root is None else raw_root).strip()
    if not raw_str: raise GateDigestError("Repository root path cannot be empty.")
    try: cand, cur = pathlib.Path(strip_win32_extended_prefix(raw_str)), pathlib.Path.cwd()
    except ValueError as exc: raise GateDigestError(str(exc)) from exc
    for part in (cand.parts if not cand.is_absolute() else ()):
        if part in ("", "."): continue
        if part == "..": cur = cur.parent; continue
        if is_link_or_junction(cur := cur / part): raise GateDigestError(f"Refusing symlink or junction in repo_root path: {cur}")
    if any(is_link_or_junction(p) for p in (cand, cand.parent)): raise GateDigestError(f"Refusing symlink or junction in repo_root path: {cand}")
    if not cand.exists() or not cand.is_dir(): raise GateDigestError(f"Repository root must be an existing directory: {cand}")
    try: resolved = pathlib.Path(strip_win32_extended_prefix(str(cand.resolve(strict=True))))
    except (OSError, ValueError) as exc: raise GateDigestError(f"Cannot resolve repository root {cand}: {exc}") from exc
    if is_link_or_junction(resolved) or not resolved.is_dir(): raise GateDigestError(f"Resolved repository root is invalid or a symlink/junction: {resolved}")
    return resolved

def sanitize_markdown_normative(raw_text: str, *, keep_gherkin_fences: bool = False) -> str:
    """Strip HTML comments and fenced code blocks in a single joint-state pass (RN-2403)."""
    out, in_comment, fchar, flen, keep_body = [], False, "", 0, False
    for line in raw_text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if fchar:
            if re.match(rf"^[ \t]*{re.escape(fchar)}{{{flen},}}[ \t]*$", line): fchar, flen, keep_body = "", 0, False
            elif keep_body: out.append(line)
            continue
        cleaned, in_comment = _strip_html_comments_line(line, in_comment)
        if (m := _OPEN_FENCE_RE.match(cleaned)) and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fchar, flen, info = m.group(1)[0], len(m.group(1)), m.group(2).strip()
            keep_body = bool(keep_gherkin_fences and (info.split(None, 1)[0].lower() if info else "") == "gherkin")
            continue
        out.append(cleaned)
    return "\n".join(out)

def is_gate_signed_off(norm_text: str, gate_num: int) -> bool:
    """Return True if normative Markdown contains an anchored human Gate N sign-off marker."""
    if re.search(rf"^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?Gate[ \t]+{gate_num}[ \t]+Approved(?:\*\*)?\b", norm_text, re.I | re.M):
        return True
    return bool(re.search(
        rf"^[ \t]*(?:>[ \t]*)?(?:[-*+][ \t]+)?(?:\*\*)?(?:Gate[ \t]+{gate_num}[ \t]+Sign-off|Sign-off(?:[ \t]+Gate[ \t]+{gate_num})?|"
        rf"Estado|Status|Aprobaci[oó]n[^*:\n]*)(?:[ \t]*:[ \t]*\*\*|\*\*[ \t]*:|[ \t]*:)[ \t]*`?(?:[-*+][ \t]+)?\[[xX]\][ \t]*(?:\*\*)?Gate[ \t]+{gate_num}[ \t]+Approved(?:\*\*)?\b",
        norm_text, re.I | re.M,
    ))

def _clean_md(text: str) -> str:
    txt = re.sub(r"(?<!\w)_([^_\n]+)_(?!\w)", r"\1", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text.strip()))
    return re.sub(r"\s+", " ", re.sub(r"[`*]+", "", txt)).strip()

def _split_headings(text: str, level: int) -> list[tuple[str, str]]:
    rx, sections, cur_h, cur_ls = re.compile(rf"^{'#' * level}[ \t]+(.+)$"), [], "", []
    for line in text.split("\n"):
        if m := rx.match(line): sections.append((cur_h, "\n".join(cur_ls))); cur_h, cur_ls = m.group(1).strip(), []
        else: cur_ls.append(line)
    return [*sections, (cur_h, "\n".join(cur_ls))]

def _extract_bullets(text: str, limit: int) -> tuple[str, ...]:
    return tuple(list(dict.fromkeys(c for ln in text.split("\n") if (m := _BULLET_LINE_RE.match(ln)) and (c := _clean_md(m.group(1)))))[:limit])

def _first_substantive_line(text: str, *, skip_meta: bool = False) -> str:
    for line in text.split("\n"):
        s = line.strip()
        if not s or s.startswith(("#", ">", "---", "|", "<!--")) or _CHECKBOX_LINE_RE.match(s) or (skip_meta and _META_BULLET_RE.match(s)):
            continue
        if cleaned := _clean_md(re.sub(r"^(?:[-*+]|\d+\.)[ \t]+", "", s)): return cleaned
    return ""

def _parse_gate_1(raw_text: str | None, rel_doc: str | None, kind: WorkItemKind, is_brownfield: bool) -> tuple[Gate1Digest, str]:
    if raw_text is None or rel_doc is None:
        return Gate1Digest(False, None, False, False, False, False, is_brownfield, "", (), (), (), (), 0, 0), ""
    norm = sanitize_markdown_normative(raw_text)
    signed, has_s0 = is_gate_signed_off(norm, 1), bool(_SEC_ZERO_RE.search(norm))
    is_bug_ft = kind in ("BUG", "HOTFIX") and pathlib.PurePosixPath(rel_doc).name.lower() == "01-bug-report.md"
    sections, objective, actions, untouched = _split_headings(norm, 2), "", (), ()
    if has_s0:
        s0_body = next((b for h, b in sections if re.match(r"^0\.[ \t]+Resumen\s+Ejecutivo\s+y\s+Funcional\b", h, re.I)), "")
        for head, body in _split_headings(s0_body, 3):
            low = _clean_md(head).lower()
            if "objetivo" in low and not objective: objective = _first_substantive_line(body)
            elif ("qué se va a hacer" in low or "que se va a hacer" in low) and not actions: actions = _extract_bullets(body, 8)
            elif ("no se toca" in low or "límites" in low or "limites" in low) and not untouched: untouched = _extract_bullets(body, 6)
    if not objective and (s1 := next((b for h, b in sections if re.match(r"^1\.(?:\s|$)", h)), "")): objective = _first_substantive_line(s1)
    if not objective: objective = _first_substantive_line(norm, skip_meta=True)
    if not objective and (mt := re.search(r"^#[ \t]+(.+)$", norm, re.M)): objective = _clean_md(mt.group(1))
    has_plain, reqs, ambs, lines, in_ears, idx = False, [], [], norm.split("\n"), False, {}
    for i, line in enumerate(lines):
        if not (cells := _split_markdown_row(line)): in_ears, idx = False, {}; continue
        if _is_separator_row(cells): continue
        if i + 1 < len(lines) and _is_separator_row(_split_markdown_row(lines[i + 1])):
            nh = [_clean_md(c).lower() for c in cells]
            if any("cláusula ears" in h or "clausula ears" in h or "patrón ears" in h or "patron ears" in h for h in nh):
                pat_i = next((k for k, h in enumerate(nh) if "patrón" in h or "patron" in h or "pattern" in h), -1)
                idx = {"id": next((k for k, h in enumerate(nh) if "id" in h), 0), "pat": pat_i,
                       "ears": next((k for k, h in enumerate(nh) if "cláusula" in h or "clausula" in h or ("ears" in h and k != pat_i)), -1),
                       "plain": next((k for k, h in enumerate(nh) if "en sencillo" in h), -1),
                       "comp": next((k for k, h in enumerate(nh) if "componente" in h or "component" in h), -1)}
                in_ears, has_plain = True, has_plain or (idx["plain"] >= 0)
            else: in_ears = False
            continue
        first_c = _clean_md(cells[0])
        if _AMB_ID_RE.fullmatch(first_c):
            st = _clean_md(cells[-1]) if len(cells) > 1 else ""
            ambs.append(AmbiguityDigestItem(first_c.upper(), st or "Open", re.sub(r"\s+", " ", st).lower() not in _CLOSED_AMB_STATUSES, _clean_md(cells[1]) if len(cells) > 1 else ""))
        elif in_ears and idx.get("id", 0) < len(cells) and (rid := _clean_md(cells[idx["id"]])) and not re.search(r"(?:XXX|###)", rid, re.I):
            val = lambda k: _clean_md(cells[idx[k]]) if 0 <= idx[k] < len(cells) else ""
            ears, plain = val("ears"), val("plain")
            reqs.append(RequirementDigestItem(rid, val("pat"), ears, plain or ears, val("comp")))
    gh = sanitize_markdown_normative(raw_text, keep_gherkin_fences=True)
    bdd = len(re.findall(r"^#{3,6}[ \t]+(?:Escenario|Scenario)\b", gh, re.I | re.M)) + len(re.findall(r"^[ \t]*(?:Escenario|Esquema\s+del\s+escenario|Scenario(?:\s+Outline)?)[ \t]*:", gh, re.I | re.M))
    if bdd == 0 and all(re.search(p, gh, re.I) for p in (r"\b(?:Dado|Given)\b", r"\b(?:Cuando|When)\b", r"\b(?:Entonces|Then)\b")): bdd = 1
    return Gate1Digest(True, rel_doc, signed, has_s0, has_plain, is_bug_ft, is_brownfield, objective, actions, untouched, tuple(reqs), tuple(ambs), sum(a.is_open for a in ambs), bdd), norm

def _has_visual_na(text: str) -> bool:
    return any(_VISUAL_NA_RE.match(ln) for ln in text.split("\n") if not _CHECKBOX_LINE_RE.match(ln) and "|" not in ln and "o evidencia visual" not in ln.lower())

def _extract_subblock_bullets(text: str, marker_re: re.Pattern[str], limit: int = 5) -> tuple[str, ...]:
    collecting, is_bullet, base_ind, out = False, False, -1, []
    for line in text.split("\n"):
        if not collecting:
            if marker_re.search(line): collecting, is_bullet, base_ind = True, bool(_BULLET_LINE_RE.match(line)), len(line) - len(line.lstrip(" \t"))
            continue
        if not line.strip():
            if out: break
            continue
        if re.match(r"^#{2,6}[ \t]+", line) or (is_bullet and len(line) - len(line.lstrip(" \t")) <= base_ind and _BULLET_LINE_RE.match(line)): break
        if (m := _BULLET_LINE_RE.match(line)) and (cleaned := _clean_md(m.group(1))) and cleaned not in out:
            out.append(cleaned)
            if len(out) >= limit: break
    return tuple(out)

def _extract_key_contracts(sections: list[tuple[str, str]]) -> tuple[str, ...]:
    items: list[str] = []
    for head, body in sections:
        if not re.match(r"^[2-5]\.(?:\s|$)", head) or re.search(r"aprobaci[oó]n|dise[ñn]o\s+visual|pruebas", head, re.I): continue
        subs = [_clean_md(m.group(1)) for m in re.finditer(r"^###[ \t]+(.+)$", body, re.M)]
        cands = subs or ([first] if (first := _first_substantive_line(body)) else [])
        items.extend(it for it in cands if it and it not in items)
    return tuple(items[:5])

def _parse_gate_2(raw_text: str | None, rel_doc: str | None, norm_g1: str) -> Gate2Digest:
    if raw_text is None or rel_doc is None:
        screens = tuple(sorted({m.upper() for m in _SCR_ID_RE.findall(norm_g1)}))
        return Gate2Digest(False, None, False, "NA" if _has_visual_na(norm_g1) else ("PENDING" if screens else "NOT_REQUIRED"), screens, (), (), ())
    norm_g2 = sanitize_markdown_normative(raw_text)
    signed, screens, unchecked = is_gate_signed_off(norm_g2, 2), tuple(sorted({m.upper() for m in _SCR_ID_RE.findall(norm_g1 + "\n" + norm_g2)})), bool(_VISUAL_UNCHECKED_RE.search(norm_g2))
    if _VISUAL_APP_A_RE.search(norm_g2) or _VISUAL_APP_B_RE.search(norm_g2): vstat: VisualGateStatus = "APPROVED"
    elif unchecked and screens: vstat = "PENDING"
    elif _has_visual_na(norm_g2) or (not unchecked and _has_visual_na(norm_g1)): vstat = "NA"
    else: vstat = "PENDING" if screens else "NOT_REQUIRED"
    sections = _split_headings(norm_g2, 2)
    if pathlib.PurePosixPath(rel_doc).name.lower() == "02-fix-spec.md":
        s1 = next((b for h, b in sections if re.search(r"causa\s+ra[ií]z", h, re.I)), "")
        s2 = next((b for h, b in sections if re.search(r"(?:dise[ñn]o\s+del\s+fix|parche)", h, re.I)), "")
        s3 = next((b for h, b in sections if re.search(r"test-first|estrategia", h, re.I)), "")
        boundaries, zombies = _extract_bullets(s1, 5), _extract_subblock_bullets(s2, re.compile(r"riesgos\s*/\s*seguridad|mitigaci[oó]n,\s*seguridad", re.I), 5)
        contracts = tuple(c for c in _extract_bullets(s2 + "\n" + s3, 8) if c not in zombies)[:5]
    else:
        boundaries = _extract_subblock_bullets(norm_g2, re.compile(r"frontera(?:s)?\s+productora(?:s)?|producing-boundary", re.I), 5)
        zombies = _extract_subblock_bullets(norm_g2, re.compile(r"plan\s+de\s+limpieza|zero\s+zombie\s+code", re.I), 5)
        contracts = _extract_key_contracts(sections)
    return Gate2Digest(True, rel_doc, signed, vstat, screens, boundaries, contracts, zombies)

def _matches_prefix(p_low: str, roots: Sequence[str]) -> bool:
    return any(p_low == r or p_low.startswith(f"{r}/") for r in roots)
def _is_harness_path(p: str) -> bool:
    return (low := p.lower()) in {"specs/stack.md", "pyproject.toml"} or _matches_prefix(low, (".agents", "scripts", ".githooks", ".github"))
def _is_specs_or_docs_path(p: str) -> bool:
    return (low := p.lower()) in {"readme.md", "changelog.md", "third_party_notices.md"} or _matches_prefix(low, ("specs", "docs", ".sdd", "domains"))
def _is_test_path(p: str) -> bool:
    return _matches_prefix(p.lower(), ("tests", "test", "__tests__"))
def _is_unsafe_target_path(p: str) -> bool:
    return p in {"", "."} or "\x00" in p or ".." in pathlib.PurePosixPath(p).parts or p.startswith(("/", "\\\\?\\", "//?/")) or bool(re.match(r"^[A-Za-z]:", p))

def _parse_gate_3(repo_root: pathlib.Path, raw_text: str | None, rel_doc: str | None, kind: WorkItemKind, target_gates: tuple[int, ...]) -> tuple[Gate3Digest, list[DigestRiskFlag]]:
    if 3 not in target_gates: return Gate3Digest(False, None, False, True, True, None, 0, 0, (), (), (), ()), []
    if raw_text is None or rel_doc is None: return Gate3Digest(False, None, False, False, False, None, 0, 0, (), (), (), ()), []
    signed, risks = is_gate_signed_off(sanitize_markdown_normative(raw_text), 3), []
    try:
        tasks = parse_tasks_text(raw_text, source=rel_doc)
        plan = build_and_validate_dag(tasks)
    except DagError as exc:
        return Gate3Digest(True, rel_doc, signed, False, False, str(exc), 0, 0, (), (), (), ()), [DigestRiskFlag("DAG_VALIDATION_ERROR", "BLOCKER", 3, str(exc))]
    dag_valid, dag_err, raw_paths = True, None, sorted({p for t in tasks for p in t.target_paths})
    if bad_paths := [p for p in raw_paths if _is_unsafe_target_path(p)]:
        dag_valid, dag_err = False, f"Unsafe target path(s) in '{rel_doc}': {', '.join(bad_paths)}"
        risks.append(DigestRiskFlag("DAG_VALIDATION_ERROR", "BLOCKER", 3, dag_err))
    specs_dir, stack_path = repo_root / "specs", repo_root / "specs" / "STACK.md"
    if is_link_or_junction(specs_dir) or is_link_or_junction(stack_path):
        raise GateDigestError("Refusing symlink or junction at specs/ or specs/STACK.md.")
    ownership_cfg: OwnershipMapConfig | None = None
    if stack_path.exists():
        try:
            if (ownership_cfg := parse_ownership_map(stack_path)) is not None: detect_zone_overlaps(ownership_cfg)
        except OwnershipError as exc:
            risks.append(DigestRiskFlag("OWNERSHIP_MAP_INVALID", "BLOCKER", 3, str(exc))); ownership_cfg = None
    safe_paths, write_set = [p for p in raw_paths if p not in bad_paths], []
    for p in safe_paths:
        matched = [z for z in ownership_cfg.zones if any(_paths_overlap(p, zg) for zg in z.paths)] if ownership_cfg else []
        if leg := next((z for z in matched if z.governance == "legacy-readonly"), None):
            write_set.append(WriteSetEntry(p, "legacy-readonly", leg.id, leg.owner))
        elif matched:
            best = (resolve_path_zone(ownership_cfg, p) if ownership_cfg else None) or matched[0]
            write_set.append(WriteSetEntry(p, "governed", best.id, best.owner))
        else:
            write_set.append(WriteSetEntry(p, "harness" if _is_harness_path(p) else ("specs-docs" if _is_specs_or_docs_path(p) else "unowned"), None, None))
    if leg_p := [e.path for e in write_set if e.category == "legacy-readonly"]:
        risks.append(DigestRiskFlag("LEGACY_READONLY_TARGET", "BLOCKER", 3, f"Target(s) intersect legacy-readonly zone: {', '.join(leg_p)}"))
    if har_p := [p for p in safe_paths if _is_harness_path(p)]:
        risks.append(DigestRiskFlag("HARNESS_OR_PROTECTED_TARGET", "INFO" if kind == "FWK" else "WARNING", 3, f"Protected/harness target(s): {', '.join(har_p)}"))
    if ownership_cfg is not None:
        c_roots = derive_candidate_roots(ownership_cfg)
        if unowned := [e.path for e in write_set if e.category == "unowned" and not _is_test_path(e.path) and any(_paths_overlap(e.path, cr) for cr in c_roots)]:
            risks.append(DigestRiskFlag("UNOWNED_WRITE_TARGET", "WARNING", 3, f"Unowned source target(s): {', '.join(unowned)}"))
    if len(write_set) > 12: risks.append(DigestRiskFlag("WIDE_WRITE_SET", "WARNING", 3, f"Write-set spans {len(write_set)} target paths (> 12)."))
    if dag_valid and not tasks: risks.append(DigestRiskFlag("NO_STRUCTURED_DAG_TASKS", "INFO", 3, f"'{rel_doc}' contains no structured DAG tasks."))
    waves = tuple(tuple(t.task_id for t in w) for w in plan.waves)
    specialists = tuple(dict.fromkeys(o for t in tasks for o in (t.owners or ((t.owner,) if t.owner else ()))))
    dod_cmds = tuple(dict.fromkeys(t.dod_command for t in tasks if t.dod_command))
    return Gate3Digest(True, rel_doc, signed, False, dag_valid, dag_err, len(tasks), len(waves), waves, specialists, dod_cmds, tuple(write_set)), risks

def _load_active_state(repo_root: pathlib.Path, *, required: bool) -> dict[str, object] | None:
    agents_dir, state_file = repo_root / ".agents", repo_root / ".agents" / "active_work_item.json"
    if is_link_or_junction(agents_dir) or is_link_or_junction(state_file): raise GateDigestError("State path under '.agents/' cannot be a symlink or junction.")
    if not state_file.exists():
        if required: raise GateDigestError("Missing .agents/active_work_item.json.")
        return None
    if not state_file.is_file(): raise GateDigestError(".agents/active_work_item.json is not a regular file.")
    try: loaded = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc: raise GateDigestError(f"Cannot parse .agents/active_work_item.json: {exc}") from exc
    if not isinstance(loaded, dict): raise GateDigestError(".agents/active_work_item.json root must be a JSON object.")
    return loaded

def _resolve_work_item_context(repo_root: pathlib.Path, work_item_id: str | None, _spec_dir: tuple[pathlib.Path, str] | None, _state: dict[str, object] | None) -> tuple[pathlib.Path, str, str, dict[str, object]]:
    if _spec_dir is not None:
        try: rel_spec = resolve_repo_relative_path(_spec_dir[1], repo_root)
        except ValueError as exc: raise GateDigestError(str(exc)) from exc
        spec_dir = repo_root / rel_spec
        is_m = rel_spec.lower().startswith("specs/micro/")
        if is_link_or_junction(spec_dir) or (not spec_dir.is_file() if is_m else not spec_dir.is_dir()):
            raise GateDigestError(f"Invalid or symlinked spec_dir: '{rel_spec}'.")
        lbl = spec_dir.stem if is_m else spec_dir.name
        return spec_dir, rel_spec, (work_item_id.strip() if work_item_id and work_item_id.strip() else lbl), (_state if isinstance(_state, dict) else {})
    if work_item_id is not None and work_item_id.strip():
        try: spec_dir, rel_spec = sdd_cli._resolve_work_item_spec_dir(repo_root, work_item_id.strip(), None)
        except ValueError as exc: raise GateDigestError(str(exc)) from exc
        lbl, loaded, state = (spec_dir.stem if spec_dir.is_file() else spec_dir.name), _load_active_state(repo_root, required=False), {}
        if loaded is not None:
            st_spec, st_id = str(loaded.get("spec_dir") or "").strip().replace("\\", "/").rstrip("/").lower(), str(loaded.get("active_work_item_id") or "").strip().lower()
            if st_spec == rel_spec.lower() or st_id == lbl.lower() or (st_id and lbl.lower().startswith(st_id + "-")): state = loaded
        return spec_dir, rel_spec, lbl, state
    state = _state if isinstance(_state, dict) else (_load_active_state(repo_root, required=True) or {})
    active_id, status = str(state.get("active_work_item_id") or "").strip(), str(state.get("status") or "").strip().upper()
    if not active_id or active_id.upper() == "IDLE" or status == "IDLE" or active_id.upper().startswith("REL-"):
        raise GateDigestError(f"No active work item available for gate digest (id={active_id!r}, status={status!r}).")
    spec_dir, rel_or_err = sdd_gate_seal._resolve_spec_dir(repo_root, state)
    if spec_dir is None: raise GateDigestError(rel_or_err)
    return spec_dir, rel_or_err, active_id or (spec_dir.stem if spec_dir.is_file() else spec_dir.name), state

def build_gate_digest(
    repo_root: pathlib.Path, work_item_id: str | None = None, *, gates: Sequence[int] | None = None,
    strict_dual_layer: bool = False, _spec_dir: tuple[pathlib.Path, str] | None = None, _state: dict[str, object] | None = None,
) -> GateDigestReport:
    """Build a pure read-only deterministic Decision Digest report for Gates 1..3."""
    repo_root = resolve_safe_repo_root(repo_root, _REPO_ROOT)
    explicit_gates = tuple(sorted(set(gates))) if gates is not None else None
    if gates is not None and (not explicit_gates or any(g not in (1, 2, 3) for g in explicit_gates)):
        raise GateDigestError(f"Invalid gates selection {gates!r}; expected non-empty subset of (1, 2, 3).")
    spec_dir, rel_spec, eff_id, state = _resolve_work_item_context(repo_root, work_item_id, _spec_dir, _state)
    if spec_dir.is_file():
        return _load_micro_change().build_micro_gate_digest(repo_root, spec_dir, rel_spec, state=state, gates=explicit_gates)
    try:
        for entry in sorted(spec_dir.iterdir()):
            if is_link_or_junction(entry): raise GateDigestError(f"Symlink or junction forbidden inside spec_dir '{rel_spec}': {entry.name}")
    except OSError as exc: raise GateDigestError(f"Cannot inspect spec_dir '{rel_spec}': {exc}") from exc
    if not (kind_m := _WORK_ITEM_KIND_RE.match(spec_dir.name) or _WORK_ITEM_KIND_RE.match(eff_id)): raise GateDigestError(f"Cannot determine work item kind from '{spec_dir.name}'.")
    kind: WorkItemKind = kind_m.group(1).upper()  # type: ignore[assignment]
    if (gate_seals_raw := state.get("gate_seals")) is not None and not isinstance(gate_seals_raw, dict): raise GateDigestError("'gate_seals' in active_work_item.json must be a JSON object.")
    gate_seals, gate_files = (gate_seals_raw if isinstance(gate_seals_raw, dict) else {}), sdd_gate_seal.find_work_item_gate_files(spec_dir)
    target_gates = sdd_gate_seal._resolve_target_gates(spec_dir, state, gate_seals, gate_files)
    requested_gates = explicit_gates if explicit_gates is not None else target_gates
    raw_docs: dict[int, str | None] = {1: None, 2: None, 3: None}; rel_docs: dict[int, str | None] = {1: None, 2: None, 3: None}
    seal_status: dict[str, SealState] = {}; risks: list[DigestRiskFlag] = []
    for g in (1, 2, 3):
        if g not in target_gates: seal_status[str(g)] = "EXEMPT"; continue
        if (doc := gate_files.get(g)) is None or not doc.is_file():
            seal_status[str(g)] = "UNSEALED"; risks.append(DigestRiskFlag("MISSING_GATE_ARTIFACT", "BLOCKER", g, f"Missing Gate {g} artifact in '{rel_spec}'.")); continue
        try: raw = doc.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc: raise GateDigestError(f"Cannot read Gate {g} artifact '{doc.name}': {exc}") from exc
        raw_docs[g], rel_docs[g] = raw, doc.relative_to(repo_root).as_posix()
        inline = sdd_gate_seal.extract_inline_gate_seal(raw, g)
        raw_st = gate_seals.get(str(g)) if str(g) in gate_seals else gate_seals.get(g, state.get(f"gate_{g}_sha256"))
        st_seal = sdd_gate_seal._normalize_seal_value(raw_st) if raw_st is not None else None
        if inline == "INVALID" or st_seal == "INVALID":
            seal_status[str(g)] = "MALFORMED"; risks.append(DigestRiskFlag("MALFORMED_GATE_SEAL", "BLOCKER", g, f"Malformed gate seal in Gate {g} ('{doc.name}')."))
        else:
            actual, expected = sdd_gate_seal.compute_gate_doc_sha256(raw), st_seal or inline
            if (st_seal and inline and st_seal.lower() != inline.lower()) or (expected and expected.lower() != actual.lower()):
                seal_status[str(g)] = "STALE"; risks.append(DigestRiskFlag("TAMPERED_GATE_SEAL", "BLOCKER", g, f"Gate {g} artifact '{doc.name}' changed since last seal."))
            else:
                seal_status[str(g)] = "SEALED" if expected else "UNSEALED"
    g1, norm_g1 = _parse_gate_1(raw_docs[1], rel_docs[1], kind, sdd_gate_seal.is_brownfield_mined_baseline(spec_dir))
    g2 = _parse_gate_2(raw_docs[2], rel_docs[2], norm_g1)
    g3, g3_risks = _parse_gate_3(repo_root, raw_docs[3], rel_docs[3], kind, target_gates)
    if g1.open_ambiguities_count > 0: risks.append(DigestRiskFlag("OPEN_AMBIGUITIES", "BLOCKER", 1, f"Open ambiguities in Gate 1: {', '.join(a.amb_id for a in g1.ambiguities if a.is_open)}."))
    if g1.present and kind in ("FEAT", "CR", "FWK") and not (g1.has_section_zero and g1.has_plain_column):
        risks.append(DigestRiskFlag("LEGACY_SINGLE_LAYER_SPEC", "BLOCKER" if strict_dual_layer else "INFO", 1, "Gate 1 lacks dual-layer §0 and/or 'En Sencillo' column."))
    if g1.present and g1.is_bug_fast_track: risks.append(DigestRiskFlag("FAST_TRACK_BUG_SPEC", "INFO", 1, f"Fast-track bug report ({rel_docs[1]})."))
    if g2.visual_gate_status == "PENDING": risks.append(DigestRiskFlag("UNAPPROVED_VISUAL_GATE", "BLOCKER", 2, f"Unapproved Sub-Gate 2V screens: {', '.join(g2.detected_screens)}."))
    risks.extend(g3_risks)
    in_scope_blockers = [r for r in risks if r.severity == "BLOCKER" and (r.gate is None or r.gate in requested_gates)]
    active_req, g_map = [g for g in requested_gates if g in target_gates], {1: g1, 2: g2, 3: g3}
    if in_scope_blockers: readiness: ReadinessStatus = "BLOCKED"
    elif all(seal_status[str(g)] == "EXEMPT" for g in requested_gates): readiness = "EXEMPT"
    elif any((not g_map[g].present) or (not g_map[g].signed_off) for g in active_req): readiness = "PENDING_SIGNATURES"
    elif active_req and all(seal_status[str(g)] == "SEALED" for g in active_req): readiness = "SEALED"
    else: readiness = "READY_TO_SEAL"
    return GateDigestReport(eff_id, kind, rel_spec, target_gates, requested_gates, readiness, g1, g2, g3, tuple(risks), seal_status)

def assert_no_digest_blockers(report: GateDigestReport, *, gates: Sequence[int] | None = None, ignore_codes: Collection[str] = ()) -> None:
    """Fail-closed guard raising GateDigestError if applicable BLOCKER flags exist."""
    scope, ignored = tuple(gates) if gates is not None else report.requested_gates, frozenset(ignore_codes)
    if applicable := [r for r in report.risks if r.severity == "BLOCKER" and r.code not in ignored and (r.gate is None or r.gate in scope)]:
        raise GateDigestError("SDD Decision Digest Blocker(s): " + "; ".join(f"[{r.code}] {r.detail}" for r in applicable))

def render_gate_digest(report: GateDigestReport, fmt: DigestFormat = "text") -> str:
    """Render GateDigestReport deterministically in 'text', 'markdown', or 'json'."""
    if fmt == "json": return json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n"
    h1, end1, h2, end2 = ("# ", "", "## ", "") if fmt == "markdown" else ("=== ", " ===", "\n-- ", " --")
    seals_str = f"MICRO={report.seal_status['micro']}" if report.work_item_kind == "MICRO" else ", ".join(f"G{g}={report.seal_status[str(g)]}" for g in (1, 2, 3))
    lines = [
        f"{h1}SDD Decision Digest: {report.work_item_id} ({report.work_item_kind}){end1}",
        f"- Readiness: {report.overall_readiness} | Target Gates: {list(report.target_gates)} | Requested: {list(report.requested_gates)}",
        f"- Spec Dir: {report.spec_dir} | Seals: {seals_str}",
    ]
    if 1 in report.requested_gates:
        g1 = report.gate_1
        lines.extend([f"{h2}Gate 1 (Functional){end2}", f"- Doc: {g1.doc_path or 'MISSING'} | Signed-off: {g1.signed_off} | §0: {g1.has_section_zero} | En Sencillo: {g1.has_plain_column}", *([f"- Objective: {g1.objective}"] if g1.objective else []), *(f"  * Action: {pt}" for pt in g1.action_points), *(f"  * Out-of-scope: {lim}" for lim in g1.untouched_limits), *(f"  * {req.req_id}: {req.plain_summary}" for req in g1.requirements), f"- Ambiguities: {g1.open_ambiguities_count} open / {len(g1.ambiguities)} total | BDD Scenarios: {g1.bdd_scenarios_count}"])
    if 2 in report.requested_gates:
        g2 = report.gate_2
        lines.extend([f"{h2}Gate 2 (Technical & Visual){end2}", f"- Doc: {g2.doc_path or 'MISSING'} | Signed-off: {g2.signed_off} | Sub-Gate 2V: {g2.visual_gate_status} | Screens: {', '.join(g2.detected_screens) or 'None'}", *(f"  * Boundary: {b}" for b in g2.producing_boundaries), *(f"  * Contract: {c}" for c in g2.key_contracts), *(f"  * Cleanup: {z}" for z in g2.zero_zombie_plan)])
    if 3 in report.requested_gates:
        g3 = report.gate_3
        lines.append(f"{h2}Gate 3 (Execution DAG & Write-Set){end2}")
        lines.extend(["- Status: EXEMPT (brownfield-mined baseline)"] if g3.exempt_brownfield else [f"- Doc: {g3.doc_path or 'MISSING'} | Signed-off: {g3.signed_off} | DAG Valid: {g3.dag_valid} ({g3.task_count} tasks, {g3.wave_count} waves)", f"- Specialists: {', '.join(g3.specialists) or 'None'} | DoD Commands: {len(g3.dod_commands)}", *(f"  * {ws.path} [{ws.category}{f' ({ws.zone_id}/@{ws.owner})' if ws.zone_id else ''}]" for ws in g3.write_set)])
    scoped = [r for r in report.risks if report._in_scope(r)]
    lines.append(f"{h2}Risks ({len(report.blockers)} blockers, {len(report.warnings)} warnings){end2}")
    lines.extend([f"- [{r.severity}][{f'Gate {r.gate}' if r.gate is not None else 'Global'}] {r.code}: {r.detail}" for r in scoped] or ["- Risks: 0 blockers, 0 warnings"])
    return "\n".join(lines) + "\n"

def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SDD Decision Digest CLI (FWK-024)")
    for opt, kw in (
        ("--repo-root", {"type": pathlib.Path, "default": _REPO_ROOT, "help": "Repository root path."}),
        ("--work-item", {"type": str, "default": None, "help": "Explicit work item ID (default: active)."}),
        ("--gate", {"choices": ("1", "2", "3", "all"), "default": "all", "help": "Gate filter (1, 2, 3, or all)."}),
        ("--format", {"choices": ("text", "markdown", "json"), "default": "text", "help": "Output format."}),
        ("--require-clean", {"action": "store_true", "help": "Exit 1 if any BLOCKER flag is present."}),
        ("--strict", {"action": "store_true", "help": "Exit 1 if any BLOCKER or WARNING flag is present."}),
        ("--strict-dual-layer", {"action": "store_true", "help": "Escalate missing §0/En Sencillo to BLOCKER and exit 1 on blockers."}),
    ):
        parser.add_argument(opt, **kw)
    args = parser.parse_args(list(argv) if argv is not None else None)
    try: report = build_gate_digest(args.repo_root, args.work_item, gates=None if args.gate == "all" else (int(args.gate),), strict_dual_layer=args.strict_dual_layer)
    except GateDigestError as exc: print(f"[ERROR] {exc}", file=sys.stderr); return 1
    print(render_gate_digest(report, args.format), end="")
    return 1 if (args.strict and (report.blockers or report.warnings)) or ((args.require_clean or args.strict_dual_layer) and report.blockers) else 0

if __name__ == "__main__":
    sys.exit(main())
