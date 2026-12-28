"""Spike 325: mechanism of the parity-gap learning effect (L3): do units with more relevant-input slack keep more inert weight?
Same tasks, matching and training as Spike 322 (u = 2), new seeds; per-unit margins recorded.

python -m experiments.spike325 run      -> experiments/results/spike325_runs.json
python -m experiments.spike325 analyse  -> experiments/results/spike325.json
"""
from __future__ import annotations

import itertools
import json
import sys

import numpy as np

from experiments.spike302 import ROOT, M
from experiments.spike317 import classes

RES = ROOT / "experiments" / "results"
H, LR, STEPS, INIT, SEEDS = 8, 0.05, 30000, 0.05, 3


def real_width2():
    """4-input functions computable by two real-weight threshold units and a threshold gate."""
    L = set()
    for a in itertools.product(range(-5, 6), repeat=M):
        vals = [sum(a[j] for j in range(M) if x >> j & 1) for x in range(16)]
        for t in sorted(set(vals)) + [max(vals) + 1]:
            L.add(sum(1 << x for x in range(16) if vals[x] >= t))
    L = np.array(sorted(L), dtype=np.int64)
    gates = set()
    for v1, v2, t in itertools.product(range(-2, 3), range(-2, 3), range(-4, 6)):
        gates.add(sum(1 << (a | b << 1) for a in (0, 1) for b in (0, 1) if v1 * a + v2 * b >= t))
    out = set(L.tolist())
    for g in gates:
        # f = OR over rows; vectorised over all pairs (h1, h2)
        b = [(g >> k) & 1 for k in range(4)]
        H1 = L[:, None]; H2 = L[None, :]
        f = np.zeros((len(L), len(L)), dtype=np.int64)
        for k, (pa, pb) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            if b[k]:
                A = H1 if pa else (~H1 & 0xFFFF); B = H2 if pb else (~H2 & 0xFFFF)
                f |= A & B
        out |= set(np.unique(f).tolist())
    return out


def task_list():
    cl, c0 = classes()
    from experiments.spike302 import single_neuron
    from experiments.spike311 import FULL
    w2 = {int(l.split()[2]) for l in (ROOT / "experiments/results/spike291_raw/A_u0.txt").read_text().split("\n") if l.strip()}
    sn = single_neuron(M)
    three = {f for f, c in c0.items() if c > 0 and f not in w2 and f not in sn and f not in (0, FULL)}
    rw2 = real_width2()
    absorb = set(cl["slice_gap"]) | set(cl["weight2"])
    pool = sorted(three - absorb)
    rng = np.random.default_rng(322)
    used, out = set(), []
    for f in cl["slice_gap"]:
        key = (bin(f).count("1"), f in rw2)
        cands = [g for g in pool if (bin(g).count("1"), g in rw2) == key and g not in used]
        g = int(rng.choice(cands)); used.add(g)
        out.append({"absorbing": f, "match": g, "popcount": key[0], "real_width2": key[1]})
    return out


def run(U):
    pairs = task_list()
    tk = [(p["absorbing"], "A") for p in pairs] + [(p["match"], "N") for p in pairs]
    n = M + U
    rows = np.array([[1.0 if (r >> j) & 1 else -1.0 for j in range(n)] for r in range(1 << n)])
    xidx = np.arange(1 << n) & ((1 << M) - 1)
    runs = [(f, g, s) for (f, g) in tk for s in range(SEEDS)]
    R = len(runs)
    T = np.array([[1.0 if (f >> int(x)) & 1 else -1.0 for x in xidx] for f, g, s in runs])
    rng = np.random.default_rng(32500 + U)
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
    for r, (f, g, s) in enumerate(runs):
        live = []
        for i in range(H):
            Ha = Hh[r].copy(); Ha[:, i] = Ha[:, i].mean()
            live.append(bool(np.any(np.sign(Ha @ W2[r] + b2[r]) != np.sign(out[r]))))
        ine = np.linalg.norm(W1[r, :, M:], axis=1); rel = np.linalg.norm(W1[r, :, :M], axis=1)
        xs = rows[:, :M]
        units = []
        for i in range(H):
            if not live[i]:
                continue
            zrel = xs @ W1[r, i, :M] + b1[r, i]
            units.append({"ratio": float(ine[i] / max(rel[i], 1e-12)),
                          "margin": float(np.min(np.abs(zrel)) / max(rel[i], 1e-12))})
        res.append({"task": f, "group": g, "seed": s, "converged": bool(np.all(np.sign(out[r]) == T[r])),
                    "live_width": int(sum(live)), "units": units})
    (RES / "spike325_runs.json").write_text(json.dumps({"pairs": pairs, "runs": res}, indent=0))


def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def analyse():
    d = json.loads((RES / "spike325_runs.json").read_text())
    U = [(x["group"], x["task"], x["live_width"], u["ratio"], u["margin"]) for x in d["runs"] if x["converged"] for u in x["units"]]
    ratio = np.array([u[3] for u in U]); marg = np.array([u[4] for u in U]); grp = np.array([1.0 if u[0] == "A" else 0.0 for u in U])
    rho = spearman(ratio, marg)
    # task-level permutation for rho is unnecessary for sign; use a unit-level permutation p for reference
    rng = np.random.default_rng(3250)
    p_rho = (1 + sum(spearman(ratio, rng.permutation(marg)) >= rho for _ in range(500))) / 501
    mA = float(np.median(marg[grp == 1])); mN = float(np.median(marg[grp == 0]))
    # regression of log ratio on group, with and without log margin
    y = np.log(ratio); lm = np.log(np.maximum(marg, 1e-6))
    X0 = np.column_stack([np.ones_like(y), grp]); X1 = np.column_stack([np.ones_like(y), grp, lm])
    b0 = np.linalg.lstsq(X0, y, rcond=None)[0]; b1 = np.linalg.lstsq(X1, y, rcond=None)[0]
    shrink = float(1 - b1[1] / b0[1]) if b0[1] != 0 else None
    v1 = "HELD" if (rho >= 0.2 and p_rho < 0.01) else "BROKEN" if rho <= 0 else "NEITHER"
    v2 = "HELD" if mA / mN >= 1.10 else "BROKEN" if mA / mN <= 1.0 else "NEITHER"
    v3 = "HELD" if (shrink is not None and b0[1] > 0 and shrink >= 0.5) else "BROKEN" if (shrink is not None and shrink <= 0.1) else "NEITHER"
    out = {"n_units": len(U), "spearman_ratio_margin": rho, "p_rho": p_rho, "median_margin_A": mA, "median_margin_N": mN,
           "group_effect_log": float(b0[1]), "group_effect_log_given_margin": float(b1[1]), "margin_coef": float(b1[2]),
           "shrink": shrink, "verdicts": {"H325.1": v1, "H325.2": v2, "H325.3": v3}}
    (RES / "spike325.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(2)
    else:
        analyse()
