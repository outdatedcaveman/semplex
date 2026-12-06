"""Spike 189 (pre-registered in SPIKE_189_REPORT.md): Rosetta units in Boolean nets: scaling, polarisation, function.

  python -m experiments.spike189 run | analyse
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
RAW = ROOT / "experiments" / "results" / "spike189_raw"
OUT = ROOT / "experiments" / "results" / "spike189.json"
N, ACT, NT, WIDTHS = 6, "tanh", 30, (8, 16, 32, 64, 128)


def train(TK, m, seed):
    K = 1 << N; XS = (2 * S36.pts(N) - 1).astype(np.float64); B = len(TK) * 2
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(2)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(2)], float)
    rng = np.random.default_rng(seed); lr = 0.03 * math.sqrt(8 / m); osc = 0.5 * math.sqrt(8 / m)
    p = {"W1": rng.normal(0, 0.5, (B, m, N)), "b1": rng.normal(0, 0.5, (B, m)), "W2": rng.normal(0, osc, (B, m)), "b2": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    for t in range(3000):
        h, d = S177.act(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :], ACT); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d; g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1); s = t + 1
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** s)) / (np.sqrt(ve[k] / (1 - 0.999 ** s)) + 1e-8) - lr * 0.03 * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; h, _ = S177.act(pre, ACT)
    z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
    fit = (((z >= 0) == Y.astype(bool)) | (C == 0)).all(1)
    return pre, h, p["W2"], p["b2"], z, fit, C


def corr(A, B):
    A = A - A.mean(0); B = B - B.mean(0); na = np.linalg.norm(A, axis=0); nb = np.linalg.norm(B, axis=0)
    return (A.T @ B) / np.maximum(np.outer(na, nb), 1e-12)


def run():
    RAW.mkdir(parents=True, exist_ok=True); occ = json.loads((S36.RAW / f"occam_n{N}.json").read_text()); T = S36.tasks(N)
    TK = [T[i] for i in range(len(T)) if occ[i]["cost"] is not None][200:200 + NT]; rows = []; rng = np.random.default_rng(18_900)
    for m in WIDTHS:
        pre, h, W2, b2, z, fit, C = train(TK, m, 18_900 + m)
        for i in range(NT):
            a, b = 2 * i, 2 * i + 1
            if not (fit[a] and fit[b]):
                continue
            Cm = np.abs(corr(h[a], h[b])); Cm = np.nan_to_num(Cm); fa = Cm.argmax(1); fb = Cm.argmax(0)
            ros = [u for u in range(m) if fb[fa[u]] == u and Cm[u, fa[u]] > 0]
            bin_ = (np.abs(np.tanh(pre[a])) )  # binarity: mean |tanh(pre)| (1 = fully saturated)
            binarity = bin_.mean(0); non = [u for u in range(m) if u not in ros]
            held = C[a] == 0; base = z[a] >= 0
            def flips(units):
                zz = z[a] - h[a][:, units] @ W2[a][units]
                return float(((zz >= 0) != base)[held].mean())
            k = min(len(ros), len(non)); abl = None
            if k >= 1:
                abl = {"ros": flips(ros[:k] if len(ros) == k else list(rng.choice(ros, k, replace=False))), "non": flips(list(rng.choice(non, k, replace=False)))}
            rows.append({"m": m, "task": i, "R": len(ros), "bin_ros": float(binarity[ros].mean()) if ros else None,
                         "bin_non": float(binarity[non].mean()) if non else None, "abl": abl})
        print(m, float(fit.mean()), np.mean([r["R"] for r in rows if r["m"] == m]), flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); mR = {m: float(np.mean([r["R"] for r in R if r["m"] == m])) for m in WIDTHS}
    x = np.log(np.array(WIDTHS, float)); y = np.log(np.array([mR[m] for m in WIDTHS])); A = np.c_[np.ones(len(x)), x]
    coef, res_, *_ = np.linalg.lstsq(A, y, rcond=None); alpha = float(coef[1]); r2 = float(1 - ((y - A @ coef) ** 2).sum() / ((y - y.mean()) ** 2).sum())
    gap = {m: float(np.mean([r["bin_ros"] - r["bin_non"] for r in R if r["m"] == m and r["bin_ros"] is not None and r["bin_non"] is not None])) for m in WIDTHS}
    ab = [r["abl"] for r in R if r["m"] == 32 and r["abl"]]; ablg = float(np.mean([a["ros"] - a["non"] for a in ab])) if ab else None
    v = {"H189.1": "HELD" if alpha <= 0.8 and r2 >= 0.9 else ("BROKEN" if alpha >= 1.0 else "NEITHER"),
         "H189.2": "HELD" if all(g >= 0.05 for g in gap.values()) and gap[128] > gap[8] else ("BROKEN" if np.mean(list(gap.values())) <= 0 else "NEITHER"),
         "H189.3": "HELD" if ablg is not None and ablg >= 0.02 else ("BROKEN" if ablg is not None and ablg <= 0 else "NEITHER")}
    out = {"mean_R": mR, "alpha": alpha, "r2": r2, "binarity_gap": gap, "ablation_gap_m32": ablg, "n_rows": len(R), "verdicts": v}
    OUT.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
