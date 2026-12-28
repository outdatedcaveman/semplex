"""Spike 337: a real-data consequence of the razor-tail theorem (Theorem 17).

Bayesian perceptron (one threshold unit, scale-invariant likelihood) on the sklearn breast-cancer data
(30 standardised features + intercept), with u added pure-noise N(0, 1) features.
Likelihood: each training label is correct with prob 1 - EPS if y (x . theta) > 0, else EPS (depends on the
direction of theta only).  Priors (i.i.d. on all coordinates): uniform[-1, 1] (bounded), Gaussian N(0, 1), Cauchy.
Sampler: exact coordinate-wise Gibbs (the conditional of one coordinate is a prior density times a step
function with breakpoints at the training points; intervals are drawn exactly, then the point by inverse CDF).

usage: python -m experiments.spike337 check | run | analyse
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results" / "spike337.json"
EPS = 0.1
NTRAIN = 60
SPLITS = 6
US = [0, 30, 100, 300]
SWEEPS, BURN, THIN = 700, 200, 5
PRIORS = {"uniform": 0, "gauss": 1, "cauchy": 2}


@njit(cache=True)
def cdf_mass(kind, a, b):
    if kind == 0:
        lo = max(a, -1.0); hi = min(b, 1.0)
        return max(hi - lo, 0.0) / 2.0
    if kind == 1:
        s = math.sqrt(2.0)
        if a >= 0.0:
            return 0.5 * (math.erfc(a / s) - math.erfc(b / s))
        if b <= 0.0:
            return 0.5 * (math.erfc(-b / s) - math.erfc(-a / s))
        return 1.0 - 0.5 * math.erfc(-a / s) - 0.5 * math.erfc(b / s)
    return (math.atan(b) - math.atan(a)) / math.pi


@njit(cache=True)
def sample_in(kind, a, b, U):
    if kind == 0:
        lo = max(a, -1.0); hi = min(b, 1.0)
        return lo + U * (hi - lo)
    if kind == 2:
        return math.tan(math.atan(a) + U * (math.atan(b) - math.atan(a)))
    lo = max(a, -40.0); hi = min(b, 40.0)
    tot = cdf_mass(1, lo, hi); target = U * tot
    x0, x1 = lo, hi
    for _ in range(80):
        mid = 0.5 * (x0 + x1)
        if cdf_mass(1, lo, mid) < target:
            x0 = mid
        else:
            x1 = mid
    return 0.5 * (x0 + x1)


@njit(cache=True)
def gibbs(C, kind, theta, sweeps, burn, thin, seed, Xte, yte):
    np.random.seed(seed)
    N, d = C.shape
    m = C @ theta
    leps, l1e = math.log(EPS), math.log(1.0 - EPS)
    ntest = Xte.shape[0]
    votes = np.zeros(ntest)
    nkeep = 0
    noise_share = 0.0
    bp = np.empty(N); sg = np.empty(N)
    for sw in range(sweeps):
        for j in range(d):
            r = m - C[:, j] * theta[j]
            n0 = 0  # number correct as t -> -inf
            k = 0
            for i in range(N):
                c = C[i, j]
                if c == 0.0:
                    if r[i] > 0:
                        n0 += 1
                else:
                    if c < 0:
                        n0 += 1
                    bp[k] = -r[i] / c; sg[k] = 1.0 if c > 0 else -1.0; k += 1
            order = np.argsort(bp[:k])
            # intervals: (-inf, b0), (b0, b1), ..., (b_{k-1}, inf)
            nint = k + 1
            logw = np.empty(nint)
            lo = np.empty(nint); hi = np.empty(nint)
            ncur = n0
            prev = -np.inf
            for q in range(nint):
                h = np.inf if q == k else bp[order[q]]
                lo[q] = prev; hi[q] = h
                mass = cdf_mass(kind, prev, h)
                if mass <= 0.0:
                    logw[q] = -np.inf
                else:
                    logw[q] = math.log(mass) + ncur * l1e + (N - ncur) * leps
                if q < k:
                    ncur += 1 if sg[order[q]] > 0 else -1
                    prev = h
            mx = np.max(logw)
            w = np.exp(logw - mx)
            cs = np.cumsum(w)
            uu = np.random.random() * cs[-1]
            q = 0
            while cs[q] < uu:
                q += 1
            t = sample_in(kind, lo[q], hi[q], np.random.random())
            m = r + C[:, j] * t
            theta[j] = t
        if sw >= burn and (sw - burn) % thin == 0:
            pred = Xte @ theta
            for i in range(ntest):
                votes[i] += 1.0 if pred[i] > 0 else -1.0
            nkeep += 1
            tot = 0.0; nz = 0.0
            for j in range(d):
                tot += theta[j] * theta[j]
                if j >= 31:
                    nz += theta[j] * theta[j]
            noise_share += nz / tot
    acc = 0.0
    for i in range(ntest):
        p = 1.0 if votes[i] > 0 else (-1.0 if votes[i] < 0 else 0.0)
        acc += 1.0 if p == yte[i] else (0.5 if p == 0.0 else 0.0)
    return acc / ntest, noise_share / nkeep, votes / nkeep


def data():
    from sklearn.datasets import load_breast_cancer
    X, y = load_breast_cancer(return_X_y=True)
    X = (X - X.mean(0)) / X.std(0)
    return X, np.where(y == 1, 1.0, -1.0)


def one(prior, u, split, sweeps=SWEEPS, burn=BURN):
    X, y = data()
    rng = np.random.default_rng(10_000 + split)
    noise = rng.standard_normal((X.shape[0], u))
    Xf = np.hstack([np.ones((X.shape[0], 1)), X, noise])
    idx = rng.permutation(X.shape[0]); tr, te = idx[:NTRAIN], idx[NTRAIN:]
    C = Xf[tr] * y[tr, None]
    kind = PRIORS[prior]
    theta0 = np.zeros(Xf.shape[1]); theta0[0] = 1e-3 if prior != "uniform" else 1e-3
    seed = 337_000 + 100 * split + 10 * kind + (u % 7)
    acc, share, _ = gibbs(np.ascontiguousarray(C), kind, theta0, sweeps, burn, THIN, seed,
                          np.ascontiguousarray(Xf[te]), y[te])
    return acc, share


def check():
    # (a) sampler validity on a 1-coordinate toy: exact posterior of one coordinate with others fixed is what
    #     gibbs draws; check the long-run mean of a 2-d problem against numerical integration.
    rng = np.random.default_rng(1)
    C = rng.standard_normal((8, 2))
    out = {}
    for prior, kind in PRIORS.items():
        th = np.zeros(2); th[0] = 1e-3
        Xte = np.array([[1.0, 0.0]]); yte = np.array([1.0])
        _, _, vt = gibbs(C, kind, th, 200000, 1000, 1, 7, Xte, yte)
        gibbs_p = (1 + vt[0]) / 2
        # direct numerical posterior P(theta_1 > 0) on a grid
        if kind == 0:
            g = np.linspace(-1, 1, 801); lp = np.zeros_like(g)
        else:
            g = np.linspace(-30, 30, 3001) if kind == 1 else np.tan(np.linspace(-1.55, 1.55, 3001))
            lp = -0.5 * g ** 2 if kind == 1 else -np.log1p(g ** 2)
        G1, G2 = np.meshgrid(g, g, indexing="ij")
        M = C[:, 0, None, None] * G1 + C[:, 1, None, None] * G2
        ll = np.where(M > 0, math.log(1 - EPS), math.log(EPS)).sum(0)
        if kind == 2:
            dg = np.gradient(g); W = np.outer(dg, dg)
        else:
            W = np.ones_like(G1)
        lw = ll + lp[:, None] + lp[None, :] + np.log(W)
        w = np.exp(lw - lw.max())
        out[prior] = {"exact_P_theta1_pos": float(w[G1 > 0].sum() / w.sum()), "gibbs_P_theta1_pos": float(gibbs_p)}
    out["timing_note"] = "see run"
    import time
    t0 = time.time(); one("gauss", 300, 0, sweeps=50, burn=10); out["sec_per_50_sweeps_u300"] = time.time() - t0
    print(json.dumps(out, indent=1))


def run():
    res = {"US": US, "SPLITS": SPLITS, "cells": {}}
    for u in US:
        for prior in PRIORS:
            accs, shares = [], []
            for s in range(SPLITS):
                a, sh = one(prior, u, s)
                accs.append(a); shares.append(sh)
            res["cells"][f"{prior}_{u}"] = {"acc": accs, "noise_share": shares}
            print(prior, u, np.mean(accs), np.mean(shares), flush=True)
    RES.parent.mkdir(exist_ok=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text())
    c = res["cells"]; U = max(US)
    acc = {p: np.array(c[f"{p}_{U}"]["acc"]) for p in PRIORS}
    acc0 = {p: np.array(c[f"{p}_0"]["acc"]) for p in PRIORS}
    sh = {p: float(np.mean(c[f"{p}_{U}"]["noise_share"])) for p in PRIORS}
    d_cg = acc["cauchy"] - acc["gauss"]; d_gu = acc["gauss"] - acc["uniform"]
    drop = {p: float(np.mean(acc0[p] - acc[p])) for p in PRIORS}
    v = {
        "H337.1": "HELD" if (d_cg.mean() > 0 and d_gu.mean() > 0) else "BROKEN",
        "H337.2": "HELD" if (drop["uniform"] > drop["gauss"] > drop["cauchy"]) else "BROKEN",
        "H337.3": "HELD" if (sh["uniform"] > sh["gauss"] > sh["cauchy"]) else "BROKEN",
    }
    an = {"mean_acc": {f"{p}_{u}": float(np.mean(c[f"{p}_{u}"]["acc"])) for p in PRIORS for u in US},
          "noise_share": {f"{p}_{u}": float(np.mean(c[f"{p}_{u}"]["noise_share"])) for p in PRIORS for u in US},
          "d_cauchy_gauss": d_cg.tolist(), "d_gauss_uniform": d_gu.tolist(), "drop": drop}
    res["analysis"] = an; res["verdicts"] = v
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({"verdicts": v, "analysis": an}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
