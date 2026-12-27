"""Spike 306: brute-force check of the restriction lemma behind Theorems 9-10 (AND/XOR, m = 2, s <= 5).

python -m experiments.spike306 run -> experiments/results/spike306.json
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SMAX, M = 5, 2


def shapes(n):
    """plane binary trees with n leaves: 'L' or (op-placeholder, left, right)"""
    if n == 1:
        return ["L"]
    out = []
    for a in range(1, n):
        for l in shapes(a):
            for r in shapes(n - a):
                out.append((l, r))
    return out


def gate_fill(t):
    if t == "L":
        yield "L"
        return
    l, r = t
    for gl in gate_fill(l):
        for gr in gate_fill(r):
            for op in ("&", "^"):
                yield (op, gl, gr)


def labelings(s):
    """leaf labels: ('x', var, pol) for var in 0..M-1, or ('y', idx, pol) canonical (first occurrence positive)"""
    def rec(i, nfresh):
        if i == s:
            yield []
            return
        for v in range(M):
            for pol in (1, 0):
                for rest in rec(i + 1, nfresh):
                    yield [("x", v, pol)] + rest
        for j in range(nfresh):
            for pol in (1, 0):
                for rest in rec(i + 1, nfresh):
                    yield [("y", j, pol)] + rest
        for rest in rec(i + 1, nfresh + 1):
            yield [("y", nfresh, 1)] + rest
    yield from rec(0, 0)


def attach(t, labs, it=None):
    if it is None:
        it = iter(labs)
    if t == "L":
        return ("leaf", next(it))
    op, l, r = t
    return (op, attach(l, labs, it), attach(r, labs, it))


def ev(node, x, y):
    if node[0] == "leaf":
        kind, v, pol = node[1]
        val = (x >> v) & 1 if kind == "x" else y[v]
        return val if pol else 1 - val
    a, b = ev(node[1], x, y), ev(node[2], x, y)
    return a & b if node[0] == "&" else a ^ b


def leaves(node):
    return [node[1]] if node[0] == "leaf" else leaves(node[1]) + leaves(node[2])


def table(node, y):
    return tuple(ev(node, x, y) for x in range(1 << M))


def collapse(node, y):
    """returns ('const', c) or ('f', formula_eval_fn_table, r, k) for the collapsed formula under restriction y"""
    t = table(node, y)
    if len(set(t)) == 1:
        return ("const", t[0], None, None)
    if node[0] == "leaf":
        return ("f", t, 1, 0)
    A, B = collapse(node[1], y), collapse(node[2], y)
    op = node[0]
    if A[0] == "const" and B[0] == "const":
        raise RuntimeError("non-constant node with two constant children")
    if A[0] == "const" or B[0] == "const":
        c, F = (A, B) if A[0] == "const" else (B, A)
        if op == "&":
            if c[1] == 0:
                raise RuntimeError("maximality violated")
            return ("f", F[1], F[2], F[3])
        tbl = tuple(1 - v for v in F[1]) if c[1] == 1 else F[1]
        return ("f", tbl, F[2], F[3] + (1 if c[1] == 1 else 0))
    tbl = tuple((a & b) if op == "&" else (a ^ b) for a, b in zip(A[1], B[1]))
    return ("f", tbl, A[2] + B[2], A[3] + B[3])


def run():
    from experiments.spike299 import lk_table, sharp
    L, full = lk_table(M)
    viol1, viol2, n_phi, n_pairs = [], [], 0, 0
    for s in range(1, SMAX + 1):
        for sh in shapes(s):
            for g in gate_fill(sh):
                for labs in labelings(s):
                    phi = attach(g, labs)
                    ys = sorted({v for (k, v, p) in labs if k == "y"})
                    d = len(ys)
                    tabs = {table(phi, yy) for yy in itertools.product((0, 1), repeat=d)} if d else {table(phi, ())}
                    if len(tabs) != 1:
                        continue
                    f_tab = next(iter(tabs))
                    if len(set(f_tab)) == 1:
                        continue
                    f = sum(b << x for x, b in enumerate(f_tab))
                    n_phi += 1
                    pred = sharp(s, f, L)
                    if pred is None or d > pred:
                        viol2.append({"s": s, "f": f, "d": d, "pred": pred, "phi": str(phi)})
                    # admissible restrictions
                    choices = []
                    for v in ys:
                        pos = sum(1 for (k, vv, p) in labs if k == "y" and vv == v and p == 1)
                        neg = sum(1 for (k, vv, p) in labs if k == "y" and vv == v and p == 0)
                        choices.append([0] if neg < pos else [1] if pos < neg else [0, 1])
                    for vals in itertools.product(*choices) if choices else [()]:
                        n_pairs += 1
                        res = collapse(phi, vals)
                        assert res[0] == "f"
                        _, tbl, r, k = res
                        E = s - r
                        ok_i = tbl == f_tab
                        ok_ii = E >= d + k
                        ok_iii = E >= 2 * k
                        ok_iv = L[(min(k, 4), f)] is not None and r >= L[(min(k, 4), f)]
                        if not (ok_i and ok_ii and ok_iii and ok_iv):
                            viol1.append({"s": s, "f": f, "d": d, "k": k, "r": r, "E": E, "checks": [ok_i, ok_ii, ok_iii, ok_iv],
                                          "phi": str(phi), "rho": list(vals)})
        print("done s", s, "formulas", n_phi, "pairs", n_pairs, "viol", len(viol1), len(viol2), flush=True)
    out = {"formulas": n_phi, "pairs": n_pairs, "lemma_violations": viol1[:20], "n_lemma_violations": len(viol1),
           "thm10_violations": viol2[:20], "n_thm10_violations": len(viol2),
           "verdicts": {"H306.1": "BROKEN" if viol1 else "HELD", "H306.2": "BROKEN" if viol2 else "HELD"}}
    (ROOT / "experiments" / "results" / "spike306.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if "violations" not in k or k.startswith("n_")}, indent=1))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
