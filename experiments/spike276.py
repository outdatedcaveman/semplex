"""Spike 276: reduced-rank regression at the finite-field, p-adic and real places (CF6).

python -m experiments.spike276 run   -> experiments/results/spike276.json
See experiments/SPIKE_276_REPORT.md.
A in Mat_{HxM}, B in Mat_{NxH}, C = diag(1..1,0..) (N x M) of rank r, d = H(M+N).
"""
from __future__ import annotations

import itertools
import json
import math
import pathlib
import sys

import sympy as sp

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike276.json"
q = sp.Symbol("q")


# ---------------------------------------------------------------- real place
def g_star(m, n, h):
    s = min(n, h)
    vals = [k * k - k * (m - abs(n - h)) + m * s for k in range(s + 1)]
    g = min(vals)
    return g, vals.count(g)


def two_lambda_treisman(M, N, H, r):
    g, th = g_star(M - r, N - r, H - r)
    return r * (N + M - r) + g, th


def two_lambda_aoyagi(M, N, H, r):
    """Aoyagi-Watanabe (2005) as recalled; here M = input dim, N = output dim."""
    if M + H < N + r:
        lam = sp.Rational(H * M - H * r + N * r, 2)
    elif N + H < M + r:
        lam = sp.Rational(H * N - H * r + M * r, 2)
    elif M + N < H + r:
        lam = sp.Rational(M * N, 2)
    else:
        base = 2 * (H + r) * (M + N) - (M - N) ** 2 - (H + r) ** 2
        lam = sp.Rational(base + (1 if (M + H + N + r) % 2 else 0), 8)
    return 2 * lam


# ---------------------------------------------------------------- finite field
def qbinom(n, k):
    if k < 0 or k > n:
        return sp.Integer(0)
    num = sp.Integer(1)
    den = sp.Integer(1)
    for i in range(k):
        num *= (q ** (n - i) - 1)
        den *= (q ** (i + 1) - 1)
    return sp.cancel(num / den)


def count_poly(M, N, H, r):
    tot = sp.Integer(0)
    for k in range(r, min(H, M) + 1):
        prod = sp.Integer(1)
        for i in range(k):
            prod *= (q ** H - q ** i)
        tot += qbinom(M - r, k - r) * prod * q ** (N * (H - k))
    return sp.expand(tot)


def C_matrix(M, N, r, mod):
    return [[1 if (i == j and i < r) else 0 for j in range(M)] for i in range(N)]


