"""Spike 143 (pre-registered in SPIKE_143_REPORT.md): are the non-minimal completions of Spike 139 kernel residue?

  python -m experiments.spike143 analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike36 as S36
from experiments import spike139 as S139

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike143.json"
K, SEEDS, MS = 16, 10, 5


def analyse():
    hi = S139.table(); D = json.loads((S139.RAW / "runs.json").read_text()); Th = S36.ntk(4, "tanh")
    mf, mn, kern_nonmin = [], [], []; hits = 0; chance = []; nmiss = 0; net_hits = 0; net_miss = 0
    for i, (f, c, cost) in enumerate(D["tasks"]):
        held = [x for x in range(K) if not (c >> x) & 1]
        comps = [(f & c) | sum(((s >> j) & 1) << x for j, x in enumerate(held)) for s in range(16)]
        cc = np.array([hi[g] for g in comps]); m = cc.min(); n_non = int((cc > m).sum())
        kp = S36.kpred(Th, 4, f, c); kc = (f & c) | sum(int(kp[x]) << x for x in held)
        fl = [D["flow300"][i * MS + j] for j in range(MS) if D["fit300"][i * MS + j]]
        nt = [D["nets"][i * SEEDS + j] for j in range(SEEDS) if D["nets_fit"][i * SEEDS + j]]
        mf.append(np.mean([hi[g] > m for g in fl])); mn.append(np.mean([hi[g] > m for g in nt])); kern_nonmin.append(hi[kc] > m)
        for g in fl:
            if hi[g] > m:
                nmiss += 1; hits += g == kc; chance.append(1 / max(n_non, 1))
        for g in nt:
            if hi[g] > m:
                net_miss += 1; net_hits += g == kc
    mf, mn, kn = np.array(mf), np.array(mn), np.array(kern_nonmin)
    rho = float(spearmanr(mf, mn)[0])
    r_non, r_min = float(mf[kn].mean()) if kn.any() else None, float(mf[~kn].mean())
    ratio = (r_non / r_min) if (r_non is not None and r_min > 0) else float("inf")
    res = {"n_tasks": len(mf), "flow_miss_runs": nmiss, "rho_task_miss": rho,
           "share_kernel": hits / nmiss if nmiss else None, "share_kernel_chance": float(np.mean(chance)) if chance else None,
           "nets_share_kernel": net_hits / net_miss if net_miss else None, "nets_miss_runs": net_miss,
           "n_tasks_kernel_nonminimal": int(kn.sum()), "miss_rate_kernel_nonminimal": r_non, "miss_rate_kernel_minimal": r_min,
           "miss_ratio": ratio, "nets_miss_rate_kernel_nonminimal": float(mn[kn].mean()) if kn.any() else None,
           "nets_miss_rate_kernel_minimal": float(mn[~kn].mean())}
    sk = res["share_kernel"]
    res["verdicts"] = {"H143.1": "HELD" if rho >= 0.6 else "BROKEN" if rho <= 0.3 else "NEITHER",
                       "H143.2": "NO VERDICT" if nmiss < 30 else "HELD" if sk >= 0.5 else "BROKEN" if sk <= 0.2 else "NEITHER",
                       "H143.3": "HELD" if ratio >= 3 else "BROKEN" if ratio <= 1.5 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
