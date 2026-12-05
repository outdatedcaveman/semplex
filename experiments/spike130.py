"""Spike 130 (pre-registered in SPIKE_130_REPORT.md): a mechanistic predictor. Greedy residual boosting over threshold
units (pick the threshold unit most correlated with the labels, then the one most correlated with the residual) as a
model of the residual-driven local-Chow flow (P251). Does it predict trained nets as well as the circuit majority?

  python -m experiments.spike130 run | analyse
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike130_raw"
OUT = ROOT / "experiments" / "results" / "spike130.json"
n, K, N_TASKS = 6, 64, 300
P01 = S36.pts(n)


def ltf_bank():
    W = np.array(list(itertools.product(range(-2, 3), repeat=n)))
    W = W[np.abs(W).sum(1) > 0]
    U = []
    for b in range(-6, 7):
        U.append((P01 @ W.T + b) >= 0)
    U = np.concatenate(U, 1).T.astype(float)                       # (n_units, 64)
    keep = (U.std(1) > 0)
    U = U[keep]
    _, idx = np.unique(U, axis=0, return_index=True)
    return U[np.sort(idx)]


def best(U, target, seen):
    Uc = U[:, seen] - U[:, seen].mean(1, keepdims=True); t = target[seen] - target[seen].mean()
    c = np.abs(Uc @ t) / np.maximum(np.linalg.norm(Uc, axis=1) * np.linalg.norm(t), 1e-12)
    return int(np.argmax(c))


def greedy_predict(U, y, seen):
    u1 = U[best(U, y, seen)]
    lr1 = LogisticRegression(C=100.0, max_iter=2000).fit(u1[seen, None], y[seen])
    resid = y - lr1.predict_proba(u1[:, None])[:, 1]
    u2 = U[best(U, resid, seen)]
    F = np.stack([u1, u2, u1 * u2], 1)
    lr2 = LogisticRegression(C=100.0, max_iter=2000).fit(F[seen], y[seen])
    pred = lr2.predict(F).astype(bool)
    return pred, bool((pred[seen] == y[seen].astype(bool)).all())


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    U = ltf_bank()
    tasks = S36.tasks(6)[:N_TASKS]
    nets = json.loads((S36.RAW / "nets_n6_tanh.json").read_text()); out = np.array(nets["out"], bool); fit = np.array(nets["fit"], bool); S = nets["seeds"]
    occ = json.loads((S36.RAW / "occam_n6.json").read_text())
    Th = S36.ntk(n, "tanh"); rows = []
    for i, ((f, c), o) in enumerate(zip(tasks, occ)):
        if o["cost"] is None:
            continue
        y = np.array([(f >> x) & 1 for x in range(K)], float); seen = np.array([(c >> x) & 1 for x in range(K)], bool); held = ~seen
        gp, gfit = greedy_predict(U, y, seen)
        kp = S36.kpred(Th, n, f, c); pm = np.array(o["preds"], float).mean(0)
        op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        N = [out[i * S + j] for j in range(S) if fit[i * S + j]]
        if not N:
            continue
        N = np.array(N)[:, held]
        rows.append({"task": i, "cost": o["cost"], "greedy_fits_seen": gfit,
                     "agree_greedy": float((N == gp[held]).mean()), "agree_occam": float((N == op[held]).mean()), "agree_kernel": float((N == kp[held]).mean()),
                     "greedy_vs_occam": float((gp[held] == op[held]).mean())})
    (RAW / "rows.json").write_text(json.dumps({"n_units_bank": int(len(U)), "rows": rows})); print("rows", len(rows), "bank", len(U))


def analyse():
    D = json.loads((RAW / "rows.json").read_text()); R = D["rows"]
    m = lambda k, rs=R: float(np.mean([r[k] for r in rs]))
    res = {"n_tasks": len(R), "bank": D["n_units_bank"], "agree_greedy": m("agree_greedy"), "agree_occam": m("agree_occam"), "agree_kernel": m("agree_kernel"),
           "greedy_fits_seen_rate": m("greedy_fits_seen"), "greedy_vs_occam": m("greedy_vs_occam")}
    F = [r for r in R if r["greedy_fits_seen"]]
    res["fitted_subset"] = {"n": len(F), "agree_greedy": m("agree_greedy", F) if F else None, "agree_occam": m("agree_occam", F) if F else None}
    d1 = res["agree_greedy"] - res["agree_occam"]; d2 = res["agree_greedy"] - res["agree_kernel"]
    res["verdicts"] = {"H130.1": "HELD" if d1 >= -0.01 else "BROKEN" if res["agree_greedy"] <= res["agree_kernel"] else "NEITHER",
                       "H130.2": "HELD" if d2 >= 0.05 else "BROKEN" if d2 <= 0 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
