"""Spike 215 (pre-registered in SPIKE_215_REPORT.md): does beta fall with width? and the independent-flip kappa check.

  python -m experiments.spike215 run | analyse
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

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike215_raw"
OUT = ROOT / "experiments" / "results" / "spike215.json"
n, K, SEEDS, STEPS, LR = 4, 16, 10, 4000, 0.3
WIDTHS = (4, 8, 16, 32, 64)


def train(Y, C, M, seed):
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5 * np.sqrt(32 / M), (B, M)), "b2": np.zeros(B)}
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
    for M in WIDTHS:
        fp = RAW / f"width_{M}.json"
        if fp.exists():
            continue
        out, fit = train(Y, C, M, 21_500 + M)
        fp.write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()})); print("width", M, "fit", float(fit.mean()), flush=True)


def rows_from(path):
    base = json.loads((S210.RAW / "rows.json").read_text()); A = json.loads(path.read_text())
    for r in base:
        i = r["task"]; idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cnt = np.zeros(len(r["comps"]))
        for j in range(SEEDS):
            g = A["nets"][i * SEEDS + j]
            if A["fit"][i * SEEDS + j] and g in idx:
                cnt[idx[g]] += 1
        r["nets"] = cnt.tolist()
    return base


def analyse():
    from scipy.stats import spearmanr
    allc = [c for r in json.loads((S210.RAW / "rows.json").read_text()) for c in r["comps"]]
    sdC = float(np.std([c["C"] for c in allc])); sdK = float(np.std([c["K"] for c in allc])); res = {"widths": {}}; B = []
    for M in WIDTHS:
        rows = rows_from(RAW / f"width_{M}.json"); b, k = loglin.fit(S210.groups(rows, "M4", "nets"), 2)[0]
        res["widths"][str(M)] = {"beta": float(b), "kappa": float(k), "n_runs": float(sum(sum(r["nets"]) for r in rows)),
                                 "kernel_share": float(max(k, 0) * sdK / (max(b, 0) * sdC + max(k, 0) * sdK + 1e-12))}
        B.append(b)
    rho = round(float(spearmanr(WIDTHS, B).correlation), 6); ratio = round(B[0] / B[-1], 6)
    rows30 = rows_from(S214.RAW / "alpha_30.json"); S210.FEATS["MK"] = lambda c, m: [-float(c["K"])]
    kfit = float(loglin.fit(S210.groups(rows30, "MK", "nets"), 1)[0][0])
    dis = []; tot = 0
    for r in rows30:
        h = int(np.log2(len(r["comps"])))
        for c, cnt in zip(r["comps"], r["nets"]):
            dis.append(c["K"] * cnt); tot += h * cnt
    p = sum(dis) / tot; kpred = float(np.log((1 - p) / p)); gap = round(abs(kfit - kpred), 6)
    res.update({"rho_width_beta": rho, "beta_ratio_4_64": ratio, "flip_p": p, "kappa_pred": kpred, "kappa_fit": kfit, "kappa_gap": gap})
    res["verdicts"] = {"H215.1": "HELD" if rho <= -0.8 else ("BROKEN" if rho >= 0 else "NEITHER"),
                       "H215.2": "HELD" if ratio >= 1.5 else ("BROKEN" if ratio <= 1.0 else "NEITHER"),
                       "H215.3": "HELD" if gap <= 0.3 else ("BROKEN" if gap > 0.6 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
