"""Exact same-budget control for adaptation156. Three distinct nonconstant probes."""
from itertools import combinations, product
from math import comb, factorial
import json


def audit():
    # For each triple count distinct channel signatures by splitting the
    # eight-channel mask into cells. Ties choose the lowest index so one
    # target per nonempty cell is right. Any wrong prediction disagrees
    # on exactly 128 inputs, all outside calibration.
    counts = [0]*9
    for a, b in combinations(range(1, 255), 2):
        cells = [x for x in (a & b, a & ~b, ~a & b, 255 ^ (a | b)) if x]
        for c in range(b+1, 255):
            size = len(cells)
            for x in cells:
                if 0 < (x & c) < x:
                    size += 1
            counts[size] += 1
    # Independent full-separation count from permuting the eight labels.
    total = comb(254, 3)
    if sum(counts) != total or counts[8] != factorial(8)//factorial(3):
        raise ValueError(counts)
    # Independently count occupied codes by inclusion-exclusion. For a
    # fixed group of j channels there are 2**(9-j)-2 admissible rows on
    # which they coincide. Sum indicators of nonempty signature cells.
    hits = sum((-1)**(j+1)*comb(8, j)*comb(2**(9-j)-2, 3) for j in range(1, 9))
    if hits != sum(i*n for i, n in enumerate(counts)):
        raise ValueError("occupancy")
    rows = list(product((0, 1), repeat=8))
    for i, j in combinations(range(8), 2):
        if sum(x[i] != x[j] for x in rows) != 128:
            raise ValueError("distance")
    if len({tuple((m >> j) & 1 for m in (170, 204, 240)) for j in range(8)}) != 8:
        raise ValueError("active")
    return dict(triples=total, all_identified=counts[8], histogram=counts,
                random_miss_numerator=128*(8*total-hits), denominator=total*8*251,
                active_miss_numerator=0)


if __name__ == "__main__":
    print(json.dumps(audit()))
