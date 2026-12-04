"""Spike 105 (pre-registered in SPIKE_105_REPORT.md): are GRU hidden units aligned, axis by axis, with automaton
structure (state indicators; eigenvectors of W_c + W_o; of W_o; the output) beyond a random rotation of the unit basis?
Reuses the trained-GRU state centroids of Spike 87 (64 units x m states); untrained controls are computed here.

  python -m experiments.spike105 run | analyse
"""
from __future__ import annotations

import glob
import json
import os
import pathlib
import sys

import numpy as np

from experiments import master_principle as MP
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike105_raw"
OUT = ROOT / "experiments" / "results" / "spike105.json"
N_ROT, TOPK = 50, 3


def targets(A):
    D, O = np.array(A["D"]), np.array(A["out"], float); Dl = np.vstack([D, np.arange(D.shape[1])[None]])
    pi = np.array(A["pi"]); W = np.sqrt(pi); m = len(pi)
    ops = MP.master_operators(Dl, O, pi)
    def eig(Mx):
        ev, V = np.linalg.eigh(0.5 * (Mx + Mx.T)); V = V[:, np.argsort(-ev)][:, :TOPK]
        return [V[:, k] / W for k in range(V.shape[1])]       # sqrt(pi)-coordinates -> functions on states
    return pi, {"state": [np.eye(m)[q] for q in range(m)], "eig_WcWo": eig(np.asarray(ops["WcWo_noheat"])),
                "eig_Wo": eig(np.asarray(ops["Wo"])), "o": [O]}


def corr_pi(U, t, pi):
    """|pi-weighted correlation| of each unit (columns of U, m x d) with the state function t."""
    Uc = U - pi @ U; tc = t - pi @ t
    num = (pi[:, None] * Uc * tc[:, None]).sum(0)
    den = np.sqrt((pi[:, None] * Uc ** 2).sum(0) * (pi * tc ** 2).sum())
    return np.abs(num) / np.maximum(den, 1e-12)


def match(U, ts, pi):
    return float(np.mean([corr_pi(U, t, pi).max() for t in ts]))


def haar(d, rng):
    Q, R = np.linalg.qr(rng.standard_normal((d, d))); s = np.sign(np.diag(R)); s[s == 0] = 1
    return Q * s


def privilege(U, tg, pi, rng):
    Uc = U - pi @ U
    rots = [Uc @ haar(U.shape[1], rng) for _ in range(N_ROT)]
    return {k: match(U, ts, pi) - float(np.mean([match(R, ts, pi) for R in rots])) for k, ts in tg.items()}


def init_centroids(A, seed, learner):
    """State centroids of an untrained GRU built exactly as in Spike 87 (same seed), without training."""
    import torch
    from experiments.spike60 import build
    D = np.array(A["D"]); Dl = np.vstack([D, np.arange(D.shape[1])[None]]); m = Dl.shape[1]; L = Dl.shape[0]
    torch.manual_seed(seed)
    mdl = build("gru", L, 1)
    if learner == "mlp":
        nn = torch.nn; mdl.h = nn.Sequential(nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 1))
    r = np.random.default_rng(seed + 2 * 10 ** 6)
    X = r.integers(0, L, size=(400, 30)); ST = np.zeros((400, 30), int)
    for b in range(400):
        q = A["s0"]
        for t in range(30):
            q = Dl[X[b, t]][q]; ST[b, t] = q
    with torch.no_grad():
        H = mdl.hidden(torch.tensor(X)).numpy()
    fh, fl = H[:, 5:].reshape(-1, 64), ST[:, 5:].ravel()
    return np.stack([fh[fl == q].mean(0) if (fl == q).any() else np.full(64, np.nan) for q in range(m)])


def run():
    import torch
    torch.set_num_threads(1)
    RAW.mkdir(parents=True, exist_ok=True)
    P = {A["id"]: A for A in json.load(open(S87.PRED))["automata"]}
    rng = np.random.default_rng(10_500); rows = []
    for f in sorted(glob.glob(os.path.join(S87.RAW, "*.json"))):
        r = json.load(open(f)); A = P[r["id"]]
        Ce = np.load(f.replace(".json", "_centroids.npy"))
        if np.isnan(Ce).any():
            continue
        lid, i = os.path.basename(f)[:-5].split("_")[1:]
        seed = 8700 + 10 * A["id"] + int(i) + (5000 if lid == "mlp" else 0)
        pi, tg = targets(A)
        C0 = init_centroids(A, seed, lid)
        rows.append({"id": A["id"], "learner": lid, "seed": int(i), "fit": r["fit"], "m": len(pi),
                     "trained": privilege(Ce, tg, pi, rng),
                     "init": privilege(C0, tg, pi, rng) if not np.isnan(C0).any() else None})
    (RAW / "rows.json").write_text(json.dumps(rows)); print("rows", len(rows))


def analyse():
    R = [r for r in json.loads((RAW / "rows.json").read_text()) if r["fit"] >= 0.99]
    med = lambda xs: float(np.median(xs))
    g = lambda k, part="trained": [r[part][k] for r in R if r[part] is not None]
    tri = lambda v, hi, lo: "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    fam = ("state", "eig_WcWo", "eig_Wo", "o")
    res = {"n_fitted": len(R), "n_automata": len({r["id"] for r in R}),
           "median_privilege_trained": {k: med(g(k)) for k in fam},
           "median_privilege_init": {k: med(g(k, "init")) for k in fam},
           "by_learner": {l: {k: med([r["trained"][k] for r in R if r["learner"] == l]) for k in fam} for l in ("lin", "mlp")}}
    d3 = [r["trained"]["eig_WcWo"] - r["trained"]["eig_Wo"] for r in R]
    d4 = [r["trained"]["state"] - r["init"]["state"] for r in R if r["init"]]
    res["median_WcWo_minus_Wo"] = med(d3); res["median_state_trained_minus_init"] = med(d4)
    res["verdicts"] = {"H105.1": tri(res["median_privilege_trained"]["state"], 0.05, 0.0),
                       "H105.2": tri(res["median_privilege_trained"]["eig_WcWo"], 0.05, 0.0),
                       "H105.3": tri(med(d3), 0.02, 0.0), "H105.4": tri(med(d4), 0.03, 0.0)}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
