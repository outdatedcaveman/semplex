"""Spike 341: depth as a tail exponent on real data (research/RAZOR_LAW.md Proposition 19).

Bayesian perceptron on sklearn breast-cancer (as Spike 337: 30 standardised features + intercept + u N(0,1) noise
features, 60 training points, label-noise likelihood eps = 0.1, scale invariant).  Each weight is a product of L
independent N(0,1) factors (deep diagonal factorisation), L = 1, 2, 3.  Exact Gibbs on each factor: given the other
factors c, theta_j = c w is linear in w, so the conditional of w is N(0,1) times a step function (Spike 337's sampler).
usage: python -m experiments.spike341 check | run | analyse
"""
import json, math, sys
from pathlib import Path
import numpy as np
from numba import njit
from experiments.spike337 import cdf_mass, sample_in, data, EPS, NTRAIN

RES = Path(__file__).resolve().parent / "results" / "spike341.json"
LS = [1, 2, 3]; US = [0, 100, 300]; SPLITS = 6
SWEEPS, BURN, THIN = 900, 300, 6


@njit(cache=True)
def gibbs_deep(C, W, sweeps, burn, thin, seed, Xte, yte):
    np.random.seed(seed)
    N, d = C.shape; Ld = W.shape[1]
    theta = np.ones(d)
    for j in range(d):
        for l in range(Ld):
            theta[j] *= W[j, l]
    m = C @ theta
    leps, l1e = math.log(EPS), math.log(1.0 - EPS)
    votes = np.zeros(Xte.shape[0]); nkeep = 0; share = 0.0
    bp = np.empty(N); sg = np.empty(N)
    for sw in range(sweeps):
        for j in range(d):
            for l in range(Ld):
                c = 1.0
                for l2 in range(Ld):
                    if l2 != l:
                        c *= W[j, l2]
                if c == 0.0:
                    continue
                r = m - C[:, j] * theta[j]
                n0 = 0; k = 0
                for i in range(N):
                    cc = C[i, j] * c
                    if cc == 0.0:
                        if r[i] > 0:
                            n0 += 1
                    else:
                        if cc < 0:
                            n0 += 1
                        bp[k] = -r[i] / cc; sg[k] = 1.0 if cc > 0 else -1.0; k += 1
                order = np.argsort(bp[:k]); nint = k + 1
                logw = np.empty(nint); lo = np.empty(nint); hi = np.empty(nint)
                ncur = n0; prev = -np.inf
                for q in range(nint):
                    h = np.inf if q == k else bp[order[q]]
                    lo[q] = prev; hi[q] = h
                    mass = cdf_mass(1, prev, h)
                    logw[q] = -np.inf if mass <= 0.0 else math.log(mass) + ncur * l1e + (N - ncur) * leps
                    if q < k:
                        ncur += 1 if sg[order[q]] > 0 else -1
                        prev = h
                w = np.exp(logw - np.max(logw)); cs = np.cumsum(w)
                uu = np.random.random() * cs[-1]; q = 0
                while cs[q] < uu:
                    q += 1
                wn = sample_in(1, lo[q], hi[q], np.random.random())
                W[j, l] = wn
                theta[j] = c * wn
                m = r + C[:, j] * theta[j]
        if sw >= burn and (sw - burn) % thin == 0:
            pred = Xte @ theta
            for i in range(Xte.shape[0]):
                votes[i] += 1.0 if pred[i] > 0 else -1.0
            nkeep += 1
            tot = 0.0; nz = 0.0
            for j in range(d):
                tot += theta[j] ** 2
                if j >= 31:
                    nz += theta[j] ** 2
            share += nz / tot
    acc = 0.0
    for i in range(Xte.shape[0]):
        p = 1.0 if votes[i] > 0 else (-1.0 if votes[i] < 0 else 0.0)
        acc += 1.0 if p == yte[i] else (0.5 if p == 0.0 else 0.0)
    return acc / Xte.shape[0], share / nkeep, votes / nkeep


def one(Ld, u, split, sweeps=SWEEPS, burn=BURN):
    X, y = data()
    rng = np.random.default_rng(10_000 + split)          # same splits and noise as Spike 337
    noise = rng.standard_normal((X.shape[0], u))
    Xf = np.hstack([np.ones((X.shape[0], 1)), X, noise])
    idx = rng.permutation(X.shape[0]); tr, te = idx[:NTRAIN], idx[NTRAIN:]
    C = np.ascontiguousarray(Xf[tr] * y[tr, None])
    W = np.random.default_rng(341_000 + 100 * split + 10 * Ld + u % 7).standard_normal((Xf.shape[1], Ld))
    acc, share, _ = gibbs_deep(C, W, sweeps, burn, THIN, 341_000 + 100 * split + 10 * Ld + u % 7,
                               np.ascontiguousarray(Xf[te]), y[te])
    return acc, share


def check():
    # 2-d toy: P(theta_1 > 0) under the exact posterior with product-of-2 priors (numerical) vs the sampler
    # reference: importance sampling from the product-of-2 prior, weighted by the likelihood
    rng = np.random.default_rng(1); C = rng.standard_normal((8, 2))
    r2 = np.random.default_rng(2)
    th = r2.standard_normal((4_000_000, 2)) * r2.standard_normal((4_000_000, 2))
    M = th @ C.T
    ll = np.where(M > 0, math.log(1 - EPS), math.log(EPS)).sum(1); w = np.exp(ll - ll.max())
    exact = float((w * (th[:, 0] > 0)).sum() / w.sum())
    W = rng.standard_normal((2, 2))
    _, _, vt = gibbs_deep(C, W, 200000, 1000, 1, 7, np.array([[1.0, 0.0]]), np.array([1.0]))
    import time
    t0 = time.time(); one(3, 300, 0, sweeps=60, burn=10)
    print(json.dumps({"exact_P_theta1_pos_L2": exact, "gibbs_P_theta1_pos_L2": float((1 + vt[0]) / 2),
                      "sec_per_60_sweeps_L3_u300": time.time() - t0}, indent=1))


def run():
    res = {"cells": {}}
    for u in US:
        for Ld in LS:
            a, s = zip(*[one(Ld, u, sp) for sp in range(SPLITS)])
            res["cells"][f"L{Ld}_{u}"] = {"acc": list(a), "noise_share": list(s)}
            print(Ld, u, np.mean(a), np.mean(s), flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); c = res["cells"]
    m = lambda k, f: float(np.mean(c[k][f]))
    acc = {L: m(f"L{L}_300", "acc") for L in LS}; sh = {L: m(f"L{L}_300", "noise_share") for L in LS}
    drop = {L: m(f"L{L}_0", "acc") - acc[L] for L in LS}
    v = {"H341.1": sh[1] > sh[2] > sh[3], "H341.2": acc[3] > acc[2] > acc[1], "H341.3": drop[1] > drop[2] > drop[3]}
    v = {k: ("HELD" if x else "BROKEN") for k, x in v.items()}
    res.update(verdicts=v, acc300=acc, share300=sh, drop=drop,
               table={k: {"acc": m(k, "acc"), "share": m(k, "noise_share")} for k in c})
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "acc300", "share300", "drop", "table"]}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
