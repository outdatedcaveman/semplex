"""Spike 131 (pre-registered in SPIKE_131_REPORT.md): does joint refinement (back-fitting) of the greedy residual
boosting model (P252) close the gap to the circuit majority in predicting trained nets?

  python -m experiments.spike131 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression

from experiments import spike36 as S36
from experiments import spike130 as S130

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike131_raw"
OUT = ROOT / "experiments" / "results" / "spike131.json"
n, K, ROUNDS = 6, 64, 5


def fitpred(F, y, seen):
    lr = LogisticRegression(C=100.0, max_iter=2000).fit(F[seen], y[seen]); return lr, lr.predict_proba(F)[:, 1]


def backfit(U, y, seen):
    i1 = S130.best(U, y, seen); _, p1 = fitpred(U[i1][:, None], y, seen); i2 = S130.best(U, y - p1, seen)
    for _ in range(ROUNDS):
        _, p2 = fitpred(U[i2][:, None], y, seen); i1 = S130.best(U, y - p2, seen)
        _, p1 = fitpred(U[i1][:, None], y, seen); i2 = S130.best(U, y - p1, seen)
    F = np.stack([U[i1], U[i2], U[i1] * U[i2]], 1)
    lr, _ = fitpred(F, y, seen); pred = lr.predict(F).astype(bool)
    return pred, bool((pred[seen] == y[seen].astype(bool)).all())


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    U = S130.ltf_bank(); tasks = S36.tasks(6)[:S130.N_TASKS]
    nets = json.loads((S36.RAW / "nets_n6_tanh.json").read_text()); out = np.array(nets["out"], bool); fit = np.array(nets["fit"], bool); S = nets["seeds"]
    occ = json.loads((S36.RAW / "occam_n6.json").read_text()); Th = S36.ntk(n, "tanh"); rows = []
    for i, ((f, c), o) in enumerate(zip(tasks, occ)):
        if o["cost"] is None:
            continue
        y = np.array([(f >> x) & 1 for x in range(K)], float); seen = np.array([(c >> x) & 1 for x in range(K)], bool); held = ~seen
        bp, bfit = backfit(U, y, seen); gp, gfit = S130.greedy_predict(U, y, seen)
        kp = S36.kpred(Th, n, f, c); pm = np.array(o["preds"], float).mean(0); op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        N = [out[i * S + j] for j in range(S) if fit[i * S + j]]
        if not N:
            continue
        N = np.array(N)[:, held]
        rows.append({"task": i, "backfit_fits_seen": bfit, "agree_backfit": float((N == bp[held]).mean()), "agree_greedy": float((N == gp[held]).mean()),
                     "agree_occam": float((N == op[held]).mean()), "agree_kernel": float((N == kp[held]).mean())})
    (RAW / "rows.json").write_text(json.dumps(rows)); print("rows", len(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); m = lambda k: float(np.mean([r[k] for r in R]))
    res = {"n_tasks": len(R), **{k: m(k) for k in ("agree_backfit", "agree_greedy", "agree_occam", "agree_kernel")}, "backfit_fits_seen_rate": m("backfit_fits_seen")}
    res["share_of_gap"] = (res["agree_backfit"] - res["agree_kernel"]) / (res["agree_occam"] - res["agree_kernel"])
    d = res["agree_backfit"] - res["agree_occam"]; fr = res["backfit_fits_seen_rate"]
    res["verdicts"] = {"H131.1": "HELD" if d >= -0.01 else "BROKEN" if res["agree_backfit"] <= res["agree_greedy"] else "NEITHER",
                       "H131.2": "HELD" if fr >= 0.7 else "BROKEN" if fr <= 0.36 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
