"""Spike 107 (pre-registered in SPIKE_107_REPORT.md): does the Fisher razor (Sun & Nielsen, arXiv:1905.11027) of a
trained net predict which seeds land on the minimum circuit?

  python -m experiments.spike107 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import rankdata, spearmanr

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike107_raw"
OUT = ROOT / "experiments" / "results" / "spike107.json"
n, K, M, SEEDS, N_TASKS, SIGMA = 6, 64, 8, 10, 150, 0.25
P01 = S36.pts(n)


def tasks():
    occ = json.loads((S36.RAW / "occam_n6.json").read_text())
    keep = [o for o in occ if o["cost"] == 3][:N_TASKS]
    return [(o["f"], o["care"]) for o in keep], keep


def train(TK, seed):
    XS = (2 * P01 - 1).astype(np.float64)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; lr = 0.03
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h = np.tanh(pre); d = 1 - h * h; z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; h = np.tanh(pre); d = 1 - h * h
    z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]; pr = 1 / (1 + np.exp(-np.clip(z, -60, 60)))
    out = z >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    # per-example parameter gradient of the logit: [dW1 (M*n), db1 (M), dW2 (M), db2 (1)]
    gW1 = (p["W2"][:, None, :, None] * d[:, :, :, None] * XS[None, :, None, :]).reshape(B, K, M * n)
    gb1 = p["W2"][:, None, :] * d
    G = np.concatenate([gW1, gb1, h, np.ones((B, K, 1))], axis=2)          # (B, K, D)
    razor, rank, razor_ntk = np.zeros(B), np.zeros(B, int), np.zeros(B)
    for b in range(B):
        cm = C[b] > 0; N = int(cm.sum()); w = pr[b, cm] * (1 - pr[b, cm])
        Gs = G[b, cm]; J = (Gs * w[:, None]).T @ Gs / N
        lam = np.clip(np.linalg.eigvalsh(J), 0, None)
        razor[b] = 0.5 * np.sum(np.log(SIGMA * N * lam + 1)); rank[b] = int((lam > 1e-6 * lam.max()).sum())
        lam_n = np.clip(np.linalg.eigvalsh(0.25 * Gs.T @ Gs / N), 0, None)      # exploratory: confidence-free weight 1/4
        razor_ntk[b] = 0.5 * np.sum(np.log(SIGMA * N * lam_n + 1))
    return out, fit, razor, rank, razor_ntk


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK, _ = tasks()
    out, fit, razor, rank, razor_ntk = train(TK, 10_700)
    (RAW / "nets.json").write_text(json.dumps({"out": out.astype(int).tolist(), "fit": fit.tolist(), "razor": razor.tolist(), "rank": rank.tolist(), "razor_ntk": razor_ntk.tolist()}))
    print("fit", float(fit.mean()), "razor median", float(np.median(razor[fit])))


def analyse():
    TK, occ = tasks(); D = json.loads((RAW / "nets.json").read_text())
    out = np.array(D["out"], bool); fit = np.array(D["fit"], bool); razor = np.array(D["razor"])
    Th = S36.ntk(n, "tanh"); rhos = []; pooled_r, pooled_a = [], []; rk_k = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        h = np.array([not (c >> x) & 1 for x in range(K)]); kp = S36.kpred(Th, n, f, c)[h]
        pm = np.array(o["preds"], float).mean(0)[h]; op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        idx = [i * SEEDS + j for j in range(SEEDS) if fit[i * SEEDS + j]]
        if len(idx) < 5:
            continue
        ag = np.array([(out[b][h] == op).mean() for b in idx]); rz = razor[idx]
        ak = np.array([(out[b][h] == kp).mean() for b in idx])
        if np.ptp(ag) > 0:
            rhos.append(float(spearmanr(rz, ag)[0]))
            rk_k.append(float(spearmanr(rz, ak)[0]) if np.ptp(ak) > 0 else np.nan)
        pooled_r += list(rankdata(rz) / len(rz)); pooled_a += list(rankdata(ag) / len(ag))
    rz2 = np.array(D["razor_ntk"]); ex = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        h = np.array([not (c >> x) & 1 for x in range(K)]); kp = S36.kpred(Th, n, f, c)[h]
        pm = np.array(o["preds"], float).mean(0)[h]; op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        idx = [i * SEEDS + j for j in range(SEEDS) if fit[i * SEEDS + j]]
        ag = np.array([(out[b][h] == op).mean() for b in idx]) if idx else np.array([])
        if len(idx) >= 5 and np.ptp(ag) > 0:
            ex.append(float(spearmanr(rz2[idx], ag)[0]))
    med = float(np.median(rhos)); pooled = float(spearmanr(pooled_r, pooled_a)[0])
    tri_low = lambda v, hi, lo: "HELD" if v <= hi else "BROKEN" if v >= lo else "NEITHER"
    res = {"n_tasks_scored": len(rhos), "fit": float(fit.mean()), "median_rho_razor_occam": med,
           "median_rho_razor_kernel": float(np.nanmedian(rk_k)), "pooled_within_task_rho": pooled,
           "share_negative": float(np.mean(np.array(rhos) < 0)), "exploratory_median_rho_razor_ntk_occam": float(np.median(ex)) if ex else None,
           "verdicts": {"H107.1": tri_low(med, -0.2, 0.0), "H107.2": tri_low(pooled, -0.15, 0.0)}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
