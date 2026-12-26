"""Spike 145 (pre-registered in SPIKE_145_REPORT.md): lazy GD arm vs its exact linearisation.

  python -m experiments.spike145 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike132 as S132

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike145_raw"
OUT = ROOT / "experiments" / "results" / "spike145.json"
MOD = ROOT / "experiments" / "results" / "spike137_raw" / "model_m32.json"
n, K, M, SEEDS, STEPS, LR = 6, 64, 32, 10, 4000, 0.3
ALPHAS = (1, 100)
XS = (2 * S36.pts(n) - 1).astype(np.float64); XA = np.concatenate([XS, np.ones((K, 1))], 1)


def g_fwd(p):
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    h = np.tanh(pre); return h, 1 - h * h, np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -60, 60)))


def train(Y, C, alpha, seed):
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    p0 = {k: v.copy() for k, v in p.items()}; h0, d0, g0 = g_fwd(p0); lr = LR / alpha ** 2
    for _ in range(STEPS):
        h, d, g = g_fwd(p)
        dz = alpha * (sig(alpha * (g - g0)) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - lr * gr[k]
    _, _, g = g_fwd(p); out = alpha * (g - g0) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    A1 = np.concatenate([p["W1"], p["b1"][..., None]], 2); A0 = np.concatenate([p0["W1"], p0["b1"][..., None]], 2)
    move = np.linalg.norm((A1 - A0).reshape(B, -1), axis=1) / np.linalg.norm(A0.reshape(B, -1), axis=1)
    K0 = np.einsum("bxh,byh->bxy", h0, h0) + 1 + np.einsum("bxh,byh,bh->bxy", d0, d0, p0["W2"] ** 2) * (XA @ XA.T)[None]
    f = np.zeros((B, K))
    for _ in range(STEPS):
        f = f - LR * np.einsum("bxy,by->bx", K0, (sig(f) - Y) * C / C.sum(1, keepdims=True))
    return out, fit, move, f >= 0


def run():
    RAW.mkdir(parents=True, exist_ok=True); tasks = S36.tasks(6)
    for a in ALPHAS:
        fp = RAW / f"alpha_{a}.json"
        if fp.exists():
            continue
        O, F, Mv, L = [], [], [], []
        for s0 in range(0, len(tasks), 50):
            TK = tasks[s0:s0 + 50]
            Y = np.array([[(fn >> x) & 1 for x in range(K)] for fn, _ in TK for _ in range(SEEDS)], float)
            C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
            o, ft, mv, lin = train(Y, C, a, 14_500 + s0); O.append(o); F.append(ft); Mv.append(mv); L.append(lin)
            print("alpha", a, s0, "fit", float(ft.mean()), "move", float(np.median(mv)), flush=True)
        fp.write_text(json.dumps({"out": np.concatenate(O).astype(int).tolist(), "fit": np.concatenate(F).tolist(),
                                  "move": np.concatenate(Mv).tolist(), "lin": np.concatenate(L).astype(int).tolist()}))


def analyse():
    tasks = S36.tasks(6); occ = json.loads((S36.RAW / "occam_n6.json").read_text()); MS = S132.MSEEDS
    Mo_ = json.loads(MOD.read_text()); mo = np.array(Mo_["out"], bool); mf = np.array(Mo_["fit"], bool)
    res = {"alphas": {}}
    for a in ALPHAS:
        D = json.loads((RAW / f"alpha_{a}.json").read_text())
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
        r = {k: float(np.mean([x[k] for x in rows])) for k in ("model", "lin", "ceiling")} if rows else {}
        r.update({"n_tasks": len(rows), "fit": float(fit.mean()), "move": float(np.median(mv))})
        res["alphas"][str(a)] = r
    A1, A2 = res["alphas"]["1"], res["alphas"]["100"]; ratio = A2["move"] / A1["move"]; res["move_ratio"] = ratio; v = {}
    v["H145.1"] = "HELD" if ratio <= 0.05 else "BROKEN" if ratio >= 0.2 else "NEITHER"
    if v["H145.1"] != "HELD" or not A2.get("lin"):
        v["H145.2"] = v["H145.3"] = "NO VERDICT"
    else:
        v["H145.2"] = "HELD" if A2["lin"] >= 0.98 else "BROKEN" if A2["lin"] <= 0.93 else "NEITHER"
        d = A2["lin"] - A2["model"]; v["H145.3"] = "HELD" if d >= 0.02 else "BROKEN" if d <= 0 else "NEITHER"
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
