"""Spike 182 (pre-registered in SPIKE_182_REPORT.md): Nerode distillation in the low-data regime.

  python -m experiments.spike182 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike180 as S180
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike182_raw"
OUT = ROOT / "experiments" / "results" / "spike182.json"
NS, SEEDS, STEPS, K = (8, 32), (0, 1), 1500, 48


def labels(Dl, O, s0, X):
    Y = np.zeros(X.shape, np.float32)
    for b in range(len(X)):
        Y[b] = S109.roll(Dl, O, s0, X[b])[1]
    return Y


def run():
    import torch
    from sklearn.cluster import KMeans
    from experiments.spike60 import build
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True)
    rows = json.loads((RAW / "rows.json").read_text()) if (RAW / "rows.json").exists() else []; done = {(r["id"], r["N"], r["seed"]) for r in rows}
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]
        for N in NS:
            for s in SEEDS:
                if (A["id"], N, s) in done:
                    continue
                seed = 18_200 + 10 * A["id"] + N + s; torch.manual_seed(seed); rng = np.random.default_rng(seed)
                Xtr = rng.integers(0, L, (N, 30)); Ytr = torch.tensor(labels(Dl, O, s0, Xtr))[..., None]
                mdl = build("gru", L, 1); opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
                for _ in range(STEPS):
                    loss = torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(Xtr)), Ytr); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
                mdl.eval(); X = np.random.default_rng(seed + 1).integers(0, L, (S180.N_SEQ, S180.T))
                with torch.no_grad():
                    Hh = mdl.hidden(torch.tensor(X))
                    H = np.vstack([np.zeros((1, Hh.shape[-1])), Hh.reshape(-1, Hh.shape[-1]).numpy()]).astype(np.float32)
                    yhat = (mdl.h(torch.tensor(H))[:, 0].numpy() > 0).astype(float)
                    Fx = [mdl.hidden(torch.full((len(H), 1), x, dtype=torch.long), torch.tensor(H)[None])[:, 0].numpy().astype(np.float32) for x in range(L)]
                km = KMeans(K, n_init=4, random_state=seed).fit(H); d, o, c0 = S180.machine(km.labels_, [km.predict(F) for F in Fx], yhat, K, L, int(km.labels_[0]))
                r = {"id": A["id"], "N": N, "seed": s, "train_loss": float(loss), "size": S180.moore_min(d, o, c0), "exact": S180.equivalent(Dl, O, s0, d, o, c0)}
                for T_ in (30, 120):
                    Xs = np.random.default_rng(seed + 2 + T_).integers(0, L, (300, T_)); Y = labels(Dl, O, s0, Xs); Mo = np.zeros_like(Y)
                    for b in range(300):
                        c = c0
                        for t in range(T_):
                            c = d[c][Xs[b, t]]; Mo[b, t] = o[c]
                    with torch.no_grad():
                        net = (mdl(torch.tensor(Xs))[..., 0].numpy() > 0).astype(np.float32)
                    r[f"net{T_}"] = float(np.mean(net == Y)); r[f"mach{T_}"] = float(np.mean(Mo == Y))
                rows.append(r); print(r, flush=True)
                (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); I = [r for r in R if r["net30"] < 0.99]
    g30 = [r["mach30"] - r["net30"] for r in I]; g120 = [r["mach120"] - r["net120"] for r in I]
    m30 = float(np.mean(g30)) if I else None; m120 = float(np.mean(g120)) if I else None; share = float(np.mean([g >= 0 for g in g30])) if I else None
    if len(I) < 12:
        h1 = h2 = "NO VERDICT"
    else:
        h1 = "HELD" if m30 >= 0.01 and share >= 0.70 else ("BROKEN" if m30 <= -0.01 else "NEITHER")
        h2 = "HELD" if m120 >= 0.02 else ("BROKEN" if m120 <= 0 else "NEITHER")
    res = {"n_runs": len(R), "n_informative": len(I), "mean_gap30": m30, "share_ge30": share, "mean_gap120": m120,
           "by_N": {N: {"net30": float(np.mean([r["net30"] for r in R if r["N"] == N])), "mach30": float(np.mean([r["mach30"] for r in R if r["N"] == N])),
                        "net120": float(np.mean([r["net120"] for r in R if r["N"] == N])), "mach120": float(np.mean([r["mach120"] for r in R if r["N"] == N])),
                        "exact": int(sum(r["exact"] for r in R if r["N"] == N))} for N in NS},
           "verdicts": {"H182.1": h1, "H182.2": h2}, "rows": R}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
