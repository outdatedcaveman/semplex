"""Spike 178 (pre-registered in SPIKE_178_REPORT.md): effective hyperplanes vs weight decay and width (A9).

  python -m experiments.spike178 run | analyse
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike178_raw"
OUT = ROOT / "experiments" / "results" / "spike178.json"
n, K, SEEDS, NFIT = 6, 64, 5, 150
WIDTHS, WDS = (8, 32), (0.0, 0.003, 0.03, 0.3)


def task_list():
    occ = json.loads((S36.RAW / "occam_n6.json").read_text()); T = S36.tasks(6)
    return [T[i] for i in range(len(T)) if occ[i]["cost"] is not None]


def train_count(TK, m, wd, seed):
    XS = (2 * S36.pts(n) - 1).astype(np.float64)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(seed); lr = 0.03 * math.sqrt(8 / m); osc = 0.5 * math.sqrt(8 / m)
    p = {"W1": rng.normal(0, 0.5, (B, m, n)), "b1": rng.normal(0, 0.5, (B, m)), "W2": rng.normal(0, osc, (B, m)), "b2": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; h = np.tanh(pre); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * (1 - h * h); g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * wd * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; z = np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]
    fit = (((z >= 0) == Y.astype(bool)) | (C == 0)).all(1)
    a = np.abs(p["W2"]) * np.sqrt((p["W1"] ** 2).sum(2) + p["b1"] ** 2); sg = pre >= 0; E = np.zeros(B, int)
    for b in range(B):
        act = (a[b] >= 0.1 * a[b].max()) & sg[b].any(0) & (~sg[b]).any(0); pats = set()
        for j in np.flatnonzero(act):
            v = sg[b][:, j]; pats.add(tuple(v) if v[0] else tuple(~v))
        E[b] = len(pats)
    return fit, E


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = task_list()
    for ci, (m, wd) in enumerate([(m, wd) for m in WIDTHS for wd in WDS]):
        f = RAW / f"m{m}_wd{wd}.json"
        if f.exists():
            continue
        fit, E = train_count(T, m, wd, 17_800 + ci)
        f.write_text(json.dumps({"fit": fit.tolist(), "E": E.tolist()})); print(m, wd, float(fit.mean()), float(np.median(E[fit])) if fit.any() else None, flush=True)


def analyse():
    T = task_list(); nfit = NFIT * SEEDS; cells = {}
    for m in WIDTHS:
        for wd in WDS:
            D = json.loads((RAW / f"m{m}_wd{wd}.json").read_text()); fit = np.array(D["fit"]); E = np.array(D["E"])
            fs, fr = np.zeros(len(E), bool), np.zeros(len(E), bool); fs[:nfit] = True; fr[nfit:] = True
            cells[(m, wd)] = {"fit_rate": float(fit.mean()), "fitset_mean": float(E[fs & fit].mean()) if (fs & fit).any() else None,
                              "fresh_mean": float(E[fr & fit].mean()) if (fr & fit).any() else None, "fresh_median": float(np.median(E[fr & fit])) if (fr & fit).any() else None}
    use = [(k, v) for k, v in cells.items() if v["fit_rate"] >= 0.5 and v["fitset_mean"] is not None]
    A = np.array([[1, math.log2(k[0]), math.log10(k[1] + 0.001)] for k, _ in use]); yv = np.array([v["fitset_mean"] for _, v in use])
    coef = np.linalg.lstsq(A, yv, rcond=None)[0]
    for k, v in cells.items():
        v["law"] = float(coef @ [1, math.log2(k[0]), math.log10(k[1] + 0.001)]); v["err"] = None if v["fresh_mean"] is None else abs(v["fresh_mean"] - v["law"])
    errs = [cells[k]["err"] for k, _ in use]
    mono = all(all(cells[(m, WDS[i])]["fresh_mean"] >= cells[(m, WDS[i + 1])]["fresh_mean"] for i in range(3)) for m in WIDTHS)
    incr = any(cells[(m, 0.3)]["fresh_mean"] > cells[(m, 0.0)]["fresh_mean"] for m in WIDTHS)
    med = cells[(8, 0.3)]["fresh_median"]
    res = {"law_coef": coef.tolist(), "cells": {f"m{k[0]}_wd{k[1]}": v for k, v in cells.items()}, "n_cells_used": len(use)}
    res["verdicts"] = {"H178.1": "HELD" if len(use) == 8 and all(e <= 1 for e in errs) else "BROKEN" if sum(e > 2 for e in errs) >= 3 else "NEITHER",
                       "H178.2": "HELD" if mono else "BROKEN" if incr else "NEITHER",
                       "H178.3": "HELD" if med is not None and med <= 3 else "BROKEN" if med is not None and med >= 5 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
