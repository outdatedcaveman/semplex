"""Spike 272: geodesic (log-linear) path test of the soft extension's beta-family, on Spike 269's frozen samples."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "results" / "spike269_raw" / "samples.json"
OUT = ROOT / "results" / "spike272.json"
MID = (0.25, 0.5, 1.0, 2.0)
FLOOR = 1.0 / 6000


def lp_full(t, Phi, cost):
    """Minimum weighted l1 path norm realising table t on ALL 16 cells at margin 1 (Spike 269's lp/lp1 omit cell 0)."""
    from scipy.optimize import linprog
    y = np.array([2 * ((t >> x) & 1) - 1 for x in range(16)], float); m = Phi.shape[1]
    r = linprog(np.r_[cost, cost], A_ub=-np.c_[y[:, None] * Phi, -y[:, None] * Phi], b_ub=-np.ones(16), bounds=(0, None), method="highs")
    return float(r.fun)


def analyse():
    global DICTS
    from experiments.spike269 import dictionaries
    DICTS = dictionaries()
    S = json.loads(RAW.read_text())
    res = {"n_tables": len(S["tables"]), "mae_geodesic": {}, "mae_linear": {}, "noise": {}, "rho_tropical": {}}
    for arm in ("tanh", "relu"):
        A = S[arm]
        up = {b: np.maximum(np.array(A[str(b)]["up"]), FLOOR) for b in (0.0, *MID, 4.0)}
        dn = {b: np.maximum(np.array(A[str(b)]["dn"]), FLOOR) for b in (0.0, *MID, 4.0)}
        p = {b: up[b] / (up[b] + dn[b]) for b in up}
        eg, el = [], []
        for b in MID:
            s = b / 4.0
            gu = up[0.0] ** (1 - s) * up[4.0] ** s
            gd = dn[0.0] ** (1 - s) * dn[4.0] ** s
            eg.append(np.abs(gu / (gu + gd) - p[b]))
            el.append(np.abs((1 - s) * p[0.0] + s * p[4.0] - p[b]))
        res["mae_geodesic"][arm] = float(np.mean(eg))
        res["mae_linear"][arm] = float(np.mean(el))
        res["noise"][arm] = float(np.mean([A[str(b)]["half_gap"] for b in MID]))
        logit4 = np.log(p[4.0]) - np.log1p(-p[4.0] + 1e-12)
        gap_bug = np.array(A["lp"]) - np.array(A["lp1"])          # measurement bug kept for the record: identically 0
        res.setdefault("rho_tropical_bug", {})[arm] = None if np.ptp(gap_bug) == 0 else float(spearmanr(logit4, gap_bug)[0])
        Phi, cost = DICTS[arm]
        gap = np.array([lp_full(t & ~1, Phi, cost) - lp_full(t | 1, Phi, cost) for t in S["tables"]])
        res["rho_tropical"][arm] = float(spearmanr(logit4, gap)[0])
    r6 = lambda v: round(v, 6)
    d = {a: res["mae_linear"][a] - res["mae_geodesic"][a] for a in ("tanh", "relu")}
    rho = res["rho_tropical"]
    res["geodesic_gain"] = d
    res["verdicts"] = {
        "H272.1": "HELD" if all(r6(v) >= 0.005 for v in d.values()) else "BROKEN" if all(v < 0 for v in d.values()) else "NEITHER",
        "H272.2": "HELD" if all(r6(v) >= 0.8 for v in rho.values()) else "BROKEN" if any(v < 0.5 for v in rho.values()) else "NEITHER",
    }
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
