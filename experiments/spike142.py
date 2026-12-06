"""Spike 142 (pre-registered in SPIKE_142_REPORT.md): replication of Spike 37's H-D (P132) with a random-LTF null.
The measurement follows experiments/spike11_hb_hd.py:run_hd with the seed and element list as parameters.

  python -m experiments.spike142 run | analyse
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys

import numpy as np

from cerp import atlas, learnrules as lr
from experiments.spike11_hb_hd import _determines_n, _effective_width_n

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike142_raw"
OUT = ROOT / "experiments" / "results" / "spike142.json"
WIDTHS = (1, 2, 3, 4, 6, 8, 12, 16)
SEEDS, BASE, NULL_SEED = 50, 14_200, 14_250
FULL = 0xFFFF


def elements(tb4, arm):
    w2 = [int(tb4.exhibit[c]) for c in tb4.classes() if int(tb4.hi[tb4.exhibit[c]]) == 3]
    w3 = [int(tb4.exhibit[c]) for c in tb4.classes() if int(tb4.hi[tb4.exhibit[c]]) == 4]
    if arm == "A":
        return [(f, 2) for f in w2[:4]] + [(f, 3) for f in w3[:6]]
    return [(f, 2) for f in w2[4:8]] + [(f, 3) for f in w3[6:12]]


def classify(u, clean, omegas):
    u = min(int(u), FULL ^ int(u))
    if u == 0:
        return "constant"
    if u in clean:
        return "clean"
    if any(_determines_n(om, u, 16) for om in omegas):
        return "coarsening"
    return "folded"


def run_arm(arm, tb4, ltf_canon, null_rng):
    out = []
    for f, w_star in elements(tb4, arm):
        omegas = []
        if w_star == 2:
            omegas = [(u1, u2) for u1, u2 in itertools.combinations(ltf_canon, 2) if _determines_n((u1, u2), f, 16)]
        else:
            wit = tb4.wit[f]
            if wit[0] != "seed":
                ww = tuple(sorted(min(u, FULL ^ u) for u in wit[1]))
                if len(ww) == w_star and _determines_n(ww, f, 16):
                    omegas.append(ww)
        runs = {}; XS4 = lr.inputs(4)
        for H in WIDTHS:
            p = lr.init(SEEDS, H, 4, np.random.default_rng(BASE + f * 31 + H), scale=0.5)
            T = np.array([[(f >> x) & 1 for x in range(16)]] * SEEDS, dtype=float)
            p, _ = lr.train(p, XS4, T, np.ones_like(T), steps=350, rule="backprop", lr=0.05)
            pre, _, z = lr.forward(p, XS4)
            g = lr.bits(z >= 0); units = lr.bits(np.transpose(pre >= 0, (0, 2, 1))); runs[H] = (g, units)
            if w_star == 3 and H >= 8:
                for b in range(SEEDS):
                    if int(g[b]) == f:
                        we, iso = _effective_width_n(units[b], f, 16)
                        if we == w_star and iso not in omegas:
                            omegas.append(iso)
        clean = {u for om in omegas for u in om}
        for H in WIDTHS:
            g, units = runs[H]; cnt = {"clean": 0, "coarsening": 0, "folded": 0, "constant": 0}; nul = {"clean": 0, "coarsening": 0, "folded": 0}
            for b in range(SEEDS):
                for u in units[b]:
                    k = classify(u, clean, omegas); cnt[k] += 1
                    if k != "constant":
                        nul[classify(ltf_canon[null_rng.integers(len(ltf_canon))], clean, omegas)] += 1
            out.append({"f": f, "w_star": w_star, "H": H, "regime": "le" if H <= w_star else "above",
                        "fit": int(sum(int(x) == f for x in g)), **cnt, **{f"null_{k}": v for k, v in nul.items()}, "n_omega": len(omegas)})
        print(arm, f, w_star, len(omegas), flush=True)
    return out


def run():
    RAW.mkdir(parents=True, exist_ok=True); tb4 = atlas.build_all(4)[4]
    ltf_map, _ = atlas.ltfs(4); ltf_canon = sorted({min(b, FULL ^ b) for b in ltf_map} - {0})
    null_rng = np.random.default_rng(NULL_SEED)
    for arm in ("A", "B"):
        p = RAW / f"arm_{arm}.json"
        if not p.exists():
            p.write_text(json.dumps(run_arm(arm, tb4, ltf_canon, null_rng)))


def summ(rows):
    s = {k: sum(r[k] for r in rows) for k in ("clean", "coarsening", "folded", "null_clean", "null_coarsening", "null_folded", "fit")}
    act = s["clean"] + s["coarsening"] + s["folded"]; na = s["null_clean"] + s["null_coarsening"] + s["null_folded"]
    return {"active": act, "cc": (s["clean"] + s["coarsening"]) / act, "clean": s["clean"] / act, "folded": s["folded"] / act,
            "cc_null": (s["null_clean"] + s["null_coarsening"]) / na, "fit_rate": s["fit"] / (SEEDS * len(rows))}


def analyse():
    res = {"arms": {}}; pooled = {"le": [], "above": []}
    for arm in ("A", "B"):
        R = json.loads((RAW / f"arm_{arm}.json").read_text())
        res["arms"][arm] = {rg: summ([r for r in R if r["regime"] == rg]) for rg in ("le", "above")}
        for rg in pooled:
            pooled[rg] += [r for r in R if r["regime"] == rg]
    res["pooled"] = {rg: summ(v) for rg, v in pooled.items()}
    A = res["arms"]; cc = [A[a]["le"]["cc"] for a in A]; df = [A[a]["above"]["folded"] - A[a]["le"]["folded"] for a in A]
    gap = res["pooled"]["le"]["cc"] - res["pooled"]["le"]["cc_null"]; res["cc_minus_null"] = gap
    res["verdicts"] = {"H142.1": "HELD" if min(cc) >= 0.80 else "BROKEN" if min(cc) <= 0.70 else "NEITHER",
                       "H142.2": "HELD" if min(df) >= 0.10 else "BROKEN" if min(df) <= 0 else "NEITHER",
                       "H142.3": "HELD" if gap >= 0.20 else "BROKEN" if gap <= 0.05 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
