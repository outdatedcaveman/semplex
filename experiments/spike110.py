"""Spike 110 (pre-registered in SPIKE_110_REPORT.md): which geometry of the shared belief state is invariant across
learners? Procrustes preserves inter-state distances, so the invariant of P233 is the distance matrix between state
centroids. Compare it, across GRU seeds and readouts (Spike 87 centroids), with future-distinguishability, past-context
and output distances.

  python -m experiments.spike110 run | analyse
"""
from __future__ import annotations

import glob
import itertools
import json
import os
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike110.json"
RAW = ROOT / "experiments" / "results" / "spike110_raw"
GAMMA, K_FUT, PAST, WALK = 0.7, 8, 3, 200_000


def automaton(A):
    D = np.array(A["D"]); Dl = np.vstack([D, np.arange(D.shape[1])[None]]); return Dl, np.array(A["out"])


def d_future(Dl, O):
    """d(q,q') = sum_k gamma^(k-1) P(outputs differ at step k), letters uniform (exact, pair chain)."""
    L, m = Dl.shape; d = np.zeros((m, m))
    for a in range(m):
        for b in range(a + 1, m):
            P = np.zeros((m, m)); P[a, b] = 1.0; s = 0.0
            for k in range(K_FUT):
                Pn = np.zeros((m, m))
                for x in range(L):
                    np.add.at(Pn, (Dl[x][:, None].repeat(m, 1), Dl[x][None, :].repeat(m, 0)), P / L)
                P = Pn; s += GAMMA ** k * P[O[:, None] != O[None, :]].sum()
            d[a, b] = d[b, a] = s
    return d


def d_past(Dl, A, rng):
    """Jensen-Shannon distance between the distributions of the last PAST letters on arrival in each state."""
    L, m = Dl.shape; X = rng.integers(0, L, WALK); q = A["s0"]; hist = np.zeros((m, L ** PAST)) + 1e-9; code = 0
    for t, x in enumerate(X):
        q = Dl[x][q]; code = (code * L + x) % (L ** PAST)
        if t >= PAST:
            hist[q, code] += 1
    Pq = hist / hist.sum(1, keepdims=True); d = np.zeros((m, m))
    for a in range(m):
        for b in range(a + 1, m):
            M = 0.5 * (Pq[a] + Pq[b]); kl = lambda p: float((p * np.log(p / M)).sum())
            d[a, b] = d[b, a] = np.sqrt(max(0.5 * kl(Pq[a]) + 0.5 * kl(Pq[b]), 0))
    return d


def learned(Ce):
    return np.linalg.norm(Ce[:, None, :] - Ce[None, :, :], axis=2)


def ut(M):
    i, j = np.triu_indices(M.shape[0], 1); return M[i, j]


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    P = {A["id"]: A for A in json.load(open(S87.PRED))["automata"]}
    runs = {}
    for f in sorted(glob.glob(os.path.join(S87.RAW, "*.json"))):
        r = json.load(open(f))
        if r["fit"] < 0.99:
            continue
        Ce = np.load(f.replace(".json", "_centroids.npy"))
        if np.isnan(Ce).any():
            continue
        runs.setdefault(r["id"], []).append((os.path.basename(f)[:-5], learned(Ce)))
    rows = []
    for aid, rs in runs.items():
        A = P[aid]; Dl, O = automaton(A); m = Dl.shape[1]
        cand = {"future": d_future(Dl, O), "past": d_past(Dl, A, np.random.default_rng(11_000 + aid)),
                "output": np.abs(O[:, None] - O[None, :]).astype(float)}
        row = {"id": aid, "m": m, "n_runs": len(rs), "cross": [], "fit": {k: [] for k in cand}}
        for (_, a), (_, b) in itertools.combinations(rs, 2):
            row["cross"].append(float(spearmanr(ut(a), ut(b))[0]))
        for _, Dlrn in rs:
            for k, Dc in cand.items():
                v = ut(Dc); row["fit"][k].append(float(spearmanr(ut(Dlrn), v)[0]) if np.ptp(v) > 0 else None)
        rows.append(row)
    (RAW / "rows.json").write_text(json.dumps(rows)); print("automata", len(rows))


def analyse():
    R = [r for r in json.loads((RAW / "rows.json").read_text()) if r["m"] >= 5]
    med = lambda xs: float(np.median([x for x in xs if x is not None])) if any(x is not None for x in xs) else None
    cross = med([c for r in R for c in r["cross"]])
    fut = med([v for r in R for v in r["fit"]["future"]]); past = med([v for r in R for v in r["fit"]["past"]])
    out = med([v for r in R for v in r["fit"]["output"]])
    dfp = med([a - b for r in R for a, b in zip(r["fit"]["future"], r["fit"]["past"]) if a is not None and b is not None])
    dfo = med([a - b for r in R for a, b in zip(r["fit"]["future"], r["fit"]["output"]) if a is not None and b is not None])
    tri = lambda v, hi, lo: "NO VERDICT" if v is None else "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    res = {"n_automata": len(R), "median_cross_learner_rho": cross, "median_rho": {"future": fut, "past": past, "output": out},
           "median_future_minus_past": dfp, "median_future_minus_output": dfo,
           "verdicts": {"H110.1": tri(cross, 0.8, 0.4),
                        "H110.2": "HELD" if fut is not None and fut >= 0.6 and dfp is not None and dfp >= 0.1 else "BROKEN" if dfp is not None and dfp <= 0 else "NEITHER",
                        "H110.3": tri(dfo, 0.1, 0.0)}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
