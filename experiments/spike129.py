"""Spike 129 (pre-registered in SPIKE_129_REPORT.md): is Breast Cancer's kernel-likeness (P225) a class-imbalance
effect? Spike 101's tasks, circuits and kernel, with nets retrained under a class-balanced loss.

  python -m experiments.spike129 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike101 as S101

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike129_raw"
OUT = ROOT / "experiments" / "results" / "spike129.json"
n, K, SEEDS, M = 6, 64, 10, 8


def train_balanced(TK, seed):
    XS = (2 * S36.pts(n) - 1).astype(np.float32)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], np.float32)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], np.float32)
    pos = (Y * C).sum(1, keepdims=True); neg = ((1 - Y) * C).sum(1, keepdims=True)
    Wt = C * (Y / np.maximum(2 * pos, 1) + (1 - Y) / np.maximum(2 * neg, 1))       # each class weighs 1/2
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, M)).astype(np.float32),
         "W2": rng.normal(0, 0.5, (B, M)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; lr = 0.03
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, "tanh"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * Wt
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    out = (np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    return out, fit


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    T = S101.tasks(); Th = S36.ntk(n, "tanh"); res = {}
    for di, ds in enumerate(S101.DATASETS):
        occ = json.loads((S101.RAW / f"occam_{ds}.json").read_text())
        out, fit = train_balanced([(t["f"], t["care"]) for t in T[ds]], 12_900 + di)
        ag = ak = tot = 0
        for i, (t, o) in enumerate(zip(T[ds], occ)):
            if o["cost"] is None or o["samples"] < 10:
                continue
            h = np.array([(t["held"] >> x) & 1 for x in range(K)], bool)
            kp = S36.kpred(Th, n, t["f"], t["care"])[h]; pp = np.array(o["p"])[h]
            gp = np.where(pp > 0.5, True, np.where(pp < 0.5, False, kp))
            nets = np.array([out[i * SEEDS + j][h] for j in range(SEEDS) if fit[i * SEEDS + j]])
            if len(nets):
                ag += (nets == gp).sum(); ak += (nets == kp).sum(); tot += nets.size
        res[ds] = {"fit": float(fit.mean()), "agree_graded": ag / tot, "agree_kernel": ak / tot, "d_graded_kernel": (ag - ak) / tot}
        print(ds, res[ds], flush=True)
    (RAW / "res.json").write_text(json.dumps(res))


def analyse():
    R = json.loads((RAW / "res.json").read_text()); base = json.load(open(ROOT / "experiments" / "results" / "spike101.json"))["datasets"]
    out = {"balanced": R, "baseline_d": {d: base[d]["d_graded_kernel"] for d in R}}
    bc, db = R["breast_cancer"]["d_graded_kernel"], R["diabetes"]["d_graded_kernel"]
    n_ok = sum(v["d_graded_kernel"] >= 0.01 for v in R.values())
    tri = lambda v, hi, lo: "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    out["verdicts"] = {"H129.1": tri(bc, 0.01, -0.02), "H129.2": tri(db, 0.01, -0.02), "H129.3": "HELD" if n_ok >= 5 else "BROKEN" if n_ok <= 3 else "NEITHER"}
    OUT.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
