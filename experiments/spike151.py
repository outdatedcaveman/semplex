"""Spike 151 (pre-registered in SPIKE_151_REPORT.md): misses vs a linear (logistic) fit of the seen cells, n = 4.

  python -m experiments.spike151 analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike139 as S139
from experiments import spike148 as S148

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike151.json"
K, MS = 16, 5
XA = np.c_[S139.XS, np.ones(K)]


def linear_pred(f, c, lam=1e-3):
    s = np.array([(c >> x) & 1 for x in range(K)], bool); y = np.array([(f >> x) & 1 for x in range(K)], float)
    A = XA[s]; t = y[s]; w = np.zeros(5)
    for _ in range(50):
        p = 1 / (1 + np.exp(-np.clip(A @ w, -30, 30)))
        g = A.T @ (p - t) + lam * w; H = (A * (p * (1 - p))[:, None]).T @ A + lam * np.eye(5)
        w -= np.linalg.solve(H, g)
    return XA @ w >= 0


def analyse():
    hi = S139.table(); D = json.loads((S139.RAW / "runs.json").read_text())
    dis = dis_lin = 0; conflict = []; mrate = []; flow_lin = []; min_lin = []
    for i, (f, c, _) in enumerate(D["tasks"]):
        held, cost, local, down, code = S148.landscape(f, c, hi); m = min(cost.values()); lp = linear_pred(f, c)
        mins = [s for s in range(16) if cost[s] == m]
        conflict.append(any(all(((s >> j) & 1) != int(lp[x]) for s in mins) for j, x in enumerate(held)))
        runs = [(D["flow300"][i * MS + j], code(D["flow300"][i * MS + j])) for j in range(MS) if D["fit300"][i * MS + j]]
        mrate.append(np.mean([cost[s] > m for _, s in runs]))
        if runs:
            maj = np.mean([[(g >> x) & 1 for x in held] for g, _ in runs], 0) > 0.5
            flow_lin.append(float(np.mean(maj == lp[held])))
        min_lin.append(float(np.mean([[((s >> j) & 1) == int(lp[x]) for j, x in enumerate(held)] for s in mins])))
        for g, s in runs:
            if cost[s] <= m:
                continue
            for j, x in enumerate(held):
                if cost[s ^ (1 << j)] < cost[s]:
                    dis += 1; dis_lin += ((g >> x) & 1) == int(lp[x])
    cf = np.array(conflict); mr = np.array(mrate)
    res = {"disputed_bits": dis, "disputed_linear": dis_lin / dis, "n_conflict": int(cf.sum()),
           "miss_rate_conflict": float(mr[cf].mean()) if cf.any() else None, "miss_rate_other": float(mr[~cf].mean()),
           "flow_majority_vs_linear": float(np.mean(flow_lin)), "mincost_vs_linear": float(np.mean(min_lin))}
    ratio = res["miss_rate_conflict"] / res["miss_rate_other"] if cf.any() and res["miss_rate_other"] > 0 else None; res["ratio"] = ratio
    res["verdicts"] = {"H151.1": "HELD" if res["disputed_linear"] >= 0.7 else "BROKEN" if res["disputed_linear"] <= 0.5 else "NEITHER",
                       "H151.2": "NO VERDICT" if cf.sum() < 10 else "HELD" if ratio >= 2 else "BROKEN" if ratio <= 1.2 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
