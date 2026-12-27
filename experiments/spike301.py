"""Spike 301: XOR rate with roulette-on-relevant-draws importance sampling.

python -m experiments.spike301 run [WORKERS]  -> experiments/results/spike301_raw/{A,B}_{u}.txt
python -m experiments.spike301 analyse        -> experiments/results/spike301.json
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike301_raw"
SRC = ROOT / "experiments" / "c" / "spike301_xor.c"
BIN = ROOT / "experiments" / "c" / "spike301_xor"
UMAX, MAXN, MINPASS, K = 16, 4e10, 1000000, 8
SEEDS = {"A": 301000, "B": 302000}


def cell(tag, u):
    out = RAW / f"{tag}_{u}.txt"
    if out.exists():
        return
    r = subprocess.run([str(BIN), "2", str(u), str(SEEDS[tag] + u), str(MAXN), str(MINPASS), str(K)],
                       capture_output=True, text=True, check=True)
    out.write_text(r.stdout)
    print(tag, r.stdout.strip(), flush=True)


def run(workers=4):
    RAW.mkdir(parents=True, exist_ok=True)
    subprocess.run(["gcc", "-O3", "-o", str(BIN), str(SRC), "-lm"], check=True)
    jobs = [(t, u) for u in range(UMAX, 0, -1) for t in ("A", "B")]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda tu: cell(*tu), jobs))


def est(path):
    v = path.read_text().split()
    N, sg, sg2 = float(v[2]), float(v[9]), float(v[10])
    P = sg / N
    se = math.sqrt(max(sg2 / N - P * P, 0) / N)
    return P, se / P


def analyse():
    cells, agree = {}, []
    for u in range(1, UMAX + 1):
        pa, pb = RAW / f"A_{u}.txt", RAW / f"B_{u}.txt"
        if not (pa.exists() and pb.exists()):
            continue
        (PA, sA), (PB, sB) = est(pa), est(pb)
        lA, lB = math.log(PA), math.log(PB)
        comb_se = math.hypot(sA, sB)
        agree.append(abs(lA - lB) <= 3 * comb_se)
        wA, wB = 1 / sA ** 2, 1 / sB ** 2
        l = (wA * lA + wB * lB) / (wA + wB)
        cells[u] = {"lnP_A": lA, "se_A": sA, "lnP_B": lB, "se_B": sB, "lnP": l, "se": 1 / math.sqrt(wA + wB)}
    us = [u for u in range(9, UMAX + 1) if u in cells and u - 1 in cells]
    D = np.array([cells[u]["lnP"] - cells[u - 1]["lnP"] for u in us])
    se = np.array([math.hypot(cells[u]["se"], cells[u - 1]["se"]) for u in us])
    x = np.array([math.log(u) for u in us])
    X = np.vstack([np.ones_like(x), x]).T
    Hm = np.linalg.pinv(X)
    slope = float((Hm @ D)[1])
    # propagated s.e. accounting for shared lnP terms between consecutive D's
    lnp_se = {u: cells[u]["se"] for u in cells}
    coef = {}
    for i, u in enumerate(us):
        coef[u] = coef.get(u, 0) + Hm[1, i]
        coef[u - 1] = coef.get(u - 1, 0) - Hm[1, i]
    slope_se = math.sqrt(sum((c * lnp_se[u]) ** 2 for u, c in coef.items()))
    frac = float(np.mean(agree)) if agree else None
    v0 = "HELD" if frac is not None and frac >= 0.9 else "BROKEN" if frac is not None and frac <= 0.7 else "NEITHER"
    dev = abs(slope + 2)
    v1 = "HELD" if dev <= 0.5 else "BROKEN" if dev >= 1.0 else "NEITHER"
    d300 = json.loads((ROOT / "experiments" / "results" / "spike300.json").read_text())
    s_and = d300["tasks"]["and"]["slope_D_vs_lnu_9_16"]
    diff = slope - s_and
    v2 = "HELD" if diff <= -0.5 else "BROKEN" if diff >= 0 else "NEITHER"
    out = {"cells": {str(k): v for k, v in cells.items()}, "seed_agreement_frac": frac, "slope_xor": slope,
           "slope_se": slope_se, "underpowered": slope_se > 0.5, "slope_and_spike300": s_and,
           "verdicts": {"H301.0": v0, "H301.1": v1, "H301.2": v2}}
    (ROOT / "experiments" / "results" / "spike301.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "cells"}, indent=1))
    for u, c in cells.items():
        print(u, round(c["lnP_A"], 2), round(c["lnP_B"], 2), round(c["se_A"], 2), round(c["se_B"], 2))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    else:
        analyse()
