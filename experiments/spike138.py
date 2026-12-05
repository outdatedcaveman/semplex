"""Spike 138 (pre-registered in SPIKE_138_REPORT.md): lazy-regime boundary of the reduced mechanism.

  python -m experiments.spike138 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike132 as S132

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike138_raw"
OUT = ROOT / "experiments" / "results" / "spike138.json"
MOD = ROOT / "experiments" / "results" / "spike137_raw" / "model_m32.json"
n, K, M, SEEDS, STEPS = 6, 64, 32, 10, 3000
ALPHAS = (1, 30)
XS = (2 * S36.pts(n) - 1).astype(np.float64)


def g_fwd(p):
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    h = np.tanh(pre); return h, 1 - h * h, np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]


def train(Y, C, alpha, seed):
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    p0 = {k: v.copy() for k, v in p.items()}; _, _, g0 = g_fwd(p0)
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; lr = 0.03 / alpha
    for t in range(1, STEPS + 1):
        h, d, g = g_fwd(p); z = alpha * (g - g0)
        dz = alpha * (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, XS); gr["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * gr[k]; ve[k] = 0.999 * ve[k] + 0.001 * gr[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8)
    _, _, g = g_fwd(p); out = alpha * (g - g0) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    A1 = np.concatenate([p["W1"], p["b1"][..., None]], 2); A0 = np.concatenate([p0["W1"], p0["b1"][..., None]], 2)
    move = np.linalg.norm((A1 - A0).reshape(B, -1), axis=1) / np.linalg.norm(A0.reshape(B, -1), axis=1)
    # eNTK at init and its ridge prediction
    h, d, _ = g_fwd(p0); XA = np.concatenate([XS, np.ones((K, 1))], 1)
    Kn = np.einsum("bxh,byh->bxy", h, h) + 1 + np.einsum("bxh,byh,bh->bxy", d, d, p0["W2"] ** 2) * (XA @ XA.T)[None]
    ent = np.zeros_like(out)
    for b in range(B):
        s = C[b].astype(bool); Ks = Kn[b][np.ix_(s, s)]; lam = 1e-6 * np.mean(np.diag(Ks))
        coef = np.linalg.solve(Ks + lam * np.eye(s.sum()), 2 * Y[b, s] - 1); ent[b] = Kn[b][:, s] @ coef >= 0
    return out, fit, move, ent


def run():
    RAW.mkdir(parents=True, exist_ok=True); tasks = S36.tasks(6)
    for a in ALPHAS:
        f = RAW / f"alpha_{a}.json"
        if f.exists():
            continue
        O, F, Mv, E = [], [], [], []
        for s0 in range(0, len(tasks), 50):
            TK = tasks[s0:s0 + 50]
            Y = np.array([[(fn >> x) & 1 for x in range(K)] for fn, _ in TK for _ in range(SEEDS)], float)
            C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
            o, ft, mv, e = train(Y, C, a, 13_800 + s0); O.append(o); F.append(ft); Mv.append(mv); E.append(e)
            print("alpha", a, s0, "fit", float(ft.mean()), "move", float(np.median(mv)), flush=True)
        f.write_text(json.dumps({"out": np.concatenate(O).astype(int).tolist(), "fit": np.concatenate(F).tolist(),
                                 "move": np.concatenate(Mv).tolist(), "entk": np.concatenate(E).astype(int).tolist()}))


def analyse():
    tasks = S36.tasks(6); occ = json.loads((S36.RAW / "occam_n6.json").read_text()); MS = S132.MSEEDS
    Mo_ = json.loads(MOD.read_text()); mo = np.array(Mo_["out"], bool); mf = np.array(Mo_["fit"], bool)
    res = {"alphas": {}}
    for a in ALPHAS:
        D = json.loads((RAW / f"alpha_{a}.json").read_text())
        out = np.array(D["out"], bool); fit = np.array(D["fit"], bool); ent = np.array(D["entk"], bool); mv = np.array(D["move"])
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
            rows.append({"model": float((N == (Mm.mean(0) > 0.5)).mean()), "entk": float((N == ent[idx][:, held]).mean()),
                         "ceiling": float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)]))})
        r = {k: float(np.mean([x[k] for x in rows])) for k in ("model", "entk", "ceiling")}
        r.update({"n_tasks": len(rows), "fit": float(fit.mean()), "move": float(np.median(mv)), "over_ceiling": r["model"] / r["ceiling"]})
        res["alphas"][str(a)] = r
    A1, A30 = res["alphas"]["1"], res["alphas"]["30"]; v = {}
    ratio = A30["move"] / A1["move"]; res["move_ratio"] = ratio
    v["H138.1"] = "HELD" if ratio <= 0.2 else "BROKEN" if ratio >= 0.5 else "NEITHER"
    if v["H138.1"] != "HELD":
        v["H138.2"] = v["H138.3"] = "NO VERDICT"
    else:
        v["H138.2"] = "HELD" if A1["over_ceiling"] >= 0.98 and A30["over_ceiling"] <= 0.95 else "BROKEN" if A30["over_ceiling"] >= 0.98 else "NEITHER"
        dd = A30["entk"] - A30["model"]
        v["H138.3"] = "HELD" if dd >= 0.02 else "BROKEN" if dd <= 0 else "NEITHER"
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
