"""Spike 154 (pre-registered in SPIKE_154_REPORT.md): nets vs reduced flow vs kernel on raw digits pairs, width 32.

  python -m experiments.spike154 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike154_raw"
OUT = ROOT / "experiments" / "results" / "spike154.json"
PAIRS = ((3, 5), (3, 8), (4, 9), (7, 9), (1, 7), (5, 8), (8, 9), (2, 3), (1, 8), (5, 9))
SPLITS, NTR, M, SEEDS, MSEEDS = 5, 20, 32, 10, 5
STEPS, ETA, REFIT = 300, 0.05, 10


def tasks():
    from sklearn.datasets import load_digits
    X, y = load_digits(return_X_y=True); T = []
    for pi, (a, b) in enumerate(PAIRS):
        idx = np.flatnonzero((y == a) | (y == b))
        for s in range(SPLITS):
            rng = np.random.default_rng(15_400 + 10 * pi + s)
            tr = np.concatenate([rng.choice(idx[y[idx] == a], NTR, replace=False), rng.choice(idx[y[idx] == b], NTR, replace=False)])
            te = np.setdiff1d(idx, tr)
            mu = X[tr].mean(0); sd = np.maximum(X[tr].std(0), 0.1)
            Z = (X - mu) / sd / np.sqrt(64 / 6)
            T.append({"pair": [a, b], "Xtr": Z[tr], "ytr": (y[tr] == b).astype(float), "Xte": Z[te], "yte": (y[te] == b).astype(float)})
    return T


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -60, 60)))


def nets(t, seed):
    X = t["Xtr"]; Y = np.broadcast_to(t["ytr"], (SEEDS, len(X))); d = X.shape[1]; rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (SEEDS, M, d)), "b1": rng.normal(0, 0.5, (SEEDS, M)), "W2": rng.normal(0, 0.5, (SEEDS, M)), "b2": np.zeros(SEEDS)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    for s in range(1, 3001):
        h = np.tanh(np.einsum("bhd,xd->bxh", p["W1"], X) + p["b1"][:, None, :]); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (sig(z) - Y) / len(X)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * (1 - h * h); g["W1"] = np.einsum("bxh,xd->bhd", dh, X); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - 0.03 * (mo[k] / (1 - 0.9 ** s)) / (np.sqrt(ve[k] / (1 - 0.999 ** s)) + 1e-8) - 0.03 * 0.03 * p[k]
    out = lambda Xe: np.einsum("bxh,bh->bx", np.tanh(np.einsum("bhd,xd->bxh", p["W1"], Xe) + p["b1"][:, None, :]), p["W2"]) + p["b2"][:, None] >= 0
    return (out(X) == Y.astype(bool)).all(1), out(t["Xte"])


def readout(H, Y, iters=25, lam=1e-3):
    B, N = H.shape[:2]; F = np.concatenate([H, np.ones((B, N, 1))], 2); w = np.zeros((B, F.shape[2]))
    for _ in range(iters):
        p = sig(np.einsum("bxf,bf->bx", F, w))
        g = np.einsum("bx,bxf->bf", p - Y, F) + lam * w
        Hs = np.einsum("bx,bxf,bxg->bfg", p * (1 - p), F, F) + lam * np.eye(F.shape[2])
        w = w - np.linalg.solve(Hs, g[..., None])[..., 0]
    return w


def flow(t, seed):
    X = t["Xtr"]; XA = np.c_[X, np.ones(len(X))]; Y = np.broadcast_to(t["ytr"], (MSEEDS, len(X))); d = X.shape[1]
    rng = np.random.default_rng(seed); W = np.concatenate([rng.normal(0, 0.5, (MSEEDS, M, d)), rng.normal(0, 0.5, (MSEEDS, M, 1))], 2)
    nrm = np.linalg.norm(W, axis=2, keepdims=True)
    for s in range(STEPS):
        H = np.tanh(np.einsum("bhd,xd->bxh", W, XA)); D = 1 - H * H
        if s % REFIT == 0:
            w = readout(H, Y); A = w[:, :M]
        p = sig(np.einsum("bxh,bh->bx", H, A) + w[:, M][:, None])
        lc = np.sign(A)[:, :, None] * np.einsum("bx,bxh,xd->bhd", Y - p, D, XA)
        W = W + ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    H = np.tanh(np.einsum("bhd,xd->bxh", W, XA)); w = readout(H, Y)
    fit = ((np.einsum("bxh,bh->bx", H, w[:, :M]) + w[:, M][:, None] >= 0) == Y.astype(bool)).all(1)
    He = np.tanh(np.einsum("bhd,xd->bxh", W, np.c_[t["Xte"], np.ones(len(t["Xte"]))]))
    return fit, np.einsum("bxh,bh->bx", He, w[:, :M]) + w[:, M][:, None] >= 0


def kernel_pred(t, samples=100_000):
    X = np.r_[t["Xtr"], t["Xte"]]; rng = np.random.default_rng(15_470); d = X.shape[1]
    Kn = np.zeros((len(X), len(X)))
    for a in range(0, samples, 20_000):
        w = rng.normal(0, 0.5, (20_000, d)); b = rng.normal(0, 0.5, 20_000); h = np.tanh(X @ w.T + b); dd = 1 - h * h
        Kn += M * (h @ h.T) + M * 0.25 * (dd @ dd.T) * (X @ X.T + 1)
    Kn = Kn / samples + 1; n = len(t["Xtr"]); Kss = Kn[:n, :n]
    a = np.linalg.solve(Kss + 1e-3 * np.trace(Kss) / n * np.eye(n), 2 * t["ytr"] - 1)
    return Kn[n:, :n] @ a > 0


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = tasks(); rows = []
    for i, t in enumerate(T):
        fn, on = nets(t, 15_450 + i); ff, of = flow(t, 15_460 + i); kp = kernel_pred(t)
        N = on[fn]
        if len(N) < 6 or not ff.any():
            rows.append({"task": i, "pair": t["pair"], "valid": False, "net_fit": float(fn.mean()), "flow_fit": float(ff.mean())}); continue
        fm = of[ff].mean(0) > 0.5
        ceil = float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)]))
        rows.append({"task": i, "pair": t["pair"], "valid": True, "net_fit": float(fn.mean()), "flow_fit": float(ff.mean()),
                     "flow": float((N == fm).mean()), "kernel": float((N == kp).mean()), "ceiling": ceil,
                     "net_acc": float((N == t["yte"].astype(bool)).mean()), "flow_acc": float((fm == t["yte"].astype(bool)).mean()),
                     "kernel_acc": float((kp == t["yte"].astype(bool)).mean())})
        print(i, t["pair"], {k: round(v, 3) for k, v in rows[-1].items() if isinstance(v, float)}, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = [r for r in json.loads((RAW / "rows.json").read_text()) if r["valid"]]; I = [r for r in R if r["ceiling"] < 0.99]
    m = lambda k, S: float(np.mean([r[k] for r in S])) if S else None
    res = {"n_valid": len(R), "n_informative": len(I), "all": {k: m(k, R) for k in ("flow", "kernel", "ceiling", "net_acc", "flow_acc", "kernel_acc")},
           "informative": {k: m(k, I) for k in ("flow", "kernel", "ceiling", "net_acc", "flow_acc", "kernel_acc")}}
    if len(I) < 20:
        res["verdicts"] = {h: "NO VERDICT" for h in ("H154.1", "H154.2", "H154.3")}
    else:
        q = float(np.mean([r["flow"] / r["ceiling"] for r in I])); d = float(np.mean([r["flow"] - r["kernel"] for r in I]))
        w = float(np.mean([r["flow"] >= r["kernel"] for r in I])); res.update({"flow_over_ceiling": q, "flow_minus_kernel": d, "share_flow_ge_kernel": w})
        res["verdicts"] = {"H154.1": "HELD" if q >= 0.98 else "BROKEN" if q <= 0.93 else "NEITHER",
                           "H154.2": "HELD" if d >= 0.02 else "BROKEN" if d <= 0 else "NEITHER",
                           "H154.3": "HELD" if w >= 0.7 else "BROKEN" if w <= 0.5 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
