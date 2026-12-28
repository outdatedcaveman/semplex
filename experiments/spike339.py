"""Spike 339: the razor law at p = 2 (probable correctness), research/RAZOR_LAW.md Theorem 18.

One AND threshold unit; inert weights N(0,1); accepted iff ||v||_2 <= min(mu_plus, mu_minus) (the CLT form of
"correct with high probability over random inert inputs", z = 1).  Exact quadrature via experiments/razorquad.py.
usage: python -m experiments.spike339 check | run | analyse
"""
import json, math, sys
from pathlib import Path
import numpy as np
from experiments import razorquad as rq

RES = Path(__file__).resolve().parent / "results" / "spike339.json"
US = [16, 32, 64, 128, 256]
PRIORS = {"uniform": "uniform", "gennorm4": ("gennorm", 4.0, 1.0), "gauss": ("gennorm", 2.0, 0.5),
          "laplace": ("gennorm", 1.0, 1.0), "cauchy": "cauchy"}


def check():
    rng = np.random.default_rng(339); out = {}
    g = rq.G2Table(256)
    out["spline_err_u256"] = max(abs(float(g(np.array([M]))[0]) - g.exact(M)) for M in np.exp(rng.uniform(-3, 4, 30)))
    g4 = rq.G2Table(4)
    for name, spec in PRIORS.items():
        q = math.exp(rq.log_P_p2(spec, 4, g4)); pm, se = rq.mc_P(spec, 4, 2, 4_000_000, rng)
        out[f"u4_{name}"] = {"quad": q, "mc": pm, "se": se, "z": (q - pm) / se}
    for name in ["uniform", "gauss", "laplace", "cauchy"]:
        a = rq.log_P_p2(PRIORS[name], 256, g); b = rq.log_P_p2(PRIORS[name], 256, g, ntau=320, neta=96, nt=3600)
        out[f"refine_diff_u256_{name}"] = a - b
    print(json.dumps(out, indent=1))


def run():
    res = {"US": US, "L": {k: {} for k in PRIORS}}
    for u in US:
        g = rq.G2Table(u)
        for name, spec in PRIORS.items():
            res["L"][name][str(u)] = -rq.log_P_p2(spec, u, g); print(u, name, res["L"][name][str(u)], flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); L = res["L"]
    us4 = [32, 64, 128, 256]
    get = lambda n, us: [L[n][str(u)] for u in us]
    c = {n: rq.c_fit(us4, get(n, us4)) for n in PRIORS}
    gam = {n: rq.gamma_fit(us4, get(n, us4)) for n in PRIORS}
    v = {"H339.1": abs(c["uniform"] - 0.5) <= 0.03, "H339.2": abs(c["gennorm4"] - 0.25) <= 0.03,
         "H339.3": abs(c["gauss"]) <= 0.03,
         "H339.4": (0.4 <= gam["laplace"] <= 0.6) and (L["laplace"]["256"] / 256 < L["laplace"]["128"] / 128),
         "H339.5": 0.5 <= L["cauchy"]["256"] - L["cauchy"]["128"] <= 2.0}
    v = {k: ("HELD" if x else "BROKEN") for k, x in v.items()}
    res.update(verdicts=v, c_fit_32_256=c, gamma_fit_32_256=gam, dL_cauchy=L["cauchy"]["256"] - L["cauchy"]["128"])
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "c_fit_32_256", "gamma_fit_32_256", "dL_cauchy"]}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
