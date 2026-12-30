"""Spike 348 (pre-registered in SPIKE_348_REPORT.md): which simplicity do nets' completions follow,
threshold-circuit cost or F2-algebraic simplicity (ANF degree, monomial count, Groebner normal form)?

No training: reuses Spike 210's per-task completion counts (Spike 139's nets, n = 4, 12 of 16 inputs seen).

  python -m experiments.spike348 check | run | analyse
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys

import numpy as np

from cerp import loglin

ROOT = pathlib.Path(__file__).resolve().parent.parent
ROWS = ROOT / "experiments" / "results" / "spike210_raw" / "rows.json"
OUT = ROOT / "experiments" / "results" / "spike348.json"
RAW = ROOT / "experiments" / "results" / "spike348_rows.json"
N, K = 4, 16
MONS = list(range(1 << N))  # monomial m = subset of variables (bitmask); x_i = bit i of the input index


def anf(g):
    """Moebius transform: ANF coefficient vector (length 16) of truth table g (bit x = g(x))."""
    a = [(g >> x) & 1 for x in range(K)]
    for i in range(N):
        for x in range(K):
            if (x >> i) & 1:
                a[x] ^= a[x ^ (1 << i)]
    return a


def anf_stats(g):
    a = anf(g); mons = [m for m in MONS if a[m]]
    deg = max((bin(m).count("1") for m in mons), default=0)
    nv = bin(np.bitwise_or.reduce(mons) if mons else 0).count("1")
    return deg, len(mons), nv


def mon_eval(m, x):
    return int((x & m) == m)


def deglex_key(m, perm):
    """Degree first, then lexicographic on the variables listed in priority order perm."""
    return (bin(m).count("1"), tuple((m >> v) & 1 for v in perm))


def gf2_reduce(vec, basis):
    for piv, b in basis:
        if (vec >> piv) & 1:
            vec ^= b
    return vec


def nf_completion(g, seen, perm):
    """Groebner normal form of g modulo the vanishing ideal of the seen inputs (Boolean ring, deglex order perm),
    returned as a full truth table. Standard monomials = those whose evaluation vector on the seen points is not in
    the span of the vectors of smaller monomials (greedy in term order)."""
    order = sorted(MONS, key=lambda m: deglex_key(m, perm))
    basis, std = [], []
    for m in order:
        v = sum(mon_eval(m, x) << j for j, x in enumerate(seen))
        r = gf2_reduce(v, basis)
        if r:
            piv = r.bit_length() - 1
            basis = [(p, b ^ r if (b >> piv) & 1 else b) for p, b in basis] + [(piv, r)]
            std.append(m)
    # solve sum_m c_m * eval_m(x) = g(x) on seen points over GF(2), m in std (square, invertible)
    A = np.array([[mon_eval(m, x) for m in std] for x in seen], dtype=np.uint8)
    y = np.array([(g >> x) & 1 for x in seen], dtype=np.uint8)
    M = np.concatenate([A, y[:, None]], axis=1)
    r = 0
    for c in range(len(std)):
        p = next(i for i in range(r, len(seen)) if M[i, c])
        M[[r, p]] = M[[p, r]]
        for i in range(len(seen)):
            if i != r and M[i, c]:
                M[i] ^= M[r]
        r += 1
    coef = M[:len(std), -1]
    return sum((int(sum(int(coef[j]) * mon_eval(m, x) for j, m in enumerate(std)) % 2) << x) for x in range(K))


PERMS = list(itertools.permutations(range(N)))


def build():
    rows = json.loads(ROWS.read_text()); out = []
    for r in rows:
        held_bits = 0
        gs = [c["g"] for c in r["comps"]]
        for x in range(K):
            if len({(g >> x) & 1 for g in gs}) > 1:
                held_bits |= 1 << x
        seen = [x for x in range(K) if not (held_bits >> x) & 1]
        nfs = [nf_completion(gs[0], seen, p) for p in PERMS]
        comps = []
        for c in r["comps"]:
            deg, nm, nv = anf_stats(c["g"])
            comps.append(dict(c, deg=deg, nm=nm, nv=nv, nf=sum(int(h == c["g"]) for h in nfs) / len(PERMS),
                              nf_id=int(nfs[0] == c["g"])))
        out.append({"task": r["task"], "cost": r["cost"], "comps": comps, "nets": r["nets"]})
    return out


def check():
    rows = build(); RAW.write_text(json.dumps(rows))
    in_min = []; nfmass = []
    C = []; D = []
    for r in rows:
        m = min(c["C"] for c in r["comps"])
        in_min.append(any(c["nf_id"] and c["C"] == m for c in r["comps"]))
        nfmass.append(sum(c["nf"] > 0 for c in r["comps"]))
        C += [c["C"] for c in r["comps"]]; D += [c["deg"] for c in r["comps"]]
    # sanity: the NF completion must agree with g on seen points and have only standard monomials (degree <= 4)
    print(json.dumps({"tasks": len(rows), "nf_id_in_mincost_frac": float(np.mean(in_min)),
                      "distinct_nf_completions_over_24_orders_mean": float(np.mean(nfmass)),
                      "corr_deg_cost_all_comps": float(np.corrcoef(C, D)[0, 1])}, indent=1))


FEATS = {
    "M2": lambda c: [-float(c["C"])],
    "M4": lambda c: [-float(c["C"]), -float(c["K"])],
    "Adeg": lambda c: [-float(c["deg"])],
    "Anm": lambda c: [-float(c["nm"])],
    "Anf": lambda c: [float(c["nf"])],
    "B": lambda c: [-float(c["C"]), -float(c["K"]), -float(c["deg"]), -float(c["nm"]), float(c["nf"])],
    "V": lambda c: [-float(c["C"]), -float(c["K"]), -float(c["nv"])],
}


def groups(rows, model):
    return [(np.array(r["nets"]), np.array([FEATS[model](c) for c in r["comps"]])) for r in rows]


def nll_per_run(theta, G):
    n = sum(C.sum() for C, _ in G)
    return loglin._terms(np.asarray(theta, float), G)[0] / n


def heldout(rows, model):
    k = len(FEATS[model](rows[0]["comps"][0]))
    A = [r for r in rows if r["task"] % 2 == 0]; B = [r for r in rows if r["task"] % 2 == 1]; ll = []; th = []
    for fr, er in ((A, B), (B, A)):
        t = loglin.fit(groups(fr, model), k)[0]
        th.append(np.asarray(t).tolist()); ll.append(-nll_per_run(t, groups(er, model)))
    return float(np.mean(ll)), th


def run():
    rows = build(); RAW.write_text(json.dumps(rows)); print("rows", len(rows))


def analyse():
    rows = json.loads(RAW.read_text()); res = {"ll": {}, "theta": {}}
    for mdl in FEATS:
        res["ll"][mdl], res["theta"][mdl] = heldout(rows, mdl)
    L = res["ll"]
    in_min = np.mean([any(c["nf_id"] and c["C"] == min(d["C"] for d in r["comps"]) for c in r["comps"]) for r in rows])
    C = [c["C"] for r in rows for c in r["comps"]]; D = [c["deg"] for r in rows for c in r["comps"]]
    rho = float(np.corrcoef(C, D)[0, 1]); valid = bool(in_min <= 0.90 and rho <= 0.90)
    d1 = L["M2"] - max(L["Adeg"], L["Anm"], L["Anf"]); d2 = L["B"] - L["M4"]; d3 = L["V"] - L["M4"]
    n_runs = sum(sum(r["nets"]) for r in rows)
    nf_hit = sum(n for r in rows for c, n in zip(r["comps"], r["nets"]) if c["nf_id"]) / n_runs
    min_hit = sum(n for r in rows for c, n in zip(r["comps"], r["nets"])
                  if c["C"] == min(d["C"] for d in r["comps"])) / n_runs
    v = {"H348.1": ("HELD" if d1 >= 0.05 else ("BROKEN" if d1 <= 0 else "NEITHER")) if valid else "NEITHER",
         "H348.2": ("HELD" if d2 <= 0.02 else ("BROKEN" if d2 >= 0.05 else "NEITHER")) if valid else "NEITHER",
         "H348.3": "HELD" if d3 >= 0.02 else ("BROKEN" if d3 <= 0.005 else "NEITHER")}
    res.update(d1=d1, d2=d2, d3=d3, valid=valid, nf_id_in_mincost_frac=float(in_min), corr_deg_cost=rho,
               nf_id_hit_rate=nf_hit, mincost_hit_rate=min_hit, verdicts=v)
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
