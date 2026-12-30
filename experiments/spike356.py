"""Spike 356 (pre-registered in SPIKE_356_REPORT.md): is the feature-learning razor (P537) made by weight decay?

Spike 139's recipe (a verbatim copy of spike36.train with the weight-decay constant as a parameter: tanh, width 8,
uncentred, Adam lr 0.03, output scale 0.5, 3000 steps, 10 seeds per task, Spike 139's 200 tasks), at decoupled weight
decay wd in {0, 0.01, 0.03, 0.1}.  Prior: Spike 352's width-8 initialisation prior (same initialisation).
Fit the TV law (T log P_prior - beta C - kappa K - theta nv) and read the extra razor theta_nv at each wd.
  python -m experiments.spike356 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36, spike139 as S139, spike354 as S354

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike356_raw"
OUT = ROOT / "experiments" / "results" / "spike356.json"
n, K, SEEDS, M = 4, 16, 10, 8
WDS = (0.0, 0.01, 0.03, 0.1)


def train(TK, wd, seed, lr=0.03, out_scale=0.5):
    XS = (2 * S36.pts(n) - 1).astype(np.float32)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], dtype=np.float32)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], dtype=np.float32)
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, M)).astype(np.float32),
         "W2": rng.normal(0, out_scale, (B, M)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(x) for k, x in p.items()}
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, "tanh"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * wd * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    out = (np.einsum("bxh,bh->bx", S36.phi(pre, "tanh")[0], p["W2"]) + p["b2"][:, None]) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    TK = [(f, c) for f, c, _ in T]
    for wd in WDS:
        fp = RAW / f"wd_{wd}.json"
        if not fp.exists():
            out, fit = train(TK, wd, 35_600 + int(1000 * wd))
            fp.write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()})); print("wd", wd, "fit", float(fit.mean()), flush=True)


def analyse():
    from cerp import loglin
    res = {"wd": {}}
    for wd in WDS:
        rows = S354.rows_for(8); A = json.loads((RAW / f"wd_{wd}.json").read_text())
        for r in rows:
            idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cn = np.zeros(len(r["comps"]))
            for j in range(SEEDS):
                g = A["nets"][r["task"] * SEEDS + j]
                if A["fit"][r["task"] * SEEDS + j] and g in idx:
                    cn[idx[g]] += 1
            r["nets"] = cn.tolist()
        th = loglin.fit(S354.groups(rows, "TV"), 4)[0]
        res["wd"][str(wd)] = {"T": float(th[0]), "beta_extra": float(th[1]), "kappa_extra": float(th[2]), "theta_nv_extra": float(th[3]),
                              "gain_TV_over_T": S354.heldout(rows, "TV") - S354.heldout(rows, "T"),
                              "fit_rate": float(np.mean(A["fit"]))}
    th = [res["wd"][str(w)]["theta_nv_extra"] for w in WDS]
    mono = all(th[i + 1] > th[i] for i in range(len(th) - 1))
    res["verdicts"] = {"H356.1": "HELD" if mono else ("BROKEN" if th[-1] <= th[0] else "NEITHER"),
                       "H356.2": "HELD" if th[0] <= 0.5 * th[2] else ("BROKEN" if th[0] >= 0.9 * th[2] else "NEITHER"),
                       "H356.3": "HELD" if abs(res["wd"]["0.03"]["theta_nv_extra"] - 2.94) <= 0.6 else "BROKEN"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
