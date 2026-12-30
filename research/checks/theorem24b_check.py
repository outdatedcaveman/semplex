"""Checks for Theorem 24b (research/RAZOR_LAW.md): the symmetric box slack body.
  python research/checks/theorem24b_check.py
(1) the count C_{M,M}(u) equals sum_k C(u,k) C(u+k,k) C(M,k) and sum_j (-1)^j C(u,j) C(M+u-j,u)^2, exact, u, M <= 30;
(2) C_{M,M}(u) = i^{-u}/u! * p_u(x; 1/2,1/2,1/2,1/2) at M = -1/2 - ix (DLMF 18.20.9), sample points;
(3) symbolic: the normalized z^(u-2) coefficient equals u(u-1)(u^2-u+1)/(24(2u-1)) for general u;
(4) the Euler and Pfaff steps: series identity of the two generating functions to order 40 for u <= 12.
"""
from math import comb, factorial
import mpmath as mp
import sympy as sp


def Cb(u, p, n):
    return sum(factorial(u) // (factorial(a) * factorial(b) * factorial(u - a - b)) * comb(p, a) * comb(n, b)
               for a in range(u + 1) for b in range(u + 1 - a))


def main():
    ok1 = all(Cb(u, M, M) == sum(comb(u, k) * comb(u + k, k) * comb(M, k) for k in range(u + 1))
              == sum((-1) ** j * comb(u, j) * comb(M + u - j, u) ** 2 for j in range(u + 1))
              for u in range(0, 31) for M in range(0, 31))
    mp.mp.dps = 40
    f = lambda u, M: mp.fsum(mp.binomial(u, k) * mp.binomial(u + k, k) * mp.binomial(M, k) for k in range(u + 1))
    ch = lambda n, x: (1j) ** n * mp.rf(1, n) * mp.rf(1, n) / mp.factorial(n) * mp.hyp3f2(-n, n + 1, mp.mpf(1) / 2 + 1j * x, 1, 1, 1)
    err2 = max(abs(f(u, -mp.mpf(1) / 2 - 1j * x) - (1j) ** (-u) / mp.factorial(u) * ch(u, x))
               for u in (1, 2, 5, 9) for x in (mp.mpf("0.4"), mp.mpf("-2.3"), mp.mpf("5.1")))
    u = sp.symbols("u", positive=True); C = lambda n, k: sp.binomial(n, k)
    A1 = -C(u, 2) + u ** 2 / 2
    A2 = (3 * u - 1) * C(u, 3) / 4 - (u / 2) * u * C(u - 1, 2) + C(u, 2) * (u - 1) / (2 * (2 * u - 1)) * u * (u - 1)
    c = sp.simplify(sp.expand_func(C(u, 2) / 4 - A1 * (u - 1) / 2 + A2))
    ok3 = sp.simplify(c - u * (u - 1) * (u ** 2 - u + 1) / (24 * (2 * u - 1))) == 0 and sp.simplify(sp.expand_func(A1 - u / 2)) == 0
    x = sp.symbols("x"); ok4 = True
    for uu in range(0, 13):
        lhs = sp.series(sum(comb(uu, k) ** 2 * x ** k for k in range(uu + 1)) / (1 - x) ** (uu + 1), x, 0, 40).removeO()
        rhs = sum(Cb(uu, M, M) * x ** M for M in range(40))
        ok4 &= sp.expand(lhs - rhs) == 0
    print({"count_identities_u,M<=30": ok1, "continuous_hahn_max_err": float(err2), "second_moment_symbolic": bool(ok3),
           "generating_function_u<=12": bool(ok4)})


if __name__ == "__main__":
    main()
