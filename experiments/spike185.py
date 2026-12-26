"""Spike 185 (pre-registered in SPIKE_185_REPORT.md): the flow law with a matched (per-run) estimand; prospective re-test.

  python -m experiments.spike185 diagnose | predict | nets | analyse
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
from scipy.stats import pearsonr

from experiments import spike36 as S36
from experiments import spike177 as S177

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike185_raw"
OUT = ROOT / "experiments" / "results" / "spike185.json"
CELLS = [(n, a, m) for m in (16, 32) for n in (5, 6) for a in ("tanh", "relu")]
FRESH = (100, 200)


def tasks(n, lo, hi):
    occ = json.loads((S36.RAW / f"occam_n{n}.json").read_text()); T = S36.tasks(n)
    idx = [i for i in range(len(T)) if occ[i]["cost"] is not None][lo:hi]
    return [T[i] for i in idx], [occ[i] for i in idx]


def flow_runs(n, a, TK, m, seed):
    S177.M = m
    return S177.flow(n, a, TK, seed)  # (len(TK)*MS, K) per-run completions


def per_run_fraction(fo, TK, ok, n):
    K = 1 << n; tot = num = 0; per = []
    for i, ((f, c), (kp, op)) in enumerate(zip(TK, ok)):
        held = np.array([not (c >> x) & 1 for x in range(K)]); dt = st = 0
        for j in range(S177.MS):
            d, s = S177.sides(fo[i * S177.MS + j], kp, op, held); dt += d; st += s
        per.append([dt, st]); tot += dt; num += st
    return num / max(tot, 1), per


def diagnose():
    RAW.mkdir(parents=True, exist_ok=True); res = {}
    for n, a in S177.CELLS:
        TK, occ = S177.cell_tasks(n); ok = S177.occam_kernel(n, a, TK, occ)
        fo = flow_runs(n, a, TK, 16, 17_750 + 10 * n + (a == "relu"))
        fr, _ = per_run_fraction(fo, TK, ok, n); res[f"n{n}_{a}"] = fr; print("diag", n, a, fr, flush=True)
    (RAW / "diagnose.json").write_text(json.dumps(res))


def predict():
    RAW.mkdir(parents=True, exist_ok=True); res = {}
    for n, a, m in CELLS:
        TK, occ = tasks(n, *FRESH); ok = S177.occam_kernel(n, a, TK, occ)
        fo = flow_runs(n, a, TK, m, 18_500 + 10 * n + (a == "relu") + m)
        fr, per = per_run_fraction(fo, TK, ok, n); res[f"n{n}_{a}_m{m}"] = {"predicted_fraction": fr, "per_task": per}
        print("pred", n, a, m, fr, flush=True)
    (RAW / "predictions.json").write_text(json.dumps(res))


def nets():
    for n, a, m in CELLS:
        f = RAW / f"nets_n{n}_{a}_m{m}.json"
        if f.exists():
            continue
        TK, _ = tasks(n, *FRESH); K = 1 << n; XS = (2 * S36.pts(n) - 1).astype(np.float64); SE = S177.SEEDS
        Y = np.array([[(fn >> x) & 1 for x in range(K)] for fn, _ in TK for _ in range(SE)], float)
        C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SE)], float)
        B = len(Y); rng = np.random.default_rng(18_550 + 10 * n + (a == "relu") + m); lr = 0.03 * math.sqrt(8 / m); osc = 0.5 * math.sqrt(8 / m)
        p = {"W1": rng.normal(0, 0.5, (B, m, n)), "b1": rng.normal(0, 0.5, (B, m)), "W2": rng.normal(0, osc, (B, m)), "b2": np.zeros(B)}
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
        f.write_text(json.dumps({"fit": fit.tolist(), "out": (z >= 0).astype(int).tolist()})); print("nets", n, a, m, float(fit.mean()), flush=True)


def actual(n, a, TK, ok, out, fit):
    K = 1 << n; tot = num = 0; per = []
    for i, ((f, c), (kp, op)) in enumerate(zip(TK, ok)):
        held = np.array([not (c >> x) & 1 for x in range(K)]); dt = st = 0
        for j in range(S177.SEEDS):
            k = i * S177.SEEDS + j
            if fit[k]:
                d, s = S177.sides(out[k], kp, op, held); dt += d; st += s
        per.append([dt, st]); tot += dt; num += st
    return num / max(tot, 1), per


def analyse():
    D = json.loads((RAW / "diagnose.json").read_text()); old = json.loads(S177.OUT.read_text())["cells"]
    diag = {k: {"per_run_pred": v, "actual": old[k]["actual"], "abs_err": abs(v - old[k]["actual"]), "old_abs_err": old[k]["abs_err"]} for k, v in D.items()}
    P = json.loads((RAW / "predictions.json").read_text()); cells = {}; pp, aa = [], []
    for n, a, m in CELLS:
        key = f"n{n}_{a}_m{m}"; TK, occ = tasks(n, *FRESH); ok = S177.occam_kernel(n, a, TK, occ); N = json.loads((RAW / f"nets_{key}.json").read_text())
        fr, per = actual(n, a, TK, ok, np.array(N["out"]).astype(bool), np.array(N["fit"]))
        cells[key] = {"predicted": P[key]["predicted_fraction"], "actual": fr, "abs_err": abs(P[key]["predicted_fraction"] - fr), "fit": float(np.mean(N["fit"]))}
        for (pd, ps), (d, s) in zip(P[key]["per_task"], per):
            if pd >= 3 and d >= 3:
                pp.append(ps / pd); aa.append(s / d)
    de = [v["abs_err"] for v in diag.values()]; fe = [v["abs_err"] for v in cells.values()]; r = float(pearsonr(pp, aa)[0])
    v = {"H185.1": "HELD" if sum(e <= 0.03 for e in de) >= 3 else "BROKEN" if np.mean(de) >= np.mean([x["old_abs_err"] for x in diag.values()]) else "NEITHER",
         "H185.2": "HELD" if sum(e <= 0.03 for e in fe) >= 6 else "BROKEN" if sum(e >= 0.10 for e in fe) >= 2 else "NEITHER",
         "H185.3": "HELD" if r >= 0.6 else "BROKEN" if r <= 0.2 else "NEITHER"}
    res = {"diagnosis": diag, "cells": cells, "per_task_r": r, "n_tasks_r": len(pp), "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"diagnose": diagnose, "predict": predict, "nets": nets, "analyse": analyse}[sys.argv[1]]()
