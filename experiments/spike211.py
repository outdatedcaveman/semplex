"""Spike 211 (pre-registered in SPIKE_211_REPORT.md): the unified law in the GRU state dictionary, over training time.

No training: reuses Spike 183's case definitions and Spike 205's checkpoints.

  python -m experiments.spike211 analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from cerp import loglin

ROOT = pathlib.Path(__file__).resolve().parent.parent
R183 = ROOT / "experiments" / "results" / "spike183_raw"
R205 = ROOT / "experiments" / "results" / "spike205_raw"
OUT = ROOT / "experiments" / "results" / "spike211.json"
STEPS = ("10", "20", "30", "50", "100", "300")


def cases():
    C = []
    for j in range(30):
        a = json.loads((R183 / f"case_{j}.json").read_text()); b = json.loads((R205 / f"case_{j}.json").read_text())
        s1 = a["maj_share"] if a["majority"] == 1 else 1 - a["maj_share"]
        C.append({"j": j, "N": (a["N0"], a["N1"]), "s": (1 - s1, s1), "occam": a["occam"], "seeds": b["seeds"]})
    return C


FEATS = {"cost": lambda c, o: [-float(c["N"][o])], "freq": lambda c, o: [float(c["s"][o])],
         "both": lambda c, o: [-float(c["N"][o]), float(c["s"][o])]}


def groups(C, model, step):
    G = []
    for c in C:
        f1 = sum(s[step]["frac_one"] for s in c["seeds"]); n = len(c["seeds"])
        G.append((np.array([n - f1, f1]), np.array([FEATS[model](c, 0), FEATS[model](c, 1)])))
    return G


def per_decision(theta, G):
    return loglin._terms(np.asarray(theta, float), G)[0] / sum(C.sum() for C, _ in G)


def heldout(C, model, step):
    k = len(FEATS[model](C[0], 0)); A = [c for c in C if c["j"] % 2 == 0]; B = [c for c in C if c["j"] % 2 == 1]; ll = []
    for fa, ev in ((A, B), (B, A)):
        th = loglin.fit(groups(fa, model, step), k)[0]; ll.append(-per_decision(th, groups(ev, model, step)))
    return float(np.mean(ll))


def analyse():
    C = cases(); res = {"heldout_300": {m: heldout(C, m, "300") for m in FEATS}, "fits": {}}
    dN = np.array([c["N"][1] - c["N"][0] for c in C], float); ds = np.array([c["s"][1] - c["s"][0] for c in C], float); I = []
    for t in STEPS:
        b, k = loglin.fit(groups(C, "both", t), 2)[0]
        share = max(b, 0) * dN.std() / (max(b, 0) * dN.std() + max(k, 0) * ds.std() + 1e-12)
        res["fits"][t] = {"beta": float(b), "kappa": float(k), "cost_share": float(share)}; I.append(share)
    rho = float(spearmanr([int(t) for t in STEPS], I).correlation) if np.std(I) > 0 else 0.0
    rng = np.random.default_rng(21_100); boots = []
    for _ in range(1000):
        S = [C[i] for i in rng.integers(0, len(C), len(C))]
        boots.append(loglin.fit(groups(S, "both", "300"), 2)[0][0])
    lo, hi = np.percentile(boots, [2.5, 97.5]); b300 = res["fits"]["300"]["beta"]
    H = res["heldout_300"]; d = H["both"] - max(H["cost"], H["freq"])
    res.update({"d_both_vs_best_single": d, "rho_time_costshare": rho, "beta300_ci": [float(lo), float(hi)]})
    res["verdicts"] = {"H211.1": "HELD" if d >= 0.03 else ("BROKEN" if d <= 0 else "NEITHER"),
                       "H211.2": "HELD" if rho >= 0.8 else ("BROKEN" if rho <= 0 else "NEITHER"),
                       "H211.3": "HELD" if (lo > 0 and b300 > 0) else ("BROKEN" if b300 <= 0 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
