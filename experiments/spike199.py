"""Spike 199 (pre-registered in SPIKE_199_REPORT.md): flow-driven active learning at n = 8.

  python -m experiments.spike199 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike50 as S50
from experiments import spike177 as S177
from experiments import spike194 as S194

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike199_raw"
OUT = ROOT / "experiments" / "results" / "spike199.json"
N, NT, S0, BUDGET, FLOW_RUNS = 8, 60, 64, 16, 9
STRATS = ("random", "uncertainty", "flow")


def run():
    RAW.mkdir(parents=True, exist_ok=True); K = 1 << N; T = [f for f, _ in S50.tasks("n8_s96")][:NT]; rng = np.random.default_rng(19_900)
    Th = S36.ntk(N, "tanh"); S177.MS = FLOW_RUNS; S177.M = 8; picks = {s: [] for s in STRATS}; base = []
    for i, f in enumerate(T):
        seen = rng.choice(K, S0, replace=False); c0 = S36.bits(np.isin(np.arange(K), seen)); base.append(c0); pool = [x for x in range(K) if x not in set(seen)]
        picks["random"].append(list(rng.choice(pool, BUDGET, replace=False)))
        m = S194.margins(Th, N, f, c0); picks["uncertainty"].append(sorted(pool, key=lambda x: abs(m[x]))[:BUDGET])
        q = S177.flow(N, "tanh", [(f, c0)], 19_910 + i).astype(float).mean(0); ent = -(q * np.log(q + 1e-12) + (1 - q) * np.log(1 - q + 1e-12))
        picks["flow"].append(sorted(pool, key=lambda x: (-ent[x], abs(m[x])))[:BUDGET])
        if i % 10 == 0:
            print("picked", i, flush=True)
    res = {}
    for s in STRATS:
        TK = [(f, c0 | S36.bits(np.isin(np.arange(K), p))) for f, c0, p in zip(T, base, picks[s])]
        out, fit = S36.train(N, TK, "tanh", 10, 8, 0.03, 0.5, 19_950); acc = []
        for i, (f, c) in enumerate(TK):
            y = np.array([(f >> x) & 1 for x in range(K)], bool); held = np.array([not (c >> x) & 1 for x in range(K)])
            o = out[i * 10:(i + 1) * 10][fit[i * 10:(i + 1) * 10]]; acc.append(float((o[:, held] == y[held]).mean()) if len(o) else None)
        res[s] = {"acc": acc, "fit": float(fit.mean())}; print(s, np.mean([a for a in acc if a is not None]), float(fit.mean()), flush=True)
    (RAW / "rows.json").write_text(json.dumps(res))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); ok = [i for i in range(NT) if all(R[s]["acc"][i] is not None for s in STRATS)]
    A = {s: np.array([R[s]["acc"][i] for i in ok]) for s in STRATS}; m = {s: float(A[s].mean()) for s in STRATS}
    g_r = m["flow"] - m["random"]; g_u = m["flow"] - m["uncertainty"]
    v = {"H199.1": "HELD" if g_r >= 0.02 else "BROKEN" if g_r <= 0 else "NEITHER", "H199.2": "HELD" if g_u >= 0.01 else "BROKEN" if g_u <= 0 else "NEITHER"}
    res = {"n_tasks": len(ok), "mean_acc": m, "gain_vs_random": g_r, "gain_vs_uncertainty": g_u,
           "share_flow_beats_uncertainty": float(np.mean(A["flow"] > A["uncertainty"])), "fit": {s: R[s]["fit"] for s in STRATS}, "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
