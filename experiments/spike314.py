"""Spike 314: XOR inert headroom as a polynomial of degree W-1 (fast XOR counter, same family as Spike 291).

python -m experiments.spike314 run      -> experiments/results/spike314_raw/W{W}_u{u}.txt
python -m experiments.spike314 analyse  -> experiments/results/spike314.json
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike314_raw"
CSRC = ROOT / "experiments" / "c" / "spike314_xor.c"  # fast XOR-only counter (validated; see report)
F = 6
CELLS = [(3, 4)] + [(4, u) for u in range(5)]


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike314_xor"
    subprocess.run(["gcc", "-O3", "-o", str(exe), str(CSRC)], check=True)
    for W, u in CELLS:
        f = RAW / f"W{W}_u{u}.txt"
        if not (f.exists() and f.stat().st_size > 0):
            f.write_text(subprocess.run([str(exe), str(u), str(W)], check=True, capture_output=True, text=True).stdout)
            print("done", W, u, flush=True)


def count(p):
    for line in p.read_text().split("\n"):
        if line.strip() and int(line.split()[2]) == F:
            return int(line.split()[3])
    return 0


def diffs(v, k):
    for _ in range(k):
        v = [b - a for a, b in zip(v, v[1:])]
    return v


def analyse():
    n34 = count(RAW / "W3_u4.txt")
    v1 = "HELD" if n34 == 118336 else "BROKEN"
    N4 = [count(RAW / f"W4_u{u}.txt") for u in range(5)]
    sq = [math.isqrt(n) ** 2 == n for n in N4]
    v2 = "HELD" if all(sq) else "BROKEN"
    r = [math.isqrt(n) if s else math.sqrt(n) for n, s in zip(N4, sq)]
    d3, d4 = diffs(r, 3), diffs(r, 4)
    if all(sq):
        v3 = "HELD" if (d4[0] == 0 and all(x != 0 for x in d3)) else "BROKEN"
    else:
        v3 = "NEITHER" if abs(d4[0]) <= 0.01 * (sum(r) / len(r)) else "BROKEN"
    pred4 = [14400, 78400, 304704, 937024, 2433600]
    v4 = "HELD" if N4 == pred4 else "BROKEN"
    out = {"N_W3_u4": n34, "pred_W4": pred4, "N_W4": N4, "sqrt_W4": r, "d3": d3, "d4": d4,
           "verdicts": {"H314.1": v1, "H314.2": v2, "H314.3": v3, "H314.4": v4}}
    (ROOT / "experiments" / "results" / "spike314.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run()
    else:
        analyse()
