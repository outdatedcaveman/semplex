"""Spike 134 (pre-registered in SPIKE_134_REPORT.md): prospective test of the reduced mechanism (P255, P256) at n = 8
(Spike 50's n8_s64 tasks, 64 of 256 inputs seen, saved trained nets and graded circuit consensus).

  python -m experiments.spike134 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike50 as S50

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike134_raw"
OUT = ROOT / "experiments" / "results" / "spike134.json"
n, K, M, MSEEDS, STEPS, ETA, REFIT = 8, 256, 8, 5, 300, 0.05, 10
XS = (2 * S36.pts(n) - 1).astype(np.float64); XT = np.concatenate([XS, np.ones((K, 1))], 1)


def readout(H, Y, C, iters=25, lam=1e-3):
    B = H.shape[0]; F = np.concatenate([H, np.ones((B, K, 1))], 2); w = np.zeros((B, F.shape[2]))
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        g = np.einsum("bx,bxf->bf", (p - Y) * C, F) + lam * w
        Hs = np.einsum("bx,bxf,bxg->bfg", p * (1 - p) * C, F, F) + lam * np.eye(F.shape[2])
        w = w - np.linalg.solve(Hs, g[..., None])[..., 0]
    return w, F


def run_model(Y, C, seed):
    B = len(Y); rng = np.random.default_rng(seed)
    W = np.concatenate([rng.normal(0, 0.5, (B, M, n)), rng.normal(0, 0.5, (B, M, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    for t in range(STEPS):
        H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); D = 1 - H * H
        if t % REFIT == 0:
            w, F = readout(H, Y, C); a = w[:, :M]
        F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        lc = np.sign(a)[:, :, None] * np.einsum("bx,bxh,xn->bhn", (Y - p) * C, D, XT)
        W = W + ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); w, F = readout(H, Y, C)
    out = np.einsum("bxf,bf->bx", F, w) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK = S50.tasks("n8_s64"); occ = json.loads((S50.RAW / "occam_n8_s64.json").read_text())
    D = np.load(S50.RAW / "nets_n8_s64.npz"); out = np.unpackbits(D["out"], axis=1)[:, :K].astype(bool); fit = D["fit"]; S = S50.SEEDS
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(MSEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(MSEEDS)], float)
    mo, mf = run_model(Y, C, 13_400)
    Th = S36.ntk(n, "tanh"); rows = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        if o.get("cost") is None or o.get("samples", 0) == 0:
            continue
        held = np.array([not (c >> x) & 1 for x in range(K)])
        idx = [i * S + j for j in range(S) if fit[i * S + j]]
        Mo = [mo[i * MSEEDS + j] for j in range(MSEEDS) if mf[i * MSEEDS + j]]
        if len(idx) < 6 or not Mo:
            continue
        N = out[idx][:, held]; kp = S36.kpred(Th, n, f, c)[held]; p = np.array(o["p"])[held]
        gp = np.where(p > 0.5, True, np.where(p < 0.5, False, kp))
        ceil = float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)]))
        rows.append({"task": i, "model": float((N == (np.array(Mo)[:, held].mean(0) > 0.5)).mean()), "graded": float((N == gp).mean()),
                     "kernel": float((N == kp).mean()), "ceiling": ceil, "model_fitshare": len(Mo) / MSEEDS})
    (RAW / "rows.json").write_text(json.dumps(rows)); print("rows", len(rows), "model fit", float(mf.mean()))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); m = lambda k: float(np.mean([r[k] for r in R]))
    res = {"n_tasks": len(R), **{k: m(k) for k in ("model", "graded", "kernel", "ceiling", "model_fitshare")}}
    res["model_over_ceiling"] = res["model"] / res["ceiling"]
    res["verdicts"] = {"H134.1": "HELD" if res["model_over_ceiling"] >= 0.98 else "BROKEN" if res["model_over_ceiling"] <= 0.93 else "NEITHER",
                       "H134.2": "HELD" if res["model"] - res["graded"] >= 0 else "BROKEN" if res["model"] - res["graded"] <= -0.03 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
