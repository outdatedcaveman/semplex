"""Spike 294: exhaustive test of Theorem 4's inert-support bounds for [2,1] threshold networks.

python -m experiments.spike294 run   -> experiments/results/spike294.json
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike294.json"
CONFIGS = {"A": (1, 1, 8), "B": (1, 2, 6), "C": (2, 1, 5)}  # name: (W, m, u_max)
CUT_SECONDS = 1800


def tables(W, m, u):
    """distinct neuron truth tables (packed uint64 words) with max |supp b| and max ||b||_1"""
    n = m + u
    R = 1 << n
    bits = ((np.arange(R)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int64)  # R x n
    wts = np.array(list(itertools.product(range(-W, W + 1), repeat=n)), dtype=np.int64)  # K x n
    S = wts @ bits.T  # K x R
    supp = (wts[:, m:] != 0).sum(axis=1)
    l1 = np.abs(wts[:, m:]).sum(axis=1)
    nw = (R + 63) // 64
    packs, sp, ll = [], [], []
    for t in range(-n * W, n * W + 2):
        B = (S >= t).astype(np.uint8)
        pad = np.zeros((B.shape[0], nw * 64), dtype=np.uint8); pad[:, :R] = B
        P = np.packbits(pad, axis=1, bitorder="little").view(np.uint64)  # K x nw
        packs.append(P); sp.append(supp); ll.append(l1)
    P = np.concatenate(packs); sp = np.concatenate(sp); ll = np.concatenate(ll)
    uniq, inv = np.unique(P, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    msupp = np.full(len(uniq), -1, dtype=np.int64); ml1 = np.full(len(uniq), -1, dtype=np.int64)
    np.maximum.at(msupp, inv, sp); np.maximum.at(ml1, inv, ll)
    return uniq, msupp, ml1


def lift_info(T, m, R):
    """for packed tables T (N x nw): (is_lift_of_nonconstant) boolean array"""
    q = 1 << m
    mask = np.uint64((1 << q) - 1)
    p = T[:, 0] & mask
    reps = min(64, R) // q
    rep = np.uint64(sum(1 << (j * q) for j in range(reps)))
    full = p * rep
    ok = np.ones(len(T), dtype=bool)
    for w in range(T.shape[1]):
        ok &= T[:, w] == full
    ok &= (p != 0) & (p != mask)
    return ok


def run_one(W, m, u):
    n = m + u
    R = 1 << n
    T, msupp, ml1 = tables(W, m, u)
    lifted = lift_info(T, m, R)
    a_bound = 0 if W == 1 else m * W - 1
    a_max = int(ml1[lifted].max()) if lifted.any() else None
    a_viol = int((ml1[lifted] > a_bound).sum())
    # (b): M = max over valid pairs of min(msupp1, msupp2); search k downward
    M = None
    pairs_checked = 0
    for k in range(u, -1, -1):
        idx = np.nonzero(msupp >= k)[0]
        Tk = T[idx]
        found = False
        for i in range(len(Tk)):
            A = Tk[i:] & Tk[i]
            pairs_checked += len(A)
            if lift_info(A, m, R).any():
                found = True
                break
        if found:
            M = k
            break
    return {"W": W, "m": m, "u": u, "n_tables": int(len(T)), "n_lifted_tables": int(lifted.sum()),
            "a_bound": a_bound, "a_max_l1": a_max, "a_violations": a_viol,
            "b_bound": 2 * m * W - 1, "M": M, "pairs_checked": pairs_checked,
            "b_violation": (M is not None and M > 2 * m * W - 1)}


def run():
    res, cuts = [], {}
    for name, (W, m, umax) in CONFIGS.items():
        for u in range(1, umax + 1):
            t0 = time.time()
            r = run_one(W, m, u)
            r["config"] = name; r["seconds"] = round(time.time() - t0, 1)
            res.append(r)
            print(json.dumps(r), flush=True)
            if r["seconds"] > CUT_SECONDS and u < umax:
                cuts[name] = u
                break
    h1 = "BROKEN" if any(r["b_violation"] for r in res) else "HELD"
    h2 = "BROKEN" if any(r["a_violations"] for r in res) else "HELD"
    B = [r for r in res if r["config"] == "B"]
    MB = B[-1]["M"] if B else None
    h3 = "NO VERDICT" if MB is None else "HELD" if MB >= 3 else "BROKEN" if MB <= 1 else "NEITHER"
    out = {"configs": CONFIGS, "cuts": cuts, "results": res,
           "M_configB_largest_u": MB, "verdicts": {"H294.1": h1, "H294.2": h2, "H294.3": h3}}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out["verdicts"]))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
