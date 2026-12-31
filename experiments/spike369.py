"""Spike 369 (pre-registered in SPIKE_369_REPORT.md): noise transfer of the clean law on fresh tasks, out-of-sample ceiling.
  python -m experiments.spike369 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike36 as S36, spike139 as S139, spike354 as S354, spike367 as S367
from experiments.spike210 import kernel_matrix

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike369_raw"
OUT = ROOT / "experiments" / "results" / "spike369.json"
n, K, SEEDS, M = 4, 16, 40, 8
KS = (0, 1, 2, 4, 6)


def tasks():
    hi = S139.table(); old = {t[0] for t in json.loads((S139.RAW / "runs.json").read_text())["tasks"]}
    rng = np.random.default_rng(36_900); out = {k: [] for k in KS}
    for cost in (3, 4):
        pool = np.array([f for f in np.flatnonzero(hi == cost) if int(f) not in old])
        for f in rng.choice(pool, 100, replace=False):
            order = rng.permutation(K)[:12]; mask = int(sum(1 << int(x) for x in order))
            for k in KS:
                fk = int(f)
                for x in order[:k]:
                    fk ^= 1 << int(x)
                out[k].append((fk, mask, int(f)))
    return out


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    for k, T in tasks().items():
        out, fit = S36.train(n, [(f, m) for f, m, _ in T], "tanh", SEEDS, M, 0.03, 0.5, 36_910 + k)
        (RAW / f"k{k}.json").write_text(json.dumps({"tasks": T, "nets": S139.bits(out).tolist(), "fit": fit.tolist()}))
        print(k, float(fit.mean()), flush=True)


def rows(A, sel, aux):
    """S367.build_rows with the seeds in sel only."""
    nets = np.array(A["nets"]).reshape(-1, SEEDS)[:, sel]; fit = np.array(A["fit"]).reshape(-1, SEEDS)[:, sel]
    R = None
    for s in range(0, len(sel), S367.SEEDS):          # S367 handles 10 seeds at a time
        r = S367.build_rows([tuple(t) for t in A["tasks"]], nets[:, s:s + 10].ravel().tolist(), fit[:, s:s + 10].ravel().tolist(), *aux)
        if R is None:
            R = r
        else:
            for a, b in zip(R, r):
                a["nets"] = (np.array(a["nets"]) + np.array(b["nets"])).tolist()
    return R


def analyse():
    th = np.asarray(loglin.fit(S354.groups(S354.rows_for(8), "TV"), 4)[0], float)
    aux = (S139.table(), np.load(S367.PRIOR8).astype(float), kernel_matrix()); res = {"theta_clean": th.tolist(), "k": {}}
    for k in KS:
        A = json.loads((RAW / f"k{k}.json").read_text())
        ref, ev, al = rows(A, list(range(20)), aux), rows(A, list(range(20, 40)), aux), rows(A, list(range(40)), aux)
        ag, nr = S367.agreements(ev, th); num = 0.0
        for a, b in zip(ref, ev):
            bits = np.array([[(c["g"] >> x) & 1 for x in b["held"]] for c in b["comps"]]); na, nb = np.array(a["nets"]), np.array(b["nets"])
            maj = (na @ bits / max(na.sum(), 1) >= 0.5).astype(int); num += float(nb @ (bits == maj).mean(1))
        ceil = num / nr; pl = S367.plugin(al, th); ho = S354.heldout(al, "TV")
        res["k"][str(k)] = {"agree": ag, "ceiling": ceil, "relative": (ag["law"] - 0.5) / (ceil - 0.5), "gap": ho - pl, "plugin": pl,
                            "heldout_refit": ho, "uniform": float(np.log(1 / 16)), "fit": float(np.mean(A["fit"])),
                            "theta_refit": [float(t) for t in loglin.fit(S354.groups(al, "TV"), 4)[0]],
                            "mean_target_cost": float(np.mean([min(c["C"] for c in r["comps"]) for r in al]))}
    X = [res["k"][str(k)] for k in KS if k]
    f = lambda lo, hi, good, bad: "HELD" if good else ("BROKEN" if bad else "NEITHER")
    g = max(x["gap"] for x in X); r = min(x["relative"] for x in X); a = min(x["agree"]["law"] for x in X)
    m = min(x["agree"]["law"] - max(x["agree"]["circuit"], x["agree"]["kernel"]) for x in X)
    res["verdicts"] = {"H369.1": f(0, 0, g <= 0.10, g > 0.30), "H369.2": f(0, 0, r >= 0.85, r < 0.70),
                       "H369.3": f(0, 0, a >= 0.85, a < 0.75), "H369.4": f(0, 0, m >= 0.03, m <= 0)}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
