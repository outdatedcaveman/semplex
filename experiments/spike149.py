"""Spike 149 (pre-registered in SPIKE_149_REPORT.md): alpha sweep under GD (reuses spike145.train; alpha 1, 100 from Spike 145).

  python -m experiments.spike149 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike132 as S132
from experiments import spike145 as S145

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike149_raw"
OUT = ROOT / "experiments" / "results" / "spike149.json"
NEW = (3, 10, 30)
ALL = (1, 3, 10, 30, 100)
K, SEEDS = 64, 10


def path(a):
    return (S145.RAW if a in S145.ALPHAS else RAW) / f"alpha_{a}.json"


def run():
    RAW.mkdir(parents=True, exist_ok=True); tasks = S36.tasks(6)
    for a in NEW:
        fp = RAW / f"alpha_{a}.json"
        if fp.exists():
            continue
        O, F, Mv, L = [], [], [], []
        for s0 in range(0, len(tasks), 50):
            TK = tasks[s0:s0 + 50]
            Y = np.array([[(fn >> x) & 1 for x in range(K)] for fn, _ in TK for _ in range(SEEDS)], float)
            C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
            o, ft, mv, lin = S145.train(Y, C, a, 14_500 + s0); O.append(o); F.append(ft); Mv.append(mv); L.append(lin)
            print("alpha", a, s0, float(ft.mean()), float(np.median(mv)), flush=True)
        fp.write_text(json.dumps({"out": np.concatenate(O).astype(int).tolist(), "fit": np.concatenate(F).tolist(),
                                  "move": np.concatenate(Mv).tolist(), "lin": np.concatenate(L).astype(int).tolist()}))


def analyse():
    tasks = S36.tasks(6); occ = json.loads((S36.RAW / "occam_n6.json").read_text()); MS = S132.MSEEDS
    Mo_ = json.loads(S145.MOD.read_text()); mo = np.array(Mo_["out"], bool); mf = np.array(Mo_["fit"], bool)
    res = {"alphas": {}}
    for a in ALL:
        D = json.loads(path(a).read_text())
        out = np.array(D["out"], bool); fit = np.array(D["fit"], bool); lin = np.array(D["lin"], bool); mv = np.array(D["move"])
        rows = []
        for i, ((f, c), o) in enumerate(zip(tasks, occ)):
            if o["cost"] is None:
                continue
            held = np.array([not (c >> x) & 1 for x in range(K)])
            idx = [i * SEEDS + j for j in range(SEEDS) if fit[i * SEEDS + j]]
            Mm = mo[[i * MS + j for j in range(MS) if mf[i * MS + j]]][:, held]
            if len(idx) < 6 or len(Mm) == 0:
                continue
            N = out[idx][:, held]
            rows.append({"model": float((N == (Mm.mean(0) > 0.5)).mean()), "lin": float((N == lin[idx][:, held]).mean()),
                         "ceiling": float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)]))})
        r = {k: float(np.mean([x[k] for x in rows])) for k in ("model", "lin", "ceiling")}
        r.update({"n_tasks": len(rows), "fit": float(fit.mean()), "move": float(np.median(mv))}); res["alphas"][str(a)] = r
    A = [res["alphas"][str(a)] for a in ALL]; m1 = A[0]["move"]
    for r in A:
        r["move_ratio"] = r["move"] / m1; r["d"] = r["lin"] - r["model"]; r["cover"] = max(r["lin"], r["model"]) / r["ceiling"]
    lin_rev = max([A[k]["lin"] - A[k + 1]["lin"] for k in range(4)]); mod_rev = max([A[k + 1]["model"] - A[k]["model"] for k in range(4)])
    res["max_lin_drop"] = lin_rev; res["max_model_rise"] = mod_rev
    star = None
    for k in range(4):
        if A[k]["d"] < 0 <= A[k + 1]["d"]:
            la, lb = np.log(ALL[k]), np.log(ALL[k + 1]); t = -A[k]["d"] / (A[k + 1]["d"] - A[k]["d"])
            star = {"alpha": float(np.exp(la + t * (lb - la))),
                    "move_ratio": float(np.exp(np.log(A[k]["move_ratio"]) + t * (np.log(A[k + 1]["move_ratio"]) - np.log(A[k]["move_ratio"]))))}
            break
    res["crossover"] = star; res["min_cover"] = min(r["cover"] for r in A)
    v = {"H149.1": "HELD" if lin_rev <= 0.005 and mod_rev <= 0.005 else "BROKEN" if lin_rev > 0.02 or mod_rev > 0.02 else "NEITHER"}
    if star is None:
        v["H149.2"] = "BROKEN"
    else:
        mr = star["move_ratio"]; v["H149.2"] = "HELD" if 0.05 <= mr <= 0.5 else "BROKEN" if mr < 0.02 or mr > 0.8 else "NEITHER"
    v["H149.3"] = "HELD" if res["min_cover"] >= 0.95 else "BROKEN" if res["min_cover"] <= 0.90 else "NEITHER"
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
