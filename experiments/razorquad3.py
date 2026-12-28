"""Single-unit razor for any non-constant 2-input threshold table at p = 1 (Spike 344).

Tables are mapped onto the AND cone by an input/unit negation, which is linear in the parameters with |det| = 1:
  AND:      prior factor p(a1') p(a2') p(b')                 with theta' = r(alpha1, alpha2, -1)
  OR:       p(a1') p(a2') p(-b' - a1' - a2')   (negate both inputs and the unit; margins swap, G symmetric)
  ONEPT:    p(a1') p(a2') p(b' + a1')          (negate x1: table x1 AND NOT x2, up to the input swap)
Inert weights Laplace(0,1); G from Spike 336's frozen GTable.  Uniform priors: per-node support edge r_max(alpha),
Gauss-Legendre in t on [tlo, log r_max].
"""
import math
import numpy as np
from scipy.special import logsumexp
from experiments import razorquad as rq


def xi_nodes(n, xi0=0.05, tmax=28.0):
    """Nodes/weights for xi in (0, 1]: Gauss-Legendre on [xi0, 1] (n//2 nodes) plus xi = exp(-tau),
    tau in [-log xi0, tmax] by Gauss-Legendre (n//2 nodes; weight xi dtau).  Avoids the trapezoid endpoint error at xi = 1."""
    g, gw = np.polynomial.legendre.leggauss(n // 2)
    x1 = xi0 + (g + 1) / 2 * (1 - xi0); w1 = gw / 2 * (1 - xi0)
    t0 = -math.log(xi0)
    tau = t0 + (g + 1) / 2 * (tmax - t0); wt = gw / 2 * (tmax - t0)
    x2 = np.exp(-tau); w2 = wt * x2
    return np.concatenate([x1, x2]), np.concatenate([w1, w2])


def _third(table, a1, a2):
    # coefficient k such that the third active parameter equals r * k
    if table == "AND":
        return -np.ones_like(a1)
    if table == "OR":
        return 1.0 - a1 - a2
    if table == "ONEPT":
        return a1 - 1.0
    raise ValueError(table)


def log_P_table(spec, table, u, gt, ntau=160, neta=48, nt=1800, tlo=-14.0, thi=18.0):
    logpdf = rq.make_logpdf(spec)
    xi, wxi = xi_nodes(ntau)
    g, gw = np.polynomial.legendre.leggauss(neta)
    eta = np.concatenate([(g + 1) / 4, 0.5 + (g + 1) / 4]); weta = np.concatenate([gw / 4, gw / 4])
    XI, ETA = np.meshgrid(xi, eta, indexing="ij")
    a1 = 1.0 - XI * ETA; a2 = 1.0 - XI * (1.0 - ETA)
    lw = np.log(np.outer(wxi, weta)) + np.log(XI)   # d(alpha) = xi dxi deta
    mup = a1 + a2 - 1.0; mum = 1.0 - np.maximum(a1, a2)
    a1, a2, mup, mum, lw = (z.ravel() for z in (a1, a2, mup, mum, lw))
    k3 = _third(table, a1, a2)
    acc = []
    if spec == "uniform":
        gl, glw = np.polynomial.legendre.leggauss(nt // 4)
        rmax = 1.0 / np.maximum.reduce([np.abs(a1), np.abs(a2), np.abs(k3)])
        tmax = np.log(rmax)
        for j0 in range(0, a1.size, 400):
            sl = slice(j0, j0 + 400)
            T = tlo + (gl[None, :] + 1) / 2 * (tmax[sl, None] - tlo)
            W = glw[None, :] / 2 * (tmax[sl, None] - tlo)
            R = np.exp(T)
            lg = gt(R * mum[sl, None], R * mup[sl, None])
            acc.append(logsumexp(3 * math.log(0.5) + lg + 3 * T + np.log(W) + lw[sl, None]))
        return float(logsumexp(acc))
    t = np.linspace(tlo, thi, nt); dt = t[1] - t[0]
    wt = np.full(nt, dt); wt[0] = wt[-1] = dt / 2
    R = np.exp(t)[None, :]
    for j0 in range(0, a1.size, 400):
        sl = slice(j0, j0 + 400)
        lp = logpdf(R * a1[sl, None]) + logpdf(R * a2[sl, None]) + logpdf(R * k3[sl, None])
        lg = gt(R * mum[sl, None], R * mup[sl, None])
        acc.append(logsumexp(lp + lg + 3 * np.log(R) + np.log(wt)[None, :] + lw[sl, None]))
    return float(logsumexp(acc))


def tables_of(a1, a2, b):
    """Truth table of h = [a1 x1 + a2 x2 + b >= 0] as a 4-bit code over x = 00, 10, 01, 11."""
    code = np.zeros(a1.shape, dtype=np.int64)
    for k, (x1, x2) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
        code |= ((a1 * x1 + a2 * x2 + b) >= 0).astype(np.int64) << k
    return code


def mc_table(spec, table, u, n, rng):
    """Plain MC of one unit keeping its table on every inert slice (Laplace inert, p = 1)."""
    target = {"AND": 0b1000, "OR": 0b1110, "ONEPT": 0b0010}[table]   # ONEPT = x1 AND NOT x2 (true at x = 10)
    hits = 0
    for _ in range(n // 200000):
        m = 200000
        a1, a2, b = (rq.sample_prior(spec, m, rng) for _ in range(3))
        ok = tables_of(a1, a2, b) == target
        v = rng.laplace(0, 1, (m, u)); pos = np.clip(v, 0, None).sum(1); neg = np.clip(-v, 0, None).sum(1)
        for k, (x1, x2) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            pre = a1 * x1 + a2 * x2 + b
            if target >> k & 1:
                ok &= pre - neg >= 0
            else:
                ok &= pre + pos < 0
        hits += int(ok.sum())
    pr = hits / n
    return pr, math.sqrt(max(pr * (1 - pr), 1e-300) / n)
