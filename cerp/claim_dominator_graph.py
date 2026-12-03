"""Work Order G-B: Lean 4 declaration dependency & immediate-dominator graph (after riemann-proof-map).

Indexes Lean 4 declarations across proofs/lean/ and proofs/lean-mathlib/, extracts
inter-declaration dependency edges, joins them with claims/REGISTER.md, claims/GAPS.json,
and claims/RUNS.json, computes exact immediate dominators (Cooper-Harvey-Kennedy), and
reports reverse-reachability blast-radius sets for any claim, Spike, or Lean declaration.

Run:
  python -m cerp.claim_dominator_graph --check
  python -m cerp.claim_dominator_graph --blast-radius Spike14
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from collections import defaultdict, deque

from cerp.readback_audit import (
    BACKTICK_IDENT_RE,
    CLAIM_FILES,
    DECL_RE,
    FILE_DECL_REF_RE,
    LEAN_DIRS,
    LEAN_FILE_RE,
    ROOT,
    strip_lean_comments_and_strings,
)

GAPS_PATH = ROOT / "claims" / "GAPS.json"
RUNS_PATH = ROOT / "claims" / "RUNS.json"
IDENT_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_']*)\b")
CLAIM_ID_RE = re.compile(r"\b(P\d{3})\b")
SPIKE_REF_RE = re.compile(r"\bSpike\s+(\d+[a-z]?)\b|\bS(\d{2})\b", re.IGNORECASE)


def extract_lean_dependency_graph(
    lean_dirs: tuple[pathlib.Path, ...] = LEAN_DIRS,
    root: pathlib.Path = ROOT,
) -> dict:
    """Extract Lean declaration nodes (`file:name`) and intra/cross-file dependency edges."""
    decls: list[dict] = []
    name_to_ids: dict[str, list[str]] = defaultdict(list)
    by_file_name: dict[tuple[str, str], str] = {}

    raw_blocks: list[tuple[str, str, str, int, list[str]]] = []
    for d in lean_dirs:
        if not d.exists():
            continue
        for path in sorted(d.glob("*.lean")):
            rel = path.relative_to(root).as_posix()
            base = path.name
            stripped = strip_lean_comments_and_strings(path.read_text(encoding="utf-8", errors="ignore"))
            headers: list[tuple[int, str, str]] = []
            for idx, line in enumerate(stripped):
                m = DECL_RE.match(line)
                if m:
                    headers.append((idx, m.group(1), m.group(2)))
            for hi, (start_idx, kind, name) in enumerate(headers):
                end_idx = headers[hi + 1][0] if hi + 1 < len(headers) else len(stripped)
                nid = f"{base}:{name}"
                decls.append({"id": nid, "file": rel, "base": base, "line": start_idx + 1, "kind": kind, "name": name})
                name_to_ids[name].append(nid)
                by_file_name[(base, name)] = nid
                raw_blocks.append((nid, base, name, start_idx + 1, stripped[start_idx:end_idx]))

    edges: dict[str, set[str]] = defaultdict(set)
    for src_id, src_base, src_name, _, body_lines in raw_blocks:
        body_text = "\n".join(body_lines)
        for tok in IDENT_RE.findall(body_text):
            if tok == src_name:
                continue
            same_file_target = by_file_name.get((src_base, tok))
            if same_file_target and same_file_target != src_id:
                edges[src_id].add(same_file_target)
                continue
            cands = name_to_ids.get(tok)
            if cands and len(cands) == 1 and cands[0] != src_id:
                edges[src_id].add(cands[0])

    return {
        "nodes": decls,
        "edges": {k: sorted(v) for k, v in edges.items()},
        "name_to_ids": dict(name_to_ids),
        "by_file_name": by_file_name,
    }


def _parse_claim_and_gap_links(
    lean_graph: dict,
    claim_files: tuple[pathlib.Path, ...] = CLAIM_FILES,
    gaps_path: pathlib.Path = GAPS_PATH,
    runs_path: pathlib.Path = RUNS_PATH,
) -> dict:
    """Link P-claims, Gaps, and Spikes to Lean declarations and to one another."""
    by_file_name = lean_graph["by_file_name"]
    name_to_ids = lean_graph["name_to_ids"]
    claim_edges: dict[str, set[str]] = defaultdict(set)
    claim_meta: dict[str, dict] = {}

    for cpath in claim_files:
        if not cpath.exists():
            continue
        for line in cpath.read_text(encoding="utf-8", errors="ignore").splitlines():
            m_row = re.match(r"^\|\s*(P\d{3})\s*\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|", line)
            if m_row:
                cid = m_row.group(1)
                stmt, status, scope, evidence, deps = (m_row.group(k).strip() for k in range(2, 7))
                cnode = f"claim:{cid}"
                claim_meta[cnode] = {"kind": "claim", "id": cid, "status": status, "statement": stmt[:160]}

                # Claim -> dependency claims
                for dep_p in CLAIM_ID_RE.findall(deps):
                    if dep_p != cid:
                        claim_edges[cnode].add(f"claim:{dep_p}")

                # Claim -> referenced spikes
                for m_sp in SPIKE_REF_RE.finditer(evidence + " " + deps):
                    sp = (m_sp.group(1) or m_sp.group(2)).lstrip("0") or "0"
                    claim_edges[cnode].add(f"spike:{sp}")

                # Claim -> Lean declarations (File.lean:decl or backticked decls with .lean on row)
                for fname, sym in FILE_DECL_REF_RE.findall(line):
                    tgt = by_file_name.get((fname, sym))
                    if tgt:
                        claim_edges[cnode].add(tgt)
                lean_files = LEAN_FILE_RE.findall(line)
                if lean_files:
                    for sym in BACKTICK_IDENT_RE.findall(line):
                        matched = [by_file_name[(lf, sym)] for lf in lean_files if (lf, sym) in by_file_name]
                        if not matched and len(name_to_ids.get(sym, [])) == 1:
                            matched = name_to_ids[sym]
                        for tgt in matched:
                            claim_edges[cnode].add(tgt)

    if gaps_path.exists():
        gaps = json.loads(gaps_path.read_text(encoding="utf-8")).get("gaps", [])
        for g in gaps:
            gnode = f"gap:{g['id']}"
            claim_meta[gnode] = {"kind": "gap", "id": g["id"], "status": g.get("status", ""), "serves": g.get("serves", "")}
            for cid in g.get("claims", []):
                claim_edges[gnode].add(f"claim:{cid}")

    if runs_path.exists():
        runs = json.loads(runs_path.read_text(encoding="utf-8")).get("runs", [])
        for r in runs:
            sp = str(r.get("spike", "")).strip()
            if not sp:
                continue
            snode = f"spike:{sp}"
            claim_meta[snode] = {"kind": "spike", "id": sp, "overall": r.get("overall", "")}
            for cid in r.get("claims", []):
                claim_edges[f"claim:{cid}"].add(snode)

    return {"edges": {k: sorted(v) for k, v in claim_edges.items()}, "meta": claim_meta}


def compute_dominators(edges: dict[str, list[str]], roots: list[str]) -> dict[str, str]:
    """Compute exact immediate dominators (Cooper-Harvey-Kennedy) from virtual root `__ROOT__`."""
    ROOT_ID = "__ROOT__"
    adj: dict[str, list[str]] = defaultdict(list, {k: list(v) for k, v in edges.items()})
    adj[ROOT_ID] = list(dict.fromkeys(roots))

    # Iterative DFS postorder
    visited: set[str] = set()
    postorder: list[str] = []
    stack: list[tuple[str, int]] = [(ROOT_ID, 0)]
    visited.add(ROOT_ID)
    while stack:
        u, idx = stack[-1]
        nbrs = adj.get(u, ())
        if idx < len(nbrs):
            stack[-1] = (u, idx + 1)
            v = nbrs[idx]
            if v not in visited:
                visited.add(v)
                stack.append((v, 0))
        else:
            postorder.append(u)
            stack.pop()

    rpo = list(reversed(postorder))
    rpo_num = {u: i for i, u in enumerate(rpo)}
    preds: dict[str, list[str]] = defaultdict(list)
    for u in rpo:
        for v in adj.get(u, ()):
            if v in rpo_num:
                preds[v].append(u)

    idom: dict[str, str] = {ROOT_ID: ROOT_ID}

    def _intersect(b1: str, b2: str) -> str:
        f1, f2 = b1, b2
        while f1 != f2:
            while rpo_num[f1] > rpo_num[f2]:
                f1 = idom[f1]
            while rpo_num[f2] > rpo_num[f1]:
                f2 = idom[f2]
        return f1

    changed = True
    while changed:
        changed = False
        for u in rpo[1:]:
            processed = [p for p in preds.get(u, ()) if p in idom]
            if not processed:
                continue
            new_idom = processed[0]
            for p in processed[1:]:
                new_idom = _intersect(p, new_idom)
            if idom.get(u) != new_idom:
                idom[u] = new_idom
                changed = True

    return {k: v for k, v in idom.items() if k != ROOT_ID}


def blast_radius(edges: dict[str, list[str]], target: str) -> list[str]:
    """Return every upstream node whose dependency paths reach `target` (excluding `target`)."""
    rev: dict[str, list[str]] = defaultdict(list)
    for u, vs in edges.items():
        for v in vs:
            rev[v].append(u)
    seen: set[str] = {target}
    q = deque([target])
    out: list[str] = []
    while q:
        cur = q.popleft()
        for par in rev.get(cur, ()):
            if par not in seen:
                seen.add(par)
                out.append(par)
                q.append(par)
    return sorted(out)


def build_program_graph() -> dict:
    """Build combined Lean + Claim + Gap + Spike dependency & dominator graph."""
    lean_g = extract_lean_dependency_graph()
    claim_links = _parse_claim_and_gap_links(lean_g)

    all_edges: dict[str, list[str]] = defaultdict(list)
    for k, vs in lean_g["edges"].items():
        all_edges[k].extend(vs)
    for k, vs in claim_links["edges"].items():
        all_edges[k].extend(vs)
    all_edges_clean = {k: sorted(set(v)) for k, v in all_edges.items()}

    # Program roots: gaps + claims + any zero-in-degree Lean declarations
    indeg: dict[str, int] = defaultdict(int)
    for vs in all_edges_clean.values():
        for v in vs:
            indeg[v] += 1
    roots = sorted(
        {k for k in claim_links["edges"] if k.startswith(("gap:", "claim:"))}
        | {n["id"] for n in lean_g["nodes"] if indeg[n["id"]] == 0}
    )

    idom = compute_dominators(all_edges_clean, roots)
    # Count direct & total dominated subtree sizes
    dom_children: dict[str, list[str]] = defaultdict(list)
    for node, parent in idom.items():
        if parent != "__ROOT__":
            dom_children[parent].append(node)

    # Top foundational bottleneck Lean declarations by downstream blast radius
    in_edge_count: dict[str, int] = defaultdict(int)
    for vs in all_edges_clean.values():
        for v in vs:
            in_edge_count[v] += 1

    top_lean_hubs = sorted(
        ((n["id"], in_edge_count[n["id"]], len(blast_radius(all_edges_clean, n["id"]))) for n in lean_g["nodes"]),
        key=lambda r: (-r[2], -r[1], r[0]),
    )[:15]

    return {
        "n_lean_decls": len(lean_g["nodes"]),
        "n_lean_edges": sum(len(v) for v in lean_g["edges"].values()),
        "n_claim_gap_spike_nodes": len(claim_links["meta"]),
        "n_claim_link_edges": sum(len(v) for v in claim_links["edges"].values()),
        "n_dominated_nodes": len(idom),
        "top_bottleneck_decls": [
            {"decl": d, "direct_dependents": dd, "transitive_blast_radius": tr, "idom": idom.get(d)}
            for d, dd, tr in top_lean_hubs
        ],
        "edges": all_edges_clean,
        "idom": idom,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lean 4 claim/declaration dominator & blast-radius graph (G-B).")
    parser.add_argument("--check", action="store_true", help="Print graph & dominator summary and exit 0.")
    parser.add_argument("--blast-radius", type=str, default=None, help="Show affected claims/gaps/theorems for node ID.")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary (without giant edge map).")
    args = parser.parse_args(argv)

    g = build_program_graph()
    if args.blast_radius:
        target = args.blast_radius
        if not (":" in target) and target.startswith("P") and target[1:].isdigit():
            target = f"claim:{target}"
        affected = blast_radius(g["edges"], target)
        if args.json:
            print(json.dumps({"target": target, "n_affected": len(affected), "affected": affected}, indent=1))
        else:
            print(f"blast_radius({target}): {len(affected)} affected node(s): {affected[:25]}")
        return 0

    summary = {k: v for k, v in g.items() if k not in ("edges", "idom")}
    if args.json:
        print(json.dumps(summary, indent=1))
    else:
        print(
            f"claim_dominator_graph: {g['n_lean_decls']} Lean decls, {g['n_lean_edges']} Lean dep edges, "
            f"{g['n_claim_gap_spike_nodes']} ledger nodes, {g['n_claim_link_edges']} ledger edges, "
            f"{g['n_dominated_nodes']} nodes in dominator tree"
        )
        for row in g["top_bottleneck_decls"][:5]:
            print(
                f"  bottleneck {row['decl']} direct={row['direct_dependents']} "
                f"blast={row['transitive_blast_radius']} idom={row['idom']}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
