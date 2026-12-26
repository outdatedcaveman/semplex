"""Spike 124 (pre-registered in SPIKE_124_REPORT.md): why does the early first-layer update favour the minimum
circuit? One giant gradient step (Ba et al. 2022) and its local-Chow structure.

  python -m experiments.spike124 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike103 as S103

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike124_raw"
OUT = ROOT / "experiments" / "results" / "spike124.json"
n, K, M, SEEDS = 6, 64, 8, 10
RHOS = (0.5, 1.0, 2.0, 4.0)
P01 = S36.pts(n); XS = (2 * P01 - 1).astype(np.float64); XT = np.concatenate([XS, np.ones((K, 1))], 1)


def labels(TK):
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
    return Y, C


def init(B, seed):
    rng = np.random.default_rng(seed)
    return {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}


def train(p, Y, C, steps=3000, first_layer=True, track=None):
    p = {k: v.copy() for k, v in p.items()}; mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; lr = 0.03
    for t in range(1, steps + 1):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h = np.tanh(pre); d = 1 - h * h; z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            if not first_layer and k in ("W1", "b1"):
                continue
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
        if track is not None and t == track:
            snap = {k: v.copy() for k, v in p.items()}
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    out = (np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    return (out, fit, snap) if track is not None else (out, fit)


def first_grad(p, Y, C):
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    h = np.tanh(pre); d = 1 - h * h; z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
    dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
    dh = dz[:, :, None] * p["W2"][:, None, :] * d
    return np.einsum("bxh,xn->bhn", dh, XS), dh.sum(1), d


def giant_step(p, Y, C, rho):
    gW, gb, _ = first_grad(p, Y, C)
    G = np.concatenate([gW, gb[:, :, None]], 2); W = np.concatenate([p["W1"], p["b1"][:, :, None]], 2)
    scale = rho * np.linalg.norm(W, axis=(1, 2)) / np.maximum(np.linalg.norm(G, axis=(1, 2)), 1e-12)
    Wn = W - scale[:, None, None] * G
    q = {k: v.copy() for k, v in p.items()}; q["W1"], q["b1"] = Wn[:, :, :n], Wn[:, :, n]
    return q


def local_chow(p, Y, C):
    """sign(W2_j) * sum_seen (y - 1/2) sigma'(pre_j(x)) [x; 1]: the init gradient's label-driven part."""
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; d = 1 - np.tanh(pre) ** 2
    w = (Y - 0.5) * C
    return np.sign(p["W2"])[:, :, None] * np.einsum("bx,bxh,xn->bhn", w, d, XT)


def global_chow_features(p, Y, C):
    """Every unit's weight vector replaced by +-|w_j| * the global Chow direction of the seen labels; biases kept."""
    c = np.einsum("bx,xn->bn", (Y - 0.5) * C, XS); c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-12)
    q = {k: v.copy() for k, v in p.items()}
    s = np.sign(np.einsum("bhn,bn->bh", p["W1"], c)); s[s == 0] = 1
    q["W1"] = (s * np.linalg.norm(p["W1"], axis=2))[:, :, None] * c[:, None, :]
    return q


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK = S103.tasks(); occ = json.loads((S36.RAW / "occam_n6.json").read_text()); occ = [o for o in occ if o["cost"] == 3][:len(TK)]
    Y, C = labels(TK); p0 = init(len(Y), 12_400)
    full_out, full_fit, snap30 = train(p0, Y, C, track=30)
    arms = {"full": (full_out, full_fit)}
    for rho in RHOS:
        arms[f"giant_{rho}"] = train(giant_step(p0, Y, C, rho), Y, C, first_layer=False)
    q = giant_step(p0, Y, C, 1.0); q2 = giant_step(q, Y, C, 1.0)
    arms["two_giant_1.0"] = train(q2, Y, C, first_layer=False)
    arms["global_chow"] = train(global_chow_features(p0, Y, C), Y, C, first_layer=False)
    # direction test: actual cumulative first-layer change over steps 0-30 vs local Chow at init
    lc = local_chow(p0, Y, C)
    dW = np.concatenate([snap30["W1"] - p0["W1"], (snap30["b1"] - p0["b1"])[:, :, None]], 2)
    cosu = (dW * lc).sum(2) / np.maximum(np.linalg.norm(dW, axis=2) * np.linalg.norm(lc, axis=2), 1e-12)
    Th = S36.ntk(n, "tanh"); res_rows = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        held = np.array([not (c >> x) & 1 for x in range(K)])
        kp = S36.kpred(Th, n, f, c)[held]; pm = np.array(o["preds"], float).mean(0)[held]
        op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        for j in range(SEEDS):
            b = i * SEEDS + j; r = {"task": i, "seed": j, "cos_units": cosu[b].tolist()}
            for a, (ou, fi) in arms.items():
                r[a] = {"fit": bool(fi[b]), "occam": float((ou[b][held] == op).mean()), "kernel": float((ou[b][held] == kp).mean())}
            res_rows.append(r)
    (RAW / "rows.json").write_text(json.dumps(res_rows)); print("rows", len(res_rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text())
    arms = [k for k in R[0] if isinstance(R[0][k], dict)]
    pull = lambda a: float(np.mean([r[a]["occam"] - r[a]["kernel"] for r in R]))
    fitr = lambda a: float(np.mean([r[a]["fit"] for r in R]))
    res = {"n_nets": len(R), "arms": {a: {"fit_rate": fitr(a), "pull_all_nets": pull(a), "occam": float(np.mean([r[a]["occam"] for r in R]))} for a in arms}}
    full = res["arms"]["full"]["pull_all_nets"]
    giants = {a: v for a, v in res["arms"].items() if a.startswith("giant_")}
    chosen = max(giants, key=lambda a: (giants[a]["fit_rate"], -float(a.split("_")[1])))       # pre-registered: best seen-fit, ties -> smallest rho
    rec1 = giants[chosen]["pull_all_nets"] / full; rec2 = res["arms"]["two_giant_1.0"]["pull_all_nets"] / full
    recg = res["arms"]["global_chow"]["pull_all_nets"] / full
    cos = float(np.median([c for r in R for c in r["cos_units"]]))
    res.update({"chosen_rho": chosen, "recovery_one_giant": rec1, "recovery_two_giant": rec2, "recovery_global_chow": recg, "median_cos_dW30_localchow": cos})
    tri = lambda v, hi, lo: "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    res["verdicts"] = {"H124.1": tri(rec1, 0.5, 0.2), "H124.2": tri(cos, 0.7, 0.4), "H124.3": tri(max(rec1, rec2) - recg, 0.2, 0.0)}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
