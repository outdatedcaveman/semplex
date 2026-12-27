"""Spike 297: Monte Carlo test of Theorem 7 (continuous-weight codimension law).

python -m experiments.spike297 run [WORKERS]  -> experiments/results/spike297_raw/{task}_{u}.txt
python -m experiments.spike297 analyse        -> experiments/results/spike297.json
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
RAW = ROOT / "experiments" / "results" / "spike297_raw"
SRC = ROOT / "experiments" / "c" / "spike297_mc.c"
BIN = ROOT / "experiments" / "c" / "spike297_mc"
TASKS = {0: ("const", 0, 6), 1: ("and", 1, 6), 2: ("xor", 2, 5)}  # task: (name, w*, u_max)
MAXN, MAXHITS, K = 2e10, 4000, 64


def cell(task, u):
    out = RAW / f"{TASKS[task][0]}_{u}.txt"
    if out.exists():
        return
    seed = 297000 + 100 * task + u
    r = subprocess.run([str(BIN), str(task), str(u), str(seed), str(MAXN), str(MAXHITS), str(K)],
                       capture_output=True, text=True, check=True)
    out.write_text(r.stdout)
    print(r.stdout.strip(), flush=True)


def run(workers=2):
    RAW.mkdir(parents=True, exist_ok=True)
    subprocess.run(["gcc", "-O3", "-o", str(BIN), str(SRC), "-lm"], check=True)
    jobs = [(t, u) for t in (2, 1, 0) for u in range(TASKS[t][2], -1, -1)]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda tu: cell(*tu), jobs))


def analyse():
    res, verdicts = {}, {}
    for t, (name, ws, umax) in TASKS.items():
        rows = []
        for u in range(umax + 1):
            p = RAW / f"{name}_{u}.txt"
            if not p.exists():
                continue
            _, _, N, npass, hits, wh, smin, smax, smin2, smax2 = p.read_text().split()
            N, npass, hits, wh = float(N), float(npass), int(hits), float(wh)
            P = wh / N
            rows.append({"u": u, "N": N, "npass": npass, "hits": hits, "P": P,
                         "lnP": math.log(P) if P > 0 else None,
                         "mean_min_l1": float(smin) / hits if hits and u else 0.0,
                         "mean_max_l1": float(smax) / hits if hits and u else 0.0})
        good = [r for r in rows if r["hits"] >= 200 and r["lnP"] is not None]
        U = max(r["u"] for r in good)
        D = {r["u"]: r["lnP"] - prev["lnP"] for prev, r in zip(good, good[1:]) if r["u"] == prev["u"] + 1}
        us = [u for u in range(2, U + 1) if u in D]
        slope = float(np.polyfit([math.log(u) for u in us], [D[u] for u in us], 1)[0]) if len(us) >= 2 else None
        res[name] = {"w_star": ws, "rows": rows, "U": U, "D": {str(k): v for k, v in D.items()},
                     "slope_D_vs_lnu": slope}
    dev = [abs(res[n]["slope_D_vs_lnu"] + res[n]["w_star"]) for n in res if res[n]["slope_D_vs_lnu"] is not None]
    verdicts["H297.1"] = "HELD" if len(dev) == 3 and max(dev) <= 0.6 else "BROKEN" if any(d >= 1.2 for d in dev) else "NEITHER"
    def mx(name, u):
        return next(r["mean_max_l1"] for r in res[name]["rows"] if r["u"] == u)
    rx = mx("xor", res["xor"]["U"]) / mx("xor", 2)
    ra = mx("and", 6) / mx("and", 2)
    verdicts["H297.2"] = "HELD" if rx <= 1.8 else "BROKEN" if rx >= 2.3 else "NEITHER"
    verdicts["H297.3"] = "HELD" if ra >= 2.2 else "BROKEN" if ra <= 1.6 else "NEITHER"
    out = {"tasks": res, "xor_maxl1_ratio_U_over_2": rx, "and_maxl1_ratio_6_over_2": ra, "verdicts": verdicts}
    (ROOT / "experiments" / "results" / "spike297.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "tasks"}, indent=1))
    for n in res:
        print(n, "slope", res[n]["slope_D_vs_lnu"], "U", res[n]["U"],
              [(r["u"], r["hits"], round(r["lnP"], 3) if r["lnP"] else None, round(r["mean_max_l1"], 3)) for r in res[n]["rows"]])


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
    else:
        analyse()
