"""Spike 305: ReLU codimension law (Theorem 8) by importance sampling.

python -m experiments.spike305 run [WORKERS]  -> experiments/results/spike305_raw/{task}_{seed}_{u}.txt
python -m experiments.spike305 analyse        -> experiments/results/spike305.json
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
RAW = ROOT / "experiments" / "results" / "spike305_raw"
SRC = ROOT / "experiments" / "c" / "spike305_relu.c"
BIN = ROOT / "experiments" / "c" / "spike305_relu"
TASKS = {0: ("const", 0, 10000), 1: ("and", 1, 50000), 2: ("xor", 2, 50000)}
US = range(8, 17)
SEEDS = {"A": 305000, "B": 306000}
MAXN, K = 2e11, 8


def cell(task, tag, u):
    name, ws, npass = TASKS[task]
    out = RAW / f"{name}_{tag}_{u}.txt"
    if out.exists():
        return
    seed = SEEDS[tag] + 100 * task + u
    r = subprocess.run([str(BIN), str(task), str(u), str(seed), str(MAXN), str(npass), str(K)],
                       capture_output=True, text=True, check=True)
    out.write_text(r.stdout)
    print(name, tag, r.stdout.strip(), flush=True)


def run(workers=4):
    RAW.mkdir(parents=True, exist_ok=True)
    subprocess.run(["gcc", "-O3", "-o", str(BIN), str(SRC), "-lm"], check=True)
    jobs = [(t, tag, u) for t in (2, 1, 0) for u in US for tag in SEEDS]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda j: cell(*j), jobs))


def est(p):
    v = p.read_text().split()
    N, sg, sg2 = float(v[2]), float(v[6]), float(v[7])
    P = sg / N
    return P, math.sqrt(max(sg2 / N - P * P, 0) / N) / P


def analyse():
    res, agree = {}, []
    for t, (name, ws, _) in TASKS.items():
        cells = {}
        for u in US:
            pa, pb = RAW / f"{name}_A_{u}.txt", RAW / f"{name}_B_{u}.txt"
            if not (pa.exists() and pb.exists()):
                continue
            (PA, sA), (PB, sB) = est(pa), est(pb)
            lA, lB = math.log(PA), math.log(PB)
            agree.append(abs(lA - lB) <= 3 * math.hypot(sA, sB))
            wA, wB = 1 / max(sA, 1e-9) ** 2, 1 / max(sB, 1e-9) ** 2
            cells[u] = {"lnP_A": lA, "se_A": sA, "lnP_B": lB, "se_B": sB,
                        "lnP": (wA * lA + wB * lB) / (wA + wB), "se": 1 / math.sqrt(wA + wB)}
        us = [u for u in range(9, 17) if u in cells and u - 1 in cells]
        D = np.array([cells[u]["lnP"] - cells[u - 1]["lnP"] for u in us])
        x = np.array([math.log(u) for u in us]); X = np.vstack([np.ones_like(x), x]).T; Hm = np.linalg.pinv(X)
        slope = float((Hm @ D)[1])
        coef = {}
        for i, u in enumerate(us):
            coef[u] = coef.get(u, 0) + Hm[1, i]; coef[u - 1] = coef.get(u - 1, 0) - Hm[1, i]
        se = math.sqrt(sum((c * cells[u]["se"]) ** 2 for u, c in coef.items()))
        res[name] = {"kl": ws, "cells": {str(k): v for k, v in cells.items()}, "slope": slope, "slope_se": se}
    frac = float(np.mean(agree))
    v0 = "HELD" if frac >= 0.9 else "BROKEN" if frac <= 0.7 else "NEITHER"
    dA, dX, dC = abs(res["and"]["slope"] + 1), abs(res["xor"]["slope"] + 2), abs(res["const"]["slope"])
    v1 = "HELD" if (dA <= 0.5 and dX <= 0.6 and dC <= 0.4) else "BROKEN" if (dA >= 1.0 or dX >= 1.0) else "NEITHER"
    diff = res["xor"]["slope"] - res["and"]["slope"]
    v2 = "HELD" if diff <= -0.5 else "BROKEN" if diff >= 0 else "NEITHER"
    out = {"tasks": res, "seed_agreement": frac, "underpowered": {n: res[n]["slope_se"] > 0.5 for n in res},
           "verdicts": {"H305.0": v0, "H305.1": v1, "H305.2": v2}}
    (ROOT / "experiments" / "results" / "spike305.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "tasks"}, indent=1))
    for n in res:
        print(n, "slope", round(res[n]["slope"], 3), "+-", round(res[n]["slope_se"], 3),
              [(u, round(c["lnP"], 2), round(c["se"], 2)) for u, c in sorted(((int(k), v) for k, v in res[n]["cells"].items()))])


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    else:
        analyse()
