"""Spike 161 (pre-registered in SPIKE_161_REPORT.md): flow variants on Spike 158's sparse-XOR tasks.

  python -m experiments.spike161 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike154 as S154
from experiments import spike158 as S158

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike161_raw"
OUT = ROOT / "experiments" / "results" / "spike161.json"
M, MS = 32, 5
VARIANTS = ("base", "long", "cotrain", "adam")


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -60, 60)))


def flow_variant(t, seed, kind):
    X = t["Xtr"]; XA = np.c_[X, np.ones(len(X))]; Y = np.broadcast_to(t["ytr"], (MS, len(X))); d = X.shape[1]
    rng = np.random.default_rng(seed); W = np.concatenate([rng.normal(0, 0.5, (MS, M, d)), rng.normal(0, 0.5, (MS, M, 1))], 2)
    nrm = np.linalg.norm(W, axis=2, keepdims=True)
    steps, eta, refit = {"base": (300, 0.05, 10), "long": (1000, 0.05, 10), "cotrain": (3000, 0.005, None), "adam": (3000, 0.03, 100)}[kind]
    if kind == "cotrain":
        a = rng.normal(0, 0.5, (MS, M)); c = np.zeros(MS); ma = np.zeros_like(a); va = np.zeros_like(a); mc = np.zeros(MS); vc = np.zeros(MS)
    mw = np.zeros_like(W); vw = np.zeros_like(W)
    for s in range(1, steps + 1):
        H = np.tanh(np.einsum("bhd,xd->bxh", W, XA)); D = 1 - H * H
        if kind == "cotrain":
            p = sig(np.einsum("bxh,bh->bx", H, a) + c[:, None]); A = a
            dz = (p - Y) / len(X); ga = np.einsum("bx,bxh->bh", dz, H); gc = dz.sum(1)
            ma = 0.9 * ma + 0.1 * ga; va = 0.999 * va + 0.001 * ga ** 2; mc = 0.9 * mc + 0.1 * gc; vc = 0.999 * vc + 0.001 * gc ** 2
            a = a - 0.03 * (ma / (1 - 0.9 ** s)) / (np.sqrt(va / (1 - 0.999 ** s)) + 1e-8) - 0.03 * 0.03 * a
            c = c - 0.03 * (mc / (1 - 0.9 ** s)) / (np.sqrt(vc / (1 - 0.999 ** s)) + 1e-8)
        else:
            if (s - 1) % refit == 0:
                w = S154.readout(H, Y); A = w[:, :M]; cb = w[:, M]
            p = sig(np.einsum("bxh,bh->bx", H, A) + cb[:, None])
        lc = np.sign(A)[:, :, None] * np.einsum("bx,bxh,xd->bhd", Y - p, D, XA)
        if kind == "adam":
            mw = 0.9 * mw + 0.1 * lc; vw = 0.999 * vw + 0.001 * lc ** 2
            W = W + eta * (mw / (1 - 0.9 ** s)) / (np.sqrt(vw / (1 - 0.999 ** s)) + 1e-8)
        else:
            W = W + eta * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    H = np.tanh(np.einsum("bhd,xd->bxh", W, XA)); He = np.tanh(np.einsum("bhd,xd->bxh", W, np.c_[t["Xte"], np.ones(len(t["Xte"]))]))
    if kind == "cotrain":
        tr = np.einsum("bxh,bh->bx", H, a) + c[:, None] >= 0; te = np.einsum("bxh,bh->bx", He, a) + c[:, None] >= 0
    else:
        w = S154.readout(H, Y); tr = np.einsum("bxh,bh->bx", H, w[:, :M]) + w[:, M][:, None] >= 0; te = np.einsum("bxh,bh->bx", He, w[:, :M]) + w[:, M][:, None] >= 0
    return (tr == Y.astype(bool)).all(1), te


def run():
    RAW.mkdir(parents=True, exist_ok=True); rows = []
    for t, task in enumerate(S158.tasks()):
        fn, on = S154.nets(task, 15_850 + t); N = on[fn]
        r = {"task": t, "n_nets": int(len(N)), "ceiling": float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)])) if len(N) >= 6 else None}
        for kind in VARIANTS:
            ff, of = flow_variant(task, 16_100 + t, kind)
            r[kind] = float((N == (of[ff].mean(0) > 0.5)).mean()) if ff.any() and len(N) >= 6 else None; r[kind + "_fit"] = float(ff.mean())
        rows.append(r); print(t, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = [r for r in json.loads((RAW / "rows.json").read_text()) if r["ceiling"]]
    res = {"n_tasks": len(R)}
    for k in VARIANTS:
        v = [r[k] / r["ceiling"] for r in R if r[k] is not None]; res[k] = float(np.mean(v)); res[k + "_fit"] = float(np.mean([r[k + "_fit"] for r in R]))
    b = res["base"]; best = max(res["long"], res["cotrain"], res["adam"])
    res["verdicts"] = {"H161.1": "HELD" if best >= 0.98 else "BROKEN" if best <= b else "NEITHER",
                       "H161.2": "HELD" if res["cotrain"] >= b + 0.02 else "BROKEN" if res["cotrain"] <= b else "NEITHER",
                       "H161.3": "HELD" if res["adam"] >= b + 0.02 else "BROKEN" if res["adam"] <= b else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
