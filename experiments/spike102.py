"""Spike 102 (pre-registered in SPIKE_102_REPORT.md): Langevin temperature, active ReLU units and the Occam pull.

  python -m experiments.spike102 run | analyse
"""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike102_raw"
OUT = ROOT / "experiments" / "results" / "spike102.json"
n, K, M = 6, 64, 8
N_TASKS, SEEDS, STEPS, ETA, WD = 100, 5, 8000, 0.05, 1e-3
TEMPS = (0.0, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2)


def langevin(TK, T, seed):
    XS = (2 * S36.pts(n) - 1).astype(np.float64)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    noise = np.random.default_rng(seed + 1)
    s = np.sqrt(2 * ETA * T)
    for _ in range(STEPS):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, "relu"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - ETA * (g[k] + WD * p[k])
            if T > 0:
                p[k] = p[k] + s * noise.standard_normal(p[k].shape)
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    h = np.maximum(pre, 0)
    out = (np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    a = np.abs(p["W2"]) * np.sqrt((p["W1"] ** 2).sum(2) + p["b1"] ** 2)
    alive = (h > 0).any(1)
    active = ((a >= 0.1 * a.max(1, keepdims=True)) & alive).sum(1)
    return out, fit, active


def run():
    TK = S36.tasks(6)[:N_TASKS]
    RAW.mkdir(parents=True, exist_ok=True)
    for T in TEMPS:
        f = RAW / f"T_{T:g}.json"
        if f.exists():
            continue
        out, fit, active = langevin(TK, T, 10_200)
        f.write_text(json.dumps({"out": out.astype(int).tolist(), "fit": fit.tolist(), "active": active.tolist()}))
        print("T", T, "fit", float(fit.mean()), "active median", float(np.median(active[fit])) if fit.any() else None, flush=True)


def analyse():
    TK = S36.tasks(6)[:N_TASKS]
    occ = json.loads((S36.RAW / "occam_n6.json").read_text())[:N_TASKS]
    Th = S36.ntk(6, "relu")
    res = {"temps": {}}
    for T in TEMPS:
        D = json.loads((RAW / f"T_{T:g}.json").read_text())
        out = np.array(D["out"], bool); fit = np.array(D["fit"], bool); act = np.array(D["active"])
        ao = ak = tot = 0
        for i, ((f, c), o) in enumerate(zip(TK, occ)):
            if o["cost"] is None:
                continue
            h = np.array([not (c >> x) & 1 for x in range(K)])
            kp = S36.kpred(Th, n, f, c)[h]
            pm = np.array(o["preds"], float).mean(0)[h]
            op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
            for j in range(SEEDS):
                k = i * SEEDS + j
                if fit[k]:
                    ao += (out[k][h] == op).sum(); ak += (out[k][h] == kp).sum(); tot += h.sum()
        collapsed = float(np.mean(out.all(1) | (~out).all(1)))
        res["temps"][f"{T:g}"] = {"T": T, "fit": float(fit.mean()), "active_median": float(np.median(act[fit])) if fit.any() else None,
                                  "active_mean": float(act[fit].mean()) if fit.any() else None,
                                  "agree_occam": ao / tot if tot else None, "agree_kernel": ak / tot if tot else None,
                                  "collapsed": collapsed}
        print(f"T={T:g}", json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["temps"][f"{T:g}"].items()}), flush=True)
    R = res["temps"]; base = R["0"]
    fitting = [t for t in TEMPS if R[f"{t:g}"]["fit"] >= 0.90]
    Ts = max(fitting) if fitting else 0.0; star = R[f"{Ts:g}"]
    v = {}
    if Ts == 0:
        v["H102.1"] = v["H102.2"] = "NO VERDICT"
    else:
        da = star["active_median"] - base["active_median"]
        v["H102.1"] = "HELD" if da <= -1 else "BROKEN" if da >= 0 else "NEITHER"
        do = star["agree_occam"] - base["agree_occam"]
        v["H102.2"] = "HELD" if do >= 0.03 else "BROKEN" if do <= 0 else "NEITHER"
    cmax = max(R[f"{t:g}"]["collapsed"] for t in TEMPS)
    v["H102.3"] = "HELD" if cmax >= 0.5 else "BROKEN" if cmax < 0.1 else "NEITHER"
    res["T_star"] = Ts; res["verdicts"] = v
    print("T* =", Ts, json.dumps(v))
    OUT.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
