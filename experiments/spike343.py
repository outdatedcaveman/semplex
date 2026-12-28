"""Spike 343: the razor law at new slack exponents p = 3 and p = 4 (inert inputs in l_{3/2} and l_{4/3} balls).
usage: python -m experiments.spike343 check | run | analyse
"""
import json, math, sys
from pathlib import Path
import numpy as np
from experiments import razorquad as rq, razorquad2 as rq2

RES = Path(__file__).resolve().parent / "results" / "spike343.json"
US = [16, 32, 64, 128, 256]; PS = [3, 4]
PRIORS = {"uniform": "uniform", "gennorm4": ("gennorm", 4.0, 1.0), "gauss": ("gennorm", 2.0, 0.5),
          "laplace": ("gennorm", 1.0, 1.0), "cauchy": "cauchy"}


def check():
    rng = np.random.default_rng(343); out = {}
    for p in PS:
        g = rq2.GpTable(256, p)
        out[f"spline_err_p{p}"] = max(abs(float(g(np.array([M]))[0]) - g.exact(M)) for M in np.exp(rng.uniform(-2, 4, 30)))
        g4 = rq2.GpTable(4, p)
        for name, spec in PRIORS.items():
            q = math.exp(rq2.log_P(spec, 4, p, g4)); pm, se = rq2.mc_P(spec, 4, p, 4_000_000, rng)
            out[f"p{p}_u4_{name}"] = {"quad": q, "mc": pm, "se": se, "z": (q - pm) / se}
        for name in ["uniform", "gauss", "cauchy"]:
            a = rq2.log_P(PRIORS[name], 256, p, g); b = rq2.log_P(PRIORS[name], 256, p, g, ntau=320, neta=96, nt=3600)
            out[f"p{p}_refine_diff_u256_{name}"] = a - b
    print(json.dumps(out, indent=1))


def run():
    res = {"US": US, "L": {}}
    for p in PS:
        for u in US:
            g = rq2.GpTable(u, p)
            for name, spec in PRIORS.items():
                res["L"].setdefault(f"p{p}_{name}", {})[str(u)] = -rq2.log_P(spec, u, p, g)
                print(p, u, name, res["L"][f"p{p}_{name}"][str(u)], flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); L = res["L"]; us4 = [32, 64, 128, 256]
    get = lambda k: [L[k][str(u)] for u in us4]
    c = {k: rq.c_fit(us4, get(k)) for k in L}; gam = {k: rq.gamma_fit(us4, get(k)) for k in L}
    dC = {p: L[f"p{p}_cauchy"]["256"] - L[f"p{p}_cauchy"]["128"] for p in PS}
    sub = lambda k: L[k]["256"] / 256 < L[k]["128"] / 128
    v = {"H343.1": abs(c["p3_uniform"] - 1 / 3) <= 0.03, "H343.2": abs(c["p3_gennorm4"] - 1 / 12) <= 0.03,
         "H343.3": 0.57 <= gam["p3_gauss"] <= 0.77 and sub("p3_gauss"),
         "H343.4": 0.23 <= gam["p3_laplace"] <= 0.43 and sub("p3_laplace"),
         "H343.5": abs(c["p4_uniform"] - 0.25) <= 0.03, "H343.6": abs(c["p4_gennorm4"]) <= 0.03,
         "H343.7": 0.40 <= gam["p4_gauss"] <= 0.60 and sub("p4_gauss"),
         "H343.8": 0.15 <= gam["p4_laplace"] <= 0.35 and sub("p4_laplace"),
         "H343.9": all(0.25 * (3 / p) <= dC[p] <= 2.0 * (3 / p) for p in PS)}
    v = {k: ("HELD" if x else "BROKEN") for k, x in v.items()}
    res.update(verdicts=v, c_fit=c, gamma_fit=gam, dL_cauchy=dC)
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "c_fit", "gamma_fit", "dL_cauchy"]}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
