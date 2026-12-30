"""Spike 352 (pre-registered in SPIKE_352_REPORT.md): is the essential-variable razor (P529, P532) already in the
prior?  Sample Spike 139's network family at its initialisation distribution (tanh, width 8, W1, b1, W2 ~ N(0, 0.5^2),
b2 = 0; output = [z >= 0]), tabulate the prior P(f) over all 2^16 functions, form each task's Bayesian completion
distribution P(g | seen) ∝ P(g), and fit the same log-linear features (C, K, nv) as Spikes 210/348/350.

  python -m experiments.spike352 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike352.json"
PRIOR = ROOT / "experiments" / "results" / "spike352_prior.npy"
ROWS348 = ROOT / "experiments" / "results" / "spike348_rows.json"
n, K, M = 4, 16, 8
NSAMP, CHUNK = 20_000_000, 200_000
PSEUDO = 10.0  # pseudo-runs per task for the prior's completion distribution (matches ~10 nets per task)
XS = (2 * S36.pts(n) - 1).astype(np.float64)


def sample_prior(seed=352):
    rng = np.random.default_rng(seed); cnt = np.zeros(1 << K, np.int64); pw = (1 << np.arange(K)).astype(np.int64)
    for _ in range(NSAMP // CHUNK):
        W1 = rng.normal(0, 0.5, (CHUNK, M, n)); b1 = rng.normal(0, 0.5, (CHUNK, M)); W2 = rng.normal(0, 0.5, (CHUNK, M))
        h = np.tanh(np.einsum("bhn,xn->bxh", W1, XS) + b1[:, None, :]); z = np.einsum("bxh,bh->bx", h, W2)
        cnt += np.bincount(((z >= 0).astype(np.int64) * pw).sum(1), minlength=1 << K)
    return cnt


FEATS = {"M2": lambda c: [-float(c["C"])], "M4": lambda c: [-float(c["C"]), -float(c["K"])],
         "V": lambda c: [-float(c["C"]), -float(c["K"]), -float(c["nv"])]}


def groups(rows, model, who):
    return [(np.array(r[who]), np.array([FEATS[model](c) for c in r["comps"]])) for r in rows]


def nll(theta, G):
    return loglin._terms(np.asarray(theta, float), G)[0] / sum(C.sum() for C, _ in G)


def heldout(rows, model, who):
    k = len(FEATS[model](rows[0]["comps"][0])); A = [r for r in rows if r["task"] % 2 == 0]
    B = [r for r in rows if r["task"] % 2 == 1]
    return float(np.mean([-nll(loglin.fit(groups(fr, model, who), k)[0], groups(er, model, who)) for fr, er in ((A, B), (B, A))]))


def run():
    cnt = sample_prior(); np.save(PRIOR, cnt)
    print("samples", int(cnt.sum()), "distinct functions", int((cnt > 0).sum()))


def analyse():
    cnt = np.load(PRIOR).astype(float); rows = json.loads(ROWS348.read_text())
    for r in rows:
        p = np.array([cnt[c["g"]] + 1.0 for c in r["comps"]]); p /= p.sum()      # add-one smoothing
        r["prior"] = (PSEUDO * p).tolist(); r["prior_p"] = p.tolist()
    res = {"samples": int(cnt.sum())}
    th_prior = loglin.fit(groups(rows, "V", "prior"), 3)[0]; th_nets = loglin.fit(groups(rows, "V", "nets"), 3)[0]
    res["theta_prior"] = dict(zip(["beta", "kappa", "theta_nv"], map(float, th_prior)))
    res["theta_nets"] = dict(zip(["beta", "kappa", "theta_nv"], map(float, th_nets)))
    res["gain_nv_prior"] = heldout(rows, "V", "prior") - heldout(rows, "M4", "prior")
    n_runs = sum(sum(r["nets"]) for r in rows)
    ll_prior_on_nets = sum(float(np.dot(r["nets"], np.log(r["prior_p"]))) for r in rows) / n_runs
    res["ll_nets"] = {"prior_plugin": ll_prior_on_nets, "M2": heldout(rows, "M2", "nets"), "M4": heldout(rows, "M4", "nets"),
                      "V": heldout(rows, "V", "nets"), "uniform": float(np.log(1 / 16))}
    ratio = th_prior[2] / th_nets[2]; res["ratio_theta_nv_prior_over_nets"] = float(ratio)
    L = res["ll_nets"]
    res["verdicts"] = {
        "H352.1": "HELD" if (th_prior[2] > 0 and res["gain_nv_prior"] >= 0.02) else ("BROKEN" if th_prior[2] <= 0 else "NEITHER"),
        "H352.2": "HELD" if 2 / 3 <= ratio <= 1.5 else ("BROKEN" if (ratio < 0.5 or ratio > 2) else "NEITHER"),
        "H352.3": "HELD" if L["prior_plugin"] >= L["M2"] else ("BROKEN" if L["prior_plugin"] <= L["uniform"] else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
