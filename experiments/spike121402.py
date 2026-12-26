"""Joint unfolding over Q. The elimination trace encodes every ordered right response."""
import json
from collections import Counter
from fractions import Fraction as Q
from experiments.spike121401 import ROOT, FULL, dictionary, bits, index

P = 1000003


class Encoder:
    """Each echelon row is a linear form on right weights.

    Decompose each original row into normalized forms. Clearing rational
    denominators gives the same integer elimination.
    """
    def __init__(self, prime=None):
        self.prime = prime
        self.basis = {}
        self.sources = []

    def insert(self, row, label):
        p = self.prime
        coeffs = {}
        while row:
            j = min(row)
            c = row[j]
            coeffs[j] = c
            if j not in self.basis:
                inv = pow(c, -1, p) if p else Q(1, c)
                self.basis[j] = {k: (v * inv) % p if p else v * inv for k, v in row.items()}
                self.sources.append(label)
                break
            for k, v in self.basis[j].items():
                x = row.get(k, 0) - c * v
                if p:
                    x %= p
                if x:
                    row[k] = x
                else:
                    row.pop(k, None)
        return coeffs


def dot(row, w):
    return sum(v * w[j] for j, v in row.items())


def compute():
    gates, w = (a.tolist() for a in dictionary())
    assert min(w) > 0 and max(w) < P
    assert all(P % i for i in range(2, 1001))
    sets = [(gates, index(gates))]
    dual = [FULL ^ g for g in gates]
    sets.append((dual, index(dual)))
    tasks = json.loads((ROOT / "spike121304_predictions.json").read_bytes())["tasks"]
    joint, check, weighted = Encoder(), Encoder(P), Encoder(P)
    decoder, ranks, checks = [], [], 0
    for task in tasks:
        for h, expected in enumerate(task["mass"]):
            t = task["table"] + h
            responses = []
            for op, (gs, cols) in enumerate(sets):
                target = t if not op else FULL ^ t
                candidates = (1 << len(gs)) - 1
                for b in bits(target):
                    candidates &= cols[b]
                local, local_check = Encoder(), Encoder(P)
                for i in bits(candidates):
                    # Truth condition restated directly for the actual column set.
                    mask = candidates & ~(1 << i)
                    for b in bits(gs[i] & ~target):
                        mask &= ~cols[b]
                    if not mask:
                        continue
                    row = dict.fromkeys(bits(mask), 1)
                    assert all((gates[i] | gates[j] if op else gates[i] & gates[j]) == t for j in row)
                    label = (t, op, i)
                    local.insert(row.copy(), label)
                    local_check.insert(row.copy(), label)
                    coeff = joint.insert(row.copy(), label)
                    check.insert(row.copy(), label)
                    weighted.insert({j: w[i]*w[j] % P for j in row}, label)
                    # Exact equality as linear functionals, for arbitrary right weights.
                    back = Counter()
                    for j, c in coeff.items():
                        for k, a in joint.basis[j].items():
                            back[k] += c*a
                    assert {k: a for k, a in back.items() if a} == row
                    responses.append((i, coeff))
                assert len(local.basis) == len(local_check.basis)
                ranks.append(len(local.basis))
            decoder.append((expected, responses))
    coordinates = {j: dot(row, w) for j, row in joint.basis.items()}
    for expected, responses in decoder:
        actual = sum(w[i] * dot(coeff, coordinates) for i, coeff in responses)
        checks += int(actual == 2 * expected)
    dim = len(coordinates)
    mod = len(check.basis)
    assert dim == mod and len(ranks) == 384
    invariant = check.sources == weighted.sources and check.basis.keys() == weighted.basis.keys()
    total = sum(ranks)
    assert total >= 2772
    return dict(rank=dim, mod_rank=mod, weighted_rank=len(weighted.basis), preserved=invariant,
                exact_masses=checks, separate_sum=total, blocks=ranks, pivots=joint.sources,
                verdicts=["HELD" if 4*dim <= 3*2772 else "BROKEN" if dim >= 2772 else "NEITHER",
                          "HELD" if checks == 192 and invariant else "BROKEN",
                          "HELD" if total == 2772 else "BROKEN"])


if __name__ == "__main__":
    report = compute()
    path = ROOT / "spike121402.json"
    data = (json.dumps(report, separators=(",", ":")) + "\n").encode()
    if path.exists():
        assert path.read_bytes() == data
    else:
        with path.open("xb") as out:
            out.write(data)
    print({k: v for k, v in report.items() if k not in ("blocks", "pivots")})
