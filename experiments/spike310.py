"""Spike 310: volume-measure share of the minimal mechanism vs u (leaps L4 + L1').

python -m experiments.spike310 run [WORKERS]  -> experiments/results/spike310_raw/and_{u}_{seed}.txt
python -m experiments.spike310 analyse        -> experiments/results/spike310.json
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike310_raw"
SRC = ROOT / "experiments" / "c" / "spike309_is.c"
BIN = ROOT / "experiments" / "c" / "spike309_is"
US = range(0, 7)
SEEDS = {"A": 310000, "B": 310500}
MAXN, MINPASS, K, PRIOR, TASK = 2e9, 100000, 8, 0, 1
GD_DELTA = 0.624 - 0.594  # Spike 308: live = w* rate at u = 6 minus u = 0 (rounded as reported)


def cell(u, s):
    out = RAW / f"and_{u}_{s}.txt"
    if out.exists():
        return
    r = subprocess.run([str(BIN), str(TASK), str(u), str(SEEDS[s] + u), str(MAXN), str(MINPASS), str(K), str(PRIOR)],
                       capture_output=True, text=True, check=True)
    out.write_text(r.stdout)
    print(s, r.stdout.strip(), flush=True)


def run(workers=4):
    RAW.mkdir(parents=True, exist_ok=True)
    subprocess.run(["gcc", "-O3", "-o", str(BIN), str(SRC), "-lm"], check=True)
    jobs = [(u, s) for u in US for s in SEEDS]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda a: cell(*a), jobs))


def analyse():
    rows = {}
    for u in US:
        l1 = al = 0.0
        per = {}
        for s in SEEDS:
            v = (RAW / f"and_{u}_{s}.txt").read_text().split()
            per[s] = float(v[11]) / float(v[12])
            l1 += float(v[11]); al += float(v[12])
        rows[u] = {"share_live1": l1 / al, "per_seed": per}
    sh = [rows[u]["share_live1"] for u in US]
    mono = all(sh[i + 1] >= sh[i] - 0.01 for i in range(len(sh) - 1))
    v1 = "HELD" if (mono and rows[4]["share_live1"] >= 0.98) else \
        "BROKEN" if rows[4]["share_live1"] <= rows[0]["share_live1"] else "NEITHER"
    gap = (rows[6]["share_live1"] - rows[0]["share_live1"]) - GD_DELTA
    v2 = "HELD" if gap >= 0.05 else "BROKEN" if gap <= 0 else "NEITHER"
    out = {"rows": rows, "monotone": mono, "separation": gap, "gd_delta_308": GD_DELTA,
           "verdicts": {"H310.1": v1, "H310.2": v2}}
    (ROOT / "experiments" / "results" / "spike310.json").write_text(json.dumps(out, indent=1))
    print({u: round(r["share_live1"], 4) for u, r in rows.items()}, out["verdicts"], "gap", round(gap, 3))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    else:
        analyse()
