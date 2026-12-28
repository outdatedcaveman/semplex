"""Spike 320: paired Laplace(beta = 0.1)-vs-uniform increments (frozen Spike 318 estimator).

python -m experiments.spike320 run [WORKERS]  -> experiments/results/spike320_raw/{task}_{u}_{seed}.txt
python -m experiments.spike320 analyse        -> experiments/results/spike320.json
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
RAW = ROOT / "experiments" / "results" / "spike320_raw"
SRC = ROOT / "experiments" / "c" / "spike318_is.c"
BIN = ROOT / "experiments" / "c" / "spike320_is"
TASKS = {1: "and", 2: "xor"}
US = range(8, 17)
SEEDS = {"A": 320000, "B": 320500}
MAXN, MINPASS, K, PRIOR, BETA = 2e9, 100000, 8, 0, 0.1


def cell(task, u, s):
    out = RAW / f"{TASKS[task]}_{u}_{s}.txt"
    if out.exists():
        return
    seed = SEEDS[s] + 100 * task + u
    r = subprocess.run([str(BIN), str(task), str(u), str(seed), str(MAXN), str(MINPASS), str(K), str(PRIOR), str(BETA)],
                       capture_output=True, text=True, check=True)
    out.write_text(r.stdout)
    print(s, r.stdout.strip()[:60], flush=True)


def run(workers=4):
    RAW.mkdir(parents=True, exist_ok=True)
    subprocess.run(["gcc", "-O3", "-o", str(BIN), str(SRC), "-lm"], check=True)
    jobs = [(t, u, s) for u in US for t in TASKS for s in SEEDS]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda a: cell(*a), jobs))


def paired(name, u, s):
    v = (RAW / f"{name}_{u}_{s}.txt").read_text().split()
    N = float(v[2]); sU, sU2, sL, sL2, sUL = float(v[9]), float(v[10]), float(v[13]), float(v[14]), float(v[15])
    mU, mL = sU / N, sL / N
    vU, vL, cUL = sU2 / N - mU ** 2, sL2 / N - mL ** 2, sUL / N - mU * mL
    # Var[ln mL - ln mU] ~ (vL/mL^2 + vU/mU^2 - 2 cUL/(mL mU)) / N
    var = max(vL / mL ** 2 + vU / mU ** 2 - 2 * cUL / (mL * mU), 0) / N
    return math.log(mL) - math.log(mU), var


def analyse():
    res = {}
    for t, name in TASKS.items():
        Lu, Vu = {}, {}
        for u in US:
            vals = [paired(name, u, s) for s in SEEDS]
            w = [1 / max(v, 1e-30) for _, v in vals]
            Lu[u] = sum(wi * x for wi, (x, _) in zip(w, vals)) / sum(w)
            Vu[u] = 1 / sum(w)
        D = {u: Lu[u] - Lu[u - 1] for u in US if u - 1 in Lu}
        us = sorted(D)
        slope = float(np.polyfit([math.log(u) for u in us], [D[u] for u in us], 1)[0])
        mean = float(np.mean([D[u] for u in us]))
        se_mean = math.sqrt(Vu[us[-1]] + Vu[us[0] - 1]) / len(us)   # mean of telescoping increments
        res[name] = {"L": Lu, "se_L": {u: math.sqrt(v) for u, v in Vu.items()}, "Delta": D, "mean_Delta": mean,
                     "se_mean_Delta": se_mean, "slope_Delta_lnu": slope}
    a, x = res["and"], res["xor"]
    v1 = "HELD" if (1.85 <= a["mean_Delta"] <= 2.35 and 3.70 <= x["mean_Delta"] <= 4.65) else \
        "BROKEN" if (a["mean_Delta"] > 2.6 or x["mean_Delta"] > 5.2 or a["mean_Delta"] < 1.4 or x["mean_Delta"] < 2.8) else "NEITHER"
    v2 = "HELD" if (a["slope_Delta_lnu"] <= 0.6 and x["slope_Delta_lnu"] <= 1.2) else \
        "BROKEN" if (a["slope_Delta_lnu"] >= 1.0 or x["slope_Delta_lnu"] >= 2.0) else "NEITHER"
    v3 = "HELD" if (a["se_mean_Delta"] <= 0.10 and x["se_mean_Delta"] <= 0.20) else \
        "BROKEN" if (a["se_mean_Delta"] > 0.30 or x["se_mean_Delta"] > 0.60) else "NEITHER"
    out = {"tasks": res, "verdicts": {"H320.1": v1, "H320.2": v2, "H320.3": v3}}
    (ROOT / "experiments" / "results" / "spike320.json").write_text(json.dumps(out, indent=1))
    for n in res:
        print(n, "meanDelta", round(res[n]["mean_Delta"], 3), "se", round(res[n]["se_mean_Delta"], 3),
              "slope", round(res[n]["slope_Delta_lnu"], 3), {u: round(d, 3) for u, d in res[n]["Delta"].items()})
    print(out["verdicts"])


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    else:
        analyse()
