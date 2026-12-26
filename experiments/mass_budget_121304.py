"""Post hoc interval certificate on frozen 121304 observations. Standard library only."""
import json
import math
from fractions import Fraction as F
from itertools import product
from pathlib import Path

BASE = Path(__file__).resolve().parent / "results"


def interval(masses, factor):
    """Each positive mass can independently scale by anything in [1/factor, factor]."""
    a, b = masses
    if min(a, b) <= 0 or factor < 1:
        raise ValueError("positive masses and factor >= 1 required")
    t = F(factor) ** 2
    return b / (a * t + b), b * t / (a + b * t)


def frequency(row, arm):
    valid = [x and y for x, y in zip(row["tanh"]["fit"], row["relu"]["fit"], strict=True)]
    assert len(valid) == 32 and sum(valid) >= 24
    hits = sum(h > 0 and v for h, v in zip(row[arm]["held"], valid, strict=True))
    return F(hits, sum(valid))


def worst(loss_inputs, factor):
    # Every table appears in just one pair. All maximizing endpoints can coexist.
    total = F(0)
    for a, b, y in loss_inputs:
        al, ah = interval(a, factor)
        bl, bh = interval(b, factor)
        total += max(abs(bl - ah - y), abs(bh - al - y))
    return total / len(loss_inputs)


def exact_score(rows, obs, key):
    errors = []
    for i in range(0, len(rows), 2):
        a, b = rows[i:i + 2]
        def pred(r):
            if key == "C":
                return F(r["count"][1], sum(r["count"]))
            if key == "W":
                return F(r["mass"][1], sum(r["mass"]))
            return F(str(r[key]))
        if key == "Z":
            p = F(0)
        elif key == "F":
            delta = F(b["count"][1], sum(b["count"])) - F(a["count"][1], sum(a["count"]))
            p = F((delta > 0) - (delta < 0), 2)
        else:
            p = pred(b) - pred(a)
        errors.append(abs(p - obs[i + 1] + obs[i]))
    return sum(errors) / len(errors)


def bracket(inputs, target):
    # Bound the first tie on a grid of one part per million.
    scale = 10**6
    lo, hi = scale, 2 * scale
    assert worst(inputs, F(lo, scale)) < target < worst(inputs, F(hi, scale))
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if worst(inputs, F(mid, scale)) < target:
            lo = mid
        else:
            hi = mid
    return F(lo, scale), F(hi, scale)


def check():
    # Test against all 16 mass corners with unequal denominators.
    for k in (F(1), F(11, 10), F(2)):
        def direct(x, y, a, b):
            return y*b / (x*a + y*b)
        cases = [(2, 7), (5, 3)]
        for y in (F(0), F(1, 3), F(-1, 3)):
            brute = max(abs(direct(*cases[1], c, d) - direct(*cases[0], a, b) - y)
                        for a, b, c, d in product((1/k, k), repeat=4))
            assert brute == worst([(*cases, y)], k)


def run():
    check()
    rows = json.loads((BASE / "spike121304_predictions.json").read_bytes())["tasks"]
    data = json.loads((BASE / "spike121304.json").read_bytes())
    assert len(rows) == len({r["table"] for r in rows}) == 96
    for opt in ("adam", "rmsprop"):
        d = data[opt]
        assert d["eligible"] == 48
        assert [r["table"] for r in rows] == [r["table"] for r in d["tasks"]]
        for arm in ("tanh", "relu"):
            obs = [frequency(r, arm) for r in d["tasks"]]
            pairs = [(a["mass"], b["mass"], v-u)
                     for a, b, u, v in zip(rows[::2], rows[1::2], obs[::2], obs[1::2], strict=True)]
            scores = {k: exact_score(rows, obs, k) for k in "CWIPRZF"}
            assert all(math.isclose(scores[k], d[arm][k], abs_tol=1e-12, rel_tol=0) for k in scores)
            baseline = scores.pop("W")
            assert baseline == worst(pairs, F(1))
            rival = min(scores, key=scores.get)
            lo, hi = bracket(pairs, scores[rival])
            assert worst(pairs, lo) < scores[rival] <= worst(pairs, hi)
            print(opt, arm, rival, f"{float(baseline):.6f}", f"{float(scores[rival]):.6f}",
                  f"{float(lo):.6f}", f"{float(hi):.6f}")


if __name__ == "__main__":
    run()
