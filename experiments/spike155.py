"""Spike 155 (pre-registered in SPIKE_155_REPORT.md): exact minimum-l1-path-norm completions at n = 4 (LP).

  python -m experiments.spike155 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.optimize import linprog

from experiments import spike139 as S139
from experiments import spike152 as S152

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike155_raw"
OUT = ROOT / "experiments" / "results" / "spike155.json"
K, MS, SEEDS = 16, 5, 10
SCALES = (1.0, 2.0, 4.0, 8.0)


def dictionary(ndir=4000):
    rng = np.random.default_rng(15_500); U = rng.standard_normal((ndir, 5)); U /= np.linalg.norm(U, axis=1, keepdims=True)
    XA = np.c_[S139.XS, np.ones(K)]
    Phi = np.concatenate([np.tanh(r * (XA @ U.T)) for r in SCALES], 1)   # (16, 4*ndir)
    cost = np.concatenate([np.full(ndir, r) for r in SCALES])
    return Phi, cost


def lp_predict(f, c, Phi, cost):
    seen = [x for x in range(K) if (c >> x) & 1]; y = np.array([2 * ((f >> x) & 1) - 1 for x in seen], float)
    P = Phi[seen]; m = P.shape[1]
    # variables: a+ (m), a- (m), beta+ , beta-
    obj = np.concatenate([cost, cost, [0.0, 0.0]])
    A = -np.c_[y[:, None] * P, -y[:, None] * P, y, -y]
    res = linprog(obj, A_ub=A, b_ub=-np.ones(len(seen)), bounds=(0, None), method="highs")
    if res.status != 0:
        return None, None
    a = res.x[:m] - res.x[m:2 * m]; beta = res.x[2 * m] - res.x[2 * m + 1]
    return Phi @ a + beta, float(res.fun)


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = S139.make_tasks(S139.table()); Phi, cost = dictionary(); rows = []
    for i, (f, c, _) in enumerate(T):
        fx, val = lp_predict(f, c, Phi, cost)
        rows.append({"task": i, "f": None if fx is None else fx.tolist(), "norm": val})
        if i % 20 == 0:
            print(i, val, flush=True)
    (RAW / "lp.json").write_text(json.dumps(rows))


def analyse():
    hi = S139.table(); T = S139.make_tasks(hi); D = json.loads((S139.RAW / "runs.json").read_text())
    L = json.loads((RAW / "lp.json").read_text())
    mode_match, mincost, bl, bf, bc, nsolved = [], [], [], [], [], 0
    for i, (f, c, _) in enumerate(T):
        held = [x for x in range(K) if not (c >> x) & 1]
        if L[i]["f"] is None:
            continue
        nsolved += 1; fx = np.array(L[i]["f"])
        comps = S152.completions(f, c); costs = np.array([hi[g] for g in comps]); m = costs.min()
        nets = [D["nets"][i * SEEDS + j] for j in range(SEEDS) if D["nets_fit"][i * SEEDS + j]]
        if not nets:
            continue
        vals, cnt = np.unique(nets, return_counts=True); mode = int(vals[np.argmax(cnt)])
        tie = [abs(fx[x]) < 1e-6 for x in held]; pred = [fx[x] > 0 for x in held]
        match = all(((mode >> x) & 1) == int(p) for x, p, t in zip(held, pred, tie) if not t)
        mode_match.append((0.5 if any(tie) else 1.0) if match else 0.0)
        lpg = (f & c) | sum(int(p) << x for x, p in zip(held, pred))
        mincost.append(float(hi[lpg] == m))
        fl = [D["flow300"][i * MS + j] for j in range(MS) if D["fit300"][i * MS + j]]
        fmaj = np.mean([[(g >> x) & 1 for x in held] for g in fl], 0) > 0.5
        mins = [g for g in comps if hi[g] == m]; cmaj = np.mean([[(g >> x) & 1 for x in held] for g in mins], 0)
        for g in nets:
            nb = np.array([(g >> x) & 1 for x in held], bool)
            bl.append(np.mean([(nb[k] == pred[k]) if not tie[k] else 0.5 for k in range(len(held))]))
            bf.append(np.mean(nb == fmaj))
            bc.append(np.mean([(nb[k] == (cmaj[k] > 0.5)) if cmaj[k] != 0.5 else 0.5 for k in range(len(held))]))
    res = {"n_solved": nsolved, "mode_match": float(np.mean(mode_match)), "lp_mincost": float(np.mean(mincost)),
           "bit_agree_lp": float(np.mean(bl)), "bit_agree_flow": float(np.mean(bf)), "bit_agree_circuit": float(np.mean(bc))}
    v = {"H155.1": "HELD" if res["mode_match"] >= 0.8 else "BROKEN" if res["mode_match"] <= 0.665 else "NEITHER",
         "H155.2": "HELD" if res["bit_agree_lp"] >= res["bit_agree_flow"] - 0.01 else "BROKEN" if res["bit_agree_lp"] <= res["bit_agree_circuit"] else "NEITHER",
         "H155.3": "HELD" if res["lp_mincost"] >= 0.85 else "BROKEN" if res["lp_mincost"] <= 0.64 else "NEITHER"}
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
