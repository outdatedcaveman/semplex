"""Spike 300: importance-sampled test of Theorem 7's rate (u <= 16).

python -m experiments.spike300 run [WORKERS]  -> experiments/results/spike300_raw/{task}_{u}.txt
python -m experiments.spike300 analyse        -> experiments/results/spike300.json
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
RAW = ROOT / "experiments" / "results" / "spike300_raw"
SRC = ROOT / "experiments" / "c" / "spike300_is.c"
BIN = ROOT / "experiments" / "c" / "spike300_is"
TASKS = {0: ("const", 0), 1: ("and", 1), 2: ("xor", 2)}
UMAX, MAXN, MINPASS, K = 16, 2e9, 100000, 8


def cell(task, u):
    out = RAW / f"{TASKS[task][0]}_{u}.txt"
    if out.exists():
        return
    seed = 300000 + 100 * task + u
    r = subprocess.run([str(BIN), str(task), str(u), str(seed), str(MAXN), str(MINPASS), str(K)],
                       capture_output=True, text=True, check=True)
    out.write_text(r.stdout)
    print(r.stdout.strip(), flush=True)


def run(workers=4):
    RAW.mkdir(parents=True, exist_ok=True)
    subprocess.run(["gcc", "-O3", "-o", str(BIN), str(SRC), "-lm"], check=True)
    jobs = [(t, u) for u in range(UMAX, -1, -1) for t in (2, 1, 0)]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda tu: cell(*tu), jobs))


def analyse():
    d297 = json.loads((ROOT / "experiments" / "results" / "spike297.json").read_text())
    res = {}
    for t, (name, ws) in TASKS.items():
        rows = []
        for u in range(UMAX + 1):
            p = RAW / f"{name}_{u}.txt"
            if not p.exists():
                continue
            v = p.read_text().split()
            N, npass, hits = float(v[2]), float(v[3]), int(v[4])
            sw, swmax, swmin, sg, sg2 = float(v[5]), float(v[7]), float(v[8]), float(v[9]), float(v[10])
            P = sg / N
            se = math.sqrt(max(sg2 / N - P * P, 0) / N) if N > 0 else None
            rows.append({"u": u, "N": N, "npass": npass, "hits": hits, "P": P, "lnP": math.log(P) if P > 0 else None,
                         "se_lnP": se / P if P > 0 else None,
                         "mean_max_l1": swmax / sw if sw > 0 and u else 0.0, "mean_min_l1": swmin / sw if sw > 0 and u else 0.0})
        byu = {r["u"]: r for r in rows}
        D = {u: byu[u]["lnP"] - byu[u - 1]["lnP"] for u in range(1, UMAX + 1) if u in byu and u - 1 in byu
             and byu[u]["lnP"] is not None and byu[u - 1]["lnP"] is not None}
        us = [u for u in range(9, UMAX + 1) if u in D]
        slope = float(np.polyfit([math.log(u) for u in us], [D[u] for u in us], 1)[0]) if len(us) >= 2 else None
        # check against Spike 297 (cells with >= 2000 hits there)
        chk = []
        for r297 in d297["tasks"][name]["rows"]:
            if r297["hits"] >= 2000 and r297["lnP"] is not None and r297["u"] in byu:
                chk.append({"u": r297["u"], "d": byu[r297["u"]]["lnP"] - r297["lnP"]})
        res[name] = {"w_star": ws, "rows": rows, "D": {str(k): v for k, v in D.items()}, "slope_D_vs_lnu_9_16": slope,
                     "check_vs_297": chk}
    dmax = max(abs(c["d"]) for n in res for c in res[n]["check_vs_297"])
    v0 = "HELD" if dmax <= 0.15 else "BROKEN" if dmax >= 0.4 else "NEITHER"
    dev = {n: abs(res[n]["slope_D_vs_lnu_9_16"] + res[n]["w_star"]) for n in res}
    if dev["and"] <= 0.4 and dev["xor"] <= 0.4 and dev["const"] <= 0.4:
        v1 = "HELD"
    elif dev["and"] >= 0.9 or dev["xor"] >= 0.9:
        v1 = "BROKEN"
    else:
        v1 = "NEITHER"
    mx = lambda n: next(r["mean_max_l1"] for r in res[n]["rows"] if r["u"] == 16)
    xr, ar = mx("xor"), mx("and")
    v2 = "HELD" if (xr <= 2.5 and ar >= 6) else "BROKEN" if (xr >= 5 or ar <= 3) else "NEITHER"
    out = {"tasks": res, "max_abs_diff_vs_297": dmax, "slope_dev": dev, "xor_maxl1_u16": xr, "and_maxl1_u16": ar,
           "verdicts": {"H300.0": v0, "H300.1": v1, "H300.2": v2}}
    (ROOT / "experiments" / "results" / "spike300.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "tasks"}, indent=1))
    for n in res:
        print(n, "slope", res[n]["slope_D_vs_lnu_9_16"],
              [(r["u"], round(r["lnP"], 2) if r["lnP"] else None, round(r["se_lnP"] or 0, 2), round(r["mean_max_l1"], 2)) for r in res[n]["rows"]])


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    else:
        analyse()
