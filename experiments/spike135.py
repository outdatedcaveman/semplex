"""Spike 135 (pre-registered in SPIKE_135_REPORT.md): the reduced mechanism (P255-P257) on the six real datasets of
Spike 101. Does it predict trained nets at the seed ceiling there too, including the kernel-like datasets?

  python -m experiments.spike135 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike101 as S101
from experiments import spike132 as S132

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike135_raw"
OUT = ROOT / "experiments" / "results" / "spike135.json"
K, MS = 64, S132.MSEEDS


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    T = S101.tasks(); Th = S36.ntk(6, "tanh"); res = {}
    for di, ds in enumerate(S101.DATASETS):
        occ = json.loads((S101.RAW / f"occam_{ds}.json").read_text()); NJ = json.loads((S101.RAW / f"nets_{ds}.json").read_text())
        out = np.array(NJ["out"], bool); fit = np.array(NJ["fit"], bool); S = S101.SEEDS
        Y = np.array([[(t["f"] >> x) & 1 for x in range(K)] for t in T[ds] for _ in range(MS)], float)
        C = np.array([[(t["care"] >> x) & 1 for x in range(K)] for t in T[ds] for _ in range(MS)], float)
        mo, mf = S132.run_model(Y, C, 13_500 + di)
        rows = []
        for i, (t, o) in enumerate(zip(T[ds], occ)):
            if o["cost"] is None or o["samples"] < 10:
                continue
            h = np.array([(t["held"] >> x) & 1 for x in range(K)], bool)
            idx = [i * S + j for j in range(S) if fit[i * S + j]]; Mo = [mo[i * MS + j] for j in range(MS) if mf[i * MS + j]]
            if len(idx) < 6 or not Mo:
                continue
            N = out[idx][:, h]; kp = S36.kpred(Th, 6, t["f"], t["care"])[h]; pp = np.array(o["p"])[h]
            gp = np.where(pp > 0.5, True, np.where(pp < 0.5, False, kp))
            ceil = float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)]))
            rows.append({"model": float((N == (np.array(Mo)[:, h].mean(0) > 0.5)).mean()), "graded": float((N == gp).mean()),
                         "kernel": float((N == kp).mean()), "ceiling": ceil})
        m = lambda k: float(np.mean([r[k] for r in rows]))
        res[ds] = {"n_splits": len(rows), "model_fit": float(mf.mean()), **{k: m(k) for k in ("model", "graded", "kernel", "ceiling")}}
        res[ds]["model_over_ceiling"] = res[ds]["model"] / res[ds]["ceiling"]
        print(ds, res[ds], flush=True)
    (RAW / "res.json").write_text(json.dumps(res))


def analyse():
    R = json.loads((RAW / "res.json").read_text())
    n_ceil = sum(v["model_over_ceiling"] >= 0.98 for v in R.values())
    kl = [R[d]["model"] - max(R[d]["graded"], R[d]["kernel"]) for d in ("breast_cancer", "diabetes")]
    out = {"datasets": R, "n_at_ceiling": n_ceil, "kernel_like_margin": kl,
           "verdicts": {"H135.1": "HELD" if n_ceil >= 5 else "BROKEN" if n_ceil <= 2 else "NEITHER",
                        "H135.2": "HELD" if min(kl) >= 0.01 else "BROKEN" if max(kl) <= 0 else "NEITHER"}}
    OUT.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
