"""Corollary 24d: Theorem 24c applied to the XOR cell counts of Spike 314 (research/RAZOR_LAW.md).

Q_W(u) = 4 * sum_{a1,a2=1..W} sum_{p+n=min(a1,a2)-1} C_{p,n}(u)   (H314.4; N_u = Q_W(u)^2, exact on all counted cells)
Theorem 24c termwise:  Qlo_W(u) = 4 * sum V(p+1/2, n+1/2; u)  <=  Q_W(u)  <=  4 * sum V * exp(K/V).
  python research/checks/corollary24d_xor_check.py
"""
import json
from fractions import Fraction as Fr
from math import comb, factorial

import mpmath as mp


def C(u, p, n):
    return sum((-1) ** j * comb(u, j) * comb(p + u - j, u) * comb(n + u - j, u) for j in range(u + 1))


def VK(u, P, N):
    V = [Fr(1), P + N]; K = [Fr(0), Fr(0)]
    for k in range(2, u + 1):
        V.append(((2 * k - 1) * (P + N) * V[k - 1] - (P - N) ** 2 * V[k - 2]) / k ** 2)
        K.append(((2 * k - 1) * (P + N) * K[k - 1] - (P - N) ** 2 * K[k - 2] + (k - 1) ** 2 * V[k - 2]) / k ** 2)
    return V[u], K[u]


def Q(W, u):
    exact = 0; lo = Fr(0); hi = mp.mpf(0)
    for a1 in range(1, W + 1):
        for a2 in range(1, W + 1):
            k = min(a1, a2) - 1
            for p in range(k + 1):
                n = k - p
                exact += C(u, p, n)
                V, Kq = VK(u, Fr(2 * p + 1, 2), Fr(2 * n + 1, 2)) if u >= 1 else (Fr(1), Fr(0))
                lo += V; hi += mp.mpf(V.numerator) / V.denominator * mp.e ** (mp.mpf(Kq.numerator) / Kq.denominator / (mp.mpf(V.numerator) / V.denominator))
    return 4 * exact, 4 * lo, 4 * hi


def main():
    counted = {(3, 4): 118336, (4, 0): 14400, (4, 1): 78400, (4, 2): 304704, (4, 3): 937024, (4, 4): 2433600}
    out = {"counted_cells_match": all(Q(W, u)[0] ** 2 == N for (W, u), N in counted.items()), "table": []}
    viol = 0
    for W in (1, 2, 3, 4, 8, 16, 32, 64):
        for u in (0, 1, 2, 4, 8, 16):
            q, lo, hi = Q(W, u)
            if not (lo <= q <= hi * (1 + mp.mpf(10) ** -20)):
                viol += 1
            out["table"].append({"W": W, "u": u, "Q": q, "ratio_Q_over_lower": float(Fr(q) / lo), "ratio_upper_over_Q": float(hi / q)})
    out["violations"] = viol
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
