"""Spike 340: depth is a tail exponent (research/RAZOR_LAW.md Proposition 19), p = 1.

One AND threshold unit, Laplace(0,1) inert weights (exact correctness, as in Spikes 336/338); each active weight is a
product of L independent N(0,1) factors (L = 2, 3, 4), compared with single-layer priors matched to the predicted
effective tail exp(-(L/2)|x|^(2/L)): Laplace (L = 2), gennorm(2/3, 3/2) (L = 3), gennorm(1/2, 2) (L = 4).
usage: python -m experiments.spike340 check | run | analyse
"""
import json, math, sys
from pathlib import Path
import numpy as np
from experiments import razorquad as rq
from experiments.spike336 import GTable

RES = Path(__file__).resolve().parent / "results" / "spike340.json"
US = [16, 32, 64, 128, 256]
PRIORS = {"prod2": ("prod", 2), "prod3": ("prod", 3), "prod4": ("prod", 4),
          "match2": ("gennorm", 1.0, 1.0), "match3": ("gennorm", 2 / 3, 1.5), "match4": ("gennorm", 0.5, 2.0)}
GAUSS_L256 = 779.8113935341493  # depth 1 (Gaussian) at u = 256, Spike 338 (frozen), same estimator settings


def check():
    rng = np.random.default_rng(340); out = {"prod2_table_vs_K0_max_abs": rq.check_prod_table()}
    g4 = GTable(4)
    for name, spec in PRIORS.items():
        q = math.exp(rq.log_P_p1(spec, 4, g4)); pm, se = rq.mc_P(spec, 4, 1, 4_000_000, rng)
        out[f"u4_{name}"] = {"quad": q, "mc": pm, "se": se, "z": (q - pm) / se}
    g = GTable(256)
    for name in ["prod2", "prod3", "prod4"]:
        a = rq.log_P_p1(PRIORS[name], 256, g); b = rq.log_P_p1(PRIORS[name], 256, g, ntau=320, neta=96, nt=3600)
        out[f"refine_diff_u256_{name}"] = a - b
    print(json.dumps(out, indent=1))


def run():
    res = {"US": US, "L": {k: {} for k in PRIORS}}
    for u in US:
        g = GTable(u)
        for name, spec in PRIORS.items():
            res["L"][name][str(u)] = -rq.log_P_p1(spec, u, g); print(u, name, res["L"][name][str(u)], flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); L = res["L"]
    us4 = [32, 64, 128, 256]
    get = lambda n: [L[n][str(u)] for u in us4]
    c2 = rq.c_fit(us4, get("prod2"))
    gam = {n: rq.gamma_fit(us4, get(n)) for n in ["prod3", "prod4", "match3", "match4"]}
    ratio = {f"{d}_{u}": L[f"prod{d}"][str(u)] / L[f"match{d}"][str(u)] for d in (2, 3, 4) for u in (32, 256)}
    rate_gap = L["prod2"]["256"] / 256 - L["match2"]["256"] / 256
    def ratio_ok(d):
        r256, r32 = ratio[f"{d}_256"], ratio[f"{d}_32"]
        return 0.85 <= r256 <= 1.15 and (abs(r256 - 1) <= abs(r32 - 1) or abs(r256 - 1) <= 0.05)
    v = {"H340.1": abs(c2) <= 0.03 and abs(rate_gap) <= 0.06,
         "H340.2": 0.57 <= gam["prod3"] <= 0.77 and ratio_ok(3),
         "H340.3": 0.40 <= gam["prod4"] <= 0.60 and ratio_ok(4),
         "H340.4": GAUSS_L256 > L["prod2"]["256"] > L["prod3"]["256"] > L["prod4"]["256"]}
    v = {k: ("HELD" if x else "BROKEN") for k, x in v.items()}
    res.update(verdicts=v, c_fit_prod2=c2, gamma_fit=gam, ratio_prod_to_match=ratio, rate_gap_prod2_laplace=rate_gap)
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "c_fit_prod2", "gamma_fit", "ratio_prod_to_match", "rate_gap_prod2_laplace"]}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
