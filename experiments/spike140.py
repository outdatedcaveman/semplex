"""Spike 140 (pre-registered in SPIKE_140_REPORT.md): the layer-wise reduced flow on depth-3 nets.

  python -m experiments.spike140 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike140_raw"
OUT = ROOT / "experiments" / "results" / "spike140.json"
n, K, M, SEEDS, MSEEDS, STEPS, ETA, REFIT = 6, 64, 8, 10, 5, 300, 0.05, 10
XS = (2 * S36.pts(n) - 1).astype(np.float64); XT = np.concatenate([XS, np.ones((K, 1))], 1)


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -60, 60)))


def YC(TK, reps):
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(reps)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(reps)], float)
    return Y, C


def train_nets(Y, C, seed):
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n + 1)), "V": rng.normal(0, 0.5, (B, M, M + 1)), "a": rng.normal(0, 0.5, (B, M)), "c": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    one = np.ones((B, K, 1))
    for t in range(1, 3001):
        h1 = np.tanh(np.einsum("bjn,xn->bxj", p["W1"], XT)); H1 = np.concatenate([h1, one], 2)
        h2 = np.tanh(np.einsum("bkj,bxj->bxk", p["V"], H1)); z = np.einsum("bxk,bk->bx", h2, p["a"]) + p["c"][:, None]
        dz = (sig(z) - Y) * C / C.sum(1, keepdims=True)
        g = {"a": np.einsum("bx,bxk->bk", dz, h2), "c": dz.sum(1)}
        d2 = dz[:, :, None] * p["a"][:, None, :] * (1 - h2 * h2); g["V"] = np.einsum("bxk,bxj->bkj", d2, H1)
        d1 = np.einsum("bxk,bkj->bxj", d2, p["V"][:, :, :M]) * (1 - h1 * h1); g["W1"] = np.einsum("bxj,xn->bjn", d1, XT)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - 0.03 * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - 0.03 * 0.03 * p[k]
    h1 = np.tanh(np.einsum("bjn,xn->bxj", p["W1"], XT)); H1 = np.concatenate([h1, one], 2)
    out = np.einsum("bxk,bk->bx", np.tanh(np.einsum("bkj,bxj->bxk", p["V"], H1)), p["a"]) + p["c"][:, None] >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def readout(H, Y, C, iters=25, lam=1e-3):
    B = H.shape[0]; F = np.concatenate([H, np.ones((B, K, 1))], 2); w = np.zeros((B, F.shape[2]))
    for _ in range(iters):
        p = sig(np.einsum("bxf,bf->bx", F, w))
        g = np.einsum("bx,bxf->bf", (p - Y) * C, F) + lam * w
        Hs = np.einsum("bx,bxf,bxg->bfg", p * (1 - p) * C, F, F) + lam * np.eye(F.shape[2])
        w = w - np.linalg.solve(Hs, g[..., None])[..., 0]
    return w, F


def run_flow(Y, C, seed, inner=True):
    B = len(Y); rng = np.random.default_rng(seed); one = np.ones((B, K, 1))
    W1 = rng.normal(0, 0.5, (B, M, n + 1)); V = rng.normal(0, 0.5, (B, M, M + 1))
    n1 = np.linalg.norm(W1, axis=2, keepdims=True); n2 = np.linalg.norm(V, axis=2, keepdims=True)
    for t in range(STEPS):
        h1 = np.tanh(np.einsum("bjn,xn->bxj", W1, XT)); H1 = np.concatenate([h1, one], 2)
        h2 = np.tanh(np.einsum("bkj,bxj->bxk", V, H1)); D2 = 1 - h2 * h2
        if t % REFIT == 0:
            w, F = readout(h2, Y, C); a = w[:, :M]
        p = sig(np.einsum("bxk,bk->bx", h2, a) + w[:, M][:, None]); r = (Y - p) * C
        c2 = np.sign(a)[:, :, None] * np.einsum("bx,bxk,bxj->bkj", r, D2, H1)
        if inner:
            e = np.einsum("bk,bxk,bkj->bxj", a, D2, V[:, :, :M])
            c1 = np.einsum("bx,bxj,bxj,xn->bjn", r, e, 1 - h1 * h1, XT)
            W1 = W1 + ETA * c1 / np.maximum(np.linalg.norm(c1, axis=2, keepdims=True), 1e-12) * n1
        V = V + ETA * c2 / np.maximum(np.linalg.norm(c2, axis=2, keepdims=True), 1e-12) * n2
    h1 = np.tanh(np.einsum("bjn,xn->bxj", W1, XT)); h2 = np.tanh(np.einsum("bkj,bxj->bxk", V, np.concatenate([h1, one], 2)))
    w, F = readout(h2, Y, C); out = np.einsum("bxf,bf->bx", F, w) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True); tasks = S36.tasks(6)
    if not (RAW / "nets.json").exists():
        O, F = [], []
        for s0 in range(0, len(tasks), 50):
            Y, C = YC(tasks[s0:s0 + 50], SEEDS); o, f = train_nets(Y, C, 14_000 + s0); O.append(o); F.append(f)
            print("nets", s0, float(f.mean()), flush=True)
        (RAW / "nets.json").write_text(json.dumps({"out": np.concatenate(O).astype(int).tolist(), "fit": np.concatenate(F).tolist()}))
    Y, C = YC(tasks, MSEEDS)
    for nm, inner in (("full", True), ("top", False)):
        f = RAW / f"flow_{nm}.json"
        if f.exists():
            continue
        o, ft = run_flow(Y, C, 14_050, inner); f.write_text(json.dumps({"out": o.astype(int).tolist(), "fit": ft.tolist()}))
        print("flow", nm, float(ft.mean()), flush=True)


def analyse():
    tasks = S36.tasks(6); occ = json.loads((S36.RAW / "occam_n6.json").read_text()); Th = S36.ntk(n, "tanh")
    N_ = json.loads((RAW / "nets.json").read_text()); out = np.array(N_["out"], bool); fit = np.array(N_["fit"], bool)
    Fl = {nm: json.loads((RAW / f"flow_{nm}.json").read_text()) for nm in ("full", "top")}
    rows = []
    for i, ((f, c), o) in enumerate(zip(tasks, occ)):
        if o["cost"] is None:
            continue
        held = np.array([not (c >> x) & 1 for x in range(K)])
        N = out[[i * SEEDS + j for j in range(SEEDS) if fit[i * SEEDS + j]]][:, held]
        if len(N) < 6:
            continue
        r = {"ceiling": float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)]))}
        kp = S36.kpred(Th, n, f, c)[held]; pm = np.array(o["preds"], float).mean(0)[held]
        r["occam"] = float((N == np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))).mean()); r["kernel"] = float((N == kp).mean())
        for nm, D in Fl.items():
            Mo = [D["out"][i * MSEEDS + j] for j in range(MSEEDS) if D["fit"][i * MSEEDS + j]]
            r[nm] = float((N == (np.array(Mo, bool)[:, held].mean(0) > 0.5)).mean()) if Mo else None
        rows.append(r)
    m = lambda k: float(np.mean([r[k] for r in rows if r[k] is not None]))
    res = {"n_tasks": len(rows), **{k: m(k) for k in ("full", "top", "occam", "kernel", "ceiling")},
           "fit": {"nets": float(fit.mean()), **{nm: float(np.mean(D["fit"])) for nm, D in Fl.items()}}}
    res["full_over_ceiling"] = res["full"] / res["ceiling"]
    d2 = res["full"] - res["top"]; d3 = res["full"] - res["occam"]; q = res["full_over_ceiling"]
    res["verdicts"] = {"H140.1": "HELD" if q >= 0.98 else "BROKEN" if q <= 0.93 else "NEITHER",
                       "H140.2": "HELD" if d2 >= 0.02 else "BROKEN" if d2 <= 0 else "NEITHER",
                       "H140.3": "HELD" if d3 >= 0.01 else "BROKEN" if d3 <= 0 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
