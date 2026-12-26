"""Spike 222 (pre-registered in SPIKE_222_REPORT.md): is beta set by the initial weight scale (beta ~ a^-2)?

  python -m experiments.spike222 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike214 as S214
from experiments import spike215 as S215
from experiments import spike221 as S221

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike222_raw"
OUT = ROOT / "experiments" / "results" / "spike222.json"
SCALES = (0.25, 0.35, 0.5, 0.7, 1.0)
n, K, M, SEEDS, STEPS, LR = 4, 16, 32, 10, 4000, 0.3


def train(Y, C, a, seed):
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, a, (B, M, n)), "b1": rng.normal(0, a, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = S214.fwd(p)
    for _ in range(STEPS):
        h, d, g = S214.fwd(p)
        dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - LR * gr[k]
    _, _, g = S214.fwd(p); out = (g - g0) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    for a in SCALES:
        fp = RAW / f"a_{a}.json"
        if fp.exists():
            continue
        out, fit = train(Y, C, a, 22_200 + round(100 * a))
        fp.write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()})); print("a", a, "fit", float(fit.mean()), flush=True)


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    res = {"scales": {}}; B = []
    for a in SCALES:
        rows = S221.attach(S215.rows_from(RAW / f"a_{a}.json"), pn); e = S221.evaluate(rows)
        e["gain_K"] = e["ll_pk"] - e["ll_refit"]; e["n_runs"] = float(sum(sum(r["nets"]) for r in rows))
        res["scales"][str(a)] = {k: v for k, v in e.items() if k != "theta_pk"}; B.append(e["beta_refit"])
    s = float(np.polyfit(np.log(SCALES), np.log(B), 1)[0]); c = B[SCALES.index(0.5)] * 0.25
    s6, c6 = round(s, 6), round(c, 6)
    res.update({"slope": s, "c_at_0.5": c, "betas": B})
    res["verdicts"] = {"H222.1": "HELD" if s6 <= -0.5 else ("BROKEN" if s6 >= 0 else "NEITHER"),
                       "H222.2": "HELD" if -2.5 <= s6 <= -1.5 else ("BROKEN" if (s6 < -3.5 or s6 > -0.5) else "NEITHER"),
                       "H222.3": "HELD" if 0.5 <= c6 <= 2 else ("BROKEN" if (c6 < 0.25 or c6 > 4) else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1, default=float)); print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
