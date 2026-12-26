"""Spike 203 (pre-registered in SPIKE_203_REPORT.md): what causes the flow law's positive bias? A diagnosis on Spike 185's cells.

  python -m experiments.spike203 run | analyse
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
RAW = ROOT / "experiments" / "results" / "spike203_raw"
OUT = ROOT / "experiments" / "results" / "spike203.json"
VARIANTS = {"base": {}, "steps100": {"steps": 100}, "steps1000": {"steps": 1000}, "eta025": {"eta": 0.025},
            "eta10": {"eta": 0.1}, "refit1": {"refit": 1}}


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    orig = S177.flow
    for name, kw in VARIANTS.items():
        f = RAW / f"{name}.json"
        if f.exists():
            continue
        res = {}
        for n, a, m in S185.CELLS:
            TK, occ = S185.tasks(n, *S185.FRESH); ok = S177.occam_kernel(n, a, TK, occ); S177.M = m
            fo = orig(n, a, TK, 18_500 + 10 * n + (a == "relu") + m, **kw)
            fr, per = S185.per_run_fraction(fo, TK, ok, n); res[f"n{n}_{a}_m{m}"] = {"pred": fr, "per_task": per}
        f.write_text(json.dumps(res)); print(name, {k: round(v["pred"], 3) for k, v in res.items()}, flush=True)


def analyse():
    act = json.loads(S185.OUT.read_text())["cells"]; out = {}
    for name in VARIANTS:
        V = json.loads((RAW / f"{name}.json").read_text()); bias = []; pp, aa = [], []
        for n, a, m in S185.CELLS:
            key = f"n{n}_{a}_m{m}"; bias.append(V[key]["pred"] - act[key]["actual"])
            TK, occ = S185.tasks(n, *S185.FRESH); ok = S177.occam_kernel(n, a, TK, occ)
            D = json.loads((S185.RAW / f"nets_{key}.json").read_text()); _, per = S185.actual(n, a, TK, ok, np.array(D["out"]).astype(bool), np.array(D["fit"]))
            for (pd, ps), (d, s) in zip(V[key]["per_task"], per):
                if pd >= 3 and d >= 3:
                    pp.append(ps / pd); aa.append(s / d)
        out[name] = {"mean_bias": float(np.mean(bias)), "mean_abs_err": float(np.mean(np.abs(bias))), "bias_relu": float(np.mean(bias[1::2])),
                     "bias_tanh": float(np.mean(bias[0::2])), "r": float(pearsonr(pp, aa)[0])}
    b0 = out["base"]["mean_bias"]
    good = [k for k, v in out.items() if k != "base" and abs(v["mean_bias"]) <= abs(b0) / 2 and v["r"] >= 0.9]
    res = {"variants": out, "halving_variants": good, "verdicts": {"H203.1": "HELD" if good else "BROKEN"}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
