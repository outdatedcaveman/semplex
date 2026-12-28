"""Shared exact-quadrature library for Spikes 339-340 (razor law, research/RAZOR_LAW.md).

One threshold unit computing AND(x1, x2) for all u inert inputs.  Active parameters theta = r (alpha1, alpha2, -1),
alpha in T = {alpha1 < 1, alpha2 < 1, alpha1 + alpha2 >= 1}, margins mu_plus = r (alpha1 + alpha2 - 1),
mu_minus = r (1 - max(alpha)).  Jacobian r^2.

* p = 1 (exact correctness, Laplace(0,1) inert weights): accepted iff sum v^- <= mu_plus and sum v^+ < mu_minus;
  log G from Spike 336's frozen GTable; quadrature as in Spike 336 (Duffy map from the corner (1,1), eta split at 1/2).
* p = 2 (probable correctness, N(0,1) inert weights): accepted iff ||v||_2 <= min(mu_plus, mu_minus);
  G = P(chi2_u <= M^2) (regularized gamma), tabulated in log M and splined; the integrand peaks at alpha = (2/3, 2/3),
  so T is split into the six triangles with apex P = (2/3, 2/3) cut by the kink lines alpha1 = alpha2,
  2 alpha1 + alpha2 = 2, alpha1 + 2 alpha2 = 2, each Duffy-mapped from P with xi = exp(-tau).

Active priors (i.i.d. on a1, a2, b): uniform[-1,1], gennorm(beta, c) ~ exp(-c|x|^beta), cauchy, prodL (product of L
independent N(0,1); log density by log-domain convolution of the density of log|N|).
"""
import math

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import gammainc, gammaln, logsumexp, k0e

from experiments.spike336 import GTable  # frozen (Spike 336); used unchanged


# ---------------------------------------------------------------- priors
_PROD_CACHE = {}


def _prod_table(L, zlo=-45.0, zhi=15.0, h=0.01):
    """log density of Z = log|X1...XL| on a grid (X_i ~ N(0,1))."""
    if L in _PROD_CACHE:
        return _PROD_CACHE[L]
    z = np.arange(zlo, zhi + h / 2, h)
    f1 = lambda t: 0.5 * math.log(2 / math.pi) + t - 0.5 * np.exp(2 * t)
    f = f1(z)
    for _ in range(L - 1):
        new = np.empty_like(f)
        for i0 in range(0, z.size, 200):
            zi = z[i0:i0 + 200, None]
            new[i0:i0 + 200] = logsumexp(f[None, :] + f1(zi - z[None, :]), axis=1) + math.log(h)
        f = new
    _PROD_CACHE[L] = (z, f)
    return z, f


def make_logpdf(spec):
    """spec: 'uniform' | 'cauchy' | ('gennorm', beta, c) | ('prod', L)."""
    if spec == "uniform":
        return lambda x: np.where(np.abs(x) <= 1.0, math.log(0.5), -np.inf)
    if spec == "cauchy":
        return lambda x: -math.log(math.pi) - np.log1p(np.asarray(x) ** 2)
    kind = spec[0]
    if kind == "gennorm":
        beta, c = spec[1], spec[2]
        lnorm = -math.log(2 * math.gamma(1 + 1 / beta) * c ** (-1 / beta))
        return lambda x: lnorm - c * np.abs(x) ** beta
    if kind == "prod":
        L = spec[1]
        if L == 1:
            return make_logpdf(("gennorm", 2.0, 0.5))
        z, f = _prod_table(L)
        def lp(x):
            ax = np.maximum(np.abs(x), 1e-300)
            lz = np.log(ax)
            return np.interp(lz, z, f, left=f[0], right=-np.inf) - np.log(2 * ax)
        return lp
    raise ValueError(spec)


def sample_prior(spec, size, rng):
    if spec == "uniform":
        return rng.uniform(-1, 1, size)
    if spec == "cauchy":
        return rng.standard_cauchy(size)
    if spec[0] == "gennorm":
        beta, c = spec[1], spec[2]
        g = (rng.gamma(1 / beta, 1.0, size) / c) ** (1 / beta)
        return g * rng.choice([-1.0, 1.0], size)
    if spec[0] == "prod":
        x = np.ones(size)
        for _ in range(spec[1]):
            x = x * rng.standard_normal(size)
        return x
    raise ValueError(spec)


