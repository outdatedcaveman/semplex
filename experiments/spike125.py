"""Spike 125 (pre-registered in SPIKE_125_REPORT.md): ingredients of the early kernel adaptation. Residual feedback vs
fixed label weighting, Adam vs plain gradient descent, trained vs frozen readout.

  python -m experiments.spike125 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike103 as S103
from experiments import spike124 as S124

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike125_raw"
OUT = ROOT / "experiments" / "results" / "spike125.json"
n, K, M, SEEDS = 6, 64, 8, 10
XS = S124.XS
GD_LRS = (0.3, 1.0, 3.0)


def loop(p, Y, C, steps, opt="adam", lr=0.03, train_first=True, train_readout=True, fixed_weights=False, first_until=None):
    p = {k: v.copy() for k, v in p.items()}; mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    for t in range(1, steps + 1):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h = np.tanh(pre); d = 1 - h * h; z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        if fixed_weights:
            dz = (0.5 - Y) * C / C.sum(1, keepdims=True)                        # no residual feedback: p held at 1/2
        else:
            dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            first = k in ("W1", "b1")
            if (first and (not train_first or (first_until is not None and t > first_until))) or (not first and not train_readout):
                continue
            if opt == "adam":
                mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
                p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
            else:
                p[k] = p[k] - lr * g[k] - lr * 1e-3 * p[k]
    return p


def outputs(p, Y, C):
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    out = (np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK = S103.tasks(); occ = json.loads((S36.RAW / "occam_n6.json").read_text()); occ = [o for o in occ if o["cost"] == 3][:len(TK)]
    Y, C = S124.labels(TK); p0 = S124.init(len(Y), 12_500)
    arms = {}
    arms["full_adam"] = outputs(loop(p0, Y, C, 3000), Y, C)
    arms["residual100_then_readout"] = outputs(loop(p0, Y, C, 3000, first_until=100), Y, C)
    q = loop(p0, Y, C, 100, train_readout=False, fixed_weights=True)
    arms["fixed100_then_readout"] = outputs(loop(q, Y, C, 3000, train_first=False), Y, C)
    arms["frozen_readout"] = outputs(loop(p0, Y, C, 3000, train_readout=False), Y, C)
    for lr in GD_LRS:
        arms[f"gd_{lr}"] = outputs(loop(p0, Y, C, 6000, opt="gd", lr=lr), Y, C)
    Th = S36.ntk(n, "tanh"); rows = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        held = np.array([not (c >> x) & 1 for x in range(K)])
        kp = S36.kpred(Th, n, f, c)[held]; pm = np.array(o["preds"], float).mean(0)[held]
        op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        for j in range(SEEDS):
            b = i * SEEDS + j
            rows.append({a: {"fit": bool(fi[b]), "occam": float((ou[b][held] == op).mean()), "kernel": float((ou[b][held] == kp).mean())} for a, (ou, fi) in arms.items()})
    (RAW / "rows.json").write_text(json.dumps(rows)); print("rows", len(rows), {a: float(fi.mean()) for a, (_, fi) in arms.items()})


def analyse():
    R = json.loads((RAW / "rows.json").read_text())
    def stats(a, fitted=True):
        rs = [r[a] for r in R if r[a]["fit"]] if fitted else [r[a] for r in R]
        return {"n": len(rs), "fit_rate": float(np.mean([r[a]["fit"] for r in R])),
                "pull": float(np.mean([x["occam"] - x["kernel"] for x in rs])) if rs else None, "occam": float(np.mean([x["occam"] for x in rs])) if rs else None}
    res = {"arms": {a: stats(a) for a in R[0]}}
    A = res["arms"]; full = A["full_adam"]["pull"]
    gd = max((a for a in A if a.startswith("gd_")), key=lambda a: (A[a]["fit_rate"], -float(a.split("_")[1])))
    r1 = A["fixed100_then_readout"]["pull"] / A["residual100_then_readout"]["pull"] if A["fixed100_then_readout"]["pull"] is not None else None
    r2 = A[gd]["pull"] / full if A[gd]["pull"] is not None else None
    r3 = A["frozen_readout"]["pull"] / full if A["frozen_readout"]["pull"] is not None else None
    res.update({"chosen_gd": gd, "ratio_fixed_vs_residual": r1, "ratio_gd_vs_adam": r2, "ratio_frozen_readout_vs_full": r3})
    v1 = "NO VERDICT" if r1 is None else "HELD" if r1 <= 0.5 else "BROKEN" if r1 >= 0.9 else "NEITHER"
    tri = lambda v, hi, lo: "NO VERDICT" if v is None else "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    res["verdicts"] = {"H125.1": v1, "H125.2": tri(r2, 0.7, 0.3), "H125.3": tri(r3, 0.7, 0.3)}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
