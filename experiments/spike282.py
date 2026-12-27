"""Spike 282: Arrhenius law for training plateaus (OC2), on Spike 281's frozen trajectories.

python -m experiments.spike282 run   -> experiments/results/spike282.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "experiments" / "results" / "spike281.json"
OUT = ROOT / "experiments" / "results" / "spike282.json"


def fit(rows):
    D = np.array([r[0] for r in rows], dtype=float)
    G = np.array([r[1] for r in rows], dtype=float)
    y = np.log(D)
    A = np.vstack([np.ones_like(G), G]).T
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = A @ coef
    ss_res = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return float(coef[1]), float(coef[0]), 1 - ss_res / ss_tot if ss_tot > 0 else None


def run():
    d = json.loads(SRC.read_text())
    trans = {"all": [], 3: [], 4: []}
    for r in d["runs"]:
        if not r["converged"]:
            continue
        c, L = r["plateau_costs"], r["plateau_lengths"]
        for i in range(len(c) - 1):
            item = (L[i], c[i + 1] - c[i])
            trans["all"].append(item)
            trans[r["target_cost"]].append(item)
    a, c0, r2 = fit(trans["all"])
    a3, _, r23 = fit(trans[3])
    a4, _, r24 = fit(trans[4])
    bygap = {}
    for D, g in trans["all"]:
        bygap.setdefault(int(g), []).append(np.log(D))
    gapstats = {str(g): {"n": len(v), "mean_logD": float(np.mean(v))} for g, v in sorted(bygap.items())}
    v1 = "HELD" if (r2 is not None and r2 >= 0.5 and a > 0) else ("BROKEN" if (r2 is None or r2 < 0.2 or a <= 0) else "NEITHER")
    mean = (a3 + a4) / 2
    rel = abs(a3 - a4) / abs(mean) if mean != 0 else float("inf")
    if a3 <= 0 or a4 <= 0 or rel > 0.5:
        v2 = "BROKEN"
    elif rel <= 0.25:
        v2 = "HELD"
    else:
        v2 = "NEITHER"
    out = {"n_transitions": len(trans["all"]), "alpha": a, "intercept": c0, "r2": r2,
           "alpha_cost3_targets": a3, "r2_cost3": r23, "alpha_cost4_targets": a4, "r2_cost4": r24,
           "alpha_rel_diff": rel, "by_gap": gapstats,
           "verdicts": {"H282.1": v1, "H282.2": v2}}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
