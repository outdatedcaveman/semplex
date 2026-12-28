"""Spike 319: inert weight retained by GD on absorbing vs matched non-absorbing three-neuron tasks (m = 4, u = 2).

python -m experiments.spike319 run      -> experiments/results/spike319_runs.json
python -m experiments.spike319 analyse  -> experiments/results/spike319.json
"""
from __future__ import annotations

import json
import sys

import numpy as np

from experiments.spike302 import ROOT, M
from experiments.spike317 import classes

RES = ROOT / "experiments" / "results"
H, LR, STEPS, INIT, SEEDS, U = 8, 0.05, 30000, 0.05, 2, 2


def task_list():
    cl, c0 = classes()
    from experiments.spike302 import single_neuron
    from experiments.spike311 import FULL
    w2 = {int(l.split()[2]) for l in (ROOT / "experiments/results/spike291_raw/A_u0.txt").read_text().split("\n") if l.strip()}
    sn = single_neuron(M)
    three = {f for f, c in c0.items() if c > 0 and f not in w2 and f not in sn and f not in (0, FULL)}
    absorb = [(f, "slice_gap") for f in cl["slice_gap"]] + [(f, "weight2") for f in cl["weight2"]]
    pool = sorted(three - set(cl["slice_gap"]) - set(cl["weight2"]))
    rng = np.random.default_rng(319)
    used, out = set(), []
    for f, k in absorb:
        cands = [g for g in pool if bin(g).count("1") == bin(f).count("1") and g not in used]
        g = int(rng.choice(cands)); used.add(g)
        out.append({"absorbing": f, "class": k, "match": g})
    return out


def run():
    pairs = task_list()
    tk = [(p["absorbing"], "A", p["class"]) for p in pairs] + [(p["match"], "N", p["class"]) for p in pairs]
    n = M + U
    rows = np.array([[1.0 if (r >> j) & 1 else -1.0 for j in range(n)] for r in range(1 << n)])
    xidx = np.arange(1 << n) & ((1 << M) - 1)
    runs = [(f, g, k, s) for (f, g, k) in tk for s in range(SEEDS)]
    R = len(runs)
    T = np.array([[1.0 if (f >> int(x)) & 1 else -1.0 for x in xidx] for f, g, k, s in runs])
    rng = np.random.default_rng(31900)
    W1 = rng.normal(0, INIT, (R, H, n)); b1 = np.zeros((R, H))
    W2 = rng.normal(0, INIT, (R, H)); b2 = np.zeros(R)
    NR = rows.shape[0]
    for _ in range(STEPS):
        Z = np.einsum("rhi,ni->rnh", W1, rows) + b1[:, None, :]
        Hh = np.tanh(Z)
        out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
        err = (out - T) / NR
        gW2 = np.einsum("rn,rnh->rh", err, Hh); gb2 = err.sum(axis=1)
        dZ = err[:, :, None] * W2[:, None, :] * (1 - Hh ** 2)
        gW1 = np.einsum("rnh,ni->rhi", dZ, rows); gb1 = dZ.sum(axis=1)
        W1 -= LR * gW1; b1 -= LR * gb1; W2 -= LR * gW2; b2 -= LR * gb2
    Hh = np.tanh(np.einsum("rhi,ni->rnh", W1, rows) + b1[:, None, :])
    out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
    res = []
    for r, (f, g, k, s) in enumerate(runs):
        live = []
        for i in range(H):
            Ha = Hh[r].copy(); Ha[:, i] = Ha[:, i].mean()
            live.append(bool(np.any(np.sign(Ha @ W2[r] + b2[r]) != np.sign(out[r]))))
        ine = np.linalg.norm(W1[r, :, M:], axis=1); rel = np.linalg.norm(W1[r, :, :M], axis=1)
        ratios = [float(ine[i] / max(rel[i], 1e-12)) for i in range(H) if live[i]]
        res.append({"task": f, "group": g, "class": k, "seed": s, "converged": bool(np.all(np.sign(out[r]) == T[r])),
                    "live_width": int(sum(live)), "median_ratio_live": float(np.median(ratios)) if ratios else None})
    (RES / "spike319_runs.json").write_text(json.dumps({"pairs": pairs, "runs": res}, indent=0))


def mw_one_sided(a, b):
    """P(X > Y) U-test, normal approximation with tie correction ignored (continuous data)."""
    a, b = np.asarray(a), np.asarray(b)
    allv = np.concatenate([a, b]); ranks = allv.argsort().argsort() + 1.0
    ra = ranks[: len(a)].sum(); n1, n2 = len(a), len(b)
    U1 = ra - n1 * (n1 + 1) / 2
    mu, sd = n1 * n2 / 2, np.sqrt(n1 * n2 * (n1 + n2 + 1) / 12)
    from math import erfc, sqrt
    z = (U1 - mu) / sd
    return float(0.5 * erfc(z / sqrt(2))), float(U1 / (n1 * n2))


def analyse():
    d = json.loads((RES / "spike319_runs.json").read_text())
    per = {}
    for x in d["runs"]:
        if x["converged"] and x["median_ratio_live"] is not None:
            per.setdefault((x["group"], x["class"], x["task"]), []).append(x["median_ratio_live"])
    m = {k: float(np.mean(v)) for k, v in per.items()}
    def grp(g, cls=None):
        return [v for (gg, c, t), v in m.items() if gg == g and (cls is None or c == cls)]
    A, N = grp("A"), grp("N")
    ratio = float(np.median(A) / np.median(N)); p, auc = mw_one_sided(A, N)
    v1 = "HELD" if (ratio >= 1.10 and p < 0.01) else "BROKEN" if ratio <= 1.00 else "NEITHER"
    sub = {c: float(np.median(grp("A", c)) / np.median(grp("N", c))) for c in ("slice_gap", "weight2")}
    v2 = "HELD" if all(r >= 1.05 for r in sub.values()) else "BROKEN" if any(r <= 0.95 for r in sub.values()) else "NEITHER"
    conv = {g: float(np.mean([x["converged"] for x in d["runs"] if x["group"] == g])) for g in ("A", "N")}
    lw = {g: float(np.mean([x["live_width"] for x in d["runs"] if x["group"] == g and x["converged"]])) for g in ("A", "N")}
    out = {"median_A": float(np.median(A)), "median_N": float(np.median(N)), "ratio": ratio, "p_one_sided": p, "auc": auc,
           "subgroup_ratio": sub, "converged": conv, "mean_live_width": lw, "n_tasks": {"A": len(A), "N": len(N)},
           "verdicts": {"H319.1": v1, "H319.2": v2}}
    (RES / "spike319.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run()
    else:
        analyse()
