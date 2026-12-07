"""Spike 192 (pre-registered in SPIKE_192_REPORT.md): the flow law prospectively at n = 8.

  python -m experiments.spike192 predict | nets | analyse
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
from scipy.stats import pearsonr

from experiments import spike36 as S36
from experiments import spike50 as S50
from experiments import spike177 as S177
from experiments import spike185 as S185

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike192_raw"
OUT = ROOT / "experiments" / "results" / "spike192.json"
CELLS = [(c, a, m) for m in (16, 32) for c in ("n8_s64", "n8_s96") for a in ("tanh", "relu")]
N = 8


def cell_tasks(cell):
    occ = json.loads((S50.RAW / f"occam_{cell}.json").read_text()); T = S50.tasks(cell)
    idx = [i for i in range(len(T)) if occ[i]["cost"] is not None and occ[i]["samples"] > 0]
    return [T[i] for i in idx], [occ[i] for i in idx]


def occam_kernel(a, TK, occ):
    Th = S36.ntk(N, a); out = []
    for (f, c), o in zip(TK, occ):
        kp = S36.kpred(Th, N, f, c); pm = np.array(o["p"], float)
        out.append((kp, np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))))
    return out


def predict():
    RAW.mkdir(parents=True, exist_ok=True); res = {}
    for cell, a, m in CELLS:
        TK, occ = cell_tasks(cell); ok = occam_kernel(a, TK, occ)
        fo = S185.flow_runs(N, a, TK, m, 19_200 + (a == "relu") + m + (cell == "n8_s96") * 7)
        fr, per = S185.per_run_fraction(fo, TK, ok, N); res[f"{cell}_{a}_m{m}"] = {"predicted_fraction": fr, "per_task": per}
        print("pred", cell, a, m, fr, flush=True)
    (RAW / "predictions.json").write_text(json.dumps(res))


def nets():
    for cell, a, m in CELLS:
        f = RAW / f"nets_{cell}_{a}_m{m}.json"
        if f.exists():
            continue
        TK, _ = cell_tasks(cell); K = 1 << N; XS = (2 * S36.pts(N) - 1).astype(np.float64); SE = S177.SEEDS
        Y = np.array([[(fn >> x) & 1 for x in range(K)] for fn, _ in TK for _ in range(SE)], float)
        C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SE)], float)
        B = len(Y); rng = np.random.default_rng(19_250 + (a == "relu") + m + (cell == "n8_s96") * 7); lr = 0.03 * math.sqrt(8 / m); osc = 0.5 * math.sqrt(8 / m)
        p = {"W1": rng.normal(0, 0.5, (B, m, N)), "b1": rng.normal(0, 0.5, (B, m)), "W2": rng.normal(0, osc, (B, m)), "b2": np.zeros(B)}
        mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
        for t in range(3000):
            h, d = S177.act(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :], a); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
            dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
            g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
            dh = dz[:, :, None] * p["W2"][:, None, :] * d; g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1); s = t + 1
            for k in p:
                mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
                p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** s)) / (np.sqrt(ve[k] / (1 - 0.999 ** s)) + 1e-8) - lr * 0.03 * p[k]
        h, _ = S177.act(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :], a); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        fit = (((z >= 0) == Y.astype(bool)) | (C == 0)).all(1)
        f.write_text(json.dumps({"fit": fit.tolist(), "out": (z >= 0).astype(int).tolist()})); print("nets", cell, a, m, float(fit.mean()), flush=True)


def analyse():
    P = json.loads((RAW / "predictions.json").read_text()); cells = {}; pp, aa = [], []
    for cell, a, m in CELLS:
        key = f"{cell}_{a}_m{m}"; TK, occ = cell_tasks(cell); ok = occam_kernel(a, TK, occ); D = json.loads((RAW / f"nets_{key}.json").read_text())
        fr, per = S185.actual(N, a, TK, ok, np.array(D["out"]).astype(bool), np.array(D["fit"]))
        cells[key] = {"predicted": P[key]["predicted_fraction"], "actual": fr, "abs_err": abs(P[key]["predicted_fraction"] - fr), "fit": float(np.mean(D["fit"]))}
        for (pd, ps), (d, s) in zip(P[key]["per_task"], per):
            if pd >= 3 and d >= 3:
                pp.append(ps / pd); aa.append(s / d)
    fe = [v["abs_err"] for v in cells.values()]; r = float(pearsonr(pp, aa)[0]); low = [k for k, v in cells.items() if v["fit"] < 0.5]
    v = {"H192.1": "HELD" if sum(e <= 0.03 for e in fe) >= 6 else "BROKEN" if sum(e >= 0.10 for e in fe) >= 2 else "NEITHER",
         "H192.2": "HELD" if r >= 0.6 else "BROKEN" if r <= 0.2 else "NEITHER"}
    res = {"cells": cells, "per_task_r": r, "n_tasks_r": len(pp), "low_fit_cells": low, "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"predict": predict, "nets": nets, "analyse": analyse}[sys.argv[1]]()
