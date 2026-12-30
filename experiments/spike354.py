"""Spike 354 (pre-registered in SPIKE_354_REPORT.md): does the decomposition "trained completion law = tempered prior
x feature-learning razor" (P537) hold at every width?

New training at widths 4, 16, 32 with Spike 139's exact recipe (S36.train: tanh, uncentred, Adam, weight decay 0.03,
lr 0.03, output scale 0.5, 3000 steps, 10 seeds per task, Spike 139's 200 tasks); width 8 = Spike 139's own nets.
Prior per width: 2e7 samples of that width's initialisation (W1, b1, W2 ~ N(0, 0.5^2), b2 = 0); width 8 reuses Spike 352.
  python -m experiments.spike354 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike36 as S36, spike139 as S139
from experiments.spike348 import anf_stats

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike354_raw"
OUT = ROOT / "experiments" / "results" / "spike354.json"
ROWS348 = ROOT / "experiments" / "results" / "spike348_rows.json"
PRIOR8 = ROOT / "experiments" / "results" / "spike352_prior.npy"
n, K, SEEDS = 4, 16, 10
NEW = (4, 16, 32); WIDTHS = (4, 8, 16, 32)
NSAMP, CHUNK = 20_000_000, 200_000
XS = (2 * S36.pts(n) - 1).astype(np.float64)


def sample_prior(M, seed):
    rng = np.random.default_rng(seed); cnt = np.zeros(1 << K, np.int64); pw = (1 << np.arange(K)).astype(np.int64)
    for _ in range(NSAMP // CHUNK):
        W1 = rng.normal(0, 0.5, (CHUNK, M, n)); b1 = rng.normal(0, 0.5, (CHUNK, M)); W2 = rng.normal(0, 0.5, (CHUNK, M))
        z = np.einsum("bxh,bh->bx", np.tanh(np.einsum("bhn,xn->bxh", W1, XS) + b1[:, None, :]), W2)
        cnt += np.bincount(((z >= 0).astype(np.int64) * pw).sum(1), minlength=1 << K)
    return cnt


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    TK = [(f, c) for f, c, _ in T]
    for M in NEW:
        fp = RAW / f"width_{M}.json"
        if not fp.exists():
            out, fit = S36.train(n, TK, "tanh", SEEDS, M, 0.03, 0.5, 35_400 + M)
            fp.write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()}))
            print("width", M, "fit", float(fit.mean()), flush=True)
        pp = RAW / f"prior_{M}.npy"
        if not pp.exists():
            np.save(pp, sample_prior(M, 35_450 + M)); print("prior", M, flush=True)


FEATS = {"V": lambda c: [-float(c["C"]), -float(c["K"]), -float(c["nv"])],
         "T": lambda c: [c["lp"]],
         "TV": lambda c: [c["lp"], -float(c["C"]), -float(c["K"]), -float(c["nv"])]}


def rows_for(M):
    base = json.loads(ROWS348.read_text())
    cnt = np.load(PRIOR8 if M == 8 else RAW / f"prior_{M}.npy").astype(float)
    if M != 8:
        A = json.loads((RAW / f"width_{M}.json").read_text())
    for r in base:
        if M != 8:
            idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cn = np.zeros(len(r["comps"]))
            for j in range(SEEDS):
                g = A["nets"][r["task"] * SEEDS + j]
                if A["fit"][r["task"] * SEEDS + j] and g in idx:
                    cn[idx[g]] += 1
            r["nets"] = cn.tolist()
        p = np.array([cnt[c["g"]] + 1.0 for c in r["comps"]]); p /= p.sum()
        for c, q in zip(r["comps"], p):
            c["lp"] = float(np.log(q))
    return base


def groups(rows, model):
    return [(np.array(r["nets"]), np.array([FEATS[model](c) for c in r["comps"]])) for r in rows]


def heldout(rows, model):
    k = len(FEATS[model](rows[0]["comps"][0])); A = [r for r in rows if r["task"] % 2 == 0]
    B = [r for r in rows if r["task"] % 2 == 1]; ll = []
    for fr, er in ((A, B), (B, A)):
        t = loglin.fit(groups(fr, model), k)[0]; G = groups(er, model)
        ll.append(-loglin._terms(np.asarray(t, float), G)[0] / sum(C.sum() for C, _ in G))
    return float(np.mean(ll))


def analyse():
    res = {"widths": {}}
    for M in WIDTHS:
        rows = rows_for(M); nr = sum(sum(r["nets"]) for r in rows)
        plug = sum(float(np.dot(r["nets"], [c["lp"] for c in r["comps"]])) for r in rows) / nr
        ll = {m: heldout(rows, m) for m in FEATS}; ll["plugin"] = plug
        th = loglin.fit(groups(rows, "TV"), 4)[0]
        res["widths"][str(M)] = {"ll": ll, "T": float(th[0]), "beta_extra": float(th[1]), "kappa_extra": float(th[2]),
                                 "theta_nv_extra": float(th[3]), "n_runs": float(nr)}
    W = res["widths"]; th = [W[str(M)]["theta_nv_extra"] for M in WIDTHS]
    v1 = all(W[str(M)]["ll"]["plugin"] > W[str(M)]["ll"]["V"] for M in WIDTHS)
    v2 = all(t >= 1.5 for t in th); ratio = max(th) / min(th) if min(th) > 0 else float("inf")
    v4 = all(abs(W[str(M)]["kappa_extra"]) <= 0.3 for M in WIDTHS)
    res["theta_nv_extra_ratio"] = ratio
    res["verdicts"] = {"H354.1": "HELD" if v1 else "BROKEN",
                       "H354.2": "HELD" if v2 else ("BROKEN" if any(t <= 0.5 for t in th) else "NEITHER"),
                       "H354.3": "HELD" if ratio <= 1.5 else ("BROKEN" if ratio > 2 else "NEITHER"),
                       "H354.4": "HELD" if v4 else "BROKEN"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
