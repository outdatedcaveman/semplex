"""Spike 311: structural prediction of the inert-absorbing three-neuron tasks at m = 4 (frozen Spike 302 data).

python -m experiments.spike311 analyse  -> experiments/results/spike311.json
"""
from __future__ import annotations

import itertools
import json
import pathlib

from experiments.spike302 import counts, single_neuron, ROOT, M

ROWS = range(1 << M)
FULL = (1 << (1 << M)) - 1


def dot(a, x):
    return sum(a[j] for j in range(M) if (x >> j) & 1)


def slice_gap_family():
    fam = set()
    vecs = list(itertools.product((-1, 0, 1), repeat=M))
    for a in vecs:
        if not any(a):
            continue
        for c in sorted({dot(a, x) for x in ROWS}):
            sl = [x for x in ROWS if dot(a, x) == c]
            for b in vecs:
                vals = sorted({dot(b, x) for x in sl})
                # cuts between consecutive attained values on the slice; keep those with a gap
                for lo, hi in zip(vals, vals[1:]):
                    if hi - lo >= 2:
                        f = sum(1 << x for x in sl if dot(b, x) >= hi)
                        fam.add(f)
                        fam.add(FULL ^ f)
    return fam


def analyse():
    c0, c1 = counts(0), counts(1)
    w2 = {int(l.split()[2]) for l in (ROOT / "experiments/results/spike291_raw/A_u0.txt").read_text().split("\n") if l.strip()}
    sn = single_neuron(M)
    three = {f for f, c in c0.items() if c > 0 and f not in w2 and f not in sn and f not in (0, FULL)}
    absorbing = {f for f in three if c1.get(f, 0) != c0[f]}
    fam = slice_gap_family()
    fam3 = fam & three
    miss1 = sorted(absorbing - fam)        # absorbing but not slice-with-gap
    miss2 = sorted(fam3 - absorbing)       # slice-with-gap three-neuron tasks that do not absorb
    v = lambda k: "HELD" if k == 0 else "BROKEN" if k >= 10 else "NEITHER"
    out = {"n_three": len(three), "n_absorbing": len(absorbing), "n_family": len(fam), "n_family_three": len(fam3),
           "absorbing_outside_family": miss1[:50], "n_absorbing_outside": len(miss1),
           "family_not_absorbing": miss2[:50], "n_family_not_absorbing": len(miss2),
           "verdicts": {"H311.1": v(len(miss1)), "H311.2": v(len(miss2))}}
    (ROOT / "experiments" / "results" / "spike311.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in out if not isinstance(out[k], list)}, indent=1))


if __name__ == "__main__":
    analyse()
