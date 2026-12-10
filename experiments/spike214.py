"""Spike 214 (pre-registered in SPIKE_214_REPORT.md): laziness (alpha) shifts the selection law from cost to kernel.

  python -m experiments.spike214 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike139 as S139
from experiments import spike210 as S210

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike214_raw"
OUT = ROOT / "experiments" / "results" / "spike214.json"
n, K, M, SEEDS, STEPS, LR = 4, 16, 32, 10, 4000, 0.3
ALPHAS = (1, 3, 10, 30)
XS = S139.XS


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -60, 60)))


def fwd(p):
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; h = np.tanh(pre)
    return h, 1 - h * h, np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]


def train(Y, C, alpha, seed):
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = fwd(p); lr = LR / alpha ** 2
    for _ in range(STEPS):
        h, d, g = fwd(p)
        dz = alpha * (sig(alpha * (g - g0)) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - lr * gr[k]
    _, _, g = fwd(p); out = alpha * (g - g0) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True); D = json.loads((S139.RAW / "runs.json").read_text()); T = D["tasks"]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    for a in ALPHAS:
        fp = RAW / f"alpha_{a}.json"
        if fp.exists():
            continue
        out, fit = train(Y, C, a, 21_400 + a)
        fp.write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()})); print("alpha", a, "fit", float(fit.mean()), flush=True)


def rows_for(a):
    base = json.loads((S210.RAW / "rows.json").read_text()); A = json.loads((RAW / f"alpha_{a}.json").read_text())
    for r in base:
        i = r["task"]; idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cnt = np.zeros(len(r["comps"]))
        for j in range(SEEDS):
            g = A["nets"][i * SEEDS + j]
            if A["fit"][i * SEEDS + j] and g in idx:
                cnt[idx[g]] += 1
        r["nets"] = cnt.tolist()
    return base


def analyse():
    res = {"alphas": {}}; shares = []; gains = []
    allc = [c for r in json.loads((S210.RAW / "rows.json").read_text()) for c in r["comps"]]
    sdC = float(np.std([c["C"] for c in allc])); sdK = float(np.std([c["K"] for c in allc]))
    for a in ALPHAS:
        rows = rows_for(a); ll = {m: S210.heldout(rows, m)[0] for m in ("M2", "M4")}
        rows_k = [dict(r) for r in rows]; S210.FEATS["MK"] = lambda c, m: [-float(c["K"])]
        ll["MK"] = S210.heldout(rows_k, "MK")[0]
        b, k = loglin.fit(S210.groups(rows, "M4", "nets"), 2)[0]
        share = max(k, 0) * sdK / (max(b, 0) * sdC + max(k, 0) * sdK + 1e-12)
        gain = ll["M4"] - max(ll["M2"], ll["MK"])
        res["alphas"][str(a)] = {"beta": float(b), "kappa": float(k), "kernel_share": float(share), "ll": ll, "gain_two_term": float(gain),
                                 "n_runs": float(sum(sum(r["nets"]) for r in rows))}
        shares.append(share); gains.append(gain)
    from scipy.stats import spearmanr
    rho = float(spearmanr(ALPHAS, shares).correlation) if np.std(shares) > 0 else 0.0
    b1 = res["alphas"]["1"]["beta"]; s30 = res["alphas"]["30"]["kernel_share"]
    res.update({"rho_alpha_kernel_share": rho})
    res["verdicts"] = {"H214.1": "HELD" if rho >= 0.8 else ("BROKEN" if rho <= 0 else "NEITHER"),
                       "H214.2": "HELD" if min(gains) >= 0.02 else ("BROKEN" if sum(g <= 0 for g in gains) >= 2 else "NEITHER"),
                       "H214.3": "HELD" if (b1 >= 1 and s30 >= 0.5) else ("BROKEN" if (b1 < 1 and s30 < 0.5) else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
