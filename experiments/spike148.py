"""Spike 148 (pre-registered in SPIKE_148_REPORT.md): local-minimum and downhill-from-kernel test on Spike 139's runs.

  python -m experiments.spike148 analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike139 as S139

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike148.json"
K, MS, SEEDS = 16, 5, 10


def landscape(f, c, hi):
    held = [x for x in range(K) if not (c >> x) & 1]
    comp = lambda s: (f & c) | sum(((s >> j) & 1) << x for j, x in enumerate(held))
    cost = {s: int(hi[comp(s)]) for s in range(16)}
    nb = {s: [s ^ (1 << j) for j in range(4)] for s in range(16)}
    local = {s for s in range(16) if all(cost[t] >= cost[s] for t in nb[s])}
    memo = {}
    def down(s):
        if s in memo:
            return memo[s]
        lower = [t for t in nb[s] if cost[t] < cost[s]]
        r = {s} if not lower else set().union(*[down(t) for t in lower])
        memo[s] = r; return r
    code = lambda g: sum(((g >> x) & 1) << j for j, x in enumerate(held))
    return held, cost, local, down, code


def analyse():
    hi = S139.table(); D = json.loads((S139.RAW / "runs.json").read_text()); Th = S36.ntk(4, "tanh")
    lm = inR = nmiss = 0; ch_lm = []; ch_R = []; trapped = []; miss_rate = []; net_lm = net_miss = 0
    for i, (f, c, _) in enumerate(D["tasks"]):
        held, cost, local, down, code = landscape(f, c, hi); m = min(cost.values())
        kp = S36.kpred(Th, 4, f, c); kc = sum(int(kp[x]) << j for j, x in enumerate(held))
        R = down(kc); non = [s for s in range(16) if cost[s] > m]
        trapped.append(not any(cost[s] == m for s in R))
        runs = [code(D["flow300"][i * MS + j]) for j in range(MS) if D["fit300"][i * MS + j]]
        miss_rate.append(np.mean([cost[s] > m for s in runs]))
        for s in runs:
            if cost[s] > m:
                nmiss += 1; lm += s in local; inR += s in R
                ch_lm.append(np.mean([t in local for t in non])); ch_R.append(np.mean([t in R for t in non]))
        for j in range(SEEDS):
            if D["nets_fit"][i * SEEDS + j]:
                s = code(D["nets"][i * SEEDS + j])
                if cost[s] > m:
                    net_miss += 1; net_lm += s in local
    tr = np.array(trapped); mr = np.array(miss_rate)
    res = {"flow_miss_runs": nmiss, "missed_localmin": lm / nmiss, "chance_localmin": float(np.mean(ch_lm)),
           "missed_in_R": inR / nmiss, "chance_in_R": float(np.mean(ch_R)), "nets_missed_localmin": net_lm / net_miss if net_miss else None,
           "n_trapped": int(tr.sum()), "miss_rate_trapped": float(mr[tr].mean()) if tr.any() else None, "miss_rate_other": float(mr[~tr].mean())}
    ratio = res["miss_rate_trapped"] / res["miss_rate_other"] if tr.any() and res["miss_rate_other"] > 0 else None; res["ratio"] = ratio
    v = {"H148.1": "HELD" if res["missed_localmin"] >= 0.9 else "BROKEN" if res["missed_localmin"] <= res["chance_localmin"] + 0.1 else "NEITHER",
         "H148.2": "HELD" if res["missed_in_R"] >= 0.7 else "BROKEN" if res["missed_in_R"] <= 0.3 else "NEITHER",
         "H148.3": "NO VERDICT" if tr.sum() < 10 else "HELD" if ratio >= 3 else "BROKEN" if ratio <= 1.5 else "NEITHER"}
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
