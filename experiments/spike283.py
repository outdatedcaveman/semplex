"""Spike 283: formula size vs threshold-circuit cost at n = 3 (OC6).

python -m experiments.spike283 run   -> experiments/results/spike283.json
"""
from __future__ import annotations

import itertools
import json
import pathlib
import re
import sys

from scipy.stats import spearmanr

from experiments.spike278 import npn_orbit_ids

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike283.json"


def atlas_n3():
    rows = []
    for line in (ROOT / "atlas" / "PERIODIC_TABLE_n3.md").read_text().split("\n"):
        m = re.match(r"\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*0x([0-9a-f]+)\s*\|", line)
        if m:
            rows.append({"cost": int(m.group(1)), "name": m.group(2), "tt": int(m.group(3), 16)})
    assert len(rows) == 14, len(rows)
    return rows


def run():
    L = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike278.json").read_text())["L"].items()}
    oid = npn_orbit_ids()
    classes = []
    for r in atlas_n3():
        members = [f for f in range(256) if oid[f] == oid[r["tt"]]]
        Ls = {L[f] for f in members if f in L}
        known = len(Ls) == 1 and all(f in L for f in members)
        classes.append({**r, "L": (Ls.pop() if known else None), "n_members": len(members)})
    known = [c for c in classes if c["L"] is not None]
    excluded = [c["name"] for c in classes if c["L"] is None]
    N = len(known)
    best, best_line = 0, None
    pts = [(c["L"] + 1, c["cost"]) for c in known]
    for (x1, y1), (x2, y2) in itertools.combinations(pts, 2):
        if x1 == x2:
            continue
        a = (y2 - y1) / (x2 - x1)
        b = y1 - a * x1
        hits = sum(1 for x, y in pts if abs(a * x + b - y) < 1e-9)
        if hits > best:
            best, best_line = hits, (a, b)
    # also horizontal lines (a = 0)
    for y0 in {y for _, y in pts}:
        hits = sum(1 for _, y in pts if y == y0)
        if hits > best:
            best, best_line = hits, (0.0, float(y0))
    rho = float(spearmanr([c["L"] for c in known], [c["cost"] for c in known]).correlation)
    v1 = "HELD" if best >= N - 2 else ("BROKEN" if best < N / 2 else "NEITHER")
    v2 = "HELD" if rho >= 0.9 else ("BROKEN" if rho < 0.5 else "NEITHER")
    out = {"classes": classes, "excluded_unknown_L": excluded, "N": N, "best_line": best_line,
           "best_hits": best, "spearman": rho, "verdicts": {"H283.1": v1, "H283.2": v2}}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("excluded_unknown_L", "N", "best_line", "best_hits", "spearman", "verdicts")}, indent=1))
    for c in classes:
        print(c["cost"], c["L"], c["name"])


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