# ---------------------------------------------------------------- inert constraint, p = 2
def log_gammainc_real(a, x):
    x = np.asarray(x, dtype=float)
    out = np.full_like(x, -np.inf)
    pos = x > 0
    with np.errstate(divide="ignore"):
        d = np.log(gammainc(a, x[pos]))
    xs = x[pos]
    small = ~np.isfinite(d) | (d < -600)
    if small.any():
        xx = xs[small]; term = np.ones_like(xx); S = np.ones_like(xx)
        for j in range(1, 2000):
            term = term * xx / (a + j); S = S + term
            if np.all(term < 1e-17 * S):
                break
        d[small] = a * np.log(xx) - xx - gammaln(a + 1) + np.log(S)
    out[pos] = d
    return out


class G2Table:
    """log P(chi2_u <= M^2) as a cubic spline in log M."""
    def __init__(self, u, lo=-40.0, hi=18.0, n=6000):
        self.lm = np.linspace(lo, hi, n)
        vals = log_gammainc_real(u / 2.0, np.exp(2 * self.lm) / 2.0)
        self.spl = CubicSpline(self.lm, vals)
        self.lo, self.hi = lo, hi
        self.u = u

    def __call__(self, M):
        lm = np.log(np.maximum(M, 1e-300))
        out = self.spl(np.clip(lm, self.lo, self.hi))
        return np.where(lm < self.lo, self.u * (lm - self.lo) + self.spl(self.lo), out)

    def exact(self, M):
        return float(log_gammainc_real(self.u / 2.0, np.array([M * M / 2.0]))[0])


