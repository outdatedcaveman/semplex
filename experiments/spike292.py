"""Spike 292: exponential codimension law at width 3.

python -m experiments.spike292 run       compile experiments/c/spike292_w3.c and count (m = 2, 3; u = 0..2)
python -m experiments.spike292 analyse   -> experiments/results/spike292.json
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
RAW = ROOT / "experiments" / "results" / "spike292_raw"
OUT = ROOT / "experiments" / "results" / "spike292.json"
CSRC = ROOT / "experiments" / "c" / "spike292_w3.c"
W3 = 3
U = 2


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike292_w3"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(CSRC)], check=True)
    for m in (2, 3):
        for u in range(U + 1):
            f = RAW / f"m{m}_u{u}.txt"
            if not (f.exists() and f.stat().st_size > 0):
                f.write_text(subprocess.run([str(exe), str(m), str(u)], check=True, capture_output=True, text=True).stdout)


def single_neuron(m):
    out = set()
    for a in itertools.product((-1, 0, 1), repeat=m):
        for t in range(-m, m + 2):
            out.add(sum(1 << x for x in range(1 << m) if sum(a[j] for j in range(m) if (x >> j) & 1) >= t))
    return out


def width2_realisable(m):
    """functions realisable by [2,1] +-1 networks at u = 0 (Spike 290 raw counts)"""
    p = ROOT / "experiments" / "results" / "spike290_raw" / f"m{m}_u0.txt"
    return {int(line.split()[2]) for line in p.read_text().split("\n") if line.strip()}


def analyse():
    res = {}
    worst, const_viol = 0.0, []
    for m in (2, 3):
        N = {}
        for u in range(U + 1):
            for line in (RAW / f"m{m}_u{u}.txt").read_text().split("\n"):
                if line.strip():
                    mm, uu, f, c = line.split()
                    N[(int(uu), int(f))] = int(c)
        full = (1 << (1 << m)) - 1
        s1, s2 = single_neuron(m), width2_realisable(m)
        rows = []
        for f in range(full + 1):
            if N.get((U, f), 0) == 0:
                continue
            ws = 0 if f in (0, full) else (1 if f in s1 else (2 if f in s2 else 3))
            sigma = math.log(N[(U, f)] / N[(0, f)], 3) / 2
            dev = abs(sigma - (W3 - ws))
            worst = max(worst, dev)
            counts = [N.get((u, f), 0) for u in range(U + 1)]
            if ws == 3 and len(set(counts)) > 1:
                const_viol.append((m, f))
            rows.append({"f": f, "w_star": ws, "sigma": sigma, "N": counts})
        by = {}
        for r in rows:
            by.setdefault(r["w_star"], []).append(r["sigma"])
        res[str(m)] = {"n_realisable": len(rows),
                       "sigma_by_wstar": {str(k): {"n": len(v), "min": min(v), "max": max(v)} for k, v in sorted(by.items())},
                       "rows": rows}
        print("m", m, res[str(m)]["sigma_by_wstar"])
    n3 = sum(1 for m in res for r in res[m]["rows"] if r["w_star"] == 3)
    v1 = ("NO VERDICT" if n3 == 0 else "HELD" if not const_viol else "BROKEN")
    v2 = "HELD" if worst <= 0.75 else ("BROKEN" if worst > 1.25 else "NEITHER")
    out = {"by_m": res, "worst_dev": worst, "wstar3_functions": n3, "wstar3_count_changes": const_viol,
           "verdicts": {"H292.1": v1, "H292.2": v2}}
    OUT.write_text(json.dumps(out, indent=1))
    print("worst dev", round(worst, 3), "w*=3 functions", n3, "changing", const_viol, out["verdicts"])


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
