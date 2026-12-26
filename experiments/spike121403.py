"""Lossless right-weight orbit quotient. Run 'freeze' before 'test'."""
from collections import Counter
from math import gcd
import json
import sys

import numpy as np

from experiments.spike121401 import ROOT, FULL, bits, dictionary, index

FROZEN = ROOT / 'spike121403_basis.json'
OUT = ROOT / 'spike121403.json'
P = 1000003


def generators():
    for b in range(5):
        mask = sum(1 << x for x in range(32) if not x & (1 << b))
        yield mask, 1 << b
    for b in range(4):
        mask = sum(1 << x for x in range(32) if (x >> b) & 3 == 1)
        yield mask, 1 << b


SWAPS = tuple(generators())


def neighbors(t):
    yield FULL ^ t
    for mask, shift in SWAPS:
        changed = (t ^ (t >> shift)) & mask
        yield t ^ changed ^ (changed << shift)


def orbit(t):
    seen = {t}
    stack = [t]
    while stack:
        for u in neighbors(stack.pop()):
            if u not in seen:
                seen.add(u)
                stack.append(u)
    return seen


def quotient(gates, weights):
    lookup = dict(zip(gates, weights))
    orbits, ticket = {}, []
    for t in gates:
        if t not in orbits:
            for u in orbit(t):
                orbits[u] = len(ticket)
            ticket.append(lookup[t])
    assert len(orbits) == len(gates)
    edges = 0
    for t in gates:
        for u in neighbors(t):
            assert u in lookup and lookup[t] == lookup[u] and orbits[t] == orbits[u]
            edges += 1
    return [orbits[t] for t in gates], ticket, edges


def eliminate(rows, mod=None):
    # Entries are column indices repeated according to multiplicity.
    freq = Counter(i for row in rows for i in row)
    basis = {}
    for indices in sorted(rows, key=lambda r: (len(r), r)):
        row = dict(Counter(indices))
        while row:
            j = min(row, key=lambda k: (freq[k], k))
            if j not in basis:
                if mod:
                    u = pow(row[j], -1, mod)
                    basis[j] = {k: (u * v) % mod for k, v in row.items()}
                else:
                    d = gcd(*row.values())
                    basis[j] = {k: v//d for k, v in row.items()}
                break
            other = basis[j]
            a, b = other[j], row[j]
            new = {}
            for k in row.keys() | other.keys():
                v = a*row.get(k, 0) - b*other.get(k, 0)
                if mod:
                    v %= mod
                if v:
                    new[k] = v
            row = new
    return basis


def certified(rows):
    basis = eliminate(rows)
    assert len(basis) == len(eliminate(rows, P))
    return basis


def compile_targets(targets, g, w, groups, tickets, verify):
    gates = g.tolist()
    dual = [FULL ^ x for x in gates]
    systems = [(gates, index(gates), np.bitwise_and), (dual, index(dual), np.bitwise_or)]
    rows, grouped, results = set(), set(), []
    for t in targets:
        hits = mass = 0
        for op, (gs, cols, truth) in enumerate(systems):
            target = t if op == 0 else FULL ^ t
            mask = (1 << len(gates)) - 1
            for j in bits(target):
                mask &= cols[j]
            block_count = block_mass = 0
            for i in bits(mask):
                row = mask & ~(1 << i)
                for j in bits(gs[i] ^ target):
                    row &= ~cols[j]
                    if not row:
                        break
                if row:
                    indices = tuple(bits(row))
                    proj = tuple(sorted(groups[j] for j in indices))
                    rows.add(indices)
                    grouped.add(proj)
                    block_count += len(indices)
                    block_mass += int(w[i]) * sum(tickets[j] for j in proj)
            if verify:
                candidates = np.flatnonzero(truth(g, t) == t)
                pairs = total = 0
                for pos in range(0, len(candidates), 64):
                    left = candidates[pos:pos+64]
                    valid = truth(g[left, None], g[candidates]) == t
                    valid &= left[:, None] != candidates
                    pairs += int(valid.sum())
                    total += int(w[left] @ (valid @ w[candidates]))
                assert pairs == block_count and total == block_mass
            hits += block_count
            mass += block_mass
        assert hits and hits % 2 == mass % 2 == 0
        results.append([t, hits//2, mass//2])
    return rows, grouped, results


def old():
    return [r['table'] + h for r in json.loads((ROOT / 'spike121304_predictions.json').read_bytes())['tasks']
            for h in (0, 1)]


def write_once(path, data):
    b = (json.dumps(data, separators=(',', ':')) + '\n').encode()
    if path.exists():
        assert path.read_bytes() == b
    else:
        with path.open('xb') as f:
            f.write(b)


def freeze():
    g, w = dictionary()
    groups, tickets, edges = quotient(g.tolist(), w.tolist())
    raw, proj, _ = compile_targets(old(), g, w, groups, tickets, False)
    assert len(certified(raw)) == 2124
    basis = certified(proj)
    write_once(FROZEN, dict(gates=g.tolist(), orbit=groups, tickets=tickets, edges=edges,
                            basis=basis, train=old(), rank=len(basis)))
    print(len(tickets), edges, len(basis))


def fresh(g):
    banned = set(g.tolist()) | {0, FULL}
    for t in old():
        if t not in banned:
            banned.update(orbit(t))
    rng = np.random.default_rng(121403)
    a, b = rng.choice(g, size=(2, 600000))
    ts = np.where(rng.integers(2, size=len(a)), a & b, a | b)
    pool = sorted(set(ts[a != b].tolist()) - set(g.tolist()) - {0, FULL})
    rng.shuffle(pool)
    selected = []
    for t in pool:
        if t in banned:
            continue
        selected.append(t)
        banned.update(orbit(t))
        if len(selected) == 192:
            break
    return selected


def test():
    frozen = json.loads(FROZEN.read_bytes())
    g, w = dictionary()
    assert g.tolist() == frozen['gates'] and old() == frozen['train']
    ids, values = frozen['orbit'], frozen['tickets']
    assert [values[i] for i in ids] == w.tolist()
    train, grouped, _ = compile_targets(old(), g, w, ids, values, False)
    assert json.loads(json.dumps(certified(grouped))) == frozen['basis']
    targets = fresh(g)
    new, quotient_rows, masses = compile_targets(targets, g, w, ids, values, True)
    r = len(certified(grouped | quotient_rows))
    j = len(certified(train | new))
    k = r - frozen['rank']
    m = j - 2124
    def verdict(ok, bad):
        return 'HELD' if ok else 'BROKEN' if bad else 'NEITHER'
    flags = [verdict(len(values) <= 64, len(values) > 128)]
    flags += (['HELD', verdict(k == 0, k >= 4), verdict(m >= 256, m == 0)]
              if len(masses) == 192 else ['NO VERDICT'] * 3)
    summary = dict(orbits=len(values), edges=frozen['edges'], matches=len(masses),
                   train=frozen['rank'], joint=r, growth=k, unrestricted=j, increase=m, verdicts=flags)
    write_once(OUT, dict(**summary, targets=masses))
    print(summary)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    {'freeze': freeze, 'test': test}[sys.argv[1]]()
