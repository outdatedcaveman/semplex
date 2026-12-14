"""Exact bitset compilation for the tagged two-gate slice, with minor witnesses."""
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
from experiments.spike121304 import dictionary

ROOT = Path(__file__).resolve().parent / "results"
FULL = (1 << 32) - 1


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def index(gates):
    columns = [0] * 32
    for j, gate in enumerate(gates):
        for b in bits(gate):
            columns[b] |= 1 << j
    return columns


def compile_slice(target, gates, weights, cols):
    # OR is AND in complemented coordinates, keeping the original gate indices.
    allowed = (1 << len(gates)) - 1
    for b in bits(target):
        allowed &= cols[b]
    groups = defaultdict(list)
    for i in bits(allowed):
        row = allowed & ~(1 << i)
        for b in bits(gates[i] ^ target):
            row &= ~cols[b]
            if not row:
                break
        if row:
            groups[row].append(i)
    basis, ri, ci = {}, [], []
    count = mass = 0
    for row, members in groups.items():
        count += len(members) * row.bit_count()
        mass += sum(weights[i] for i in members) * sum(weights[j] for j in bits(row))
        v = row
        while v:
            c = v.bit_length() - 1
            if c not in basis:
                basis[c] = v
                ri.append(members[0])
                ci.append(c)
                break
            v ^= basis[c]
    assert count % 2 == mass % 2 == 0
    return dict(E=count, D=len(groups), L=len(basis), ordered_mass=mass, rows=ri, cols=ci)


def replay(t, op, gates, proof):
    # Rebuild only the proposed minor from truth tables. Column elimination
    # uses the opposite orientation from discovery.
    rows, cols = proof["rows"], proof["cols"]
    r = proof["L"]
    assert len(set(rows)) == len(set(cols)) == len(rows) == len(cols) == r
    vectors = [sum(1 << k for k, i in enumerate(rows)
                   if i != j and op(gates[i], gates[j]) == t) for j in cols]
    for k in range(r):
        bit = 1 << k
        j = next(j for j in range(k, r) if vectors[j] & bit)
        vectors[j], vectors[k] = vectors[k], vectors[j]
        for j in range(k+1, r):
            if vectors[j] & bit:
                vectors[j] ^= vectors[k]


def analyse():
    gates, tickets = (a.tolist() for a in dictionary())
    assert len(set(gates)) == len(gates) == 6986 and min(tickets) > 0
    dual = [FULL ^ g for g in gates]
    indices = index(gates), index(dual)
    tasks = json.loads((ROOT / "spike121304_predictions.json").read_bytes())["tasks"]
    result = []
    for task in tasks:
        for h in (0, 1):
            t = task["table"] + h
            a = compile_slice(t, gates, tickets, indices[0])
            b = compile_slice(FULL ^ t, dual, tickets, indices[1])
            replay(t, int.__and__, gates, a)
            replay(t, int.__or__, gates, b)
            ok = int((a["E"] + b["E"]) // 2 == task["count"][h])
            ok += int((a["ordered_mass"] + b["ordered_mass"]) // 2 == task["mass"][h])
            result.append(dict(target=t, AND=a, OR=b, checks=ok,
                               **{key: a[key]+b[key] for key in ("E", "D", "L")}))
    assert len(set(x["target"] for x in result)) == len(result) == 192
    E, D, L, ok = (sum(x[key] for x in result) for key in ("E", "D", "L", "checks"))
    maximum = max(x["L"] for x in result)
    ds = sorted(x["D"] for x in result)
    scores = [ok, float(Fraction(E,D)), float(Fraction(L,D)), maximum]
    flags = [(ok == 384, ok != 384), (E >= 4*D, E <= D),
             (5*L >= 4*D, 2*L < D), (maximum >= 32, maximum < 8)]
    summary = dict(E=E, D=D, L=L, D_min_median_max=[ds[0], (ds[95]+ds[96])/2, ds[-1]],
                   scores=scores, verdicts=["HELD" if h else "BROKEN" if b else "NEITHER"
                                          for h, b in flags])
    return dict(**summary, certificates=result)


if __name__ == "__main__":
    report = analyse()
    data = (json.dumps(report, separators=(",", ":")) + "\n").encode()
    output = ROOT / "spike121401.json"
    if output.exists():
        assert output.read_bytes() == data
    else:
        with output.open("xb") as f:
            f.write(data)
    print({k: v for k, v in report.items() if k != "certificates"})
