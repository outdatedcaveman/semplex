"""Spike 177 (pre-registered in SPIKE_177_REPORT.md): prospective flow-law prediction of the Occam-sides fraction; two-phase S(t).

  python -m experiments.spike177 predict | nets | analyse
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
from scipy.stats import pearsonr

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike177_raw"
OUT = ROOT / "experiments" / "results" / "spike177.json"
CELLS = ((5, "tanh"), (5, "relu"), (6, "tanh"), (6, "relu"))
M, NT, SEEDS, MS, SNAPS = 16, 100, 10, 5, (0, 1, 10, 100, 1000, 3000)


def cell_tasks(n):
    occ = json.loads((S36.RAW / f"occam_n{n}.json").read_text()); T = S36.tasks(n)
    idx = [i for i in range(len(T)) if occ[i]["cost"] is not None][:NT]
    return [T[i] for i in idx], [occ[i] for i in idx]


def act(z, a):
    if a == "tanh":
        h = np.tanh(z); return h, 1 - h * h
    return np.maximum(z, 0), (z > 0).astype(float)


def readout(H, Y, C, iters=25, lam=1e-3):
    B, K = H.shape[:2]; F = np.concatenate([H, np.ones((B, K, 1))], 2); w = np.zeros((B, F.shape[2]))
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        g = np.einsum("bx,bxf->bf", (p - Y) * C, F) + lam * w
        Hs = np.einsum("bx,bxf,bxg->bfg", p * (1 - p) * C, F, F) + lam * np.eye(F.shape[2])
        w = w - np.linalg.solve(Hs, g[..., None])[..., 0]
    return w, F


def flow(n, a, TK, seed, steps=300, eta=0.05, refit=10):
    K = 1 << n; XT = np.c_[(2 * S36.pts(n) - 1).astype(float), np.ones(K)]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(MS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(MS)], float)
    B = len(Y); rng = np.random.default_rng(seed)
    W = np.concatenate([rng.normal(0, 0.5, (B, M, n)), rng.normal(0, 0.5, (B, M, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    for t in range(steps):
        H, D = act(np.einsum("bhn,xn->bxh", W, XT), a)
        if t % refit == 0:
            w, F = readout(H, Y, C); A = w[:, :M]
        F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        lc = np.sign(A)[:, :, None] * np.einsum("bx,bxh,xn->bhn", (Y - p) * C, D, XT)
        W = W + eta * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    H, _ = act(np.einsum("bhn,xn->bxh", W, XT), a); w, F = readout(H, Y, C)
    return np.einsum("bxf,bf->bx", F, w) >= 0


def occam_kernel(n, a, TK, occ):
    Th = S36.ntk(n, a); K = 1 << n; out = []
    for (f, c), o in zip(TK, occ):
        kp = S36.kpred(Th, n, f, c); pm = np.array(o["preds"], float).mean(0)
        out.append((kp, np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))))
    return out


def sides(pred_out, kp, op, held):
    d = held & (pred_out != kp)
    return int(d.sum()), int((d & (op == pred_out)).sum())


def predict():
    RAW.mkdir(parents=True, exist_ok=True); res = {}
    for n, a in CELLS:
        TK, occ = cell_tasks(n); K = 1 << n; fo = flow(n, a, TK, 17_750 + 10 * n + (a == "relu")); ok = occam_kernel(n, a, TK, occ); per = []
        tot = num = 0
        for i, ((f, c), (kp, op)) in enumerate(zip(TK, ok)):
            held = np.array([not (c >> x) & 1 for x in range(K)]); maj = fo[i * MS:(i + 1) * MS].mean(0) > 0.5
            d, s = sides(maj, kp, op, held); per.append([d, s]); tot += d; num += s
        res[f"n{n}_{a}"] = {"predicted_fraction": num / max(tot, 1), "n_disagree": tot, "per_task": per}
        print(n, a, res[f"n{n}_{a}"]["predicted_fraction"], tot, flush=True)
    (RAW / "predictions.json").write_text(json.dumps(res))


def nets():
    for n, a in CELLS:
        f = RAW / f"nets_n{n}_{a}.json"
        if f.exists():
            continue
        TK, _ = cell_tasks(n); K = 1 << n; XS = (2 * S36.pts(n) - 1).astype(np.float64)
        Y = np.array([[(fn >> x) & 1 for x in range(K)] for fn, _ in TK for _ in range(SEEDS)], float)
        C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
        B = len(Y); rng = np.random.default_rng(17_700 + 10 * n + (a == "relu")); lr = 0.03 * math.sqrt(8 / M); osc = 0.5 * math.sqrt(8 / M)
        p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, osc, (B, M)), "b2": np.zeros(B)}
        mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; snaps = {}
        def fwd():
            h, d = act(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :], a)
            return h, d, np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        for t in range(0, 3001):
            h, d, z = fwd()
            if t in SNAPS:
                snaps[t] = z.copy()
            if t == 3000:
                break
            dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
            g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
            dh = dz[:, :, None] * p["W2"][:, None, :] * d; g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
            s = t + 1
            for k in p:
                mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
                p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** s)) / (np.sqrt(ve[k] / (1 - 0.999 ** s)) + 1e-8) - lr * 0.03 * p[k]
        fit = (((snaps[3000] >= 0) == Y.astype(bool)) | (C == 0)).all(1)
        f.write_text(json.dumps({"fit": fit.tolist(), "snaps": {str(t): np.round(v, 4).tolist() for t, v in snaps.items()}}))
        print("nets", n, a, float(fit.mean()), flush=True)


def analyse():
    P = json.loads((RAW / "predictions.json").read_text()); res = {"cells": {}}; pp, aa = [], []
    for n, a in CELLS:
        TK, occ = cell_tasks(n); K = 1 << n; ok = occam_kernel(n, a, TK, occ); D = json.loads((RAW / f"nets_n{n}_{a}.json").read_text())
        fit = np.array(D["fit"]); Z = {int(t): np.array(v) for t, v in D["snaps"].items()}; out = Z[3000] >= 0
        tot = num = 0; S = {t: [0, 0] for t in SNAPS if t > 0}
        for i, ((f, c), (kp, op)) in enumerate(zip(TK, ok)):
            held = np.array([not (c >> x) & 1 for x in range(K)]); dt = st = 0
            for j in range(SEEDS):
                k = i * SEEDS + j
                if not fit[k]:
                    continue
                d, s = sides(out[k], kp, op, held); dt += d; st += s
                conf = held & (op != kp)
                for t in S:
                    delta = Z[t][k] - Z[0][k]; S[t][0] += int(conf.sum()); S[t][1] += int((conf & ((delta > 0) == op)).sum())
            tot += dt; num += st
            pd, ps = P[f"n{n}_{a}"]["per_task"][i]
            if pd >= 3 and dt >= 3:
                pp.append(ps / pd); aa.append(st / dt)
        St = {t: v[1] / max(v[0], 1) for t, v in S.items()}
        act_frac = num / max(tot, 1); pred = P[f"n{n}_{a}"]["predicted_fraction"]
        res["cells"][f"n{n}_{a}"] = {"predicted": pred, "actual": act_frac, "abs_err": abs(pred - act_frac), "fit": float(fit.mean()),
                                     "S": St, "two_phase": bool(St[1] <= 0.45 and St[3000] - St[1] >= 0.15)}
    C = res["cells"]; errs = [c["abs_err"] for c in C.values()]; r = float(pearsonr(pp, aa)[0]); res["per_task_r"] = r; res["n_tasks_r"] = len(pp)
    tp = sum(c["two_phase"] for c in C.values())
    res["verdicts"] = {"H177.1": "HELD" if sum(e <= 0.03 for e in errs) >= 3 else "BROKEN" if sum(e >= 0.10 for e in errs) >= 2 else "NEITHER",
                       "H177.2": "HELD" if r >= 0.6 else "BROKEN" if r <= 0.2 else "NEITHER",
                       "H177.3": "HELD" if tp >= 3 else "BROKEN" if tp <= 1 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"predict": predict, "nets": nets, "analyse": analyse}[sys.argv[1]]()
