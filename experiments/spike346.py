"""Spike 346: the slowly converging regimes at very large u (to 2^20).
Cases (one AND unit; inert inputs in the l_q ball, slack ||v||_p <= min margin, inert density ~ exp(-|v|^p)):
  p4_laplace (Laplace active, p = 4; predicted u^(1/4));
  p1_prod4 / p1_match4 (depth-4 Gaussian product vs exp(-2|x|^(1/2)), p = 1 symmetric; predicted u^(1/2), ratio -> 1);
  p1_prod3 / p1_match3 (depth 3 vs exp(-1.5|x|^(2/3)); predicted u^(2/3), ratio -> 1).
usage: python -m experiments.spike346 check | run | analyse
"""
import json, sys
from pathlib import Path
import numpy as np
from experiments import razorquad as rq, razorquad4 as rq4

RES = Path(__file__).resolve().parent / "results" / "spike346.json"
US = [2 ** k for k in range(8, 21, 2)]
CASES = {"p4_laplace": (("gennorm", 1.0, 1.0), 4), "p1_prod4": (("prod", 4), 1), "p1_match4": (("gennorm", 0.5, 2.0), 1),
         "p1_prod3": (("prod", 3), 1), "p1_match3": (("gennorm", 2 / 3, 1.5), 1)}


def check():
    out = {}
    for name in ["p4_laplace", "p1_prod4", "p1_match3"]:
        spec, p = CASES[name]
        a = rq4.log_P(spec, 2 ** 20, p); b = rq4.log_P(spec, 2 ** 20, p, ntau=320, neta=96, n1=600, n2=600, n3=600)
        out[f"refine_diff_u2^20_{name}"] = a - b
    print(json.dumps(out, indent=1))


def run():
    res = {"US": US, "L": {k: {} for k in CASES}}
    for u in US:
        for name, (spec, p) in CASES.items():
            res["L"][name][str(u)] = -rq4.log_P(spec, u, p); print(u, name, res["L"][name][str(u)], flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); L = res["L"]; top = US[-4:]
    gam = {k: rq.gamma_fit(top, [L[k][str(u)] for u in top]) for k in L}
    ratio = {f"{d}_{u}": L[f"p1_prod{d}"][str(u)] / L[f"p1_match{d}"][str(u)] for d in (3, 4) for u in US}
    mono = {d: all(abs(ratio[f"{d}_{US[i+1]}"] - 1) < abs(ratio[f"{d}_{US[i]}"] - 1) for i in range(len(US) - 1)) for d in (3, 4)}
    v = {"H346.1": 0.18 <= gam["p4_laplace"] <= 0.32,
         "H346.2": 0.45 <= gam["p1_prod4"] <= 0.55 and 0.45 <= gam["p1_match4"] <= 0.55,
         "H346.3": 0.60 <= gam["p1_prod3"] <= 0.73 and 0.60 <= gam["p1_match3"] <= 0.73,
         "H346.4": abs(ratio[f"4_{US[-1]}"] - 1) <= 0.05 and mono[4],
         "H346.5": abs(ratio[f"3_{US[-1]}"] - 1) <= 0.03 and mono[3]}
    v = {k: ("HELD" if x else "BROKEN") for k, x in v.items()}
    res.update(verdicts=v, gamma_fit_top4=gam, ratio=ratio)
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "gamma_fit_top4", "ratio"]}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
