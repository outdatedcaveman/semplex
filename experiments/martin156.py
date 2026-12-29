"""Finite checks of section 4.4 in Srinivasan, Hexagon 2612.09069v1.

Use eight equiprobable states, a fixed event B of size k, and
density 1 +/- (1/4)(1_B - k/8). Implement inverse CDFs using the
same 256 equiprobable seeds. Inputs and observer are specified.
This is a measurement control, not a model of the transfinite proof.
"""
from collections import Counter
from fractions import Fraction
from itertools import accumulate
from bisect import bisect_right
import json


def check(value):
    if not value:
        raise ValueError("finite control failed")


def blind_control():
    # Predeclare seven balanced parity partitions, before seeing any labels.
    # The unperturbed mean supplies the constant coefficient. Each paired
    # contrast is the Walsh coefficient sum scaled by eight seed slots.
    signs = [[1 if (j & a).bit_count()%2 == 0 else -1
              for j in range(8)] for a in range(8)]
    check(all(sum(x*y for x,y in zip(r,s)) == 8*int(i==j)
              for i,r in enumerate(signs) for j,s in enumerate(signs)))
    seen = set()
    reduced = set()
    balanced = set()
    for mask in range(256):
        y = [(mask >> i) & 1 for i in range(8)]
        response = [sum(y)]
        for s in signs[1:]:
            plus = sum((32+4*w)*b for w,b in zip(s,y))
            minus = sum((32-4*w)*b for w,b in zip(s,y))
            check(plus+minus==64*sum(y))
            check((plus-minus)%8==0)
            response.append((plus-minus)//8)
        recovered = [sum(response[a]*signs[a][j] for a in range(8)) for j in range(8)]
        check(recovered == [8*b for b in y])
        seen.add(tuple(response))
        reduced.add(tuple(response[:-1]))
        if sum(y)==4:
            balanced.add(tuple(response))
    check(len(seen)==256 and len(balanced)==70 and len(reduced)<256)
    return dict(full=len(seen), balanced=len(balanced), reduced=len(reduced))


def audit():
    # Threshold constants, including the strict majority and rounding margins.
    check(Fraction(7, 8)**72 < Fraction(1, 8192))
    check(1 - 6*Fraction(1, 128) > Fraction(7, 8))
    check(Fraction(7, 8)**2 - Fraction(1, 8) > Fraction(1, 2))
    check(2*Fraction(15, 16)-1 == Fraction(7, 8))
    divergent = Counter()
    equal = 0
    saturated = 0
    for mask in range(256):
        event = [(mask >> j) & 1 for j in range(8)]
        k = sum(event)
        paths = []
        for sign in [-1, 1]:
            widths = [32 + sign*(8*b-k) for b in event]
            check(min(widths)>0 and sum(widths)==256)
            stops = list(accumulate(widths))
            xs = [bisect_right(stops, i) for i in range(256)]
            check(xs == [j for j, w in enumerate(widths) for _ in range(w)])
            paths.append(xs)
        # Blinding the intervention sign preserves the *full* input law.
        check(Counter(paths[0]+paths[1]) == Counter({i:64 for i in range(8)}))
        answers = [[event[x] for x in group] for group in paths]
        left, right = map(sum, answers)
        gap = right-left
        check(gap == 2*k*(8-k))
        # Toggling the sign with the same latent seed. Arbitrary coupling
        # can only guarantee at least the marginal discrepancy.
        changed = sum(a != b for a,b in zip(*answers))
        check(changed >= gap)
        saturated += changed == gap
        # Independent random signs, same seed. Equal signs do not differ.
        disagreements = sum(answers[i][u] != answers[j][u]
                            for u in range(256) for i in (0,1) for j in (0,1))
        check(disagreements == 2*changed)
        check(disagreements >= 4*k*(8-k))
        if gap == 0:
            equal += 1
        else:
            divergent[changed] += 1
    # A separate readout, unaffected by the chosen event: intervene on
    # the low bit and observe the high bit of the state instead.
    def high(sign):
        return sum(32+sign*(8*(i%2)-4) for i in range(4,8))
    check(high(1)==high(-1)==128)
    return dict(blind=blind_control(), events=256, pooled_uniform=256, detectable=sum(divergent.values()),
                uninformative=equal, tight=saturated, min_flips=min(divergent),
                max_flips=max(divergent), null_gap=high(1)-high(-1),
                balanced_gap_numerator=2*4*4, denominator=256)


if __name__ == "__main__":
    print(json.dumps(audit(),sort_keys=True))
