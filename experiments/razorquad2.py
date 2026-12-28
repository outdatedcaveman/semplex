"""Exact quadrature for the razor law at general slack exponent p (Spikes 343+).

Inert inputs range over the unit l_q ball (worst case), so a unit is correct for all of them iff
||v||_p <= min(mu_plus, mu_minus) with p = q/(q-1) (dual norm).  Inert weights i.i.d. gennorm(p): density
~ exp(-|v|^p), so ||v||_p^p ~ Gamma(u/p, 1) exactly and G = P(Gamma(u/p) <= M^p).
Quadrature: Spike 339's six-triangle scheme (experiments/razorquad.py, frozen), with G replaced.
"""
import math
import numpy as np
from scipy.interpolate import CubicSpline
from experiments import razorquad as rq   # frozen; reused unchanged


class GpTable:
    """log P(Gamma(u/p, 1) <= M^p) as a cubic spline in log M."""
    def __init__(self, u, p, lo=-40.0, hi=18.0, n=6000):
        self.lm = np.linspace(lo, hi, n)
        self.u, self.p = u, p
        vals = rq.log_gammainc_real(u / p, np.exp(p * self.lm))
        self.spl = CubicSpline(self.lm, vals)
        self.lo, self.hi = lo, hi

    def __call__(self, M):
        lm = np.log(np.maximum(M, 1e-300))
        out = self.spl(np.clip(lm, self.lo, self.hi))
        return np.where(lm < self.lo, self.u * (lm - self.lo) + self.spl(self.lo), out)

    def exact(self, M):
        return float(rq.log_gammainc_real(self.u / self.p, np.array([M ** self.p]))[0])


def log_P(spec, u, p, gt, ntau=160, neta=48, nt=1800, tlo=-14.0, thi=18.0):
    """Spike 339's six-triangle scheme (apex (2/3, 2/3)), with the radial xi grid of razorquad3.xi_nodes
    (Gauss-Legendre near xi = 1, exponential map near 0) to remove the trapezoid endpoint error at small u."""
    from scipy.special import logsumexp
    from experiments.razorquad3 import xi_nodes
    logpdf = rq.make_logpdf(spec)
    xi, wxi = xi_nodes(ntau)
    eta, weta = np.polynomial.legendre.leggauss(neta); eta = (eta + 1) / 2; weta = weta / 2
    t, wt = rq._rgrid(spec, nt, tlo, 0.0 if spec == "uniform" else thi)
    R = np.exp(t)[None, :]
    acc = []
    for k in range(6):
        Va, Vb = rq._BND[k], rq._BND[(k + 1) % 6]
        e1, e2 = Va - rq._P, Vb - Va
        jac = abs(e1[0] * e2[1] - e1[1] * e2[0])
        XI, ETA = np.meshgrid(xi, eta, indexing="ij")
        a1 = rq._P[0] + XI * (e1[0] + ETA * e2[0]); a2 = rq._P[1] + XI * (e1[1] + ETA * e2[1])
        lw = (np.log(np.outer(wxi, weta)) + np.log(XI) + math.log(jac)).ravel()
        a1, a2 = a1.ravel(), a2.ravel()
        M = np.minimum(a1 + a2 - 1.0, 1.0 - np.maximum(a1, a2))
        if spec == "uniform":   # support edge: r <= 1 / max|coordinate| ; here third coordinate is -1 -> r <= 1
            pass
        for j0 in range(0, a1.size, 400):
            sl = slice(j0, j0 + 400)
            lp = logpdf(R * a1[sl, None]) + logpdf(R * a2[sl, None]) + logpdf(R)
            lg = gt(R * M[sl, None])
            acc.append(logsumexp(lp + lg + 3 * np.log(R) + np.log(wt)[None, :] + lw[sl, None]))
    return float(logsumexp(acc))


def mc_P(spec, u, p, n, rng):
    hits = 0
    for _ in range(n // 200000):
        m = 200000
        a1, a2, b = (rq.sample_prior(spec, m, rng) for _ in range(3))
        mup = a1 + a2 + b
        mum = np.minimum.reduce([-b, -(a1 + b), -(a2 + b)])
        v = rq.sample_prior(("gennorm", float(p), 1.0), m * u, rng).reshape(m, u)
        nv = (np.abs(v) ** p).sum(1) ** (1 / p)
        hits += int(((nv <= mup) & (nv <= mum)).sum())
    pr = hits / n
    return pr, math.sqrt(max(pr * (1 - pr), 1e-300) / n)
