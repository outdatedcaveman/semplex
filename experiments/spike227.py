"""Spike 227 (pre-registered in SPIKE_227_REPORT.md): beta as a function of effective time eta*t; saturating ceiling.

  python -m experiments.spike227 run | analyse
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
RAW = ROOT / "experiments" / "results" / "spike227_raw"
OUT = ROOT / "experiments" / "results" / "spike227.json"
RES = ROOT / "experiments" / "results"
n, K, M, SEEDS, LR = 4, 16, 32, 10, 0.15
CHECKS = (2000, 8000, 32000)


def run():
    RAW.mkdir(parents=True, exist_ok=True); fp = RAW / "gd015.json"
    if fp.exists():
        return
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(22_400)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = S214.fwd(p); snaps = {}
    for t in range(1, CHECKS[-1] + 1):
        h, d, g = S214.fwd(p)
        dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - LR * gr[k]
        if t in CHECKS:
            _, _, g = S214.fwd(p); out = (g - g0) >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            snaps[t] = {"nets": S139.bits(out).tolist(), "fit": fit.tolist()}; print(t, float(fit.mean()), flush=True)
            fp.with_suffix(".partial.json").write_text(json.dumps(snaps))
    fp.write_text(json.dumps(snaps))


def ref_curve():
    pts = {}
    for f in ("spike224.json", "spike225.json"):
        for c in json.loads((RES / f).read_text())["curves"]["gd"]:
            pts[c["step"]] = c["beta"]
    s = sorted(pts); return np.array(s, float), np.array([pts[k] for k in s])


def analyse():
    from scipy.optimize import curve_fit
    pn = {int(k): v for k, v in json.loads((RES / "spike217_raw" / "pn.json").read_text()).items()}
    S = json.loads((RAW / "gd015.json").read_text()); ts, bs = ref_curve(); res = {"points": []}; errs = []
    for t in CHECKS:
        tmp = RAW / f"_{t}.json"; tmp.write_text(json.dumps(S[str(t)]))
        rows = S221.attach(S215.rows_from(tmp), pn); tmp.unlink()
        S210.FEATS["MP"] = lambda c, m: [-c.get("P", 0.0)]
        b = float(loglin.fit(S210.groups(rows, "MP", "nets"), 1)[0][0])
        pred = float(np.interp(np.log(t / 2), np.log(ts), bs)); e = abs(b - pred) / pred; errs.append(e)
        res["points"].append({"step": t, "beta": b, "pred": pred, "rel_err": e})
    tau = ts * 0.3
    try:
        (binf, c, gam), _ = curve_fit(lambda x, a, c, g: a - c * x ** (-g), tau, bs, p0=(4.0, 3.0, 0.3), maxfev=20000)
        fit_ok = True
    except Exception:
        binf = c = gam = float("nan"); fit_ok = False
    res.update({"beta_inf": float(binf), "c": float(c), "gamma": float(gam)})
    r = [round(e, 6) for e in errs]; bi = round(float(binf), 6)
    res["verdicts"] = {"H227.1": "HELD" if max(r) <= 0.05 else ("BROKEN" if max(r) > 0.15 else "NEITHER"),
                       "H227.2": "HELD" if (fit_ok and 3.8 <= bi <= 4.6 and gam > 0) else ("BROKEN" if (not fit_ok or bi < 3.5 or bi > 5.5) else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
