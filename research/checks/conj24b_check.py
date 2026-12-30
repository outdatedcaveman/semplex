"""Numerical evidence for Conjecture 24b (research/RAZOR_LAW.md): box slack bodies.
  python research/checks/conj24b_check.py
C_{p,n}(u) = #{v in Z^u : sum v+ <= p, sum v- <= n}; V(P,N) = (1/u!) sum_k C(u,k)^2 P^k N^(u-k).
(1) lower bound C_{p,n}(u) >= V(p+1/2, n+1/2), exact rational arithmetic, u <= 24, 0 <= p, n <= 24 and some large cells;
(2) zeros of C_{M,M}(u) in M on Re M = -1/2, u <= 16 (60 digits);
(4) the zeros' second moment sum y_j^2 = u(u-1)(u^2-u+1)/(12(2u-1)) for u <= 12 (exact, from the z^(u-2) coefficient);
(3) for p = n = M >= u: log excess over V(M+1/2, M+1/2) divided by u^3/M^2 (does the l1 scaling carry over?).
"""
from fractions import Fraction
from math import comb, factorial, log
import mpmath as mp
import sympy as sp


def Cb(u, p, n):
    return sum(factorial(u) // (factorial(a) * factorial(b) * factorial(u - a - b)) * comb(p, a) * comb(n, b)
               for a in range(u + 1) for b in range(u + 1 - a))


def V(u, P, N):
    return sum(comb(u, k) ** 2 * P ** k * N ** (u - k) for k in range(u + 1)) / Fraction(factorial(u))


def main():
    h = Fraction(1, 2); viol = 0; cells = 0
    for u in range(1, 25):
        for p in list(range(25)) + [64, 200]:
            for n in list(range(25)) + [64, 200]:
                cells += 1; viol += Cb(u, p, n) < V(u, p + h, n + h)
    mp.mp.dps = 60; M = sp.symbols("M"); worst = 0
    for u in range(1, 17):
        P = sp.Poly(sp.expand(sum(sp.factorial(u) / (sp.factorial(a) * sp.factorial(b) * sp.factorial(u - a - b))
                                  * sp.expand_func(sp.binomial(M, a)) * sp.expand_func(sp.binomial(M, b))
                                  for a in range(u + 1) for b in range(u + 1 - a))), M)
        if P.degree() >= 1:
            r = mp.polyroots([mp.mpf(sp.Rational(c).p) / sp.Rational(c).q for c in P.all_coeffs()], maxsteps=500, extraprec=500)
            worst = max(worst, max(abs(z.real + mp.mpf(1) / 2) for z in r))
    sc = []
    for u in (4, 8, 16, 32):
        for Mv in (64, 256, 1024, 4096):
            if Mv >= u:
                sc.append((u, Mv, round((log(Cb(u, Mv, Mv)) - log(float(V(u, Mv + 0.5, Mv + 0.5)))) * Mv ** 2 / u ** 3, 4)))
    z = sp.symbols("z"); mom = []
    for u in range(1, 13):
        Lp = sum(sp.factorial(u) / (sp.factorial(a) * sp.factorial(b) * sp.factorial(u - a - b)) * sp.expand_func(sp.binomial(M, a))
                 * sp.expand_func(sp.binomial(M, b)) for a in range(u + 1) for b in range(u + 1 - a))
        co = sp.Poly(sp.expand(Lp.subs(M, z - sp.Rational(1, 2))), z).all_coeffs()
        c2 = co[2] / co[0] if len(co) > 2 else 0
        mom.append(bool(sp.simplify(2 * c2 - sp.Rational(u * (u - 1) * (u * u - u + 1), 12 * (2 * u - 1))) == 0) and (len(co) < 2 or co[1] == 0))
    print({"second_moment_formula_u<=12": all(mom), "lower_bound_cells": cells, "lower_bound_violations": int(viol), "max_|Re+1/2|_u<=16": float(worst),
           "excess*M^2/u^3": sc})


if __name__ == "__main__":
    main()