# ---------------------------------------------------------------- counting mod p^k
def snf_cols(A, H, M, p, k):
    """Smith form of A (H x M) over Z/p^k. Returns (valuations e_0..e_{s-1}, V) with U A V = diag(p^e)."""
    mod = p ** k
    A = [row[:] for row in A]
    V = [[1 if i == j else 0 for j in range(M)] for i in range(M)]
    es = []
    def val(x):
        x %= mod
        if x == 0:
            return k
        e = 0
        while x % p == 0:
            x //= p
            e += 1
        return e
    for t in range(min(H, M)):
        best = None
        for i in range(t, H):
            for j in range(t, M):
                v = val(A[i][j])
                if best is None or v < best[0]:
                    best = (v, i, j)
        e, i, j = best
        if e == k:
            es.extend([k] * (min(H, M) - t))
            break
        A[t], A[i] = A[i], A[t]
        for row in A:
            row[t], row[j] = row[j], row[t]
        for row in V:
            row[t], row[j] = row[j], row[t]
        a = A[t][t] % mod
        u = (a // p ** e) % mod
        uinv = pow(u, -1, mod)
        for i2 in range(t + 1, H):        # clear below (row ops; U not needed)
            f = ((A[i2][t] % mod) // p ** e) * uinv % mod
            if f:
                A[i2] = [(x - f * y) % mod for x, y in zip(A[i2], A[t])]
        for j2 in range(t + 1, M):        # clear right (column ops, tracked in V)
            f = ((A[t][j2] % mod) // p ** e) * uinv % mod
            if f:
                for row in A:
                    row[j2] = (row[j2] - f * row[t]) % mod
                for row in V:
                    row[j2] = (row[j2] - f * row[t]) % mod
        for row in A:                      # normalise pivot to p^e
            row[t] = row[t] * uinv % mod
        for row in V:
            row[t] = row[t] * uinv % mod
        es.append(e)
    return es, V


def count_B(A, H, M, N, Cm, p, k):
    """#{B in (Z/p^k)^{N x H} : B A == C}, row by row via b' D = c V."""
    mod = p ** k
    es, V = snf_cols(A, H, M, p, k)
    s = min(H, M)
    total = 1
    for c in Cm:
        cV = [sum(c[i] * V[i][j] for i in range(M)) % mod for j in range(M)]
        n = 1
        for t in range(s):
            e = es[t]
            if cV[t] % (p ** e if e < k else mod):
                return 0
            n *= p ** e
        for j in range(s, M):
            if cV[j] % mod:
                return 0
        n *= mod ** (H - s)
        total *= n
    return total


def count_mod(M, N, H, r, p, k):
    mod = p ** k
    Cm = C_matrix(M, N, r, mod)
    tot = 0
    for flat in itertools.product(range(mod), repeat=H * M):
        A = [list(flat[h * M:(h + 1) * M]) for h in range(H)]
        tot += count_B(A, H, M, N, Cm, p, k)
    return tot


def cases():
    out = []
    for M in range(1, 4):
        for N in range(1, 4):
            for H in (1, 2):
                if H * M > 4 or H * (M + N) > 12:
                    continue
                for r in range(0, min(H, M, N) + 1):
                    out.append((M, N, H, r))
    return out


KMAX = {2: 5, 3: 3}
BUDGET = 600_000     # max number of A matrices enumerated per count


def run():
    rows = []
    for (M, N, H, r) in cases():
        d = H * (M + N)
        tl, th = two_lambda_treisman(M, N, H, r)
        ta = two_lambda_aoyagi(M, N, H, r)
        P = count_poly(M, N, H, r)
        deg = sp.degree(P, q)
        codim = d - deg
        # brute-force check of the closed form at q = 2 for d <= 8
        bf = None
        if d <= 8:
            bf = count_mod(M, N, H, r, 2, 1)
            assert bf == int(P.subs(q, 2)), (M, N, H, r, bf, P.subs(q, 2))
        padic = {}
        for p, kmax in KMAX.items():
            seq = []
            Nk = []
            for k in range(1, kmax + 1):
                work = (p ** k) ** (H * M)
                if work > BUDGET:
                    break
                Nk.append(count_mod(M, N, H, r, p, k))
            for k in range(len(Nk) - 1):
                if Nk[k] > 0 and Nk[k + 1] > 0:
                    seq.append(d - math.log(Nk[k + 1] / Nk[k], p))
            padic[str(p)] = {"N_k": Nk, "e_k": seq, "e_K": seq[-1] if seq else None}
        row = {"M": M, "N": N, "H": H, "r": r, "d": d, "two_lambda_treisman": tl, "theta": th,
               "two_lambda_aoyagi": float(ta), "aoyagi_agrees": bool(ta == tl),
               "count_poly": str(P), "deg_q": int(deg), "codim_q": int(codim),
               "bruteforce_q2": bf, "padic": padic}
        rows.append(row)
        print(json.dumps({k: row[k] for k in ("M", "N", "H", "r", "d", "two_lambda_treisman", "theta",
                                              "aoyagi_agrees", "codim_q")}),
              {p: (v["e_K"], len(v["N_k"])) for p, v in padic.items()}, flush=True)
    h1 = all(x["codim_q"] == x["two_lambda_treisman"] for x in rows)
    v1 = "HELD" if h1 else "BROKEN"
    dev = []
    for x in rows:
        ds = {p: (abs(v["e_K"] - x["two_lambda_treisman"]) if v["e_K"] is not None else None)
              for p, v in x["padic"].items()}
        dev.append(ds)
    have_both = [ds for ds in dev if ds["2"] is not None and ds["3"] is not None]
    held2 = all(ds["2"] <= 0.5 and ds["3"] <= 0.5 for ds in have_both) and len(have_both) == len(dev)
    broken2 = any(ds["2"] > 1.0 and ds["3"] > 1.0 for ds in have_both)
    v2 = "BROKEN" if broken2 else "HELD" if held2 else "NEITHER"
    out = {"cases": rows, "padic_deviation": dev, "n_cases": len(rows),
           "n_cases_both_primes": len(have_both),
           "verdicts": {"H276.1": v1, "H276.2": v2}}
    OUT.write_text(json.dumps(out, indent=1))
    print(out["verdicts"], "cases", len(rows), "with both primes", len(have_both))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
