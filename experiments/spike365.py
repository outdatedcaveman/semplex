"""Spike 365 (pre-registered in SPIKE_365_REPORT.md; Spike 364 with 40 seeds): power law of unsupported weight share; GD vs Adam vs AdamW.
  python -m experiments.spike365 run OPT   (OPT in gd adam adamw) | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36, spike139 as S139
from experiments.spike363 import varset

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike365_raw"
OUT = ROOT / "experiments" / "results" / "spike365.json"
n, K, SEEDS, M = 4, 16, 40, 8
CK = tuple(100 * 2 ** k for k in range(9))          # 100 ... 25600
OPTS = ("gd", "adam", "adamw")


def run(opt):
    RAW.mkdir(parents=True, exist_ok=True)
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]; TK = [(f, c) for f, c, _ in T]
    XS = (2 * S36.pts(n) - 1).astype(np.float32)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], dtype=np.float32)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], dtype=np.float32)
    B = len(Y); rng = np.random.default_rng(36_500)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, M)).astype(np.float32),
         "W2": rng.normal(0, 0.5, (B, M)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    F, FIT, W1, W2 = [], [], [], []
    for t in range(1, CK[-1] + 1):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, "tanh"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            if opt == "gd":
                p[k] = p[k] - 1.0 * g[k]
            else:
                mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
                p[k] = p[k] - 0.03 * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8)
                if opt == "adamw":
                    p[k] = p[k] - 0.03 * 0.003 * p[k]
        if t in CK:
            pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
            out = (np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]) >= 0
            fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            F.append(np.array(S139.bits(out))); FIT.append(fit); W1.append(p["W1"].copy()); W2.append(p["W2"].copy())
            print(opt, t, float(fit.mean()), flush=True)
    np.savez_compressed(RAW / f"{opt}.npz", F=np.stack(F), FIT=np.stack(FIT), W1=np.stack(W1), W2=np.stack(W2))


def ols(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); A = np.vstack([np.ones_like(x), x]).T
    coef, *_ = np.linalg.lstsq(A, y, rcond=None); pred = A @ coef
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return float(coef[0]), float(coef[1]), float(r2)


def analyse():
    cache = {}
    vs = lambda g: cache.setdefault(int(g), varset(g))
    i0 = CK.index(400); res = {}
    for opt in OPTS:
        D = np.load(RAW / f"{opt}.npz"); F, FIT, W1, W2 = D["F"], D["FIT"], D["W1"], D["W2"]
        s = np.einsum("tbh,tbhn->tbn", np.abs(W2), np.abs(W1)); ls = np.log(s / s.sum(2, keepdims=True))
        ok = FIT[i0:].all(0); nets = []; L = np.zeros(len(CK) - i0); cnt = 0; drop = np.zeros(len(CK) - i0); ndrop = 0
        for b in np.where(ok)[0]:
            v0 = vs(F[i0, b]); inert = [i for i in range(n) if not (v0 >> i) & 1]
            nv0 = bin(v0).count("1"); ndrop += 1
            drop += np.array([bin(vs(F[k, b])).count("1") < nv0 for k in range(i0, len(CK))], float)
            if inert:
                L += ls[i0:, b][:, inert].mean(1); cnt += 1
        L /= max(cnt, 1); drop /= max(ndrop, 1)
        a, slope, r2 = ols(np.log(CK[i0:]), L)
        da, dslope, dr2 = ols(np.log(CK[i0:]), drop)
        res[opt] = {"qualifying_nets": int(cnt), "fit_frac_end": float(FIT[-1].mean()), "gamma": -slope, "r2": r2,
                    "L_by_step": {str(CK[i0 + k]): float(L[k]) for k in range(len(L))},
                    "drop_frac_by_step": {str(CK[i0 + k]): float(drop[k]) for k in range(len(drop))},
                    "drop_slope_per_log_t": dslope, "drop_r2": dr2}
    g = {o: res[o]["gamma"] for o in OPTS}
    okg = {o: res[o]["qualifying_nets"] >= 300 and res[o]["r2"] >= 0.9 for o in OPTS}
    v = {}
    v["H365.1"] = ("HELD" if 0.08 <= g["gd"] <= 0.20 else ("BROKEN" if (g["gd"] < 0.04 or g["gd"] > 0.30) else "NEITHER")) if okg["gd"] else "NEITHER"
    v["H365.2"] = ("HELD" if g["adam"] <= g["gd"] - 0.03 else ("BROKEN" if g["adam"] >= g["gd"] else "NEITHER")) if (okg["gd"] and okg["adam"]) else "NEITHER"
    v["H365.3"] = ("HELD" if g["adamw"] >= g["adam"] + 0.05 else ("BROKEN" if g["adamw"] <= g["adam"] else "NEITHER")) if (okg["adam"] and okg["adamw"]) else "NEITHER"
    d = res["gd"]
    v["H365.4"] = ("HELD" if (d["drop_slope_per_log_t"] > 0 and d["drop_r2"] >= 0.8) else ("BROKEN" if d["drop_slope_per_log_t"] <= 0 else "NEITHER")) if res["gd"]["qualifying_nets"] >= 300 else "NEITHER"
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
