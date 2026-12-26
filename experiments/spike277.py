"""Spike 277: rank-7 decompositions of <2,2,2> over F_q: orbit of Strassen vs full count (CF5, CF1).

python -m experiments.spike277 run   -> experiments/results/spike277.json
Full counts come from experiments/c/spike277_count.c (compiled and run by this script).
"""
from __future__ import annotations

import itertools
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike277.json"
CSRC = ROOT / "experiments" / "c" / "spike277_count.c"


def E(i, j):
    m = np.zeros((2, 2), dtype=np.int64)
    m[i, j] = 1
    return m


def tensor(terms, p):
    T = np.zeros((4, 4, 4), dtype=np.int64)
    for x, y, z in terms:
        T += np.einsum("a,b,c->abc", x.reshape(4), y.reshape(4), z.reshape(4))
    return T % p


def target(p):
    return tensor([(E(i, j), E(j, k), E(k, i)) for i in range(2) for j in range(2) for k in range(2)], p)


def strassen():
    """Strassen's algorithm as (a-coeffs, b-coeffs, c-coeffs) for C = AB, converted to cyclic form."""
    A = lambda *pairs: sum(s * E(i, j) for s, (i, j) in pairs)
    m = [  # (A-part, B-part, which C entries with sign)
        (A((1, (0, 0)), (1, (1, 1))), A((1, (0, 0)), (1, (1, 1))), [(1, (0, 0)), (1, (1, 1))]),
        (A((1, (1, 0)), (1, (1, 1))), A((1, (0, 0))), [(1, (1, 0)), (-1, (1, 1))]),
        (A((1, (0, 0))), A((1, (0, 1)), (-1, (1, 1))), [(1, (0, 1)), (1, (1, 1))]),
        (A((1, (1, 1))), A((1, (1, 0)), (-1, (0, 0))), [(1, (0, 0)), (1, (1, 0))]),
        (A((1, (0, 0)), (1, (0, 1))), A((1, (1, 1))), [(-1, (0, 0)), (1, (0, 1))]),
        (A((1, (1, 0)), (-1, (0, 0))), A((1, (0, 0)), (1, (0, 1))), [(1, (1, 1))]),
        (A((1, (0, 1)), (-1, (1, 1))), A((1, (1, 0)), (1, (1, 1))), [(1, (0, 0))]),
    ]
    terms = []
    for a, b, cs in m:
        # bilinear form <a,A><b,B> with <a,A> = sum a_ij A_ij; C_ik gets the product.
        # cyclic tensor sum E_ij x E_jk x E_ki pairs x=A-entry, y=B-entry, z=E_ki for C_ik.
        z = sum(s * E(k, i) for s, (i, k) in cs)
        terms.append((a, b, z))
    return terms


def pgl2(p):
    out = []
    for a, b, c, d in itertools.product(range(p), repeat=4):
        if (a * d - b * c) % p == 0:
            continue
        v = [a, b, c, d]
        first = next(x for x in v if x % p)
        if first != 1:
            continue
        out.append(np.array([[a, b], [c, d]], dtype=np.int64))
    return out


def inv2(M, p):
    a, b, c, d = M.reshape(4)
    det = int((a * d - b * c) % p)
    di = pow(det, -1, p)
    return (np.array([[d, -b], [-c, a]], dtype=np.int64) * di) % p


def proj(v, p):
    v = v.reshape(-1) % p
    nz = np.nonzero(v)[0]
    if len(nz) == 0:
        return None
    s = pow(int(v[nz[0]]), -1, p)
    return tuple((v * s) % p)


def rank1_key(x, y, z, p):
    t = np.einsum("a,b,c->abc", x.reshape(4), y.reshape(4), z.reshape(4)) % p
    return tuple(t.reshape(-1))


def sigmas():
    cyc = lambda t: (t[1], t[2], t[0])
    tr = lambda t: (t[2].T.copy(), t[1].T.copy(), t[0].T.copy())
    idf = lambda t: t
    c2 = lambda t: cyc(cyc(t))
    return [idf, cyc, c2, tr, lambda t: tr(cyc(t)), lambda t: tr(c2(t))]


def act(P, Q, R, t, p):
    x, y, z = t
    return ((P @ x @ inv2(Q, p)) % p, (Q @ y @ inv2(R, p)) % p, (R @ z @ inv2(P, p)) % p)


def stabiliser(D, p):
    G = pgl2(p)
    Dkey = sorted(rank1_key(*t, p) for t in D)
    Xproj = {proj(t[0], p) for t in D}
    T = target(p)
    stab = 0
    checks = {"sandwich_invariant": True, "sigma_invariant": True}
    # invariance checks on random elements
    rng = np.random.default_rng(0)
    for _ in range(5):
        P, Q, R = (G[i] for i in rng.integers(0, len(G), 3))
        if not np.array_equal(tensor([act(P, Q, R, t, p) for t in D], p), T):
            checks["sandwich_invariant"] = False
    for s in sigmas():
        if not np.array_equal(tensor([s(t) for t in D], p), T):
            checks["sigma_invariant"] = False
    for s in sigmas():
        Ds = [s(t) for t in D]
        for P in G:
            for Q in G:
                Qi = inv2(Q, p)
                if any(proj((P @ t[0] @ Qi) % p, p) not in Xproj for t in Ds):
                    continue
                for R in G:
                    key = sorted(rank1_key(*act(P, Q, R, t, p), p) for t in Ds)
                    if key == Dkey:
                        stab += 1
    order = 6 * len(G) ** 3
    return stab, order, checks


def full_count(p):
    exe = pathlib.Path(tempfile.gettempdir()) / "spike277_count"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(CSRC)], check=True)
    out = subprocess.run([str(exe), str(p)], check=True, capture_output=True, text=True)
    return json.loads(out.stdout)


def run():
    res = {}
    for p in (2, 3, 5):
        D = strassen()
        assert np.array_equal(tensor(D, p), target(p)), f"Strassen fails mod {p}"
        stab, order, checks = stabiliser(D, p)
        orbit = order // stab
        res[str(p)] = {"group_order": order, "stabiliser": stab, "orbit": orbit, "checks": checks}
        print(p, res[str(p)], flush=True)
    for p in (2, 3):
        fc = full_count(p)
        res[str(p)]["full"] = fc
        print(p, fc, flush=True)
    h1 = all(res[str(p)]["full"]["decompositions"] == res[str(p)]["orbit"] for p in (2, 3))
    stabs = {res[str(p)]["stabiliser"] for p in (2, 3, 5)}
    out = {"by_q": res,
           "verdicts": {"H277.1": "HELD" if h1 else "BROKEN",
                        "H277.2": "HELD" if len(stabs) == 1 else "BROKEN"}}
    OUT.write_text(json.dumps(out, indent=1))
    print(out["verdicts"])


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
