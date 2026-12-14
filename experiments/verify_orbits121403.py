"""Independent full group action and rank replay for 121403. No graph traversal."""
from itertools import permutations
from pathlib import Path
import json
import numpy as np
from experiments.spike121304 import dictionary
from experiments.verify_tensor1214 import rank

ROOT = Path(__file__).resolve().parent / 'results'


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    old = json.loads((ROOT / 'spike121403_basis.json').read_bytes())
    outcomes = json.loads((ROOT / 'spike121403.json').read_bytes())
    g, w = dictionary()
    assert g.tolist() == old['gates']
    ids = np.array(old['orbit'])
    assert np.array_equal(w, np.array(old['tickets'])[ids])

    # All 120 coordinate permutations times 32 flips, then output complement.
    group = []
    for p in permutations(range(5)):
        perm = np.array([sum(((i >> j) & 1) << p[j] for j in range(5)) for i in range(32)])
        group.extend(perm ^ mask for mask in range(32))
    action = np.array(group)
    assert np.unique(action, axis=0).shape == (3840, 32)
    powers = 1 << np.arange(32)
    def images(t):
        orbit = ((t >> action) & 1) @ powers
        return np.concatenate((orbit, 4294967295 ^ orbit))

    for j in range(19):
        part = g[ids == j]
        assert len(part) and np.array_equal(np.unique(images(int(part[0]))), part)
    seen = {int(images(t).min()) for t in old['train']}
    previous = len(seen)
    for t, _, _ in outcomes['targets']:
        key = int(images(t).min())
        assert key not in seen
        seen.add(key)
    assert len(seen) == previous + 192

    # Direct filtered truth-table construction, using neither saved compiled rows
    # nor the frontier algorithm. A modular minor proves the full 19-column rank.
    basis = {}
    rows = set()
    for phase, tasks in enumerate(([(t, None, None) for t in old['train']], outcomes['targets'])):
        for t, count, mass in tasks:
            hits = total = 0
            for op in (np.bitwise_and, np.bitwise_or):
                ix = np.flatnonzero(op(g, t) == t)
                for start in range(0, len(ix), 32):
                    left = ix[start:start+32]
                    valid = op(g[left, None], g[ix]) == t
                    valid &= left[:, None] != ix
                    for i, flag in zip(left, valid):
                        partners = ix[flag]
                        if not len(partners):
                            continue
                        rows.add(tuple(map(int, partners)))
                        coeff = np.bincount(ids[partners], minlength=19)
                        hits += len(partners)
                        total += int(w[i]) * int(coeff @ old['tickets'])
                        if not phase and len(basis) < 19:
                            for j in range(18, -1, -1):
                                a = int(coeff[j] % 65537)
                                if a and j not in basis:
                                    basis[j] = coeff * pow(a, -1, 65537) % 65537
                                    break
                                if a:
                                    coeff = (coeff - a*basis[j]) % 65537
            if phase:
                assert (hits,total) == (2*count,2*mass)
        assert len(basis) == 19
        assert rank(rows) == (2124 if not phase else 3024)
    print('Verified all 19 orbits under 7680 actions, old rank 19, '
          '192 disjoint fresh targets and masses, unrestricted ranks 2124 and 3024.')


if __name__ == '__main__':
    check()
