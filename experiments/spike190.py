"""Spike 190 (pre-registered in SPIKE_190_REPORT.md): two-phase timing at width 8 in Spike 177's four cells.

  python -m experiments.spike190 nets | analyse
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike177 as S177

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike190_raw"
OUT = ROOT / "experiments" / "results" / "spike190.json"
M = 8


def nets():
    RAW.mkdir(parents=True, exist_ok=True)
    for n, a in S177.CELLS:
        f = RAW / f"nets_n{n}_{a}.json"
        if f.exists():
            continue
        TK, _ = S177.cell_tasks(n); K = 1 << n; XS = (2 * S36.pts(n) - 1).astype(np.float64); SE = S177.SEEDS
        Y = np.array([[(fn >> x) & 1 for x in range(K)] for fn, _ in TK for _ in range(SE)], float)
        C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SE)], float)
        B = len(Y); rng = np.random.default_rng(19_000 + 10 * n + (a == "relu")); lr = 0.03 * math.sqrt(8 / M); osc = 0.5 * math.sqrt(8 / M)
        p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, osc, (B, M)), "b2": np.zeros(B)}
        mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; snaps = {}
        for t in range(3001):
            h, d = S177.act(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :], a); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
            if t in S177.SNAPS:
                snaps[t] = z.copy()
            if t == 3000:
                break
            dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
            g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
            dh = dz[:, :, None] * p["W2"][:, None, :] * d; g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1); s = t + 1
            for k in p:
                mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
                p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** s)) / (np.sqrt(ve[k] / (1 - 0.999 ** s)) + 1e-8) - lr * 0.03 * p[k]
        fit = (((snaps[3000] >= 0) == Y.astype(bool)) | (C == 0)).all(1)
        f.write_text(json.dumps({"fit": fit.tolist(), "snaps": {str(t): np.round(v, 4).tolist() for t, v in snaps.items()}})); print("nets", n, a, float(fit.mean()), flush=True)


def analyse():
    res = {"cells": {}}
    for n, a in S177.CELLS:
        TK, occ = S177.cell_tasks(n); K = 1 << n; ok = S177.occam_kernel(n, a, TK, occ); D = json.loads((RAW / f"nets_n{n}_{a}.json").read_text())
        fit = np.array(D["fit"]); Z = {int(t): np.array(v) for t, v in D["snaps"].items()}; S = {t: [0, 0] for t in S177.SNAPS if t > 0}
        for i, ((f, c), (kp, op)) in enumerate(zip(TK, ok)):
            held = np.array([not (c >> x) & 1 for x in range(K)]); conf = held & (op != kp)
            for j in range(S177.SEEDS):
                k = i * S177.SEEDS + j
                if fit[k]:
                    for t in S:
                        delta = Z[t][k] - Z[0][k]; S[t][0] += int(conf.sum()); S[t][1] += int((conf & ((delta > 0) == op)).sum())
        St = {t: v[1] / max(v[0], 1) for t, v in S.items()}
        res["cells"][f"n{n}_{a}"] = {"fit": float(fit.mean()), "S": St, "two_phase": bool(St[1] <= 0.45 and St[3000] - St[1] >= 0.15)}
    tp = sum(c["two_phase"] for c in res["cells"].values())
    res["verdicts"] = {"H190.1": "HELD" if tp >= 3 else "BROKEN" if tp <= 1 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"nets": nets, "analyse": analyse}[sys.argv[1]]()
