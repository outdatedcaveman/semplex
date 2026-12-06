"""Spike 160 (pre-registered in SPIKE_160_REPORT.md): which refinement of the path-norm LP closes the gap?

  python -m experiments.spike160 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.optimize import linprog

from experiments import spike36 as S36
from experiments import spike139 as S139
from experiments import spike155 as S155
from experiments import spike159 as S159

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike160_raw"
OUT = ROOT / "experiments" / "results" / "spike160.json"
K, SCALES = 16, (1.0, 2.0, 4.0, 8.0)


def dirs(ndir=4000):
    rng = np.random.default_rng(15_500); U = rng.standard_normal((ndir, 5)); return U / np.linalg.norm(U, axis=1, keepdims=True)


def dictionary(kind):
    U = dirs(); XA = np.c_[S139.XS, np.ones(K)]; Z = XA @ U.T
    if kind == "relu":
        Phi = np.concatenate([np.maximum(0, r * Z) for r in SCALES], 1); cost = np.concatenate([np.full(len(U), r) for r in SCALES])
    else:
        Phi = np.concatenate([np.tanh(r * Z) for r in SCALES], 1)
        l1 = np.abs(U).sum(1); cost = np.concatenate([r * (l1 if kind == "tanh_l1" else np.ones(len(U))) for r in SCALES])
    return Phi, cost


def lp(f, c, Phi, cost, margin=1.0):
    seen = [x for x in range(K) if (c >> x) & 1]; y = np.array([2 * ((f >> x) & 1) - 1 for x in seen], float); P = Phi[seen]; m = P.shape[1]
    res = linprog(np.concatenate([cost, cost, [0.0, 0.0]]), A_ub=-np.c_[y[:, None] * P, -y[:, None] * P, y, -y],
                  b_ub=-margin * np.ones(len(seen)), bounds=(0, None), method="highs")
    if res.status != 0:
        return None
    return (Phi @ (res.x[:m] - res.x[m:2 * m]) + res.x[2 * m] - res.x[2 * m + 1]).tolist()


def gd_nets(TK, seed, seeds=10, M=8, lr=0.5, steps=6000, wd=1e-4):
    XS = S139.XS; Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(seeds)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(seeds)], float); B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, 4)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    for _ in range(steps):
        h = np.tanh(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * (1 - h * h); g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - lr * (g[k] + wd * p[k])
    h = np.tanh(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]); out = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None] >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = S139.make_tasks(S139.table()); TK = [(f, c) for f, c, _ in T]
    jobs = {"lp_relu": ("relu", 1.0), "lp_tanh_l1": ("tanh_l1", 1.0), "lp_m025": ("tanh", 0.25), "lp_m4": ("tanh", 4.0)}
    for name, (kind, margin) in jobs.items():
        f = RAW / f"{name}.json"
        if f.exists():
            continue
        Phi, cost = dictionary(kind)
        f.write_text(json.dumps([{"task": i, "f": lp(fn, c, Phi, cost, margin)} for i, (fn, c, _) in enumerate(T)])); print(name, flush=True)
    if not (RAW / "nets_relu.json").exists():
        o, ft = S36.train(4, TK, "relu", 10, 8, 0.03, 0.5, 16_000); (RAW / "nets_relu.json").write_text(json.dumps({"out": o.astype(int).tolist(), "fit": ft.tolist()}))
    if not (RAW / "nets_gd.json").exists():
        o, ft = gd_nets(TK, 16_010); (RAW / "nets_gd.json").write_text(json.dumps({"out": o.astype(int).tolist(), "fit": ft.tolist()})); print("gd fit", float(ft.mean()))


def analyse():
    T = S139.make_tasks(S139.table()); D = json.loads((S139.RAW / "runs.json").read_text())
    L = {k: json.loads((RAW / f"{k}.json").read_text()) for k in ("lp_relu", "lp_tanh_l1", "lp_m025", "lp_m4")}
    L155 = json.loads((S155.RAW / "lp.json").read_text())
    R = json.loads((RAW / "nets_relu.json").read_text()); G = json.loads((RAW / "nets_gd.json").read_text())
    mm = lambda Lx, o, f: S159.mode_match(T, Lx, o, f)
    res = {"S_relu": mm(L["lp_relu"], R["out"], R["fit"]), "A_tanh_l1": mm(L["lp_tanh_l1"], D["nets"], D["nets_fit"]),
           "G_gd": mm(L155, G["out"], G["fit"]), "M_025": mm(L["lp_m025"], D["nets"], D["nets_fit"]), "M_4": mm(L["lp_m4"], D["nets"], D["nets_fit"]),
           "reference_tanh_adam": mm(L155, D["nets"], D["nets_fit"]), "fit_relu": float(np.mean(R["fit"])), "fit_gd": float(np.mean(G["fit"])),
           "relu_lp_vs_tanh_nets": mm(L["lp_relu"], D["nets"], D["nets_fit"]), "tanh_lp_vs_relu_nets": mm(L155, R["out"], R["fit"])}
    a = max(res["A_tanh_l1"], res["G_gd"]); m = max(res["M_025"], res["M_4"])
    res["verdicts"] = {"H160.1": "HELD" if res["S_relu"] >= 0.85 else "BROKEN" if res["S_relu"] <= 0.765 else "NEITHER",
                       "H160.2": "HELD" if a >= 0.815 else "BROKEN" if a <= 0.765 else "NEITHER",
                       "H160.3": "HELD" if m >= 0.815 else "BROKEN" if m <= 0.765 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
