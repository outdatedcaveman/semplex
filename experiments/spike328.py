"""Spike 328: is the retained inert weight on parity-gap tasks hidden by cancellation across units (L3 mechanism, after
Codex P745 on hiding costs)? Same tasks/training as Spike 325 (same seeds); per-run cancellation index recorded.

python -m experiments.spike328 run      -> experiments/results/spike328_runs.json
python -m experiments.spike328 analyse  -> experiments/results/spike328.json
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
        Z = rows @ W1[r].T + b1[r]
        dpre = (1 - np.tanh(Z) ** 2)                      # (rows, H) local slopes
        # first-order effect of the inert inputs on the output pre-activation, per row:
        # sum_i v_i * tanh'(z_i) * w_inert_i  (a vector in R^U per row); cancellation index compares it with the
        # sum of the per-unit magnitudes, over live units
        livei = [i for i in range(H) if live[i]]
        if livei:
            eff = np.einsum("ni,i,ij->nj", dpre[:, livei], W2[r, livei], W1[r, livei, M:])
            mag = np.einsum("ni,i,i->n", dpre[:, livei], np.abs(W2[r, livei]), ine[livei])
            C = float(np.mean(np.linalg.norm(eff, axis=1)) / max(np.mean(mag), 1e-12))
            ratio = float(np.median([ine[i] / max(rel[i], 1e-12) for i in livei]))
        else:
            C, ratio = None, None
        res.append({"task": f, "group": g, "seed": s, "converged": bool(np.all(np.sign(out[r]) == T[r])),
                    "live_width": int(sum(live)), "cancel": C, "median_ratio_live": ratio})
    (RES / "spike328_runs.json").write_text(json.dumps({"pairs": pairs, "runs": res}, indent=0))


def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def analyse():
    d = json.loads((RES / "spike328_runs.json").read_text())
    ok = [x for x in d["runs"] if x["converged"] and x["cancel"] is not None]
    CA = [x["cancel"] for x in ok if x["group"] == "A"]; CN = [x["cancel"] for x in ok if x["group"] == "N"]
    rC = float(np.median(CA) / np.median(CN))
    rho = spearman(np.array([x["median_ratio_live"] for x in ok]), -np.array([x["cancel"] for x in ok]))
    v1 = "HELD" if rC <= 0.9 else "BROKEN" if rC >= 1.0 else "NEITHER"
    v2 = "HELD" if rho >= 0.2 else "BROKEN" if rho <= 0 else "NEITHER"
    out = {"n_runs": len(ok), "median_cancel_A": float(np.median(CA)), "median_cancel_N": float(np.median(CN)),
           "ratio_A_over_N": rC, "spearman_ratio_vs_cancellation": rho, "verdicts": {"H328.1": v1, "H328.2": v2}}
    (RES / "spike328.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(2)
    else:
        analyse()
