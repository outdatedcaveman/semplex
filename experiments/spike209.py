"""Spike 209 (pre-registered in SPIKE_209_REPORT.md): is the flow law's ReLU bias the readout's regularisation?

  python -m experiments.spike209 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import pearsonr

from experiments import spike177 as S177
from experiments import spike185 as S185

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike209_raw"
OUT = ROOT / "experiments" / "results" / "spike209.json"
LAMS = (1e-3, 1e-2, 3e-2, 1e-1)


def run():
    RAW.mkdir(parents=True, exist_ok=True); orig = S177.readout
    for lam in LAMS:
        f = RAW / f"lam{lam}.json"
        if f.exists():
            continue
        S177.readout = lambda H, Y, C, iters=25, _l=lam: orig(H, Y, C, iters=iters, lam=_l)
        res = {}
        for n, a, m in S185.CELLS:
            TK, occ = S185.tasks(n, *S185.FRESH); ok = S177.occam_kernel(n, a, TK, occ); S177.M = m
            fo = S177.flow(n, a, TK, 18_500 + 10 * n + (a == "relu") + m)
            fr, per = S185.per_run_fraction(fo, TK, ok, n); res[f"n{n}_{a}_m{m}"] = {"pred": fr, "per_task": per}
        f.write_text(json.dumps(res)); print(lam, {k: round(v["pred"], 3) for k, v in res.items()}, flush=True)
    S177.readout = orig


def analyse():
    act = json.loads(S185.OUT.read_text())["cells"]; out = {}
    for lam in LAMS:
        V = json.loads((RAW / f"lam{lam}.json").read_text()); br, bt, pp, aa = [], [], [], []
        for n, a, m in S185.CELLS:
            key = f"n{n}_{a}_m{m}"; b = V[key]["pred"] - act[key]["actual"]; (br if a == "relu" else bt).append(b)
            TK, occ = S185.tasks(n, *S185.FRESH); ok = S177.occam_kernel(n, a, TK, occ)
            D = json.loads((S185.RAW / f"nets_{key}.json").read_text()); _, per = S185.actual(n, a, TK, ok, np.array(D["out"]).astype(bool), np.array(D["fit"]))
            for (pd, ps), (d, s) in zip(V[key]["per_task"], per):
                if pd >= 3 and d >= 3:
                    pp.append(ps / pd); aa.append(s / d)
        out[str(lam)] = {"bias_relu": float(np.mean(br)), "bias_tanh": float(np.mean(bt)), "r": float(pearsonr(pp, aa)[0])}
    b0 = out[str(LAMS[0])]["bias_relu"]
    good = [k for k, v in out.items() if k != str(LAMS[0]) and abs(v["bias_relu"]) <= abs(b0) / 2 and abs(v["bias_tanh"]) <= 0.01 and v["r"] >= 0.9]
    res = {"variants": out, "fixing_lambdas": good, "verdicts": {"H209.1": "HELD" if good else "BROKEN"}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
