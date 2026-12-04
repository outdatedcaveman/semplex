"""Spike 117 (pre-registered in SPIKE_117_REPORT.md): why do NextLat transformers reach the shared state yet answer
wrongly? Decodability of the minimal state, a refitted readout, and the state at error positions.

  python -m experiments.spike117 run PART/K | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike114 as S114
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike117_raw"
OUT = ROOT / "experiments" / "results" / "spike117.json"
N_TR, N_TE, T = 600, 400, 30


def data(A, n, rng):
    Dl, O = S109.automaton(A); L = Dl.shape[0]
    X = rng.integers(0, L, size=(n, T)); Q = np.zeros((n, T), int); Y = np.zeros((n, T), bool)
    for b in range(n):
        q = A["s0"]
        for t in range(T):
            q = Dl[X[b, t]][q]; Q[b, t] = q; Y[b, t] = O[q]
    return X, Q, Y


def run(part="0/1"):
    import torch
    from sklearn.linear_model import LogisticRegression
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True)
    P = json.load(open(S87.PRED)); k, K = map(int, part.split("/"))
    for j, A in enumerate(P["automata"]):
        if j % K != k:
            continue
        pth = RAW / f"{A['id']}.json"
        if pth.exists():
            continue
        mdl, fit = S114.train(A, 10_900 + 10 * A["id"] + 3, True)       # Spike 114's depth-4 NextLat transformer, same seed
        rng = np.random.default_rng(11_700 + A["id"])
        Xa, Qa, Ya = data(A, N_TR, rng); Xb, Qb, Yb = data(A, N_TE, rng)
        with torch.no_grad():
            Ha = mdl.hidden(torch.tensor(Xa)).numpy().reshape(-1, 64); Hb = mdl.hidden(torch.tensor(Xb)).numpy().reshape(-1, 64)
            pred = (mdl(torch.tensor(Xb))[..., 0] > 0).numpy().ravel()
        qa, qb, ya, yb = Qa.ravel(), Qb.ravel(), Ya.ravel(), Yb.ravel()
        probe = LogisticRegression(max_iter=3000, C=10.0).fit(Ha, qa)
        qhat = probe.predict(Hb)
        if len(np.unique(ya)) > 1:
            ro = LogisticRegression(max_iter=3000, C=10.0).fit(Ha, ya); yref = ro.predict(Hb)
        else:
            yref = np.full_like(yb, ya[0])
        err = pred != yb
        pos = np.tile(np.arange(T), N_TE)
        r = {"id": A["id"], "fit": fit, "acc_original": float((pred == yb).mean()), "acc_refit_readout": float((yref == yb).mean()),
             "state_probe_acc": float((qhat == qb).mean()), "n_err": int(err.sum()),
             "state_probe_acc_at_errors": float((qhat == qb)[err].mean()) if err.any() else None,
             "err_rate_by_position": [float(err[pos == t].mean()) for t in range(T)]}
        pth.write_text(json.dumps(r)); print(json.dumps({k2: v for k2, v in r.items() if k2 != "err_rate_by_position"}), flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    U = [r for r in R if r["fit"] < 0.99]
    med = lambda xs: float(np.median(xs)) if xs else None
    probe = med([r["state_probe_acc"] for r in U]); fixed = sum(r["acc_refit_readout"] >= 0.99 for r in U)
    at_err = med([r["state_probe_acc_at_errors"] for r in U if r["state_probe_acc_at_errors"] is not None])
    pos = np.mean([r["err_rate_by_position"] for r in U], axis=0).tolist() if U else []
    res = {"n_automata": len(R), "n_unlearned": len(U), "median_state_probe_acc_unlearned": probe,
           "n_unlearned_fixed_by_refit_readout": fixed, "median_refit_acc_unlearned": med([r["acc_refit_readout"] for r in U]),
           "median_original_acc_unlearned": med([r["acc_original"] for r in U]), "median_state_probe_acc_at_errors": at_err,
           "mean_err_rate_by_position_unlearned": pos}
    v1 = "NO VERDICT" if probe is None else "HELD" if probe >= 0.95 else "BROKEN" if probe <= 0.8 else "NEITHER"
    v2 = "NO VERDICT" if not U else "HELD" if fixed >= len(U) / 2 else "BROKEN" if fixed == 0 else "NEITHER"
    v3 = "NO VERDICT" if at_err is None else "HELD" if at_err <= 0.5 else "BROKEN" if at_err >= 0.9 else "NEITHER"
    res["verdicts"] = {"H117.1": v1, "H117.2": v2, "H117.3": v3}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
