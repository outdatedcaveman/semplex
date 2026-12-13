"""Prospective intervention on disjoint task orbits. See SPIKE_121204_REPORT.md."""
from collections import defaultdict
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path
from statistics import mean

from experiments.spike121201 import run, save, tasks


def orbit(table):
    for perm in permutations(range(4)):
        image = 0
        for i in range(1, 16):
            j = sum(((i >> k) & 1) << perm[k] for k in range(4))
            image |= ((table >> i) & 1) << j
        yield image
        yield image ^ 65534


def pairs():
    used = set()
    root = Path(__file__).with_name("results")
    for number in (121201, 121203):
        data = json.loads((root / f"spike{number}.json").read_text())
        for row in data["tasks"]:
            used.update(orbit(row["table"]))
    groups = defaultdict(list)
    for ratio, table, a, b in tasks():
        if a == b or table in used:
            continue
        shells = tuple(sum((table >> j) & 1 for j in range(1, 16) if j.bit_count() == d)
                       for d in range(1, 5))
        if shells[0] == 2:
            assert shells[-1] == 0
            groups[shells].append((Fraction(b, a+b), table, ratio, a, b))
            used.update(orbit(table))
    candidates = []
    for rows in groups.values():
        rows.sort()
        for left, right in zip(rows, reversed(rows)):
            if not left[0] < Fraction(1, 2) < right[0]:
                break
            candidates.append((left[0]-right[0], left[1], right[1], left, right))
    return [(item[2], item[1], item[3], item[4])
            for pair in sorted(candidates)[:48] for item in pair[3:]]


def main():
    selected = pairs()
    if not selected:
        save(dict(tasks=[], eligible=0, verdicts=["NO VERDICT"] * 2), 121204)
        return
    result = run(selected, 121204, 12)
    rows = result["tasks"]
    changes = []
    for left, right in zip(rows[::2], rows[1::2]):
        assert abs(left["probabilities"][2] - right["probabilities"][2]) < 1e-10
        if min(left["fit"], right["fit"]) < 16:
            continue
        observed = right["ones"]/right["fit"] - left["ones"]/left["fit"]
        predicted = right["probabilities"][0] - left["probabilities"][0]
        changes.append([observed, predicted])
    verdicts = ["NO VERDICT"] * 2
    effect = error = None
    if changes:
        effect = mean(o for o, p in changes)
        error = mean(abs(o-p)-abs(o) for o, p in changes)
    if len(changes) >= 6:
        verdicts = ["HELD" if effect >= .15 else "BROKEN" if effect <= 0 else "NEITHER",
                    "HELD" if error <= -.03 else "BROKEN" if error >= 0 else "NEITHER"]
    print("pairs", len(changes), effect, error, verdicts)
    save(dict(eligible=len(changes), effect=effect, error_gap=error, verdicts=verdicts,
              changes=changes, tasks=rows), 121204)


if __name__ == "__main__":
    main()
