"""Spike 327: exact exponential-polynomial law for [2,1] grid counts (m = 2, W = 1).

python -m experiments.spike327 run      -> experiments/results/spike327_raw.json   (slackfree2 counts u = 6..10)
python -m experiments.spike327 analyse  -> experiments/results/spike327.json
"""
from __future__ import annotations

import json
import pathlib
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"
FS = list(range(16))


def run():
    sys.path.insert(0, str(ROOT / "experiments"))
    from slackfree2 import count_all
    raw = RES / "spike327_raw.json"
    data = json.loads(raw.read_text()) if raw.exists() else {}
    for u in range(6, 11):
        if str(u) in data:
            continue
        data[str(u)] = {str(k): v for k, v in count_all(2, 1, u, FS).items()}
        raw.write_text(json.dumps(data, indent=1))
        print("done", u, flush=True)


def frozen(u):
    d = {}
    for l in (RES / f"spike290_raw/m2_u{u}.txt").read_text().split("\n"):
        if l.strip():
            _, _, f, c = l.split(); d[int(f)] = int(c)
    return d


def solve(A, y):
    n = len(A); M = [[Fraction(v) for v in row] + [Fraction(t)] for row, t in zip(A, y)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                fac = M[r][c] / M[c][c]; M[r] = [a - fac * b for a, b in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def analyse():
    pred = json.loads((RES / "spike327_pred.json").read_text())
    raw = json.loads((RES / "spike327_raw.json").read_text())
    N = {f: [frozen(u).get(f, 0) for u in range(6)] + [raw[str(u)][str(f)] for u in range(6, 11)] for f in FS}
    bad1 = [(f, u) for f in map(int, pred) for u in range(6, 11) if N[f][u] != pred[str(f)]["N"][u]]
    v1 = "HELD" if not bad1 else "BROKEN"
    bad2, fits = [], {}
    for f in (0, 15):
        basis = lambda u: [9 ** u * u ** k for k in range(3)] + [3 ** u * u ** k for k in range(3)] + [u ** k for k in range(3)]
        coef = solve([basis(u) for u in range(9)], N[f][:9])
        fits[f] = [str(c) for c in coef]
        for u in (9, 10):
            if sum(c * b for c, b in zip(coef, basis(u))) != N[f][u]:
                bad2.append((f, u))
    v2 = "HELD" if not bad2 else "BROKEN"
    bad3 = [(f, u) for f in (6, 9) for u in range(6, 11) if N[f][u] != 16]
    v3 = "HELD" if not bad3 else "BROKEN"
    out = {"N": N, "const_fit": fits, "mismatch1": bad1, "mismatch2": bad2, "mismatch3": bad3,
           "verdicts": {"H327.1": v1, "H327.2": v2, "H327.3": v3}}
    (RES / "spike327.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "N"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
