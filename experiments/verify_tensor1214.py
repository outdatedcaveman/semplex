"""Fast independent replay for spikes 121401 and 121402. No fitting or file writes."""
from collections import Counter
import json
from math import gcd
from pathlib import Path

import numpy as np

from experiments.spike121304 import dictionary

ROOT = Path(__file__).resolve().parent / "results"


def rank(rows):
    """Exact integer elimination. Sort sparse rows first and pivot on rare columns."""
    freq = Counter(j for row in rows for j in row)
    basis = {}
    for r in sorted(rows, key=lambda v: (len(v), v)):
        row = dict.fromkeys(r, 1)
        while row:
            j = min(row, key=lambda k: (freq[k], k))
            if j not in basis:
                g = gcd(*row.values())
                basis[j] = {k: v//g for k, v in row.items()}
                break
            pivot = basis[j]
            a, b = pivot[j], row[j]
            row = {k: t for k in row.keys() | pivot.keys()
                   if (t := a*row.get(k, 0) - b*pivot.get(k, 0))}
    return len(basis)


def odd_minor(rows, proof):
    # Independent row reducer. Nonzero modulo two certifies a rational minor.
    basis = {}
    for i in proof["rows"]:
        v = sum(1 << k for k, j in enumerate(proof["cols"]) if j in rows[i])
        while v:
            bit = v & -v
            if bit not in basis:
                basis[bit] = v
                break
            v ^= basis[bit]
        assert v
    return len(basis)


def verify():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    tasks = json.loads((ROOT / "spike121304_predictions.json").read_bytes())["tasks"]
    first = json.loads((ROOT / "spike121401.json").read_bytes())
    second = json.loads((ROOT / "spike121402.json").read_bytes())
    g, w = dictionary()
    assert np.all(w > 0)
    all_rows, ranks = set(), []
    count = terms = lower = 0
    for z, record in enumerate(first["certificates"]):
        task = tasks[z//2]
        t = task["table"] + z%2
        assert record["target"] == t
        hits = mass = 0
        for tag, op in (("AND", np.bitwise_and), ("OR", np.bitwise_or)):
            # Direct pair evaluation on feasible indices, no bitset index.
            idx = np.flatnonzero(op(g, t) == t)
            rows = {}
            for start in range(0, len(idx), 32):
                block = idx[start:start+32]
                test = op(g[block, None], g[idx]) == t
                test &= block[:, None] != idx
                for i, flags in zip(block, test):
                    if flags.any():
                        row = tuple(map(int, idx[flags]))
                        rows[int(i)] = row
                        mass += int(w[i]) * sum(int(w[j]) for j in row)
                        hits += len(row)
            unique = set(rows.values())
            proof = record[tag]
            assert len(unique) == proof["D"]
            assert odd_minor(rows, proof) == proof["L"] == rank(unique)
            ranks.append(proof["L"])
            terms += len(unique)
            lower += proof["L"]
            all_rows.update(unique)
        assert hits == 2 * task["count"][z%2] and mass == 2 * task["mass"][z%2]
        count += hits
    assert len(ranks) == 384 and ranks == second["blocks"]
    assert (count, terms, lower) == (first["E"], first["D"], first["L"])
    joint = rank(all_rows)
    assert joint == second["rank"] == second["weighted_rank"] == second["mod_rank"]
    print("Verified 192 counts and masses, 384 exact block ranks and minors.")
    print("Ordered entries, rectangles, block rank sum, joint rank:", count, terms, lower, joint)


if __name__ == "__main__":
    verify()
