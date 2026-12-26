"""Spike 170 (pre-registered in SPIKE_170_REPORT.md): order-free Nerode count of Boolean completions at n = 4.

  python -m experiments.spike170 analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike139 as S139
from experiments import spike152 as S152
from experiments import spike166 as S166

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike170.json"
n, K, SEEDS = 4, 16, 10


def nerode_count(g):
    total = 0
    for S in range(1 << n):
        fixed = [i for i in range(n) if (S >> i) & 1]; free = [i for i in range(n) if not (S >> i) & 1]; subs = set()
        for a in range(1 << len(fixed)):
            tt = []
            for b in range(1 << len(free)):
                x = 0
                for j, v in enumerate(fixed):
                    x |= ((a >> j) & 1) << v
                for j, v in enumerate(free):
                    x |= ((b >> j) & 1) << v
                tt.append((g >> x) & 1)
            subs.add(tuple(tt))
        total += len(subs)
    return total


def analyse():
    T = S139.make_tasks(S139.table()); D = json.loads((S139.RAW / "runs.json").read_text()); M = json.loads((S166.RAW / "measures.json").read_text())
    acc, rho = [], []
    for i, (f, c, _) in enumerate(T):
        comps = S152.completions(f, c); Nn = np.array([nerode_count(g) for g in comps], float)
        nets = [D["nets"][i * SEEDS + j] for j in range(SEEDS) if D["nets_fit"][i * SEEDS + j]]
        if nets:
            v, cnt = np.unique(nets, return_counts=True); acc.append(S152.credit(Nn, comps.index(int(v[np.argmax(cnt)]))))
        pn = np.array([x if x is not None else np.nan for x in M[i]["pn"]], float); ok = np.isfinite(pn)
        if ok.sum() > 3 and np.std(Nn[ok]) > 0:
            rho.append(spearmanr(Nn[ok], pn[ok])[0])
    res = {"mode_match_N": float(np.mean(acc)), "mode_match_obdd_ref": 0.23626814851814854, "rho_N_pathnorm": float(np.nanmean(rho))}
    m = res["mode_match_N"]; r = res["rho_N_pathnorm"]; o = res["mode_match_obdd_ref"]
    res["verdicts"] = {"H170.1": "HELD" if m >= 0.5 else "BROKEN" if m <= 0.256 else "NEITHER",
                       "H170.2": "HELD" if r >= 0.6 else "BROKEN" if r <= 0.3 else "NEITHER",
                       "H170.3": "HELD" if m >= o + 0.05 else "BROKEN" if m <= o else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
