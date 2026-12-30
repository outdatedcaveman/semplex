"""Proposal C (research/NEXT_DIRECTIONS.md): half-plane property of the bivariate box count.

C_{p,n}(u) = sum_j (-1)^j C(u,j) C(p+u-j,u) C(n+u-j,u)   (lattice points of p*Delta + n*(-Delta)).
Real stability in (p, n) is impossible: the diagonal C_{M,M} has non-real zeros on Re M = -1/2 (Theorem 24b).
The shifted question: does C have no zeros with Re p > -1/2 and Re n > -1/2 (Hurwitz stability of
(a, b) -> C(a - 1/2, b - 1/2))?  Test: for random n0 with Re n0 > -1/2, every root p of C(., n0) has Re p <= -1/2.
  python research/checks/conj24c_stability_check.py
"""
import json

import numpy as np
import sympy as sp

p, n = sp.symbols("p n")


def C(u):
    return sp.expand(sum((-1) ** j * sp.binomial(u, j) * sp.binomial(p + u - j, u).expand(func=True)
                         * sp.binomial(n + u - j, u).expand(func=True) for j in range(u + 1)))


def check_counts(u, poly):
    import itertools
    f = sp.lambdify((p, n), poly)
    for P in range(3):
        for N in range(3):
            brute = sum(1 for v in itertools.product(range(-N, P + 1), repeat=u)
                        if sum(x for x in v if x > 0) <= P and -sum(x for x in v if x < 0) <= N)
            assert round(f(P, N)) == brute, (u, P, N)


def main():
    rng = np.random.default_rng(0); out = {}
    for u in range(1, 9):
        poly = C(u)
        if u <= 5:
            check_counts(u, poly)
        Pn = sp.Poly(poly, p)
        coeffs = [sp.lambdify(n, c) for c in Pn.all_coeffs()]
        worst = -np.inf; nsamp = 4000
        for _ in range(nsamp):
            n0 = -0.5 + rng.exponential(3.0) + 1j * rng.normal(0, 10.0)
            if rng.random() < 0.2:
                n0 = -0.5 + 1e-6 + 1j * rng.normal(0, 30.0)        # near the boundary
            cs = np.array([complex(c(n0)) for c in coeffs])
            r = np.roots(cs)
            worst = max(worst, float(np.max(r.real)))
        out[u] = {"max_Re_root_p_given_Re_n_gt_-0.5": worst, "violates": bool(worst > -0.5 + 1e-7)}
        print(u, out[u], flush=True)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
