"""Spike 336: the razor-tail theorem (Theorem 17) on one threshold unit.

A single threshold unit h = 1[a1 x1 + a2 x2 + b + v.y >= 0] must compute AND(x1, x2) for every value of u inert inputs y.
Active parameters (a1, a2, b) are i.i.d. from an "active" prior with a chosen tail; inert weights v_i are i.i.d.
Laplace(0, 1) (|v| ~ Exp(1), so sums of |v| have exact gamma CDFs).

Exact reduction (box case, one unit): with theta = r (alpha1, alpha2, -1), alpha in the triangle
T = {alpha1 < 1, alpha2 < 1, alpha1 + alpha2 >= 1}, the margins are mu_plus = r (alpha1 + alpha2 - 1) (slack on f = 1 rows)
and mu_minus = r (1 - max(alpha1, alpha2)) (slack on f = 0 rows), and the unit is correct for all y iff
sum v_i^- <= mu_plus and sum v_i^+ < mu_minus.  Hence
    P_u = int_T dalpha int_0^inf r^2 p(r a1) p(r a2) p(-r) G_u(r mu_minus, r mu_plus) dr,
    G_u(A, B) = 2^-u sum_k C(u, k) P(k, A) P(u - k, B),   P = regularized lower gamma (P(0, .) = 1).
Everything is computed in log space; log G_u is tabulated on a log-log grid and evaluated by bicubic spline.

usage: python -m experiments.spike336 check | run | analyse
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RectBivariateSpline
from scipy.special import gammainc, gammaln, logsumexp

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results" / "spike336.json"
US = [8, 16, 32, 64, 128]
PRIORS = ["uniform", "gennorm4", "gauss", "laplace", "cauchy"]
PRED_C = {"uniform": 1.0, "gennorm4": 0.75, "gauss": 0.5, "laplace": 0.0, "cauchy": 0.0}


def logpdf(name, x):
    x = np.abs(x)
    if name == "uniform":
        return np.where(x <= 1.0, math.log(0.5), -np.inf)
    if name == "gennorm4":
        return math.log(4.0 / (2.0 * math.gamma(0.25))) - x ** 4
    if name == "gauss":
        return -0.5 * math.log(2 * math.pi) - 0.5 * x * x
    if name == "laplace":
        return math.log(0.5) - x
    if name == "cauchy":
        return -math.log(math.pi) - np.log1p(x * x)
    raise ValueError(name)


def log_gammainc(k, x):
    """log P(k, x) for integer k >= 0 and array x >= 0 (log of 0 -> -inf)."""
    x = np.asarray(x, dtype=float)
    if k == 0:
        return np.zeros_like(x)
    out = np.full_like(x, -np.inf)
    pos = x > 0
    with np.errstate(divide="ignore"):
        direct = np.log(gammainc(k, x[pos]))
    xs = x[pos]
    small = ~np.isfinite(direct) | (direct < -600)
    if small.any():
        xx = xs[small]
        # series: P(k,x) = x^k e^-x / k! * sum_j x^j / ((k+1)...(k+j))
        term = np.ones_like(xx); S = np.ones_like(xx)
        for j in range(1, 400):
            term = term * xx / (k + j); S = S + term
            if np.all(term < 1e-17 * S):
                break
        direct[small] = k * np.log(xx) - xx - gammaln(k + 1) + np.log(S)
    out[pos] = direct
    return out


class GTable:
    def __init__(self, u, lo=-40.0, hi=16.0, n=1400):
        self.u = u
        self.lx = np.linspace(lo, hi, n)
        x = np.exp(self.lx)
        LF = np.stack([log_gammainc(k, x) for k in range(u + 1)])  # (u+1, n)
        logC = gammaln(u + 1) - gammaln(np.arange(u + 1) + 1) - gammaln(u - np.arange(u + 1) + 1)
        G = np.full((n, n), -np.inf)
        for i0 in range(0, n, 100):
            blk = logC[:, None, None] + LF[:, i0:i0 + 100, None] + LF[::-1, None, :]
            G[i0:i0 + 100] = logsumexp(blk, axis=0)
        self.G = G - u * math.log(2.0)
        self.G0 = LF[u] - u * math.log(2.0)  # A -> 0: only k = 0 term survives -> 2^-u P(u, B)
        self.spl = RectBivariateSpline(self.lx, self.lx, self.G, kx=3, ky=3)
        self.lo, self.hi = lo, hi

    def __call__(self, A, B):
        la = np.clip(np.log(np.maximum(A, 1e-300)), self.lo, self.hi)
        lb = np.clip(np.log(np.maximum(B, 1e-300)), self.lo, self.hi)
        return self.spl.ev(la, lb)

    def exact(self, A, B):
        u = self.u
        terms = [gammaln(u + 1) - gammaln(k + 1) - gammaln(u - k + 1) + log_gammainc(k, np.array([A]))[0]
                 + log_gammainc(u - k, np.array([B]))[0] for k in range(u + 1)]
        return logsumexp(terms) - u * math.log(2.0)


def log_P(prior, u, gt, ntau=160, neta=48, nt=1800, tlo=-14.0, thi=18.0):
    """log P_u by quadrature: Duffy map of T from the corner (1,1), xi = exp(-tau); r = exp(t)."""
    tau = np.linspace(0.0, 28.0, ntau); dtau = tau[1] - tau[0]
    wtau = np.full(ntau, dtau); wtau[0] = wtau[-1] = dtau / 2
    # split eta at 1/2: mu_minus = 1 - max(alpha1, alpha2) has a kink there (pre-verdict fix, see report)
    g, gw = np.polynomial.legendre.leggauss(neta)
    eta = np.concatenate([(g + 1) / 4, 0.5 + (g + 1) / 4]); weta = np.concatenate([gw / 4, gw / 4])
    xi = np.exp(-tau)
    # alpha = V0 + xi [ (V1 - V0) + eta (V2 - V1) ],  V0=(1,1), V1=(1,0), V2=(0,1); Jacobian xi (dalpha = xi dxi deta)
    XI, ETA = np.meshgrid(xi, eta, indexing="ij")
    a1 = 1.0 - XI * ETA
    a2 = 1.0 - XI * (1.0 - ETA)
    lw_alpha = np.log(np.outer(wtau, weta)) + 2 * np.log(XI)  # dxi = xi dtau, Jacobian xi
    mup = a1 + a2 - 1.0
    mum = 1.0 - np.maximum(a1, a2)
    a1, a2, mup, mum, lw_alpha = (z.ravel() for z in (a1, a2, mup, mum, lw_alpha))
    if prior == "uniform":
        # integrand peaks at the support edge r = 1 (t = 0): Gauss-Legendre on [tlo, -2] and [-2, 0]
        g, gw = np.polynomial.legendre.leggauss(nt // 8)
        t = np.concatenate([tlo + (g + 1) / 2 * (-2 - tlo), -2 + (g + 1)]); wt = np.concatenate([gw / 2 * (-2 - tlo), gw])
    else:
        t = np.linspace(tlo, thi, nt); dt = t[1] - t[0]
        wt = np.full(nt, dt); wt[0] = wt[-1] = dt / 2
    r = np.exp(t)
    acc = []
    for j0 in range(0, a1.size, 400):
        sl = slice(j0, j0 + 400)
        R = r[None, :]
        lp = logpdf(prior, R * a1[sl, None]) + logpdf(prior, R * a2[sl, None]) + logpdf(prior, R)
        lg = gt(R * mum[sl, None], R * mup[sl, None])
        tot = lp + lg + 3 * np.log(R) + np.log(wt)[None, :] + lw_alpha[sl, None]  # r^2 dr = r^3 dt
        acc.append(logsumexp(tot))
    return float(logsumexp(acc))


def mc_check(prior, u, n, rng):
    """Plain Monte Carlo of P_u (only for small u)."""
    def draw(size):
        if prior == "uniform":
            return rng.uniform(-1, 1, size)
        if prior == "gennorm4":
            g = rng.gamma(0.25, 1.0, size) ** 0.25
            return g * rng.choice([-1.0, 1.0], size)
        if prior == "gauss":
            return rng.standard_normal(size)
        if prior == "laplace":
            return rng.laplace(0, 1, size)
        if prior == "cauchy":
            return rng.standard_cauchy(size)
    hits = 0
    for _ in range(n // 200000):
        m = 200000
        a1, a2, b = draw(m), draw(m), draw(m)
        v = rng.laplace(0, 1, (m, u))
        neg = np.clip(-v, 0, None).sum(1); pos = np.clip(v, 0, None).sum(1)
        mup = a1 + a2 + b
        mum = np.minimum.reduce([-b, -(a1 + b), -(a2 + b)])
        hits += int(np.sum((mup >= neg) & (mum > pos)))
    p = hits / n
    return p, math.sqrt(p * (1 - p) / n)


def check():
    rng = np.random.default_rng(336)
    out = {}
    gt = GTable(128)
    errs = []
    for _ in range(40):
        A, B = np.exp(rng.uniform(-6, 8, 2))
        errs.append(abs(float(gt(np.array([A]), np.array([B]))[0]) - gt.exact(A, B)))
    out["spline_max_abs_err_u128"] = max(errs)
    gt4 = GTable(4)
    for pr in PRIORS:
        lp = log_P(pr, 4, gt4)
        p_mc, se = mc_check(pr, 4, 4_000_000, rng)
        out[f"u4_{pr}"] = {"quad": math.exp(lp), "mc": p_mc, "mc_se": se, "z": (math.exp(lp) - p_mc) / se}
    for pr in PRIORS:
        a = log_P(pr, 128, gt)
        b = log_P(pr, 128, gt, ntau=320, neta=96, nt=3600)
        out[f"refine_u128_{pr}"] = a - b
    print(json.dumps(out, indent=1))


def run():
    res = {"US": US, "L": {}}
    for u in US:
        gt = GTable(u)
        for pr in PRIORS:
            res["L"].setdefault(pr, {})[str(u)] = -log_P(pr, u, gt)
            print(u, pr, res["L"][pr][str(u)], flush=True)
    RES.parent.mkdir(exist_ok=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text())
    L = res["L"]
    an = {}
    for pr in PRIORS:
        l = {int(k): v for k, v in L[pr].items()}
        ceff = {f"{u}-{2*u}": (l[2 * u] - 2 * l[u]) / (2 * u * math.log(2)) for u in (16, 32, 64)}
        an[pr] = {"ceff": ceff, "L_over_u": {u: l[u] / u for u in US}, "dL_64_128": l[128] - l[64]}
    v = {}
    for pr in ("uniform", "gennorm4", "gauss"):
        c1, c3 = an[pr]["ceff"]["16-32"], an[pr]["ceff"]["64-128"]
        ok = abs(c3 - PRED_C[pr]) <= 0.10 and (abs(c3 - PRED_C[pr]) <= abs(c1 - PRED_C[pr]) or abs(c3 - PRED_C[pr]) <= 0.05)
        v[pr] = "HELD" if ok else "BROKEN"
    c3 = an["laplace"]["ceff"]["64-128"]; lu = an["laplace"]["L_over_u"]
    v["laplace"] = "HELD" if (abs(c3) <= 0.10 and lu[128] <= 1.2 * lu[64]) else "BROKEN"
    c3 = an["cauchy"]["ceff"]["64-128"]; d = an["cauchy"]["dL_64_128"]
    v["cauchy"] = "HELD" if (c3 <= 0.05 and 1.0 <= d <= 4.0) else "BROKEN"
    # ordering criterion: ceff(64-128) strictly ordered uniform > gennorm4 > gauss > laplace
    cs = [an[p]["ceff"]["64-128"] for p in ("uniform", "gennorm4", "gauss", "laplace")]
    v["ordering"] = "HELD" if all(cs[i] > cs[i + 1] for i in range(3)) else "BROKEN"
    res["analysis"] = an; res["verdicts"] = v
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({"verdicts": v, "analysis": an}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
