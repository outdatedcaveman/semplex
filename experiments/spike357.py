"""Spike 357 (pre-registered in SPIKE_357_REPORT.md): where in the dynamics does the feature-learning razor come from:
training length, and the optimiser (Adam vs plain GD)?

Spike 139's recipe (tanh, width 8, uncentred, out scale 0.5, Spike 139's 200 tasks, 10 seeds) with weight decay 0:
  Adam lr 0.03 for 100, 300, 1000, 3000 steps (the 3000-step cell replicates Spike 356's wd = 0 cell on new seeds);
  plain full-batch GD lr 1.0 for 3000 and 10000 steps.
Fit the TV law with Spike 352's width-8 prior and read the extra razor theta_nv (spike354's functions, unchanged).
  python -m experiments.spike357 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36, spike139 as S139, spike354 as S354

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike357_raw"
OUT = ROOT / "experiments" / "results" / "spike357.json"
n, K, SEEDS, M = 4, 16, 10, 8
CELLS = [("adam", 100), ("adam", 300), ("adam", 1000), ("adam", 3000), ("gd", 3000), ("gd", 10000)]


def train(TK, opt, steps, seed, out_scale=0.5):
    XS = (2 * S36.pts(n) - 1).astype(np.float32)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], dtype=np.float32)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], dtype=np.float32)
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, M)).astype(np.float32),
         "W2": rng.normal(0, out_scale, (B, M)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(x) for k, x in p.items()}
    for t in range(1, steps + 1):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, "tanh"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            if opt == "adam":
                mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
                p[k] = p[k] - 0.03 * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8)
            else:
                p[k] = p[k] - 1.0 * g[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    out = (np.einsum("bxh,bh->bx", S36.phi(pre, "tanh")[0], p["W2"]) + p["b2"][:, None]) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    TK = [(f, c) for f, c, _ in T]
    for opt, st in CELLS:
        fp = RAW / f"{opt}_{st}.json"
        if not fp.exists():
            out, fit = train(TK, opt, st, 35_700 + st + (opt == "gd"))
            fp.write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()})); print(opt, st, "fit", float(fit.mean()), flush=True)


def analyse():
    from cerp import loglin
    res = {"cells": {}}
    for opt, st in CELLS:
        rows = S354.rows_for(8); A = json.loads((RAW / f"{opt}_{st}.json").read_text())
        for r in rows:
            idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cn = np.zeros(len(r["comps"]))
            for j in range(SEEDS):
                g = A["nets"][r["task"] * SEEDS + j]
                if A["fit"][r["task"] * SEEDS + j] and g in idx:
                    cn[idx[g]] += 1
            r["nets"] = cn.tolist()
        th = loglin.fit(S354.groups(rows, "TV"), 4)[0]
        res["cells"][f"{opt}_{st}"] = {"T": float(th[0]), "beta_extra": float(th[1]), "kappa_extra": float(th[2]),
                                       "theta_nv_extra": float(th[3]), "fit_rate": float(np.mean(A["fit"])),
                                       "n_runs": float(sum(sum(r["nets"]) for r in rows))}
    c = res["cells"]; ad = [c[f"adam_{s}"]["theta_nv_extra"] for s in (100, 300, 1000, 3000)]
    from scipy.stats import spearmanr
    rho = float(spearmanr([100, 300, 1000, 3000], ad).correlation)
    gd = c["gd_3000"]["theta_nv_extra"]; ref = c["adam_3000"]["theta_nv_extra"]
    res.update(rho_steps_theta=rho)
    res["verdicts"] = {"H357.1": "HELD" if rho >= 0.8 else ("BROKEN" if rho <= 0 else "NEITHER"),
                       "H357.2": "HELD" if gd >= 1.5 else ("BROKEN" if gd <= 0.5 else "NEITHER"),
                       "H357.3": "HELD" if abs(ref - 2.29) <= 0.6 else "BROKEN"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
