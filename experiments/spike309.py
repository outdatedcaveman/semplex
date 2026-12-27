"""Spike 309: spike-and-slab inert prior vs Theorem 7's factorial razor (leaps L2 + L5).

python -m experiments.spike309 run [WORKERS]  -> experiments/results/spike309_raw/{task}_{u}_{seed}.txt
python -m experiments.spike309 analyse        -> experiments/results/spike309.json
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
RAW = ROOT / "experiments" / "results" / "spike309_raw"
SRC = ROOT / "experiments" / "c" / "spike309_is.c"
BIN = ROOT / "experiments" / "c" / "spike309_is"
TASKS = {1: "and", 2: "xor"}
US = range(8, 17)
SEEDS = {"A": 309000, "B": 309500}
MAXN, MINPASS, K, PRIOR = 2e9, 100000, 8, 1


def cell(task, u, s):
    out = RAW / f"{TASKS[task]}_{u}_{s}.txt"
    if out.exists():
        return
    seed = SEEDS[s] + 100 * task + u
    r = subprocess.run([str(BIN), str(task), str(u), str(seed), str(MAXN), str(MINPASS), str(K), str(PRIOR)],
                       capture_output=True, text=True, check=True)
    out.write_text(r.stdout)
    print(s, r.stdout.strip(), flush=True)


def run(workers=4):
    RAW.mkdir(parents=True, exist_ok=True)
    subprocess.run(["gcc", "-O3", "-o", str(BIN), str(SRC), "-lm"], check=True)
    jobs = [(t, u, s) for u in US for t in TASKS for s in SEEDS]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda a: cell(*a), jobs))


def read(name, u, s):
    v = (RAW / f"{name}_{u}_{s}.txt").read_text().split()
    N, sg, sg2 = float(v[2]), float(v[9]), float(v[10])
    P = sg / N
    se = math.sqrt(max(sg2 / N - P * P, 0) / N)
    return {"u": u, "N": N, "hits": int(v[4]), "lnP": math.log(P), "se_lnP": se / P}


def analyse():
    res, agree, tot = {}, 0, 0
    for t, name in TASKS.items():
        cells = {s: {u: read(name, u, s) for u in US} for s in SEEDS}
        for u in US:
            a, b = cells["A"][u], cells["B"][u]
            tot += 1
            agree += abs(a["lnP"] - b["lnP"]) <= 3 * math.hypot(a["se_lnP"], b["se_lnP"])
        # pooled lnP (inverse-variance on lnP)
        pooled = {}
        for u in US:
            a, b = cells["A"][u], cells["B"][u]
            wa, wb = 1 / a["se_lnP"] ** 2, 1 / b["se_lnP"] ** 2
            pooled[u] = (wa * a["lnP"] + wb * b["lnP"]) / (wa + wb)
        D = {u: pooled[u] - pooled[u - 1] for u in US if u - 1 in pooled}
        us = sorted(D)
        slope = float(np.polyfit([math.log(u) for u in us], [D[u] for u in us], 1)[0])
        res[name] = {"cells": cells, "pooled_lnP": pooled, "D": D, "slope_D_vs_lnu_9_16": slope,
                     "mean_D_9_16": float(np.mean([D[u] for u in us]))}
    sa, sx = res["and"]["slope_D_vs_lnu_9_16"], res["xor"]["slope_D_vs_lnu_9_16"]
    v1 = "HELD" if (sa >= -0.4 and sx >= -0.6) else "BROKEN" if (sa <= -0.8 or sx <= -1.5) else "NEITHER"
    ma, mx = res["and"]["mean_D_9_16"], res["xor"]["mean_D_9_16"]
    v2 = "HELD" if (-1.0 <= ma <= -0.2 and -2.0 <= mx <= -0.4) else "BROKEN" if (ma <= -1.5 or mx <= -3.0) else "NEITHER"
    fr = agree / tot
    v3 = "HELD" if fr >= 0.9 else "BROKEN" if fr <= 0.7 else "NEITHER"
    out = {"tasks": res, "seed_agreement": fr, "verdicts": {"H309.1": v1, "H309.2": v2, "H309.3": v3}}
    (ROOT / "experiments" / "results" / "spike309.json").write_text(json.dumps(out, indent=1, default=str))
    for n in res:
        print(n, "slope", round(res[n]["slope_D_vs_lnu_9_16"], 3), "meanD", round(res[n]["mean_D_9_16"], 3),
              {u: round(d, 3) for u, d in res[n]["D"].items()})
    print("agreement", fr, out["verdicts"])


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    else:
        analyse()
