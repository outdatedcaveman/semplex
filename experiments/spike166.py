"""Spike 166 (pre-registered in SPIKE_166_REPORT.md): semantic vs syntactic complexity of completions at n = 4.

  python -m experiments.spike166 run | analyse
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike139 as S139
from experiments import spike152 as S152
from experiments import spike155 as S155

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike166_raw"
OUT = ROOT / "experiments" / "results" / "spike166.json"
K, n, SEEDS = 16, 4, 10


def influence(g):
    return sum(np.mean([((g >> x) & 1) != ((g >> (x ^ (1 << i))) & 1) for x in range(K)]) for i in range(n))


def junta(g):
    return sum(any(((g >> x) & 1) != ((g >> (x ^ (1 << i))) & 1) for x in range(K)) for i in range(n))


def obdd(g):
    best = None
    for order in itertools.permutations(range(n)):
        total = 0
        for lvl in range(n + 1):
            fixed = order[:lvl]; free = order[lvl:]; subs = set()
            for a in range(1 << lvl):
                tt = []
                for b in range(1 << len(free)):
                    x = 0
                    for j, v in enumerate(fixed):
                        x |= ((a >> j) & 1) << v
                    for j, v in enumerate(free):
                        x |= ((b >> j) & 1) << v
                    tt.append((g >> x) & 1)
                subs.add(tuple(tt))
            total += len(subs)
        best = total if best is None else min(best, total)
    return best


def full_path_norm(g, Phi, cost):
    return S155.lp_predict(g, (1 << K) - 1, Phi, cost)[1]


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = S139.make_tasks(S139.table())
    if (RAW / "measures.json").exists():
        return
    Phi, cost = S155.dictionary(); rows = []
    for i, (f, c, _) in enumerate(T):
        comps = S152.completions(f, c)
        rows.append({"pn": [full_path_norm(g, Phi, cost) for g in comps], "I": [influence(g) for g in comps],
                     "obdd": [obdd(g) for g in comps], "J": [junta(g) for g in comps]})
        if i % 20 == 0:
            print(i, flush=True)
    (RAW / "measures.json").write_text(json.dumps(rows))


def lex(primary, secondary, tol_rel=0.0):
    p = np.array(primary, float); s = np.array(secondary, float); m = p.min()
    cand = np.flatnonzero(p <= m * (1 + tol_rel) + 1e-12)
    s2 = np.full(len(p), np.inf); s2[cand] = s[cand]; return s2


def analyse():
    hi = S139.table(); T = S139.make_tasks(hi); D = json.loads((S139.RAW / "runs.json").read_text())
    M = json.loads((RAW / "measures.json").read_text())
    acc = {k: [] for k in ("cost", "pn", "I", "obdd", "J", "pn_then_I", "I_then_pn")}; rho = []
    for i, (f, c, _) in enumerate(T):
        comps = S152.completions(f, c); nets = [D["nets"][i * SEEDS + j] for j in range(SEEDS) if D["nets_fit"][i * SEEDS + j]]
        if not nets:
            continue
        v, cnt = np.unique(nets, return_counts=True); mode = comps.index(int(v[np.argmax(cnt)]))
        pn = np.array([x if x is not None else np.inf for x in M[i]["pn"]], float)
        pn_t = np.where(pn <= pn.min() * 1.01, pn.min(), pn)
        sc = {"cost": [hi[g] for g in comps], "pn": pn_t, "I": M[i]["I"], "obdd": M[i]["obdd"], "J": M[i]["J"],
              "pn_then_I": lex(pn, M[i]["I"], 0.01), "I_then_pn": lex(M[i]["I"], pn)}
        for k, s in sc.items():
            acc[k].append(S152.credit(np.array(s, float), mode))
        fin = np.isfinite(pn)
        if fin.sum() > 3 and np.std(np.array(M[i]["I"])[fin]) > 0:
            rho.append(spearmanr(pn[fin], np.array(M[i]["I"])[fin])[0])
    res = {"mode_match": {k: float(np.mean(v)) for k, v in acc.items()}, "rho_pn_I": float(np.nanmean(rho))}
    mm = res["mode_match"]; sem = max(mm["I"], mm["obdd"], mm["J"]); comb = max(mm["pn_then_I"], mm["I_then_pn"])
    res["verdicts"] = {"H166.1": "HELD" if sem >= 0.5 else "BROKEN" if sem <= 0.256 else "NEITHER",
                       "H166.2": "HELD" if comb >= 0.8 else "BROKEN" if comb <= 0.765 else "NEITHER",
                       "H166.3": "HELD" if res["rho_pn_I"] >= 0.5 else "BROKEN" if res["rho_pn_I"] <= 0.2 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
