"""Spike 291: exponential codimension law at m = 4 (W = 1) and at W = 2 (m = 2).

python -m experiments.spike291 run       compile experiments/c/spike291_thresh.c and count
python -m experiments.spike291 analyse   -> experiments/results/spike291.json
"""
from __future__ import annotations

import itertools
import json
import math
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike291_raw"
OUT = ROOT / "experiments" / "results" / "spike291.json"
CSRC = ROOT / "experiments" / "c" / "spike291_thresh.c"
PARTS = {"A": (4, 1, 3), "B": (2, 2, 4)}     # (m, W, U)


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike291_thresh"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(CSRC)], check=True)
    for part, (m, W, U) in PARTS.items():
        for u in range(U + 1):
            f = RAW / f"{part}_u{u}.txt"
            if not (f.exists() and f.stat().st_size > 0):
                f.write_text(subprocess.run([str(exe), str(m), str(u), str(W)], check=True, capture_output=True, text=True).stdout)


def single_neuron(m, W):
    out = set()
    for a in itertools.product(range(-W, W + 1), repeat=m):
        for t in range(-m * W, m * W + 2):
            out.add(sum(1 << x for x in range(1 << m) if sum(a[j] for j in range(m) if (x >> j) & 1) >= t))
    return out


def analyse():
    res, verdicts = {}, {}
    for part, (m, W, U) in PARTS.items():
        N = {}
        for u in range(U + 1):
            for line in (RAW / f"{part}_u{u}.txt").read_text().split("\n"):
                if line.strip():
                    mm, uu, f, c = line.split()
                    N[(int(uu), int(f))] = int(c)
        full = (1 << (1 << m)) - 1
        single = single_neuron(m, W)
        base = 2 * W + 1
        rows, const_viol, worst = [], [], 0.0
        for f in range(full + 1):
            if N.get((U, f), 0) == 0:
                continue
            ws = 0 if f in (0, full) else (1 if f in single else 2)
            sigma = math.log(N[(U, f)] / N[(U - 2, f)], base) / 2
            dev = abs(sigma - (2 - ws))
            worst = max(worst, dev)
            counts = [N.get((u, f), 0) for u in range(U + 1)]
            if ws == 2 and len(set(counts)) > 1:
                const_viol.append(f)
            rows.append({"f": f, "w_star": ws, "sigma": sigma, "N": counts})
        by = {}
        for r in rows:
            by.setdefault(r["w_star"], []).append(r["sigma"])
        res[part] = {"m": m, "W": W, "U": U, "n_realisable": len(rows), "worst_dev": worst,
                     "sigma_by_wstar": {str(k): {"n": len(v), "min": min(v), "max": max(v)} for k, v in sorted(by.items())},
                     "wstar2_count_changes_with_u": len(const_viol), "rows": rows}
        print(part, res[part]["sigma_by_wstar"], "worst dev", round(worst, 3), "w*2 changing:", len(const_viol))
    A, B = res["A"], res["B"]
    verdicts["H291.1"] = "HELD" if A["wstar2_count_changes_with_u"] == 0 else "BROKEN"
    verdicts["H291.2"] = "HELD" if A["worst_dev"] <= 0.6 else ("BROKEN" if A["worst_dev"] > 1 else "NEITHER")
    verdicts["H291.3"] = "HELD" if B["worst_dev"] <= 0.6 else ("BROKEN" if B["worst_dev"] > 1 else "NEITHER")
    OUT.write_text(json.dumps({"parts": res, "verdicts": verdicts}, indent=1))
    print(verdicts)


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
