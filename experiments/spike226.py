"""Spike 226 (pre-registered in SPIKE_226_REPORT.md): does law overlap predict cross-architecture Plato's Key transfer?

  python -m experiments.spike226 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike108 as S108
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike226_raw"
OUT = ROOT / "experiments" / "results" / "spike226.json"
n, K, SEEDS = 4, 16, 4
B_T, B_R = 3.2557, 3.617


def train(TK, act, M, seed):
    XS = (2 * S36.pts(n) - 1).astype(np.float64)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(seed); sc = np.sqrt(8 / M)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5 * sc, (B, M)), "b2": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; lr = 0.03 * sc
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, act); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    H = S36.phi(pre, act)[0]
    out = (np.einsum("bxh,bh->bx", H, p["W2"]) + p["b2"][:, None]) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    return {"H": H, "W2": p["W2"], "b2": p["b2"], "out": out, "fit": fit}


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]; TK = [(f, c) for f, c, _ in T]
    nets = {"tanh": train(TK, "tanh", 8, 22_600), "relu": train(TK, "relu", 32, 22_601)}
    print("fit", {k: float(v["fit"].mean()) for k, v in nets.items()}, flush=True)
    rows = []
    for i, (f, c) in enumerate(TK):
        seen = np.array([(c >> x) & 1 for x in range(K)], bool); held = ~seen; hits = 0; tot = 0
        for da, ra in (("tanh", "relu"), ("relu", "tanh")):
            for a in range(SEEDS):
                for b in range(SEEDS):
                    A, Bn = i * SEEDS + a, i * SEEDS + b
                    if not (nets[da]["fit"][A] and nets[ra]["fit"][Bn]):
                        continue
                    Xa, Xb = nets[da]["H"][A], nets[ra]["H"][Bn]
                    f_map = S108.procrustes(Xa[seen], Xb[seen])
                    y = S108.readout(nets[ra], Bn, f_map(Xa)); dis = held & (nets[da]["out"][A] != nets[ra]["out"][Bn])
                    hits += int((y == nets[da]["out"][A])[dis].sum()); tot += int(dis.sum())
        rows.append({"task": i, "hits": hits, "n_dis": tot})
    (RAW / "rows.json").write_text(json.dumps(rows))


def overlap():
    pt = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    pr = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike221_raw" / "pn_relu.json").read_text()).items()}
    out = {}
    for r in json.loads((S210.RAW / "rows.json").read_text()):
        def dist(pn, beta):
            v = [pn.get(c["g"]) for c in r["comps"]]; top = max(x for x in v if x is not None) + 1
            e = -beta * np.array([x if x is not None else top for x in v]); e -= e.max(); p = np.exp(e); return p / p.sum()
        out[r["task"]] = float(np.minimum(dist(pt, B_T), dist(pr, B_R)).sum())
    return out


def analyse():
    from scipy.stats import spearmanr
    rows = [r for r in json.loads((RAW / "rows.json").read_text()) if r["n_dis"] >= 3]; ov = overlap()
    x = np.array([ov[r["task"]] for r in rows]); y = np.array([r["hits"] / r["n_dis"] for r in rows])
    res = {"n_tasks": len(rows)}
    if len(rows) >= 30:
        rho = float(spearmanr(x, y).correlation); q1, q2 = np.quantile(x, [1 / 3, 2 / 3])
        gap = float(y[x >= q2].mean() - y[x <= q1].mean())
        res.update({"rho": rho, "tercile_gap": gap, "mean_transfer": float(y.mean()), "ov_range": [float(x.min()), float(x.max())]})
        res["verdicts"] = {"H226.1": "HELD" if round(rho, 6) >= 0.30 else ("BROKEN" if rho <= 0 else "NEITHER"),
                           "H226.2": "HELD" if round(gap, 6) >= 0.10 else ("BROKEN" if gap <= 0 else "NEITHER")}
    else:
        res["verdicts"] = {"H226.1": "NO VERDICT", "H226.2": "NO VERDICT"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
