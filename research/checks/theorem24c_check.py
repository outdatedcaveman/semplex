"""Checks for Theorem 24c (asymmetric box slack bodies), research/RAZOR_LAW.md.

G_u(a, b) = C_{a-1/2, b-1/2}(u), C_{p,n}(u) = #{v in Z^u : sum v+ <= p, sum v- <= n}.
 (1) recurrence  u^2 G_u = (2u-1)(a+b) G_{u-1} + ((u-1)^2 - (a-b)^2) G_{u-2}, symbolic in u via the generating function
     sum_{p,n} C_{p,n}(u) X^p Y^n = B^u / A^{u+1}, A = (1-X)(1-Y), B = 1-XY  (p <-> theta_X, n <-> theta_Y);
 (2) the recurrence and the parity G_u(-a,-b) = (-1)^u G_u(a,b) on exact polynomials for u <= 10;
 (3) lower bound C_{p,n}(u) >= V(p+1/2, n+1/2) and the upper bound V*exp(K/V) exactly (rationals) for u <= 30, p, n <= 30;
 (4) all zeros of t -> G_u(t*alpha, t*beta) on Re t = 0 (numerically) for random rays, u <= 24.
  python research/checks/theorem24c_check.py
"""
import json
import random
from fractions import Fraction as Fr
from math import comb, factorial

import mpmath as mp
import sympy as sp


def check_recurrence_symbolic():
    X, Y, u = sp.symbols("X Y u")
    A = (1 - X) * (1 - Y); B = 1 - X * Y
    thL = lambda k, V: sp.together(V * (k * sp.diff(B, V) / B - (k + 1) * sp.diff(A, V) / A))
    def th(k, V, W=None):
        l = thL(k, V)
        return l if W is None else sp.together(thL(k, W) * l + W * sp.diff(l, W))
    lhs = u ** 2 * B ** 2 / A ** 2
    rhs = (2 * u - 1) * B / A * (th(u - 1, X) + th(u - 1, Y) + 1) + (u - 1) ** 2 \
        - (th(u - 2, X, X) - 2 * th(u - 2, X, Y) + th(u - 2, Y, Y))
    return sp.simplify(sp.together(lhs - rhs)) == 0


def C(u, p, n):
    return sum((-1) ** j * comb(u, j) * comb(p + u - j, u) * comb(n + u - j, u) for j in range(u + 1))


def Gpolys(U):
    a, b = sp.symbols("a b")
    G = [sp.Integer(1), a + b]
    for u in range(2, U + 1):
        G.append(sp.expand(((2 * u - 1) * (a + b) * G[-1] + ((u - 1) ** 2 - (a - b) ** 2) * G[-2]) / u ** 2))
    return a, b, G


def check_polys(U=10):
    a, b, G = Gpolys(U); p, n = sp.symbols("p n"); ok = True
    for u in range(1, U + 1):
        direct = sp.expand(sum((-1) ** j * sp.binomial(u, j) * sp.expand_func(sp.binomial(p + u - j, u))
                               * sp.expand_func(sp.binomial(n + u - j, u)) for j in range(u + 1)))
        ok &= sp.expand(direct.subs({p: a - sp.Rational(1, 2), n: b - sp.Rational(1, 2)}, simultaneous=True) - G[u]) == 0
        ok &= sp.expand(G[u].subs({a: -a, b: -b}, simultaneous=True) - (-1) ** u * G[u]) == 0
    return bool(ok)


def bounds_check(U=30, R=30):
    viol_lo = viol_hi = 0; worst_ratio = 0.0; n_cells = 0
    for u in range(1, U + 1):
        for p in range(R + 1):
            for n in range(R + 1):
                P, N = Fr(2 * p + 1, 2), Fr(2 * n + 1, 2)
                V = [Fr(1), P + N]; K = [Fr(0), Fr(0)]
                for k in range(2, u + 1):
                    Vk = ((2 * k - 1) * (P + N) * V[k - 1] - (P - N) ** 2 * V[k - 2]) / k ** 2
                    Kk = ((2 * k - 1) * (P + N) * K[k - 1] - (P - N) ** 2 * K[k - 2] + (k - 1) ** 2 * V[k - 2]) / k ** 2
                    V.append(Vk); K.append(Kk)
                c = C(u, p, n); n_cells += 1
                Vc = sum(Fr(comb(u, k) ** 2) * P ** k * N ** (u - k) for k in range(u + 1)) / factorial(u)
                assert Vc == V[u]
                if c < V[u]:
                    viol_lo += 1
                if mp.log(c) > mp.log(mp.mpf(V[u].numerator) / V[u].denominator) + mp.mpf((K[u] / V[u]).numerator) / (K[u] / V[u]).denominator + mp.mpf(10) ** -30:
                    viol_hi += 1
                worst_ratio = max(worst_ratio, float(K[u] / V[u]))
    return {"cells": n_cells, "lower_violations": viol_lo, "upper_violations": viol_hi, "max_K_over_V": worst_ratio}


def zeros_on_axis(U=24, rays=12, seed=0):
    mp.mp.dps = 60; rnd = random.Random(seed); worst = 0.0
    a, b, G = Gpolys(U); t = sp.symbols("t")
    for u in (4, 8, 12, 16, 20, 24):
        for _ in range(rays):
            al, be = sp.Rational(rnd.randint(1, 40), 2), sp.Rational(rnd.randint(1, 40), 2)
            g = sp.Poly(sp.expand(G[u].subs({a: al * t, b: be * t})), t)
            rts = mp.polyroots([mp.mpf(sp.Rational(c).p) / mp.mpf(sp.Rational(c).q) for c in g.all_coeffs()], maxsteps=400, extraprec=400)
            worst = max(worst, max(abs(mp.re(r)) for r in rts))
    return float(worst)


if __name__ == "__main__":
    out = {"recurrence_symbolic_in_u": check_recurrence_symbolic(), "polys_parity_u_le_10": check_polys(),
           "bounds": bounds_check(), "max_abs_Re_zero_on_rays": zeros_on_axis()}
    print(json.dumps(out, indent=1))
