"""Spike 363 (pre-registered in SPIKE_363_REPORT.md): relative decay vs cancellation when post-fit drift drops a variable.
Spike 358's recipe exactly, now also recording W1, W2 and the minimum seen margin at each checkpoint.
  python -m experiments.spike363 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike36 as S36, spike139 as S139
from experiments.spike348 import anf

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike363_raw.npz"
OUT = ROOT / "experiments" / "results" / "spike363.json"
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
    F, FIT, W1, W2, MARG = [], [], [], [], []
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
            zz = np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]
            out = zz >= 0
            fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            marg = np.where(C > 0, (2 * Y - 1) * zz, np.inf).min(1)
            F.append(np.array(S139.bits(out))); FIT.append(fit); W1.append(p["W1"].copy()); W2.append(p["W2"].copy())
            MARG.append(marg); print(t, float(fit.mean()), flush=True)
    np.savez_compressed(RAW, F=np.stack(F), FIT=np.stack(FIT), W1=np.stack(W1), W2=np.stack(W2), MARG=np.stack(MARG))


def varset(g):
    a = anf(int(g)); v = 0
    for m in range(16):
        if a[m]:
            v |= m
    return v


def analyse():
    D = np.load(RAW); F, FIT, W1, W2, MARG = D["F"], D["FIT"], D["W1"], D["W2"], D["MARG"]
    s = np.einsum("tbh,tbhn->tbn", np.abs(W2), np.abs(W1)); share = s / s.sum(2, keepdims=True); ls = np.log(share)
    cache = {}
    vs = lambda g: cache.setdefault(int(g), varset(g))
    ev = []; base = []
    T, B = F.shape
    for b in range(B):
        for k in range(T - 1):
            if not (FIT[k, b] and FIT[k + 1, b]):
                continue
            v1, v2 = vs(F[k, b]), vs(F[k + 1, b]); dl = ls[k + 1, b] - ls[k, b]
            if F[k, b] == F[k + 1, b]:
                inert = [i for i in range(n) if not (v1 >> i) & 1]
                base.extend(dl[inert].tolist()); continue
            if (v2 & v1) == v2 and v2 != v1:
                drop = [i for i in range(n) if (v1 >> i) & 1 and not (v2 >> i) & 1]
                kept = [i for i in range(n) if (v2 >> i) & 1]
                ev.append({"net": b, "k": k, "dd": float(dl[drop].mean()),
                           "dk": float(dl[kept].mean()) if kept else None,
                           "lm": float(np.log(max(MARG[k + 1, b], 1e-9) / max(MARG[k, b], 1e-9)))})
    res = {"events": len(ev), "baseline_inert_unchanged": {"n": len(base), "median": float(np.median(base)) if base else None,
                                                             "mean": float(np.mean(base)) if base else None}}
    if len(ev) < 30:
        res["verdicts"] = {h: "NEITHER" for h in ("H363.1", "H363.2", "H363.3")}
    else:
        f1 = float(np.mean([e["dd"] < 0 for e in ev]))
        diffs = [e["dd"] - e["dk"] for e in ev if e["dk"] is not None]; d2 = float(np.median(diffs))
        rho = float(spearmanr([e["lm"] for e in ev], [-e["dd"] for e in ev]).correlation)
        res.update(frac_dropped_share_falls=f1, median_dropped_minus_kept=d2, n_with_kept=len(diffs), spearman_margin=rho,
                   median_dd=float(np.median([e["dd"] for e in ev])), median_dk=float(np.median([e["dk"] for e in ev if e["dk"] is not None])),
                   by_interval={str(CK[k]) + "-" + str(CK[k + 1]): sum(e["k"] == k for e in ev) for k in range(T - 1)})
        v = lambda x, hi, lo, up=True: ("HELD" if x >= hi else ("BROKEN" if x <= lo else "NEITHER")) if up else \
            ("HELD" if x <= hi else ("BROKEN" if x >= lo else "NEITHER"))
        res["verdicts"] = {"H363.1": v(f1, 0.70, 0.50), "H363.2": v(d2, -0.05, 0.0, up=False), "H363.3": v(rho, 0.2, 0.05)}
    res["event_list"] = ev
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "event_list"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
