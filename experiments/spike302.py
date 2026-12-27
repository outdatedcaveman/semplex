"""Spike 302: exact constancy of [3,1] counts for 4-input tasks needing three neurons (frozen Spike 292 counter).

python -m experiments.spike302 run      -> experiments/results/spike302_raw/m4_u{u}.txt
python -m experiments.spike302 analyse  -> experiments/results/spike302.json
"""
from __future__ import annotations

import itertools
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike302_raw"
CSRC = ROOT / "experiments" / "c" / "spike292_w3.c"
M = 4


def run(umax=1):
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike302_w3"
    subprocess.run(["gcc", "-O3", "-march=native", "-o", str(exe), str(CSRC)], check=True)
    for u in range(umax + 1):
        f = RAW / f"m{M}_u{u}.txt"
        if not (f.exists() and f.stat().st_size > 0):
            f.write_text(subprocess.run([str(exe), str(M), str(u)], check=True, capture_output=True, text=True).stdout)
            print("done u", u, flush=True)


def counts(u):
    p = RAW / f"m{M}_u{u}.txt"
    if not p.exists():
        return None
    out = {}
    for line in p.read_text().split("\n"):
        if line.strip():
            mm, uu, f, c = line.split()
            out[int(f)] = int(c)
    return out


def single_neuron(m):
    s = set()
    for a in itertools.product((-1, 0, 1), repeat=m):
        for t in range(-m, m + 2):
            s.add(sum(1 << x for x in range(1 << m) if sum(a[j] for j in range(m) if (x >> j) & 1) >= t))
    return s


def analyse():
    c0, c1, c2 = counts(0), counts(1), counts(2)
    w2 = {int(l.split()[2]) for l in (ROOT / "experiments/results/spike291_raw/A_u0.txt").read_text().split("\n") if l.strip()}
    sn = single_neuron(M)
    full = (1 << (1 << M)) - 1
    three = sorted(f for f, c in c0.items() if c > 0 and f not in w2 and f not in sn and f not in (0, full))
    bad1 = [f for f in three if c1.get(f, 0) != c0[f]]
    v1 = "BROKEN" if bad1 else "HELD"
    if c2 is None:
        v2, bad2 = "NOT RUN", None
    else:
        bad2 = [f for f in three if c2.get(f, 0) != c0[f]]
        v2 = "BROKEN" if bad2 else "HELD"
    out = {"n_three_neuron_tasks": len(three), "examples": [(f, c0[f], c1.get(f), (c2 or {}).get(f)) for f in three[:10]],
           "u1_mismatch": [(f, c0[f], c1.get(f)) for f in bad1][:20], "u2_mismatch": bad2 and bad2[:20],
           "verdicts": {"H302.1": v1, "H302.2": v2}}
    (ROOT / "experiments" / "results" / "spike302.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    else:
        analyse()
