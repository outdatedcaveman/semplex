"""Spike 157 (pre-registered in SPIKE_157_REPORT.md): depth-2 vs depth-3 threshold cost, symmetric functions at n = 5.

  python -m experiments.spike157 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

from cerp import netsolve

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike157_raw"
OUT = ROOT / "experiments" / "results" / "spike157.json"
n, TL, W = 5, 20.0, 4


def functions():
    seen, F = set(), []
    for lab in range(1, 63):
        comp = 63 ^ lab
        if lab in seen or comp in seen:
            continue
        seen.add(lab); f = sum(((lab >> bin(x).count("1")) & 1) << x for x in range(32)); F.append((lab, f))
    return F


def run():
    RAW.mkdir(parents=True, exist_ok=True); path = RAW / "results.json"
    R = json.loads(path.read_text()) if path.exists() else {}
    for lab, f in functions():
        if str(lab) in R:
            continue
        d2 = {}; cost2 = None
        for w in range(1, 7):
            st, _ = netsolve.solve(f, n, netsolve.layered(n, [w]), W=W, time_limit=TL, workers=4); d2[w] = st
            if st == "sat":
                cost2 = w; break
        certain = cost2 is not None and all(d2.get(w) == "unsat" for w in range(1, cost2))
        d3 = {}
        if cost2 is not None:
            for w1 in range(1, cost2):
                for w2 in range(1, cost2 - w1):
                    st, _ = netsolve.solve(f, n, netsolve.layered(n, [w1, w2]), W=W, time_limit=TL, workers=4); d3[f"{w1},{w2}"] = st
        R[str(lab)] = {"labels": [(lab >> k) & 1 for k in range(6)], "f": f, "depth2": d2, "cost2": cost2, "certain": certain, "depth3": d3}
        path.write_text(json.dumps(R)); print(lab, cost2, certain, d3, flush=True)


def analyse():
    R = json.loads((RAW / "results.json").read_text()); adv, blocked, out = [], [], {}
    for lab, r in R.items():
        sat3 = [k for k, s in r["depth3"].items() if s == "sat"]; unk = [k for k, s in r["depth3"].items() if s == "unknown"]
        a = bool(sat3) and r["certain"]; out[lab] = {"labels": r["labels"], "cost2": r["cost2"], "certain": r["certain"], "sat3": sat3, "unknown3": unk, "advantaged": a}
        if a:
            adv.append(lab)
        elif unk or not r["certain"]:
            blocked.append(lab)
    par = str(sum(((k % 2) << k) for k in range(6)))
    parity_lab = par if par in R else str(63 ^ int(par))
    res = {"n_functions": len(R), "advantaged": adv, "undecided": blocked, "functions": out, "parity5": out.get(parity_lab)}
    v = {"H157.1": "HELD" if adv else ("BROKEN" if not blocked else "NEITHER")}
    p = out.get(parity_lab)
    v["H157.2"] = "HELD" if p and p["advantaged"] else ("BROKEN" if p and not p["unknown3"] and p["certain"] else "NEITHER")
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "functions"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
