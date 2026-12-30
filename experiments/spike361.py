"""Spike 361 (pre-registered in SPIKE_361_REPORT.md): code prior vs network prior (Proposal A, research/NEXT_DIRECTIONS.md).

Code prior: the exact distribution over all 2^16 four-input truth tables computed by a random formula from the grammar
  E -> x_i (prob q, i uniform in 1..4) | NOT E | E AND E | E OR E (each (1-q)/3),
i.e. the fixed point P = q L + (1-q)/3 (NOT P + P AND P + P OR P).  AND/OR convolutions of truth tables are computed
exactly with superset / subset zeta transforms on 16-bit masks.  Primary q = 0.5; q = 0.45 and 0.6 reported.
Compared on Spike 348's rows (Spike 139's nets, 200 tasks x 16 completions) with Spike 352's network prior.
  python -m experiments.spike361 check | run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike361.json"
CODE = ROOT / "experiments" / "results" / "spike361_code_prior.npy"
PRIOR = ROOT / "experiments" / "results" / "spike352_prior.npy"
ROWS = ROOT / "experiments" / "results" / "spike348_rows.json"
n, K, NF = 4, 16, 1 << 16
QS = (0.5, 0.45, 0.6)
PTS = S36.pts(n)                                   # PTS[x, i] = bit i of input x (bit order of Spikes 139/210/348)


def leaves():
    L = np.zeros(NF)
    for i in range(n):
        L[sum(int(PTS[x, i]) << x for x in range(K))] += 1 / n
    return L


def zeta_sup(h):      # Z(S) = sum_{T superset of S} h(T)
    h = h.copy()
    for b in range(K):
        m = 1 << b; idx = np.arange(NF); lo = idx[(idx & m) == 0]
        h[lo] += h[lo | m]
    return h


def mobius_sup(h):
    h = h.copy()
    for b in range(K):
        m = 1 << b; idx = np.arange(NF); lo = idx[(idx & m) == 0]
        h[lo] -= h[lo | m]
    return h


def zeta_sub(h):      # Z(S) = sum_{T subset of S} h(T)
    h = h.copy()
    for b in range(K):
        m = 1 << b; idx = np.arange(NF); hi = idx[(idx & m) != 0]
        h[hi] += h[hi ^ m]
    return h


def mobius_sub(h):
    h = h.copy()
    for b in range(K):
        m = 1 << b; idx = np.arange(NF); hi = idx[(idx & m) != 0]
        h[hi] -= h[hi ^ m]
    return h


NOT_IDX = (NF - 1) ^ np.arange(NF)


def code_prior(q, iters=400, tol=1e-15):
    L = leaves(); P = q * L
    for _ in range(iters):
        AND = mobius_sup(zeta_sup(P) ** 2); OR = mobius_sub(zeta_sub(P) ** 2)
        Pn = q * L + (1 - q) / 3 * (P[NOT_IDX] + AND + OR)
        if np.abs(Pn - P).max() < tol:
            P = Pn; break
        P = Pn
    return np.clip(P, 0, None)


def check():
    P = code_prior(0.5)
    out = {"mass": float(P.sum()), "x1": float(P[sum(int(PTS[x, 0]) << x for x in range(K))]),
           "and_x1x2": float(P[sum(int(PTS[x, 0] & PTS[x, 1]) << x for x in range(K))]),
           "support": int((P > 1e-30).sum())}
    # brute-force check of the AND convolution on a random small vector
    rng = np.random.default_rng(0); a = rng.random(NF) * (rng.random(NF) < 0.001); b = rng.random(NF) * (rng.random(NF) < 0.001)
    fast = mobius_sup(zeta_sup(a) * zeta_sup(b)); ia, ib = np.nonzero(a)[0], np.nonzero(b)[0]
    slow = np.zeros(NF)
    for i in ia:
        np.add.at(slow, i & ib, a[i] * b[ib])
    out["and_conv_max_err"] = float(np.abs(fast - slow).max())
    print(json.dumps(out, indent=1))


def run():
    np.save(CODE, np.stack([code_prior(q) for q in QS])); print("saved", CODE)


def groups(rows, feats):
    return [(np.array(r["nets"]), np.array([feats(c) for c in r["comps"]])) for r in rows]


def heldout(rows, feats, k):
    A = [r for r in rows if r["task"] % 2 == 0]; B = [r for r in rows if r["task"] % 2 == 1]; ll = []
    for fr, er in ((A, B), (B, A)):
        t = loglin.fit(groups(fr, feats), k)[0]; G = groups(er, feats)
        ll.append(-loglin._terms(np.asarray(t, float), G)[0] / sum(C.sum() for C, _ in G))
    return float(np.mean(ll))


def analyse():
    codes = np.load(CODE); prior = np.load(PRIOR).astype(float); rows = json.loads(ROWS.read_text())
    nr = sum(sum(r["nets"]) for r in rows)
    def norm_lp(vec, r, eps):
        p = np.array([vec[c["g"]] + eps for c in r["comps"]]); p /= p.sum(); return np.log(p)
    for r in rows:
        lpn = norm_lp(prior, r, 1.0)
        for c, a in zip(r["comps"], lpn):
            c["lpn"] = float(a)
        for qi in range(len(QS)):
            lpc = norm_lp(codes[qi], r, 1e-300)
            for c, a in zip(r["comps"], lpc):
                c[f"lpc{qi}"] = float(a)
    plug = lambda key: sum(float(np.dot(r["nets"], [c[key] for c in r["comps"]])) for r in rows) / nr
    res = {"plugin": {"network": plug("lpn"), **{f"code_q{q}": plug(f"lpc{i}") for i, q in enumerate(QS)}},
           "uniform": float(np.log(1 / 16))}
    TV = lambda c: [c["lpn"], -float(c["C"]), -float(c["K"]), -float(c["nv"])]
    TVc = lambda c: [c["lpn"], -float(c["C"]), -float(c["K"]), -float(c["nv"]), c["lpc0"]]
    res["heldout"] = {"TV": heldout(rows, TV, 4), "TV+code": heldout(rows, TVc, 5),
                      "code_tempered": heldout(rows, lambda c: [c["lpc0"]], 1), "net_tempered": heldout(rows, lambda c: [c["lpn"]], 1)}
    x = np.array([c["lpc0"] for r in rows for c in r["comps"]]); y = np.array([-c["C"] for r in rows for c in r["comps"]])
    rho = float(np.corrcoef(x, y)[0, 1]); valid = rho <= 0.95
    P = res["plugin"]; H = res["heldout"]
    d1 = P["network"] - P["code_q0.5"]; d2 = P["code_q0.5"] - res["uniform"]; d3 = H["TV+code"] - H["TV"]
    res.update(corr_logcode_negcost=rho, valid=valid, d1=d1, d2=d2, d3=d3)
    res["verdicts"] = {"H361.1": ("HELD" if d1 >= 0.05 else ("BROKEN" if d1 <= 0 else "NEITHER")) if valid else "NEITHER",
                       "H361.2": "HELD" if d2 >= 0.3 else ("BROKEN" if d2 <= 0 else "NEITHER"),
                       "H361.3": ("HELD" if d3 >= 0.02 else ("BROKEN" if d3 <= 0.005 else "NEITHER")) if valid else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
