"""Spike 368 (pre-registered in SPIKE_368_REPORT.md): functional influence vs weight share of unsupported inputs.
Repeats Spike 365's runs exactly and records functional quantities.
  python -m experiments.spike368 run OPT   (gd adam adamw) | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36, spike139 as S139
from experiments.spike363 import varset
from experiments.spike365 import ols, CK, OPTS, SEEDS

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike368_raw"
R365 = ROOT / "experiments" / "results" / "spike365_raw"
OUT = ROOT / "experiments" / "results" / "spike368.json"
n, K, M = 4, 16, 8


def run(opt):
    RAW.mkdir(parents=True, exist_ok=True)
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]; TK = [(f, c) for f, c, _ in T]
    P = S36.pts(n); XS = (2 * P - 1).astype(np.float32)
    code = {tuple(P[x]): x for x in range(K)}
    flip = np.array([[code[tuple(P[x][j] ^ (j == i) for j in range(n))] for x in range(K)] for i in range(n)])
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], dtype=np.float32)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], dtype=np.float32)
    B = len(Y); rng = np.random.default_rng(36_500)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, M)).astype(np.float32),
         "W2": rng.normal(0, 0.5, (B, M)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    rec = {k: [] for k in ("F", "FIT", "S", "I", "SAT", "MUN")}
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
            H = np.tanh(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :])
            z = np.einsum("bxh,bh->bx", H, p["W2"]) + p["b2"][:, None]; out = z >= 0
            rec["F"].append(np.array(S139.bits(out))); rec["FIT"].append(((out == Y.astype(bool)) | (C == 0)).all(1))
            rec["S"].append(np.einsum("bh,bhn->bn", np.abs(p["W2"]), np.abs(p["W1"])))
            rec["I"].append(np.stack([np.abs(z - z[:, flip[i]]).mean(1) for i in range(n)], 1))
            rec["SAT"].append((H ** 2).mean((1, 2))); rec["MUN"].append(np.where(C == 0, np.abs(z), np.inf).min(1))
            print(opt, t, float(rec["FIT"][-1].mean()), flush=True)
    np.savez_compressed(RAW / f"{opt}.npz", **{k: np.stack(v) for k, v in rec.items()})


def analyse():
    i0 = CK.index(400); x = np.log(CK[i0:]); cache = {}; res = {}
    vs = lambda g: cache.setdefault(int(g), varset(g))
    for opt in OPTS:
        D = np.load(RAW / f"{opt}.npz"); same = float((D["F"] == np.load(R365 / f"{opt}.npz")["F"]).mean())
        ok = D["FIT"][i0:].all(0); S, I = D["S"][i0:], np.maximum(D["I"][i0:], 1e-12)
        lp = np.log(S / S.sum(2, keepdims=True)); lf = np.log(I / I.sum(2, keepdims=True)); la = np.log(S)
        acc = {k: [] for k in ("path_share", "func_share", "abs_path", "abs_influence", "infl_over_min_unseen")}; nets = []
        for b in np.where(ok)[0]:
            v = vs(D["F"][i0, b]); inert = [i for i in range(n) if not (v >> i) & 1]
            if not inert:
                continue
            nets.append(b)
            acc["path_share"].append(lp[:, b][:, inert].mean(1)); acc["func_share"].append(lf[:, b][:, inert].mean(1))
            acc["abs_path"].append(la[:, b][:, inert].mean(1)); acc["abs_influence"].append(np.log(I[:, b][:, inert]).mean(1))
            acc["infl_over_min_unseen"].append(np.log(I[:, b][:, inert]).mean(1) - np.log(np.maximum(D["MUN"][i0:, b], 1e-12)))
        cur = {k: np.mean(v, 0) for k, v in acc.items()}
        boot = np.random.default_rng(0); fs = np.array(acc["func_share"])
        bs = [-ols(x, fs[boot.integers(0, len(fs), len(fs))].mean(0))[1] for _ in range(500)]
        _, sp, rp = ols(x, cur["path_share"]); _, sf, rf = ols(x, cur["func_share"])
        res[opt] = {"same_functions": same, "nets": len(nets), "gamma_path": -sp, "r2_path": rp, "gamma_func": -sf, "r2_func": rf,
                    "gamma_func_ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                    "A_abs_path_change": float(cur["abs_path"][-1] - cur["abs_path"][0]),
                    "curves": {k: v.tolist() for k, v in cur.items()},
                    "saturation": D["SAT"][i0:, nets].mean(1).tolist(), "total_path": S[:, nets].sum(2).mean(1).tolist()}
    g = {o: res[o]["gamma_func"] for o in OPTS}; A = res["adam"]["A_abs_path_change"]; d = g["adam"] - g["gd"]
    gate = all(res[o]["same_functions"] >= 0.999 for o in OPTS)
    v = {"H368.1": "HELD" if d <= -0.02 else ("BROKEN" if d >= 0.02 else "NEITHER"),
         "H368.2": "HELD" if A >= 0 else ("BROKEN" if A <= -0.3 else "NEITHER"),
         "H368.3": "HELD" if g["adamw"] > g["gd"] > g["adam"] else ("BROKEN" if g["adam"] > min(g.values()) else "NEITHER")}
    res["verdicts"] = v if gate else {k: "NEITHER" for k in v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
