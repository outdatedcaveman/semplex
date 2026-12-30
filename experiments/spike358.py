"""Spike 358 (pre-registered in SPIKE_358_REPORT.md): the mechanism of the post-fit razor (P543).  Track each net's
completion through training: after a net first fits, do later changes of its completion move it toward fewer
essential variables?

Spike 139's recipe with plain GD (lr 1.0, wd 0; the Spike 357 GD cell), Spike 139's 200 tasks, 10 seeds; the net's
function is recorded at steps 25, 50, 100, 200, 400, 800, 1600, 3200, 6400, 10000.
  python -m experiments.spike358 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36, spike139 as S139
from experiments.spike348 import anf_stats

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike358_raw.json"
OUT = ROOT / "experiments" / "results" / "spike358.json"
n, K, SEEDS, M = 4, 16, 10, 8
CK = (25, 50, 100, 200, 400, 800, 1600, 3200, 6400, 10000)


def run():
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]; TK = [(f, c) for f, c, _ in T]
    XS = (2 * S36.pts(n) - 1).astype(np.float32)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], dtype=np.float32)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], dtype=np.float32)
    B = len(Y); rng = np.random.default_rng(35_800)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, M)).astype(np.float32),
         "W2": rng.normal(0, 0.5, (B, M)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    rec = {}
    for t in range(1, CK[-1] + 1):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, "tanh"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - 1.0 * g[k]
        if t in CK:
            pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
            out = (np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]) >= 0
            fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            rec[t] = {"f": S139.bits(out).tolist(), "fit": fit.tolist()}
            print(t, float(fit.mean()), flush=True)
    RAW.write_text(json.dumps(rec))


def analyse():
    rec = {int(k): v for k, v in json.loads(RAW.read_text()).items()}; B = len(rec[CK[0]]["f"])
    nv = lambda g: anf_stats(g)[2]
    down = up = same_nv_change = 0; changed = 0; fitted_once = 0; nv_first = []; nv_last = []
    per_ck = {t: [] for t in CK}
    for b in range(B):
        first = next((t for t in CK if rec[t]["fit"][b]), None)
        if first is None:
            continue
        fitted_once += 1; g0 = rec[first]["f"][b]; gL = rec[CK[-1]]["f"][b]
        if not rec[CK[-1]]["fit"][b]:
            continue
        nv_first.append(nv(g0)); nv_last.append(nv(gL))
        for t in CK:
            if t >= first and rec[t]["fit"][b]:
                per_ck[t].append(nv(rec[t]["f"][b]))
        if gL != g0:
            changed += 1
            if nv(gL) < nv(g0): down += 1
            elif nv(gL) > nv(g0): up += 1
            else: same_nv_change += 1
    frac_changed = changed / max(len(nv_first), 1)
    mean_nv = {str(t): float(np.mean(v)) for t, v in per_ck.items() if len(v) > 50}
    res = {"nets": B, "fitted": len(nv_first), "changed_after_first_fit": changed, "frac_changed": frac_changed,
           "down": down, "up": up, "same_nv": same_nv_change, "mean_nv_first_fit": float(np.mean(nv_first)),
           "mean_nv_end": float(np.mean(nv_last)), "mean_nv_by_step_among_fitted": mean_nv}
    ratio = down / max(up, 1)
    res["verdicts"] = {"H358.1": "HELD" if frac_changed >= 0.05 else ("BROKEN" if frac_changed < 0.01 else "NEITHER"),
                       "H358.2": "HELD" if (down >= 2 * up and down >= 20) else ("BROKEN" if down <= up else "NEITHER"),
                       "H358.3": "HELD" if res["mean_nv_end"] < res["mean_nv_first_fit"] - 0.02 else
                                 ("BROKEN" if res["mean_nv_end"] >= res["mean_nv_first_fit"] else "NEITHER")}
    res["down_up_ratio"] = ratio
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
