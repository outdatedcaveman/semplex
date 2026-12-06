"""Spike 171 (pre-registered in SPIKE_171_REPORT.md): unpaired exact Gromov-Wasserstein alignment of two GRUs' state geometry.

  python -m experiments.spike171 run | analyse
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike113 as S113
from experiments import spike168 as S168
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike171_raw"
OUT = ROOT / "experiments" / "results" / "spike171.json"


def automorphisms(Dl, O):
    m = Dl.shape[1]; G = []
    for p in itertools.permutations(range(m)):
        if all(O[p[q]] == O[q] for q in range(m)) and all(p[Dl[x][q]] == Dl[x][p[q]] for x in range(Dl.shape[0]) for q in range(m)):
            G.append(p)
    return G


def exact_gw(Da, Db):
    m = len(Da); best = (np.inf, None); costs = []
    for p in itertools.permutations(range(m)):
        c = float(((Da - Db[np.ix_(p, p)]) ** 2).sum()); costs.append(c)
        if c < best[0]:
            best = (c, p)
    costs.sort()
    return best[1], best[0], costs[1] if len(costs) > 1 else np.inf


def run():
    import torch
    from experiments.spike60 import build
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True); rows = []
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, O = S109.automaton(A); O = np.array(O); cent = {}
        for name, seed in (("gru_a", 17_100), ("gru_b", 17_150)):
            mdl = build("gru", Dl.shape[0], 1); mdl.load_state_dict(torch.load(S113.RAW / f"{A['id']}_{name}.pt")); mdl.eval()
            Hf, Qf, _, _, _ = S168.geometry(A, mdl, seed + A["id"])
            cent[name] = {int(q): Hf[Qf == q].mean(0) for q in np.unique(Qf)}
        common = sorted(set(cent["gru_a"]) & set(cent["gru_b"])); m = len(common)
        Da = np.array([[np.linalg.norm(cent["gru_a"][i] - cent["gru_a"][j]) for j in common] for i in common])
        Db = np.array([[np.linalg.norm(cent["gru_b"][i] - cent["gru_b"][j]) for j in common] for i in common])
        Da /= np.linalg.norm(Da); Db /= np.linalg.norm(Db)
        perm, c1, c2 = exact_gw(Da, Db); auts = automorphisms(Dl, O)
        r = {"id": A["id"], "m": m, "accuracy": float(np.mean([perm[i] == i for i in range(m)])), "chance": 1 / m,
             "cost_best": c1, "cost_second": c2, "ambiguous": bool(c2 <= 1.05 * c1 + 1e-12), "n_automorphisms": len(auts), "symmetric": len(auts) > 1}
        rows.append(r); print(r, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); asym = [r for r in R if not r["symmetric"]]; sym = [r for r in R if r["symmetric"]]
    res = {"n": len(R), "n_symmetric": len(sym), "median_acc_asym": float(np.median([r["accuracy"] for r in asym])) if asym else None,
           "mean_acc": float(np.mean([r["accuracy"] for r in R])), "mean_chance": float(np.mean([r["chance"] for r in R])),
           "ambig_sym": float(np.mean([r["ambiguous"] for r in sym])) if sym else None, "ambig_asym": float(np.mean([r["ambiguous"] for r in asym])) if asym else None, "rows": R}
    d = res["mean_acc"] - res["mean_chance"]; v = {}
    v["H171.1"] = "NO VERDICT" if not asym else "HELD" if res["median_acc_asym"] >= 0.9 else "BROKEN" if res["median_acc_asym"] <= 0.5 else "NEITHER"
    v["H171.2"] = "HELD" if d >= 0.4 else "BROKEN" if d <= 0.1 else "NEITHER"
    if not sym:
        v["H171.3"] = "NO VERDICT"
    else:
        a, b = res["ambig_sym"], res["ambig_asym"]
        v["H171.3"] = "HELD" if a >= 0.8 and b <= 0.2 else "BROKEN" if abs(a - b) < 1e-9 else "NEITHER"
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
