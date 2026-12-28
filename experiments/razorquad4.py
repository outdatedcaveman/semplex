"""Adaptive exact quadrature for very large u (Spike 346+).

Same model as razorquad2 (inert inputs in the unit l_q ball; slack ||v||_p <= min margin; inert density ~ exp(-|v|^p),
so G = P(Gamma(u/p, 1) <= M^p)), but for u up to 2^20 the constraint switches on within a log-window of width
~ (1/p) sqrt(p/u).  So (i) G is evaluated exactly at every node (no spline) and (ii) the radial grid is, per
alpha node, Gauss-Legendre on [tlo, t*-w], [t*-w, t*+w], [t*+w, thi] with t* = log(M*/m(alpha)), M* = (u/p)^(1/p).
Product-of-Gaussian log densities are tabulated up to |x| = e^22.
"""
import math
import numpy as np
from scipy.special import logsumexp
from experiments import razorquad as rq
from experiments.razorquad3 import xi_nodes

_TAB = {}


def prod_logpdf(L):
    if L not in _TAB:
        h = 0.01; z = np.arange(-45.0, 22.0 + h / 2, h)
        f1 = lambda t: 0.5 * math.log(2 / math.pi) + t - 0.5 * np.exp(np.minimum(2 * t, 700))
        f = f1(z)
        for _ in range(L - 1):
            new = np.empty_like(f)
            for i0 in range(0, z.size, 200):
                zi = z[i0:i0 + 200, None]
                new[i0:i0 + 200] = logsumexp(f[None, :] + f1(zi - z[None, :]), axis=1) + math.log(h)
            f = new
        _TAB[L] = (z, f)
    z, f = _TAB[L]
    def lp(x):
        ax = np.maximum(np.abs(x), 1e-300); lz = np.log(ax)
        return np.interp(lz, z, f, left=f[0], right=-np.inf) - np.log(2 * ax)
    return lp


def make_logpdf(spec):
    if isinstance(spec, tuple) and spec[0] == "prod":
        return prod_logpdf(spec[1])
    return rq.make_logpdf(spec)


def logG(u, p, M):
    return rq.log_gammainc_real(u / p, np.maximum(M, 1e-300) ** p)


def log_P(spec, u, p, ntau=160, neta=48, n1=300, n2=300, n3=300, tlo=-14.0, thi=24.0):
    logpdf = make_logpdf(spec)
    xi, wxi = xi_nodes(ntau)
    eta, weta = np.polynomial.legendre.leggauss(neta); eta = (eta + 1) / 2; weta = weta / 2
    g1, w1 = np.polynomial.legendre.leggauss(n1); g2, w2 = np.polynomial.legendre.leggauss(n2)
    g3, w3 = np.polynomial.legendre.leggauss(n3)
    Mstar = (u / p) ** (1 / p)
    w = max(0.05, 8.0 / (p * math.sqrt(u / p)))
    acc = []
    for k in range(6):
        Va, Vb = rq._BND[k], rq._BND[(k + 1) % 6]
        e1, e2 = Va - rq._P, Vb - Va
        jac = abs(e1[0] * e2[1] - e1[1] * e2[0])
        XI, ETA = np.meshgrid(xi, eta, indexing="ij")
        a1 = (rq._P[0] + XI * (e1[0] + ETA * e2[0])).ravel(); a2 = (rq._P[1] + XI * (e1[1] + ETA * e2[1])).ravel()
        lw = (np.log(np.outer(wxi, weta)) + np.log(XI) + math.log(jac)).ravel()
        m = np.minimum(a1 + a2 - 1.0, 1.0 - np.maximum(a1, a2))
        for j0 in range(0, a1.size, 200):
            sl = slice(j0, j0 + 200)
            ts = np.clip(np.log(Mstar / np.maximum(m[sl], 1e-300)), tlo + 2 * w, thi - 2 * w)[:, None]
            seg = [(np.full_like(ts, tlo), ts - w, g1, w1), (ts - w, ts + w, g2, w2), (ts + w, np.full_like(ts, thi), g3, w3)]
            T = np.concatenate([lo + (g[None, :] + 1) / 2 * (hi - lo) for lo, hi, g, _ in seg], axis=1)
            W = np.concatenate([wg[None, :] / 2 * (hi - lo) for lo, hi, _, wg in seg], axis=1)
            R = np.exp(T)
            if spec == "uniform":
                lp = np.where(R <= 1.0, 3 * math.log(0.5), -np.inf)
            else:
                lp = logpdf(R * a1[sl, None]) + logpdf(R * a2[sl, None]) + logpdf(R)
            lg = logG(u, p, R * m[sl, None])
            acc.append(logsumexp(lp + lg + 3 * T + np.log(W) + lw[sl, None]))
    return float(logsumexp(acc))
