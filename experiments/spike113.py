"""Spike 113 (pre-registered in SPIKE_113_REPORT.md): do learners converge to the minimal automaton, or to a finer
state set, and is any finer structure shared across learners?

  python -m experiments.spike113 run PART/K | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike113_raw"
OUT = ROOT / "experiments" / "results" / "spike113.json"
N_SEQ, T, BURN = 300, 30, 5


def states_and_hidden(A, models, rng):
    import torch
    Dl, O = S109.automaton(A); L = Dl.shape[0]
    X = rng.integers(0, L, size=(N_SEQ, T)); Q = np.zeros((N_SEQ, T), int)
    for b in range(N_SEQ):
        q = A["s0"]
        for t in range(T):
            q = Dl[X[b, t]][q]; Q[b, t] = q
    with torch.no_grad():
        H = {k: m.hidden(torch.tensor(X)).numpy()[:, BURN:].reshape(-1, 64) for k, m in models.items()}
    lastk = (X[:, BURN - 1:T - 1] * L + X[:, BURN:]).ravel()           # last two letters, as a context code
    return Q[:, BURN:].ravel(), lastk, H


def analyse_one(Q, ctx, H):
    out = {}
    def resid(Hm):
        R = Hm.copy()
        for q in np.unique(Q):
            R[Q == q] -= Hm[Q == q].mean(0)
        return R
    for k, Hm in H.items():
        R = resid(Hm); tot = ((Hm - Hm.mean(0)) ** 2).sum()
        out[f"collapse_{k}"] = float((R ** 2).sum() / tot)
        # share of the within-state residual explained by the last-two-letter context (means within state x context)
        C = R.copy()
        for q in np.unique(Q):
            for c in np.unique(ctx[Q == q]):
                s = (Q == q) & (ctx == c); C[s] = R[s].mean(0)
        out[f"ctx_share_{k}"] = float((C ** 2).sum() / max((R ** 2).sum(), 1e-12))
    Ra, Rb = resid(H["gru_a"]), resid(H["gru_b"])
    f = S109.procrustes(H["gru_b"], H["gru_a"])
    Rmap = resid(f(H["gru_b"]))
    out["resid_shared_R2"] = float(1 - ((Ra - Rmap) ** 2).sum() / max((Ra ** 2).sum(), 1e-12))
    return out


def run(part="0/1"):
    import torch
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True)
    P = json.load(open(S87.PRED)); k, K = map(int, part.split("/"))
    for j, A in enumerate(P["automata"]):
        if j % K != k:
            continue
        pth = RAW / f"{A['id']}.json"
        if pth.exists():
            continue
        base = 10_900 + 10 * A["id"]
        models, fits = {}, {}
        for name, off in (("gru_a", 0), ("gru_b", 1)):
            models[name], fits[name] = S109.train(A, "gru", "lin", base + off)
            torch.save(models[name].state_dict(), RAW / f"{A['id']}_{name}.pt")
        Q, ctx, H = states_and_hidden(A, models, np.random.default_rng(11_300 + A["id"]))
        r = {"id": A["id"], "m": len(A["pi"]), "fit": fits, **analyse_one(Q, ctx, H)}
        pth.write_text(json.dumps(r)); print(json.dumps(r), flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    R = [r for r in R if min(r["fit"].values()) >= 0.99]
    med = lambda k: float(np.median([r[k] for r in R]))
    col = float(np.median([r[f"collapse_{k}"] for r in R for k in ("gru_a", "gru_b")]))
    ctx = float(np.median([r[f"ctx_share_{k}"] for r in R for k in ("gru_a", "gru_b")]))
    sh = med("resid_shared_R2")
    tri = lambda v, hi, lo, up=True: ("HELD" if v <= hi else "BROKEN" if v >= lo else "NEITHER") if not up else ("HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER")
    res = {"n_automata": len(R), "median_collapse": col, "median_ctx_share": ctx, "median_resid_shared_R2": sh,
           "verdicts": {"H113.1": tri(col, 0.10, 0.30, up=False), "H113.2": tri(sh, 0.3, 0.05), "H113.3": tri(ctx, 0.5, 0.2)}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
