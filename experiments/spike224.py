"""Spike 224 (pre-registered in SPIKE_224_REPORT.md): beta as an annealing inverse temperature, GD vs Adam.

  python -m experiments.spike224 run | analyse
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
RAW = ROOT / "experiments" / "results" / "spike224_raw"
OUT = ROOT / "experiments" / "results" / "spike224.json"
n, K, M, SEEDS = 4, 16, 32, 10
CHECKS = (25, 50, 100, 200, 400, 800, 1600, 4000)


def train(Y, C, opt, seed):
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    m = {k: np.zeros_like(v) for k, v in p.items()}; v2 = {k: np.zeros_like(v) for k, v in p.items()}
    _, _, g0 = S214.fwd(p); snaps = {}
    for t in range(1, CHECKS[-1] + 1):
        h, d, g = S214.fwd(p)
        dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            if opt == "gd":
                p[k] = p[k] - 0.3 * gr[k]
            else:
                m[k] = 0.9 * m[k] + 0.1 * gr[k]; v2[k] = 0.999 * v2[k] + 0.001 * gr[k] ** 2
                p[k] = p[k] - 0.03 * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v2[k] / (1 - 0.999 ** t)) + 1e-8)
        if t in CHECKS:
            _, _, g = S214.fwd(p); z = g - g0; out = z >= 0
            q = S214.sig(z); loss = -(C * (Y * np.log(q + 1e-12) + (1 - Y) * np.log(1 - q + 1e-12))).sum(1) / C.sum(1)
            fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            snaps[t] = {"nets": S139.bits(out).tolist(), "fit": fit.tolist(), "loss": float(loss.mean())}
            print(opt, t, round(float(fit.mean()), 3), round(float(loss.mean()), 4), flush=True)
    return snaps


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    for opt in ("gd", "adam"):
        fp = RAW / f"{opt}.json"
        if not fp.exists():
            fp.write_text(json.dumps(train(Y, C, opt, 22_400 + (opt == "adam"))))


def analyse():
    from scipy.stats import spearmanr
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    res = {"curves": {}}
    for opt in ("gd", "adam"):
        S = json.loads((RAW / f"{opt}.json").read_text()); cur = []
        for t in CHECKS:
            s = S[str(t)]
            if np.mean(s["fit"]) < 0.5:
                continue
            tmp = RAW / f"_{opt}_{t}.json"; tmp.write_text(json.dumps({"nets": s["nets"], "fit": s["fit"]}))
            rows = S221.attach(S215.rows_from(tmp), pn); tmp.unlink()
            S210.FEATS["MP"] = lambda c, m: [-c.get("P", 0.0)]
            b = float(loglin.fit(S210.groups(rows, "MP", "nets"), 1)[0][0])
            cur.append({"step": t, "loss": s["loss"], "fit": float(np.mean(s["fit"])), "beta": b})
        res["curves"][opt] = cur
    G, A = res["curves"]["gd"], res["curves"]["adam"]
    usable = len(G) >= 3 and len(A) >= 3
    rho = {o: float(spearmanr([c["step"] for c in res["curves"][o]], [c["beta"] for c in res["curves"][o]]).correlation)
           if len(res["curves"][o]) >= 3 else None for o in ("gd", "adam")}
    gl = np.log([c["loss"] for c in G]); gb = np.array([c["beta"] for c in G]); order = np.argsort(gl)
    devs = []
    for c in A:
        x = np.log(c["loss"])
        if gl.min() <= x <= gl.max():
            bg = float(np.interp(x, gl[order], gb[order])); devs.append(abs(c["beta"] - bg) / bg)
    dev = float(np.mean(devs)) if devs else None
    fin = {o: res["curves"][o][-1]["beta"] for o in ("gd", "adam") if res["curves"][o]}
    rel = {o: abs(b - 3.3) / 3.3 for o, b in fin.items()}
    res.update({"rho": rho, "collapse_dev": dev, "n_collapse_points": len(devs), "final_beta": fin})
    r6 = lambda x: None if x is None else round(x, 6)
    v1 = "NO VERDICT" if not usable else ("HELD" if min(rho.values()) >= 0.9 else ("BROKEN" if min(rho.values()) <= 0 else "NEITHER"))
    v2 = "NO VERDICT" if (not usable or dev is None) else ("HELD" if r6(dev) <= 0.15 else ("BROKEN" if r6(dev) > 0.40 else "NEITHER"))
    v3 = "HELD" if all(r6(x) <= 0.20 for x in rel.values()) else ("BROKEN" if any(r6(x) > 0.40 for x in rel.values()) else "NEITHER")
    res["verdicts"] = {"H224.1": v1, "H224.2": v2, "H224.3": v3}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
