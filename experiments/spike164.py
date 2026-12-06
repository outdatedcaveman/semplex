"""Spike 164 (pre-registered in SPIKE_164_REPORT.md): flow majority at t = 0, 30, 100, 300 vs nets' mode on LP-miss tasks.

  python -m experiments.spike164 analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike139 as S139
from experiments import spike144 as S144
from experiments import spike155 as S155

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike164.json"
K, MS, SEEDS, TIMES = 16, 5, 10, ("0", "30", "100", "300")


def analyse():
    T = S139.make_tasks(S139.table()); D = json.loads((S139.RAW / "runs.json").read_text())
    R = json.loads((S144.RAW / "rec.json").read_text()); L = json.loads((S155.RAW / "lp.json").read_text())
    acc = {g: {t: [] for t in TIMES} for g in ("miss", "hit")}; nmiss = 0
    for i, (f, c, _) in enumerate(T):
        held = [x for x in range(K) if not (c >> x) & 1]
        nets = [D["nets"][i * SEEDS + j] for j in range(SEEDS) if D["nets_fit"][i * SEEDS + j]]
        if not nets or L[i]["f"] is None:
            continue
        v, cnt = np.unique(nets, return_counts=True); mode = int(v[np.argmax(cnt)]); mb = np.array([(mode >> x) & 1 for x in held])
        fx = np.array(L[i]["f"]); lp_match = all(((mode >> x) & 1) == int(fx[x] > 0) for x in held if abs(fx[x]) >= 1e-6)
        grp = "hit" if lp_match else "miss"; nmiss += grp == "miss"
        for t in TIMES:
            O = np.array(R[t]["out"][i * MS:(i + 1) * MS], float)[:, held].mean(0)
            score = 1.0
            for k in range(len(held)):
                score *= 0.5 if O[k] == 0.5 else float((O[k] > 0.5) == bool(mb[k]))
            acc[grp][t].append(score)
    res = {"n_lp_miss": nmiss, "match": {g: {t: float(np.mean(v)) for t, v in d.items()} for g, d in acc.items()}}
    m = res["match"]["miss"]
    res["verdicts"] = {"H164.1": "HELD" if m["300"] >= 0.6 else "BROKEN" if m["300"] <= 0.3 else "NEITHER",
                       "H164.2": "HELD" if m["30"] >= 0.5 else "BROKEN" if m["30"] <= 0.25 else "NEITHER",
                       "H164.3": "HELD" if m["0"] <= m["300"] - 0.2 else "BROKEN" if m["0"] >= m["300"] else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
