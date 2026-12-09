"""Spike 200 (pre-registered in SPIKE_200_REPORT.md): flow-driven active learning on six real datasets.

  python -m experiments.spike200 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike101 as S101
from experiments import spike177 as S177
from experiments import spike194 as S194

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike200_raw"
OUT = ROOT / "experiments" / "results" / "spike200.json"
N, REPS, START, BUDGET, FLOW_RUNS = 6, 10, 0.30, 8, 9
STRATS = ("random", "uncertainty", "flow")


def run():
    RAW.mkdir(parents=True, exist_ok=True); K = 1 << N; T = S101.tasks(); Th = S36.ntk(N, "tanh"); S177.MS = FLOW_RUNS; S177.M = 8
    rng = np.random.default_rng(20_000); jobs = []; picks = {s: [] for s in STRATS}
    for ds in S101.DATASETS:
        f = T[ds][0]["f"]; obs = [x for x in range(K) if ((T[ds][0]["care"] | T[ds][0]["held"]) >> x) & 1]
        for r in range(REPS):
            while True:
                seen = [int(x) for x in rng.choice(obs, int(round(START * len(obs))), replace=False)]
                if len({(f >> x) & 1 for x in seen}) == 2:
                    break
            c0 = sum(1 << int(x) for x in seen); pool = [x for x in obs if x not in set(seen)]; jobs.append((ds, f, c0, pool, obs))
            picks["random"].append([int(x) for x in rng.choice(pool, BUDGET, replace=False)])
            m = S194.margins(Th, N, f, c0); picks["uncertainty"].append(sorted(pool, key=lambda x: abs(m[x]))[:BUDGET])
            q = S177.flow(N, "tanh", [(f, c0)], 20_010 + len(jobs)).astype(float).mean(0); ent = -(q * np.log(q + 1e-12) + (1 - q) * np.log(1 - q + 1e-12))
            picks["flow"].append(sorted(pool, key=lambda x: (-ent[x], abs(m[x])))[:BUDGET])
        print("picked", ds, flush=True)
    res = {"jobs": [[ds, int(c0)] for ds, _, c0, _, _ in jobs]}
    for s in STRATS:
        TK = [(f, c0 | sum(1 << int(x) for x in p)) for (ds, f, c0, pool, obs), p in zip(jobs, picks[s])]
        out, fit = S36.train(N, TK, "tanh", 10, 8, 0.03, 0.5, 20_050); acc = []
        for i, ((f, c), (ds, _, _, _, obs)) in enumerate(zip(TK, jobs)):
            y = np.array([(f >> x) & 1 for x in range(K)], bool); held = np.zeros(K, bool); held[[x for x in obs if not (c >> x) & 1]] = True
            o = out[i * 10:(i + 1) * 10][fit[i * 10:(i + 1) * 10]]; acc.append(float((o[:, held] == y[held]).mean()) if len(o) and held.any() else None)
        res[s] = {"acc": acc, "fit": float(fit.mean())}; print(s, np.mean([a for a in acc if a is not None]), float(fit.mean()), flush=True)
    (RAW / "rows.json").write_text(json.dumps(res))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); n = len(R["jobs"]); ok = [i for i in range(n) if all(R[s]["acc"][i] is not None for s in STRATS)]
    A = {s: np.array([R[s]["acc"][i] for i in ok]) for s in STRATS}; m = {s: float(A[s].mean()) for s in STRATS}
    by = {ds: {s: float(np.mean([R[s]["acc"][i] for i in ok if R["jobs"][i][0] == ds])) for s in STRATS} for ds in S101.DATASETS}
    g_r = m["flow"] - m["random"]; g_u = m["flow"] - m["uncertainty"]
    v = {"H200.1": "HELD" if g_u >= 0.01 else "BROKEN" if g_u <= 0 else "NEITHER", "H200.2": "HELD" if g_r >= 0.02 else "BROKEN" if g_r <= 0 else "NEITHER"}
    res = {"n": len(ok), "mean_acc": m, "gain_vs_uncertainty": g_u, "gain_vs_random": g_r, "by_dataset": by,
           "share_flow_beats_uncertainty": float(np.mean(A["flow"] > A["uncertainty"])), "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
