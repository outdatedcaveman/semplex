"""Spike 162 (pre-registered in SPIKE_162_REPORT.md): depth-2 vs depth-3 cost for XORs of two halfspaces at n = 5.

  python -m experiments.spike162 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import netsolve

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike162_raw"
OUT = ROOT / "experiments" / "results" / "spike162.json"
n, TL, W = 5, 20.0, 4
P = np.array([[(x >> i) & 1 for i in range(n)] for x in range(32)])


def candidates():
    rng = np.random.default_rng(16_200); seen = set()
    while True:
        w = rng.integers(-3, 4, (2, n)); b = rng.integers(-6, 7, 2)
        u = (P @ w.T + b >= 0); y = u[:, 0] ^ u[:, 1]; f = int(sum(int(v) << x for x, v in enumerate(y)))
        key = min(f, (1 << 32) - 1 - f)
        if f in (0, (1 << 32) - 1) or key in seen:
            continue
        seen.add(key); yield f


def run():
    RAW.mkdir(parents=True, exist_ok=True); path = RAW / "results.json"
    R = json.loads(path.read_text()) if path.exists() else {}
    gen = candidates()
    while len(R) < 20:
        f = next(gen)
        if str(f) in R:
            continue
        st1, _ = netsolve.solve(f, n, netsolve.layered(n, [1]), W=W, time_limit=TL, workers=4)
        if st1 != "unsat":
            continue
        d2 = {1: st1}; cost2 = None
        for w in range(2, 7):
            st, _ = netsolve.solve(f, n, netsolve.layered(n, [w]), W=W, time_limit=TL, workers=4); d2[w] = st
            if st == "sat":
                cost2 = w; break
        certain = cost2 is not None and all(d2.get(w) == "unsat" for w in range(1, cost2))
        d3 = {}
        if cost2 is not None:
            for w1 in range(1, cost2):
                for w2 in range(1, cost2 - w1):
                    st, _ = netsolve.solve(f, n, netsolve.layered(n, [w1, w2]), W=W, time_limit=TL, workers=4); d3[f"{w1},{w2}"] = st
        R[str(f)] = {"depth2": d2, "cost2": cost2, "certain": certain, "depth3": d3}
        path.write_text(json.dumps(R)); print(len(R), f, cost2, certain, d3, flush=True)


def analyse():
    R = json.loads((RAW / "results.json").read_text()); adv, undecided, out = [], [], {}
    for f, r in R.items():
        sat3 = [k for k, s in r["depth3"].items() if s == "sat"]; unk = [k for k, s in r["depth3"].items() if s == "unknown"]
        a = bool(sat3) and r["certain"]; out[f] = {"cost2": r["cost2"], "certain": r["certain"], "sat3": sat3, "unknown3": unk, "advantaged": a}
        if a:
            adv.append(f)
        elif unk or not r["certain"]:
            undecided.append(f)
    import collections
    res = {"n_functions": len(R), "advantaged": adv, "undecided": undecided, "cost2_hist": dict(collections.Counter(r["cost2"] for r in R.values())), "functions": out}
    res["verdicts"] = {"H162.1": "HELD" if adv else ("BROKEN" if not undecided else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "functions"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
