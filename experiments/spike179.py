"""Spike 179 (pre-registered in SPIKE_179_REPORT.md): consensus law at width 32 (n8 cost 3) and on cost-4 n = 8 targets.

  python -m experiments.spike179 tasks | occam | nets | analyse
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from cerp import netsolve
from experiments import spike36 as S36
from experiments import spike48 as S48
from experiments import spike50 as S50

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike179_raw"
OUT = ROOT / "experiments" / "results" / "spike179.json"
n, K, SEEDS, NS = 8, 256, 10, 20


def tasks():
    f = RAW / "tasks_c4.json"
    if f.exists():
        return [tuple(t) for t in json.loads(f.read_text())]
    RAW.mkdir(parents=True, exist_ok=True); P = S36.pts(n); rng = np.random.default_rng(17_950); rs = np.random.default_rng(17_951); T = []; tried = 0
    while len(T) < 40 and tried < 200:
        W = rng.integers(-3, 4, (3, n)); b = rng.integers(-8, 9, 3); h = (P @ W.T + b >= 0).astype(int)
        y = (h @ rng.integers(-2, 3, 3) + int(rng.integers(-2, 3)) >= 0)
        if not 0.25 * K <= y.sum() <= 0.75 * K:
            continue
        tried += 1; fn = S48.bits(y); care = S48.bits(np.isin(np.arange(K), rs.choice(K, 96, replace=False)))
        r = netsolve.compile_partial(fn, n, care, W=4, time_limit=60)
        print("cand", tried, r["status"], r.get("cost"), flush=True)
        if r["status"] == "sat" and r["cost"] == 4:
            T.append((fn, care))
    f.write_text(json.dumps(T)); print("tasks", len(T), "of", tried, flush=True)
    return T


def occam():
    f = RAW / "occam_c4.json"
    if f.exists():
        return
    saved = S50.RAW; S50.RAW = RAW
    S50.tasks = lambda cell: tasks()
    S50.CELLS["c4"] = (n, 96)
    try:
        S50.run_occam("c4")
    finally:
        S50.RAW = saved


def nets():
    jobs = [("w32_s96", S50.tasks("n8_s96"), 32, 17_900), ("c4_w8", tasks(), 8, 17_960), ("c4_w32", tasks(), 32, 17_961)]
    for name, TK, m, seed in jobs:
        f = RAW / f"nets_{name}.npz"
        if f.exists():
            continue
        out, fit = S36.train(n, TK, "tanh", SEEDS, m, 0.03 * math.sqrt(8 / m), 0.5 * math.sqrt(8 / m), seed)
        np.savez_compressed(f, out=np.packbits(out, axis=1), fit=fit); print(name, float(fit.mean()), flush=True)


def measure(TK, occ, D, min_mixed):
    out = np.unpackbits(D["out"], axis=1)[:, :K].astype(bool); fit = D["fit"]; Th = S36.ntk(n, "tanh"); ag = agk = tot = 0; PP, QQ = [], []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        if o["cost"] is None or o.get("samples", 0) == 0:
            continue
        h = np.array([not (c >> x) & 1 for x in range(K)]); p = np.array(o["p"])[h]; kp = S36.kpred(Th, n, f, c)[h]
        gp = np.where(p > 0.5, True, np.where(p < 0.5, False, kp)); nets = [out[i * SEEDS + j][h] for j in range(SEEDS) if fit[i * SEEDS + j]]
        if not nets:
            continue
        Nn = np.array(nets); q = Nn.mean(0); ag += (Nn == gp).sum(); agk += (Nn == kp).sum(); tot += Nn.size
        mx = (p > 0) & (p < 1); PP += p[mx].tolist(); QQ += q[mx].tolist()
    r = {"fit": float(fit.mean()), "compiled": float(np.mean([o["cost"] is not None for o in occ])), "agree_graded": ag / tot, "agree_kernel": agk / tot,
         "rho": float(spearmanr(PP, QQ)[0]) if len(PP) > 2 else None, "n_mixed": len(PP)}
    r["guard_ok"] = bool(r["fit"] >= 0.9 and r["compiled"] >= 0.9 and len(PP) >= min_mixed)
    return r


def verdict(r):
    if not r["guard_ok"]:
        return "NO VERDICT"
    d = r["agree_graded"] - r["agree_kernel"]
    return "HELD" if d >= 0.03 and r["rho"] >= 0.40 else "BROKEN" if d <= 0 or r["rho"] <= 0.10 else "NEITHER"


def analyse():
    occ50 = json.loads((S50.RAW / "occam_n8_s96.json").read_text()); occ4 = json.loads((RAW / "occam_c4.json").read_text())
    res = {"W": measure(S50.tasks("n8_s96"), occ50, np.load(RAW / "nets_w32_s96.npz"), 500),
           "C8": measure(tasks(), occ4, np.load(RAW / "nets_c4_w8.npz"), 300), "C32": measure(tasks(), occ4, np.load(RAW / "nets_c4_w32.npz"), 300), "n_c4_tasks": len(tasks())}
    res["verdicts"] = {"H179.1": verdict(res["W"]), "H179.2": verdict(res["C8"]), "H179.3": verdict(res["C32"])}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"tasks": lambda: print(len(tasks())), "occam": occam, "nets": nets, "analyse": analyse}[sys.argv[1]]()
