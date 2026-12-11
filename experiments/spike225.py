"""Spike 225 (pre-registered in SPIKE_225_REPORT.md): prospective log-t growth of beta at 16k and 64k steps.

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
RAW = ROOT / "experiments" / "results" / "spike225_raw"
OUT = ROOT / "experiments" / "results" / "spike225.json"
n, K, M, SEEDS = 4, 16, 32, 10
CHECKS = (4000, 8000, 16000, 32000, 64000)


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


def run(only=None):
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    for opt in ([only] if only else ("gd", "adam")):
        fp = RAW / f"{opt}.json"
        if not fp.exists():
            fp.write_text(json.dumps(train(Y, C, opt, 22_400 + (opt == "adam"))))


def analyse():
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
    PRED = {"gd": (1.206, 0.1915), "adam": (1.609, 0.1647)}; P354 = {"gd": 3.46, "adam": 3.50}
    by = {o: {c["step"]: c["beta"] for c in res["curves"][o]} for o in ("gd", "adam")}
    errs = {o: {t: abs(by[o][t] - (PRED[o][0] + PRED[o][1] * np.log2(t))) / (PRED[o][0] + PRED[o][1] * np.log2(t))
                for t in (16000, 64000) if t in by[o]} for o in ("gd", "adam")}
    stopped = any(by[o].get(64000, 0) <= by[o].get(4000, 1e9) for o in ("gd", "adam"))
    allin = all(len(errs[o]) == 2 and all(round(e, 6) <= 0.10 for e in errs[o].values()) for o in ("gd", "adam"))
    rep = {o: abs(by[o].get(4000, 0) - P354[o]) / P354[o] for o in ("gd", "adam")}
    res.update({"pred_rel_err": errs, "replication_rel": rep})
    res["verdicts"] = {"H225.1": "HELD" if allin else ("BROKEN" if stopped else "NEITHER"),
                       "H225.2": "HELD" if all(round(x, 6) <= 0.03 for x in rep.values()) else ("BROKEN" if any(round(x, 6) > 0.10 for x in rep.values()) else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(*sys.argv[2:]), "analyse": analyse}[sys.argv[1]]()
