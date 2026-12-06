"""Spike 165 (pre-registered in SPIKE_165_REPORT.md): Spike 161's Adam-scaled flow on the n = 6 Boolean settings.

  python -m experiments.spike165 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike161 as S161

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike165_raw"
OUT = ROOT / "experiments" / "results" / "spike165.json"
K, SEEDS = 64, 10
XS = (2 * S36.pts(6) - 1).astype(np.float64)
SETTINGS = {"w8": (8, S36.RAW / "nets_n6_tanh.json"), "w32": (32, ROOT / "experiments" / "results" / "spike137_raw" / "nets_m32.json")}


def run():
    RAW.mkdir(parents=True, exist_ok=True); tasks = S36.tasks(6); occ = json.loads((S36.RAW / "occam_n6.json").read_text())
    for name, (M, path) in SETTINGS.items():
        fp = RAW / f"{name}.json"
        if fp.exists():
            continue
        S161.M = M; N_ = json.loads(path.read_text()); out = np.array(N_["out"], bool); fit = np.array(N_["fit"], bool); rows = []
        for i, ((f, c), o) in enumerate(zip(tasks, occ)):
            if o["cost"] is None:
                continue
            idx = [i * SEEDS + j for j in range(SEEDS) if fit[i * SEEDS + j]]
            if len(idx) < 6:
                continue
            seen = np.array([(c >> x) & 1 for x in range(K)], bool)
            t = {"Xtr": XS[seen], "ytr": np.array([(f >> x) & 1 for x in range(K)], float)[seen], "Xte": XS[~seen]}
            ff, te = S161.flow_variant(t, 16_500 + i, "adam")
            N = out[idx][:, ~seen]
            ceil = float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)]))
            rows.append({"task": i, "ceiling": ceil, "adam": float((N == (te[ff].mean(0) > 0.5)).mean()) if ff.any() else None, "fit": float(ff.mean())})
            if i % 30 == 0:
                print(name, i, rows[-1], flush=True)
        fp.write_text(json.dumps(rows))


def analyse():
    res = {}; ref = {"w8": 1.000, "w32": 0.997}
    for name in SETTINGS:
        R = [r for r in json.loads((RAW / f"{name}.json").read_text()) if r["adam"] is not None]
        res[name] = {"n_tasks": len(R), "over_ceiling": float(np.mean([r["adam"] / r["ceiling"] for r in R])), "fit": float(np.mean([r["fit"] for r in R])), "base_ref": ref[name]}
    a, b = res["w8"]["over_ceiling"], res["w32"]["over_ceiling"]; d = [a - ref["w8"], b - ref["w32"]]
    res["verdicts"] = {"H165.1": "HELD" if a >= 0.99 else "BROKEN" if a <= 0.95 else "NEITHER",
                       "H165.2": "HELD" if b >= 0.99 else "BROKEN" if b <= 0.95 else "NEITHER",
                       "H165.3": "HELD" if min(d) >= -0.01 else "BROKEN" if min(d) <= -0.03 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
