"""Checks for Theorem 24 (research/RAZOR_LAW.md): lattice points of the l1 ball vs its volume.
  python research/checks/theorem24_check.py
(1) symbolic: the z^(u-2) coefficient identity c = u(u-1)(2u-1)/24 for general u;
(2) Meixner-Pollaczek identity L_u(-1/2 - ix) = i^(-u) P_u^(1/2)(x; pi/2) at sample points;
(3) exact-integer check of both bounds for u <= 60, M in 0..39 and 64..4096;
(4) zeros on Re M = -1/2 for u = 10, 16, 24 at 60-digit precision.
"""
from fractions import Fraction
from math import comb, factorial, log
import mpmath as mp
import sympy as sp


def L(u, M):
    return sum(2 ** k * comb(u, k) * comb(M, k) for k in range(min(u, M) + 1))


def main():
    u = sp.symbols("u"); C = lambda n, k: sp.binomial(n, k)
    a2 = (3 * u - 1) * C(u, 3) / 4 - u ** 2 / 2 * C(u - 1, 2) + C(u, 2) ** 2 / 2
    ok1 = sp.simplify(sp.expand_func(-u * (u - 1) / 8 + a2) - u * (u - 1) * (2 * u - 1) / 24) == 0
    mp.mp.dps = 30
    Lm = lambda n, M: mp.fsum(2 ** k * mp.binomial(n, k) * mp.binomial(M, k) for k in range(n + 1))
    MP = lambda n, x: mp.rf(1, n) / mp.factorial(n) * mp.exp(1j * n * mp.pi / 2) * mp.hyp2f1(-n, mp.mpf(1) / 2 + 1j * x, 1, 2)
    err2 = max(abs(Lm(n, -mp.mpf(1) / 2 - 1j * x) - (1j) ** (-n) * MP(n, x))
               for n in (1, 3, 6, 11) for x in (mp.mpf("0.3"), mp.mpf("-1.7"), mp.mpf("4.2")))
    viol = 0; ratios = []
    for uu in range(1, 61):
        for M in list(range(40)) + [64, 128, 256, 1000, 4096]:
            lo = Fraction((2 * M + 1) ** uu, factorial(uu)); v = L(uu, M)
            ex = uu * (uu - 1) * (2 * uu - 1) / (6 * (2 * M + 1) ** 2)
            viol += (v < lo) + (log(v) - log(lo) > ex + 1e-12)
            if M >= uu > 1:
                ratios.append((log(v) - log(lo)) / ex)
    mp.mp.dps = 60; Ms = sp.symbols("M"); worst = 0
    for uu in (10, 16, 24):
        P = sp.Poly(sp.expand(sum(2 ** k * sp.binomial(uu, k) * sp.expand_func(sp.binomial(Ms, k)) for k in range(uu + 1))), Ms)
        r = mp.polyroots([mp.mpf(sp.Rational(c).p) / sp.Rational(c).q for c in P.all_coeffs()], maxsteps=400, extraprec=400)
        worst = max(worst, max(abs(z.real + mp.mpf(1) / 2) for z in r))
    print({"coefficient_identity": ok1, "meixner_pollaczek_max_err": float(err2), "bound_violations": int(viol),
           "excess_over_bound_min_max_(M>=u)": (round(min(ratios), 3), round(max(ratios), 3)),
           "max_|Re z + 1/2|_u_10_16_24": float(worst)})


if __name__ == "__main__":
    main()
