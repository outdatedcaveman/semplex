"""Spike 316: slack-budget (no-compensation) law at m = 3; compensation classes.

python -m experiments.spike316 run      -> experiments/results/spike316_raw/W{W}_u{u}.txt
python -m experiments.spike316 analyse  -> experiments/results/spike316.json
"""
from __future__ import annotations

import itertools
import json
import pathlib
import subprocess
import sys
import tempfile
from math import comb

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike316_raw"
CSRC = ROOT / "experiments" / "c" / "spike316_pair.c"
FS = [6, 22, 24, 25, 27, 30, 60]
CELLS = [(2, 4)] + [(3, u) for u in range(5)]
QUAD = {6: 10592, 22: 1904, 24: 2336, 25: 2288, 27: 4896, 30: 272, 60: 3600}


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike316_pair"
    subprocess.run(["gcc", "-O3", "-o", str(exe), str(CSRC)], check=True)
    for W, u in CELLS:
        f = RAW / f"W{W}_u{u}.txt"
        if not (f.exists() and f.stat().st_size > 0):
            f.write_text(subprocess.run([str(exe), "3", str(u), str(W)] + [str(x) for x in FS],
                                        check=True, capture_output=True, text=True).stdout)
            print("done", W, u, flush=True)


def C(p, n, u):
    return sum(comb(u, i) * comb(u - i, j) * comb(p, i) * comb(n, j) for i in range(u + 1) for j in range(u + 1 - i))


def pred(m, W, f, u):
    sg = {}
    for a in itertools.product(range(-W, W + 1), repeat=m):
        vals = [sum(a[j] for j in range(m) if x >> j & 1) for x in range(1 << m)]
        for t in range(min(vals) + 1, max(vals) + 1):
            T = sum(1 << x for x in range(1 << m) if vals[x] >= t)
            sg.setdefault(T, []).append((t - 1 - max(v for v in vals if v < t), min(v for v in vals if v >= t) - t))
    full = (1 << (1 << m)) - 1
    s = {T: sum(C(p, n, u) for p, n in L) for T, L in sg.items()}
    tot = 0
    for typ, na, nb in itertools.product((0, 1), repeat=3):
        for Ta in s:
            la = Ta ^ (full if na else 0)
            for Tb in s:
                lb = Tb ^ (full if nb else 0)
                if ((la & lb) if typ == 0 else (la | lb)) == f:
                    tot += s[Ta] * s[Tb]
    return tot


def read(W, u):
    out = {}
    for line in (RAW / f"W{W}_u{u}.txt").read_text().split("\n"):
        if line.strip():
            _, _, f, c = line.split()
            out[int(f)] = int(c)
    return out


def analyse():
    n24 = read(2, 4)
    bad1 = [f for f in FS if n24[f] != QUAD[f]]
    v1 = "HELD" if not bad1 else "BROKEN" if len(bad1) >= 2 else "NEITHER"
    w3 = {u: read(3, u) for u in range(5)}
    pr = {f: [pred(3, 3, f, u) for u in range(5)] for f in FS}
    bad2 = [(f, u) for f in (22, 24, 25, 30, 60) for u in range(5) if w3[u][f] != pr[f][u]]
    v2 = "HELD" if not bad2 else "BROKEN" if len(bad2) >= 3 else "NEITHER"
    ok3 = all(w3[0][f] == pr[f][0] and all(w3[u][f] > pr[f][u] for u in range(1, 5)) for f in (6, 27))
    bad3 = any(w3[u][f] <= pr[f][u] for f in (6, 27) for u in range(1, 5))
    v3 = "HELD" if ok3 else "BROKEN" if bad3 else "NEITHER"
    out = {"W2_u4": n24, "W2_u4_pred": QUAD, "W3": {f: [w3[u][f] for u in range(5)] for f in FS}, "W3_pred": pr,
           "W3_excess": {f: [w3[u][f] - pr[f][u] for u in range(5)] for f in FS},
           "mismatch_H1": bad1, "mismatch_H2": bad2, "verdicts": {"H316.1": v1, "H316.2": v2, "H316.3": v3}}
    (ROOT / "experiments" / "results" / "spike316.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run()
    else:
        analyse()
