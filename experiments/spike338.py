"""Spike 338: out-of-sample test of the light-tailed razor coefficients (Theorem 17) at u = 256.

Follows Spike 336 (frozen). For each prior, fix c at its theoretical value, fit L = c u log u + a u + b log u + d on
Spike 336's u = 32, 64, 128 (three points, three unknowns), and forecast L(256). Cauchy: free 4-parameter fit
{u log u, u, log u, 1} on u = 16..128. Then compute L(256) with Spike 336's frozen estimator.

usage: python -m experiments.spike338 forecast | check | run | analyse
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

from experiments.spike336 import GTable, log_P

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "results" / "spike336.json"
RES = ROOT / "results" / "spike338.json"
C_THEORY = {"uniform": 1.0, "gennorm4": 0.75, "gauss": 0.5, "laplace": 0.0}
TOL = {"uniform": 0.5, "gennorm4": 0.5, "gauss": 0.5, "laplace": 0.5, "cauchy": 1.0}


def forecasts():
    L = json.loads(SRC.read_text())["L"]
    out = {}
    g = lambda us: np.c_[us, np.log(us), np.ones(len(us))]
    for p, c in C_THEORY.items():
        us = np.array([32.0, 64.0, 128.0])
        y = np.array([L[p][str(int(u))] for u in us]) - c * us * np.log(us)
        co = np.linalg.solve(g(us), y)
        out[p] = float((g(np.array([256.0])) @ co)[0] + c * 256 * math.log(256))
    f = lambda us: np.c_[us * np.log(us), us, np.log(us), np.ones(len(us))]
    us = np.array([16.0, 32.0, 64.0, 128.0])
    co = np.linalg.solve(f(us), np.array([L["cauchy"][str(int(u))] for u in us]))
    out["cauchy"] = float((f(np.array([256.0])) @ co)[0])
    return out


def forecast():
    print(json.dumps(forecasts(), indent=1))


def check():
    gt = GTable(256)
    out = {}
    for p in ["uniform", "gauss", "cauchy"]:
        a = log_P(p, 256, gt)
        b = log_P(p, 256, gt, ntau=320, neta=96, nt=3600)
        out[p] = a - b  # differences only; the values themselves are not printed before registration
    print(json.dumps({"refine_u256_diff": out}, indent=1))


def run():
    gt = GTable(256)
    res = {"forecast": forecasts(), "L256": {}}
    for p in ["uniform", "gennorm4", "gauss", "laplace", "cauchy"]:
        res["L256"][p] = -log_P(p, 256, gt)
        print(p, res["L256"][p], flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text())
    v, err = {}, {}
    for i, p in enumerate(["uniform", "gennorm4", "gauss", "laplace", "cauchy"], 1):
        e = res["L256"][p] - res["forecast"][p]
        err[p] = e
        v[f"H338.{i}"] = "HELD" if abs(e) <= TOL[p] else "BROKEN"
    # post-verdict description: free fit c on u = 32..256
    L = json.loads(SRC.read_text())["L"]
    f = lambda us: np.c_[us * np.log(us), us, np.log(us), np.ones(len(us))]
    cfree = {}
    for p in res["L256"]:
        us = np.array([32.0, 64.0, 128.0, 256.0])
        y = np.array([L[p]["32"], L[p]["64"], L[p]["128"], res["L256"][p]])
        cfree[p] = float(np.linalg.solve(f(us), y)[0])
    res["errors"] = err; res["verdicts"] = v; res["c_free_32_256"] = cfree
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({"verdicts": v, "errors": err, "c_free_32_256": cfree}, indent=1))


if __name__ == "__main__":
    {"forecast": forecast, "check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
