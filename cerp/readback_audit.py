"""WP-5: Lean declaration index, proof-hole hygiene, and claim readback anchor auditor.

Inspired by nasqret/readback (v0.9.0): indexes all Lean 4 declarations across proofs/lean/
and proofs/lean-mathlib/ with exact (file, line) locations, checks for forbidden proof-hole
tokens outside comments/strings, and validates explicit `File.lean:decl` or backticked Lean
declaration citations inside claims/*.md.

Run:
  python -m cerp.readback_audit --check
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from dataclasses import asdict, dataclass

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEAN_DIRS = (ROOT / "proofs" / "lean", ROOT / "proofs" / "lean-mathlib")
CLAIM_FILES = (ROOT / "claims" / "REGISTER.md", ROOT / "claims" / "PROPOSED.md")

DECL_RE = re.compile(
    r"^\s*(?:private\s+|protected\s+|noncomputable\s+|partial\s+|unsafe\s+)*"
    r"(theorem|lemma|def|structure|inductive|abbrev|class|instance)\s+([A-Za-z_][A-Za-z0-9_']*)"
)
FORBIDDEN_RE = re.compile(r"\b(sorry|admit|axiom|native_decide)\b")
FILE_DECL_REF_RE = re.compile(r"([A-Za-z0-9_]+\.lean):([A-Za-z_][A-Za-z0-9_']*)")
LEAN_FILE_RE = re.compile(r"([A-Za-z0-9_]+\.lean)\b")
BACKTICK_IDENT_RE = re.compile(r"`([A-Za-z_][A-Za-z0-9_']*)`")


@dataclass
class LeanDecl:
    file: str
    line: int
    kind: str
    name: str


@dataclass
class ForbiddenHit:
    file: str
    line: int
    token: str
    text: str


def strip_lean_comments_and_strings(source: str) -> list[str]:
    """Return lines with `--`, `/- ... -/` comments and string literals blanked (preserving line count)."""
    out: list[str] = []
    n = len(source)
    i = 0
    block_depth = 0
    in_string = False
    buf: list[str] = []

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if in_string:
            if ch == "\\" and i + 1 < n:
                buf.append("  ")
                i += 2
                continue
            if ch == '"':
                in_string = False
            buf.append("\n" if ch == "\n" else " ")
            i += 1
        elif block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                buf.append("  ")
                i += 2
            elif ch == "-" and nxt == "/":
                block_depth -= 1
                buf.append("  ")
                i += 2
            else:
                buf.append("\n" if ch == "\n" else " ")
                i += 1
        else:
            if ch == "/" and nxt == "-":
                block_depth += 1
                buf.append("  ")
                i += 2
            elif ch == "-" and nxt == "-":
                while i < n and source[i] != "\n":
                    buf.append(" ")
                    i += 1
            elif ch == '"':
                in_string = True
                buf.append(" ")
                i += 1
            else:
                buf.append(ch)
                i += 1

    return "".join(buf).splitlines()


def index_lean_declarations(
    lean_dirs: tuple[pathlib.Path, ...] = LEAN_DIRS,
    root: pathlib.Path = ROOT,
) -> tuple[list[LeanDecl], list[ForbiddenHit]]:
    """Index declarations and scan stripped code lines for forbidden tokens."""
    decls: list[LeanDecl] = []
    hits: list[ForbiddenHit] = []
    for d in lean_dirs:
        if not d.exists():
            continue
        for path in sorted(d.glob("*.lean")):
            rel = path.relative_to(root).as_posix()
            raw = path.read_text(encoding="utf-8", errors="ignore")
            stripped_lines = strip_lean_comments_and_strings(raw)
            for lineno, line in enumerate(stripped_lines, start=1):
                m_decl = DECL_RE.match(line)
                if m_decl:
                    decls.append(LeanDecl(file=rel, line=lineno, kind=m_decl.group(1), name=m_decl.group(2)))
                m_bad = FORBIDDEN_RE.search(line)
                if m_bad:
                    hits.append(ForbiddenHit(file=rel, line=lineno, token=m_bad.group(1), text=line.strip()))
    return decls, hits


def verify_explicit_file_decl_anchors(
    decls: list[LeanDecl],
    claim_files: tuple[pathlib.Path, ...] = CLAIM_FILES,
    root: pathlib.Path = ROOT,
) -> tuple[list[dict], list[dict]]:
    """Check explicit `File.lean:decl_name` anchors inside claim ledgers."""
    by_basename: dict[str, dict[str, list[LeanDecl]]] = {}
    for dec in decls:
        base = pathlib.Path(dec.file).name
        by_basename.setdefault(base, {}).setdefault(dec.name, []).append(dec)

    resolved: list[dict] = []
    broken: list[dict] = []
    for cpath in claim_files:
        if not cpath.exists():
            continue
        crel = cpath.relative_to(root).as_posix()
        for lineno, line in enumerate(cpath.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            for fname, sym in FILE_DECL_REF_RE.findall(line):
                matches = by_basename.get(fname, {}).get(sym, [])
                if matches:
                    resolved.append({
                        "claim_file": crel,
                        "claim_line": lineno,
                        "ref": f"{fname}:{sym}",
                        "target": f"{matches[0].file}:{matches[0].line}",
                    })
                else:
                    broken.append({
                        "claim_file": crel,
                        "claim_line": lineno,
                        "ref": f"{fname}:{sym}",
                    })
    return resolved, broken


def verify_contextual_lean_anchors(
    decls: list[LeanDecl],
    claim_files: tuple[pathlib.Path, ...] = CLAIM_FILES,
    root: pathlib.Path = ROOT,
) -> list[dict]:
    """Resolve backticked Lean declaration names on claim lines that cite `.lean` files."""
    by_basename: dict[str, dict[str, list[LeanDecl]]] = {}
    by_name: dict[str, list[LeanDecl]] = {}
    for dec in decls:
        base = pathlib.Path(dec.file).name
        by_basename.setdefault(base, {}).setdefault(dec.name, []).append(dec)
        by_name.setdefault(dec.name, []).append(dec)

    resolved: list[dict] = []
    seen_pairs: set[tuple[str, int, str]] = set()
    for cpath in claim_files:
        if not cpath.exists():
            continue
        crel = cpath.relative_to(root).as_posix()
        for lineno, line in enumerate(cpath.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            lean_files = LEAN_FILE_RE.findall(line)
            if not lean_files:
                continue
            for sym in BACKTICK_IDENT_RE.findall(line):
                matches: list[LeanDecl] = []
                for lf in lean_files:
                    matches.extend(by_basename.get(lf, {}).get(sym, []))
                if not matches and len(by_name.get(sym, [])) == 1:
                    matches = by_name[sym]
                if matches:
                    key = (crel, lineno, sym)
                    if key in seen_pairs:
                        continue
                    seen_pairs.add(key)
                    resolved.append({
                        "claim_file": crel,
                        "claim_line": lineno,
                        "sym": sym,
                        "target": f"{matches[0].file}:{matches[0].line}",
                    })
    return resolved


def audit(
    lean_dirs: tuple[pathlib.Path, ...] = LEAN_DIRS,
    claim_files: tuple[pathlib.Path, ...] = CLAIM_FILES,
    root: pathlib.Path = ROOT,
) -> dict:
    """Run full Lean declaration index, hole scan, and claim readback anchor audit."""
    decls, hits = index_lean_declarations(lean_dirs=lean_dirs, root=root)
    resolved, broken = verify_explicit_file_decl_anchors(decls, claim_files=claim_files, root=root)
    ctx_resolved = verify_contextual_lean_anchors(decls, claim_files=claim_files, root=root)
    return {
        "n_lean_files": len({d.file for d in decls}),
        "n_declarations": len(decls),
        "n_forbidden_hits": len(hits),
        "forbidden_hits": [asdict(h) for h in hits],
        "n_explicit_anchors_resolved": len(resolved),
        "n_explicit_anchors_broken": len(broken),
        "broken_anchors": broken,
        "sample_resolved_anchors": resolved[:10],
        "n_contextual_lean_anchors_resolved": len(ctx_resolved),
        "sample_contextual_anchors": ctx_resolved[:15],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit Lean declarations and claim readback anchors.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if forbidden holes or broken anchors exist.")
    parser.add_argument("--json", action="store_true", help="Emit full JSON summary.")
    args = parser.parse_args(argv)
    report = audit()
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        print(
            f"readback_audit: {report['n_lean_files']} files, {report['n_declarations']} decls, "
            f"{report['n_forbidden_hits']} forbidden hole(s), "
            f"{report['n_explicit_anchors_resolved']} explicit anchor(s) resolved, "
            f"{report['n_contextual_lean_anchors_resolved']} contextual Lean anchor(s) resolved, "
            f"{report['n_explicit_anchors_broken']} broken"
        )
    if args.check and (report["n_forbidden_hits"] > 0 or report["n_explicit_anchors_broken"] > 0):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
