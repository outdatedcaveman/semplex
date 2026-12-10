"""Spike 213 (pre-registered in SPIKE_213_REPORT.md): law-derived label-free model selector on six real datasets.

  python -m experiments.spike213 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike101 as S101
from experiments import spike132 as S132

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike213_raw"
OUT = ROOT / "experiments" / "results" / "spike213.json"
K, MS = 64, S132.MSEEDS


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = S101.tasks()
    for di, ds in enumerate(S101.DATASETS):
        fp = RAW / f"{ds}.json"
        if fp.exists():
            continue
        NJ = json.loads((S101.RAW / f"nets_{ds}.json").read_text()); out = np.array(NJ["out"], bool); fit = np.array(NJ["fit"], bool); S = S101.SEEDS
        Y = np.array([[(t["f"] >> x) & 1 for x in range(K)] for t in T[ds] for _ in range(MS)], float)
        C = np.array([[(t["care"] >> x) & 1 for x in range(K)] for t in T[ds] for _ in range(MS)], float)
        mo, mf = S132.run_model(Y, C, 21_300 + di); rows = []
        for i, t in enumerate(T[ds]):
            h = np.array([(t["held"] >> x) & 1 for x in range(K)], bool); truth = np.array([(t["f"] >> x) & 1 for x in range(K)], bool)[h]
            idx = [i * S + j for j in range(S) if fit[i * S + j]]; Mo = [mo[i * MS + j] for j in range(MS) if mf[i * MS + j]]
            if len(idx) < 6 or not Mo:
                continue
            N = out[idx][:, h]; acc = (N == truth).mean(1)
            cons = np.array(Mo)[:, h].mean(0) > 0.5
            cen = [float((N[j] == (np.delete(N, j, 0).mean(0) > 0.5)).mean()) for j in range(len(N))]
            fl = [float((N[j] == cons).mean()) for j in range(len(N))]
            rows.append({"split": i, "random": float(acc.mean()), "centrality": float(acc[int(np.argmax(cen))]),
                         "flow": float(acc[int(np.argmax(fl))]), "flow_consensus": float((cons == truth).mean()),
                         "seed_majority": float(((N.mean(0) > 0.5) == truth).mean())})
        fp.write_text(json.dumps(rows)); print(ds, len(rows), {k: round(float(np.mean([r[k] for r in rows])), 4) for k in rows[0] if k != "split"}, flush=True)


def analyse():
    D = {ds: json.loads((RAW / f"{ds}.json").read_text()) for ds in S101.DATASETS}; res = {"datasets": {}}
    for ds, rows in D.items():
        res["datasets"][ds] = {k: float(np.mean([r[k] for r in rows])) for k in ("random", "centrality", "flow", "flow_consensus", "seed_majority")}
        res["datasets"][ds]["n_splits"] = len(rows)
    n_beat = sum(v["flow"] - v["random"] >= 0.01 for v in res["datasets"].values())
    n_lose = sum(v["flow"] - v["random"] <= 0 for v in res["datasets"].values())
    diff = lambda Dd: float(np.mean([np.mean([r["flow"] - r["centrality"] for r in rows]) for rows in Dd.values()]))
    pooled = diff(D); rng = np.random.default_rng(21_301); boots = []
    for _ in range(1000):
        boots.append(diff({ds: [rows[i] for i in rng.integers(0, len(rows), len(rows))] for ds, rows in D.items()}))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    res.update({"n_flow_beats_random": int(n_beat), "n_flow_not_above_random": int(n_lose), "pooled_flow_minus_centrality": pooled, "ci": [float(lo), float(hi)]})
    res["verdicts"] = {"H213.1": "HELD" if n_beat >= 4 else ("BROKEN" if n_lose >= 4 else "NEITHER"),
                       "H213.2": "HELD" if (pooled >= 0.005 and lo > 0) else ("BROKEN" if pooled <= 0 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