# ---------------------------------------------------------------- quadrature
def _rgrid(spec, nt, tlo, thi):
    if spec == "uniform":
        g, gw = np.polynomial.legendre.leggauss(nt // 8)
        t = np.concatenate([tlo + (g + 1) / 2 * (-2 - tlo), -2 + (g + 1)])
        wt = np.concatenate([gw / 2 * (-2 - tlo), gw])
    else:
        t = np.linspace(tlo, thi, nt); dt = t[1] - t[0]
        wt = np.full(nt, dt); wt[0] = wt[-1] = dt / 2
    return t, wt


def log_P_p1(spec, u, gt, ntau=160, neta=48, nt=1800, tlo=-14.0, thi=18.0):
    logpdf = make_logpdf(spec)
    tau = np.linspace(0.0, 28.0, ntau); dtau = tau[1] - tau[0]
    wtau = np.full(ntau, dtau); wtau[0] = wtau[-1] = dtau / 2
    g, gw = np.polynomial.legendre.leggauss(neta)
    eta = np.concatenate([(g + 1) / 4, 0.5 + (g + 1) / 4]); weta = np.concatenate([gw / 4, gw / 4])
    xi = np.exp(-tau)
    XI, ETA = np.meshgrid(xi, eta, indexing="ij")
    a1 = 1.0 - XI * ETA; a2 = 1.0 - XI * (1.0 - ETA)
    lw = np.log(np.outer(wtau, weta)) + 2 * np.log(XI)
    mup = a1 + a2 - 1.0; mum = 1.0 - np.maximum(a1, a2)
    a1, a2, mup, mum, lw = (z.ravel() for z in (a1, a2, mup, mum, lw))
    t, wt = _rgrid(spec, nt, tlo, 0.0 if spec == "uniform" else thi)
    R = np.exp(t)[None, :]
    acc = []
    for j0 in range(0, a1.size, 400):
        sl = slice(j0, j0 + 400)
        lp = logpdf(R * a1[sl, None]) + logpdf(R * a2[sl, None]) + logpdf(R)
        lg = gt(R * mum[sl, None], R * mup[sl, None])
        acc.append(logsumexp(lp + lg + 3 * np.log(R) + np.log(wt)[None, :] + lw[sl, None]))
    return float(logsumexp(acc))


_P = np.array([2 / 3, 2 / 3])
_BND = [np.array(v) for v in [(1, 0), (1, 0.5), (1, 1), (0.5, 1), (0, 1), (0.5, 0.5)]]


def log_P_p2(spec, u, g2, ntau=160, neta=48, nt=1800, tlo=-14.0, thi=18.0):
    logpdf = make_logpdf(spec)
    tau = np.linspace(0.0, 28.0, ntau); dtau = tau[1] - tau[0]
    wtau = np.full(ntau, dtau); wtau[0] = wtau[-1] = dtau / 2
    eta, weta = np.polynomial.legendre.leggauss(neta); eta = (eta + 1) / 2; weta = weta / 2
    xi = np.exp(-tau)
    t, wt = _rgrid(spec, nt, tlo, 0.0 if spec == "uniform" else thi)
    R = np.exp(t)[None, :]
    acc = []
    for k in range(6):
        Va, Vb = _BND[k], _BND[(k + 1) % 6]
        e1, e2 = Va - _P, Vb - Va
        jac = abs(e1[0] * e2[1] - e1[1] * e2[0])
        XI, ETA = np.meshgrid(xi, eta, indexing="ij")
        a1 = _P[0] + XI * (e1[0] + ETA * e2[0]); a2 = _P[1] + XI * (e1[1] + ETA * e2[1])
        lw = (np.log(np.outer(wtau, weta)) + 2 * np.log(XI) + math.log(jac)).ravel()
        a1, a2 = a1.ravel(), a2.ravel()
        M = np.minimum(a1 + a2 - 1.0, 1.0 - np.maximum(a1, a2))
        for j0 in range(0, a1.size, 400):
            sl = slice(j0, j0 + 400)
            lp = logpdf(R * a1[sl, None]) + logpdf(R * a2[sl, None]) + logpdf(R)
            lg = g2(R * M[sl, None])
            acc.append(logsumexp(lp + lg + 3 * np.log(R) + np.log(wt)[None, :] + lw[sl, None]))
    return float(logsumexp(acc))


# ---------------------------------------------------------------- Monte Carlo (checks at small u)
def mc_P(spec, u, p, n, rng):
    hits = 0
    for _ in range(n // 200000):
        m = 200000
        a1, a2, b = (sample_prior(spec, m, rng) for _ in range(3))
        mup = a1 + a2 + b
        mum = np.minimum.reduce([-b, -(a1 + b), -(a2 + b)])
        if p == 1:
            v = rng.laplace(0, 1, (m, u))
            ok = (mup >= np.clip(-v, 0, None).sum(1)) & (mum > np.clip(v, 0, None).sum(1))
        else:
            v = rng.standard_normal((m, u))
            nv = np.sqrt((v * v).sum(1))
            ok = (nv <= mup) & (nv <= mum)
        hits += int(ok.sum())
    pr = hits / n
    return pr, math.sqrt(max(pr * (1 - pr), 1e-300) / n)


def check_prod_table():
    """L = 2 table against the closed form K0(|x|)/pi."""
    lp = make_logpdf(("prod", 2))
    xs = np.array([1e-3, 0.1, 1.0, 5.0, 20.0, 100.0])
    exact = np.log(k0e(xs)) - xs - math.log(math.pi)
    return float(np.max(np.abs(lp(xs) - exact)))


def gamma_fit(us, L):
    """Fit L = A u^gamma + b log u + d (4 points -> exact) by scanning gamma; returns gamma."""
    us = np.asarray(us, float); L = np.asarray(L, float)
    best = None
    for gm in np.linspace(0.05, 1.5, 2901):
        A = np.c_[us ** gm, np.log(us), np.ones_like(us)]
        co, res, *_ = np.linalg.lstsq(A, L, rcond=None)
        r = float(np.sum((A @ co - L) ** 2))
        if best is None or r < best[0]:
            best = (r, gm)
    return best[1]


def c_fit(us, L):
    us = np.asarray(us, float)
    A = np.c_[us * np.log(us), us, np.log(us), np.ones_like(us)]
    return float(np.linalg.lstsq(A, np.asarray(L, float), rcond=None)[0][0])
