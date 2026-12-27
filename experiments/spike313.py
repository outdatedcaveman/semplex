"""Spike 313: two-class absorption law and gauge capacity at m = 4, u = 2 (frozen Spike 292 counter).

python -m experiments.spike313 run      -> experiments/results/spike313_raw/m4_u2.txt
python -m experiments.spike313 analyse  -> experiments/results/spike313.json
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

RAW = ROOT / "experiments" / "results" / "spike313_raw"
CSRC = ROOT / "experiments" / "c" / "spike292_w3.c"


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike313_w3"
    subprocess.run(["gcc", "-O3", "-march=native", "-o", str(exe), str(CSRC)], check=True)
    f = RAW / "m4_u2.txt"
    if not (f.exists() and f.stat().st_size > 0):
        f.write_text(subprocess.run([str(exe), str(M), "2"], check=True, capture_output=True, text=True).stdout)


def analyse():
    c0, c1 = counts(0), counts(1)
    c2 = {}
    for line in (RAW / "m4_u2.txt").read_text().split("\n"):
        if line.strip():
            _, _, f, c = line.split()
            c2[int(f)] = int(c)
    w2 = {int(l.split()[2]) for l in (ROOT / "experiments/results/spike291_raw/A_u0.txt").read_text().split("\n") if l.strip()}
    sn = single_neuron(M)
    three = {f for f, c in c0.items() if c > 0 and f not in w2 and f not in sn and f not in (0, FULL)}
    ltf2 = set()
    for a in itertools.product(range(-2, 3), repeat=M):
        for t in range(-2 * M, 2 * M + 2):
            ltf2.add(sum(1 << x for x in range(1 << M) if sum(a[j] for j in range(M) if (x >> j) & 1) >= t))
    classes = {"slice_gap": slice_gap_family() & three, "weight2": ltf2 & three}
    absorb = classes["slice_gap"] | classes["weight2"]
    new = sorted(f for f in three - absorb if c2.get(f, 0) != c0[f])
    v1 = "HELD" if not new else "BROKEN" if len(new) >= 10 else "NEITHER"
    per, v2s, v3s = {}, [], []
    for k, fs in classes.items():
        n2 = sorted({c2.get(f, 0) for f in fs})
        trip = sorted({(c0[f], c1[f], c2.get(f, 0)) for f in fs})
        per[k] = {"n": len(fs), "distinct_N2": n2, "triples": trip}
        v2s.append("HELD" if len(n2) == 1 else "BROKEN" if len(n2) >= 3 else "NEITHER")
        for n0, n1, nn2 in trip:
            lin, mult = 2 * n1 - n0, n0 * (n1 / n0) ** 2
            v3s.append("HELD" if nn2 == lin else "BROKEN" if (nn2 >= mult or nn2 < lin) else "NEITHER")
    agg = lambda vs: "BROKEN" if "BROKEN" in vs else "NEITHER" if "NEITHER" in vs else "HELD"
    out = {"classes": per, "new_absorbers": new[:50], "n_new_absorbers": len(new),
           "verdicts": {"H313.1": v1, "H313.2": agg(v2s), "H313.3": agg(v3s)}}
    (ROOT / "experiments" / "results" / "spike313.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run()
    else:
        analyse()
