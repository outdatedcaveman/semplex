"""Spike 317: gauge capacity at u = 3 (m = 4, width 3, unit weights), single-function exact counter.

python -m experiments.spike317 run      -> experiments/results/spike317_raw/u3.txt
python -m experiments.spike317 analyse  -> experiments/results/spike317.json
"""
from __future__ import annotations

import itertools
import json
import pathlib
import subprocess
import sys
import tempfile

from experiments.spike302 import counts, single_neuron, ROOT, M
from experiments.spike311 import slice_gap_family, FULL

RAW = ROOT / "experiments" / "results" / "spike317_raw"
CSRC = ROOT / "experiments" / "c" / "spike317_w3f.c"
NON = [6736, 12434, 38244, 40584, 45474, 46689, 53632, 55083]


def classes():
    c0 = counts(0)
    w2 = {int(l.split()[2]) for l in (ROOT / "experiments/results/spike291_raw/A_u0.txt").read_text().split("\n") if l.strip()}
    sn = single_neuron(M)
    three = {f for f, c in c0.items() if c > 0 and f not in w2 and f not in sn and f not in (0, FULL)}
    lt = set()
    for a in itertools.product(range(-2, 3), repeat=M):
        for t in range(-2 * M, 2 * M + 2):
            lt.add(sum(1 << x for x in range(1 << M) if sum(a[j] for j in range(M) if (x >> j) & 1) >= t))
    return {"slice_gap": sorted(slice_gap_family() & three), "weight2": sorted(lt & three), "non": NON}, c0


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike317_w3f"
    subprocess.run(["gcc", "-O3", "-march=native", "-o", str(exe), str(CSRC)], check=True)
    out = RAW / "u3.txt"
    done = {int(l.split()[2]) for l in out.read_text().split("\n") if l.strip()} if out.exists() else set()
    cl, _ = classes()
    with out.open("a") as fh:
        for k in ("slice_gap", "weight2", "non"):
            for f in cl[k]:
                if f in done:
                    continue
                line = subprocess.run([str(exe), str(M), "3", str(f)], check=True, capture_output=True, text=True).stdout
                fh.write(line); fh.flush()
                print(k, line.strip(), flush=True)


def analyse():
    cl, c0 = classes()
    n3 = {}
    for l in (RAW / "u3.txt").read_text().split("\n"):
        if l.strip():
            _, _, f, c = l.split()
            n3[int(f)] = int(c)
    d1 = [f for f in cl["slice_gap"] if n3[f] != 672]
    d2 = [f for f in cl["weight2"] if n3[f] != 13968]
    d3 = [f for f in cl["non"] if n3[f] != c0[f]]
    v = lambda d, b: "HELD" if not d else "BROKEN" if len(d) >= b else "NEITHER"
    out = {"N3_slice_gap": sorted({n3[f] for f in cl["slice_gap"]}), "N3_weight2": sorted({n3[f] for f in cl["weight2"]}),
           "N3_non_vs_N0": [(f, n3[f], c0[f]) for f in cl["non"]], "diff_slice": d1, "diff_w2": d2, "diff_non": d3,
           "verdicts": {"H317.1": v(d1, 5), "H317.2": v(d2, 5), "H317.3": v(d3, 2)}}
    (ROOT / "experiments" / "results" / "spike317.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run()
    else:
        analyse()
