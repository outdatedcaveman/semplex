"""Spike 290: exponential codimension law for [2,1] threshold networks with inert inputs.

python -m experiments.spike290 run       compile experiments/c/spike290_thresh.c, count (m=2: u<=5; m=3: u<=4)
python -m experiments.spike290 analyse   -> experiments/results/spike290.json
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys
import tempfile

from cerp.atlas import ltfs

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike290_raw"
OUT = ROOT / "experiments" / "results" / "spike290.json"
CSRC = ROOT / "experiments" / "c" / "spike290_thresh.c"
PLAN = {2: 5, 3: 4}
W = 2


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike290_thresh"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(CSRC)], check=True)
    for m, U in PLAN.items():
        for u in range(U + 1):
            f = RAW / f"m{m}_u{u}.txt"
            if not (f.exists() and f.stat().st_size > 0):
                f.write_text(subprocess.run([str(exe), str(m), str(u)], check=True, capture_output=True, text=True).stdout)


def analyse():
    res = {}
    all_ok, any_bad, occam_ok = True, False, True
    for m, U in PLAN.items():
        N = {}
        for u in range(U + 1):
            for line in (RAW / f"m{m}_u{u}.txt").read_text().split("\n"):
                if line.strip():
                    mm, uu, f, c = line.split()
                    N[(int(uu), int(f))] = int(c)
        full = (1 << (1 << m)) - 1
        L_general, _ = ltfs(m)          # buggy first analysis: all threshold functions (any weights)
        single = set()                   # operative definition: one hidden neuron with weights in {-1,0,1}
        import itertools as _it
        for a in _it.product((-1, 0, 1), repeat=m):
            for t in range(-m, m + 2):
                single.add(sum(1 << x for x in range(1 << m) if sum(a[j] for j in range(m) if (x >> j) & 1) >= t))
        L = single
        rows = []
        for f in range(full + 1):
            if N.get((U, f), 0) == 0:
                continue
            ws = 0 if f in (0, full) else (1 if f in L else 2)
            ws_bug = 0 if f in (0, full) else (1 if f in L_general else 2)
            sigma = math.log(N[(U, f)] / N[(U - 2, f)], 3) / 2
            pred = W - ws
            rows.append({"f": f, "w_star": ws, "w_star_buggy_general_ltf": ws_bug, "pred": pred, "sigma": sigma,
                         "N": [N.get((u, f), 0) for u in range(U + 1)],
                         "ratios": [N[(u, f)] / N[(u - 1, f)] for u in range(1, U + 1)]})
            if abs(sigma - pred) > 0.5:
                all_ok = False
            if abs(sigma - pred) > 1:
                any_bad = True
        n1 = [r["N"][-1] for r in rows if r["w_star"] == 1]
        n2 = [r["N"][-1] for r in rows if r["w_star"] == 2]
        if n2 and n1 and max(n2) >= min(n1):
            occam_ok = False
        by = {}
        for r in rows:
            by.setdefault(r["w_star"], []).append(r["sigma"])
        res[str(m)] = {"U": U, "n_realisable": len(rows),
                       "sigma_by_wstar": {str(k): {"n": len(v), "min": min(v), "max": max(v)} for k, v in sorted(by.items())},
                       "occam_min_w1": min(n1) if n1 else None, "occam_max_w2": max(n2) if n2 else None,
                       "rows": rows}
    v1 = "HELD" if all_ok else ("BROKEN" if any_bad else "NEITHER")
    v2 = "HELD" if occam_ok else "BROKEN"
    out = {"by_m": res, "verdicts": {"H290.1": v1, "H290.2": v2},
           "measurement_bug": {"description": "first analysis set w*=1 for every threshold function (cerp.atlas.ltfs, any weights); the "
                               "pre-registered operative definition is a single relevant neuron realisable in the model (weights in {-1,0,1}). "
                               "Fixed before any verdict was recorded.",
                               "buggy_verdicts": {"H290.1": "NEITHER", "H290.2": "HELD"},
                               "buggy_m3_wstar1_sigma_min": 0.0}}
    OUT.write_text(json.dumps(out, indent=1))
    for m in res:
        print("m", m, res[m]["sigma_by_wstar"], "occam min w1", res[m]["occam_min_w1"], "max w2", res[m]["occam_max_w2"])
    print(out["verdicts"])


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
