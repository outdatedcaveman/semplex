"""Spike 321: the slack-region theorem (Theorem 15) as a counting algorithm, tested on unseen direct counts.

N_u(f) = sum over relevant configurations c of Phi_{A(c)}(u), where A(c) is the slack region (set of threshold
shifts under which c still computes f) and Phi_A(u) counts u-tuples of inert vectors whose subset sums all lie in A.
Works for [2,1] grid networks and non-threshold f (both units needed); time independent of 2^u.

python -m experiments.spike321 predict   -> experiments/results/spike321_pred.json   (theory side, committed first)
python -m experiments.spike321 run       -> experiments/results/spike321_raw/W4_u{u}.txt (direct counts, frozen counter)
python -m experiments.spike321 analyse   -> experiments/results/spike321.json
"""
from __future__ import annotations

import itertools
import json
import pathlib
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"
RAW = RES / "spike321_raw"
FS = [6, 22, 24, 25, 27, 30, 60]
M = 3


def trajectories(m, W):
    R = 2 * m * W + 2
    out = Counter()
    for a in itertools.product(range(-W, W + 1), repeat=m):
        vals = [sum(a[j] for j in range(m) if x >> j & 1) for x in range(1 << m)]
        for t in range(min(vals) + 1, max(vals) + 1):
            out[tuple(sum(1 << x for x in range(1 << m) if vals[x] + s >= t) for s in range(-R, R + 1))] += 1
    return out, R


def regions(m, W, f):
    """Multiset of slack regions A(c) (as frozensets of shifts) over relevant configurations computing f."""
    tr, R = trajectories(m, W)
    full = (1 << (1 << m)) - 1
    regs = Counter()
    for typ, na, nb in itertools.product((0, 1), repeat=3):
        comb = (lambda x, y: x & y) if typ == 0 else (lambda x, y: x | y)
        for ta, ca in tr.items():
            la = [T ^ (full if na else 0) for T in ta]
            for tb, cb in tr.items():
                lb = [T ^ (full if nb else 0) for T in tb]
                if comb(la[R], lb[R]) != f:
                    continue
                A = frozenset((sa - R, sb - R) for sa in range(2 * R + 1) for sb in range(2 * R + 1) if comb(la[sa], lb[sb]) == f)
                regs[A] += ca * cb
    return regs


def phi(A, W, U, nonzero=False):
    vs = [(i, j) for i in range(-W, W + 1) for j in range(-W, W + 1) if not (nonzero and i == 0 and j == 0)]
    st = {frozenset([(0, 0)]): 1}
    res = [1]
    for _ in range(U):
        nxt = defaultdict(int)
        for S, c in st.items():
            for v in vs:
                add = [(s[0] + v[0], s[1] + v[1]) for s in S]
                if all(p in A for p in add):
                    nxt[S.union(add)] += c
        st = nxt
        res.append(sum(st.values()))
        if not st:
            res += [0] * (U - len(res) + 1)
            break
    return res


def count(m, W, f, U):
    regs = regions(m, W, f)
    tot = [0] * (U + 1)
    for A, c in regs.items():
        for u, x in enumerate(phi(A, W, U)):
            tot[u] += c * x
    return tot


def capacity(m, W, f, kmax=12):
    """F_k (full-support counts) for k = 0..kmax and the capacity kappa = max k with F_k > 0."""
    regs = regions(m, W, f)
    F = [0] * (kmax + 1)
    for A, c in regs.items():
        for k, x in enumerate(phi(A, W, kmax, nonzero=True)):
            F[k] += c * x
    return F, max(k for k in range(kmax + 1) if F[k] > 0)


def predict():
    out = {"W4_counts": {f: count(M, 4, f, 3) for f in FS}}
    out["capacity"] = {}
    for W in (2, 3):
        out["capacity"][W] = {f: capacity(M, W, f, 4 * W) for f in FS}
    (RES / "spike321_pred.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike321_pair"
    subprocess.run(["gcc", "-O3", "-o", str(exe), str(ROOT / "experiments" / "c" / "spike316_pair.c")], check=True)
    for u in range(4):
        p = RAW / f"W4_u{u}.txt"
        if not (p.exists() and p.stat().st_size > 0):
            p.write_text(subprocess.run([str(exe), str(M), str(u), "4"] + [str(f) for f in FS],
                                        check=True, capture_output=True, text=True).stdout)
            print("done", u, flush=True)


def analyse():
    pred = json.loads((RES / "spike321_pred.json").read_text())
    direct = {}
    for u in range(4):
        for line in (RAW / f"W4_u{u}.txt").read_text().split("\n"):
            if line.strip():
                _, _, f, c = line.split()
                direct.setdefault(f, [0] * 4)[u] = int(c)
    mism = [(f, u) for f in map(str, FS) for u in range(4) if direct[f][u] != pred["W4_counts"][f][u]]
    v1 = "HELD" if not mism else "BROKEN"
    kap = {W: {f: v[1] for f, v in pred["capacity"][str(W)].items()} for W in (2, 3)}
    ok2 = all(k == 2 * (W - 1) for W in (2, 3) for k in kap[W].values())
    bad2 = sum(k != 2 * (W - 1) for W in (2, 3) for k in kap[W].values())
    v2 = "HELD" if ok2 else "BROKEN" if bad2 >= 3 else "NEITHER"
    out = {"direct_W4": direct, "mismatch": mism, "kappa": kap, "verdicts": {"H321.1": v1, "H321.2": v2}}
    (RES / "spike321.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"predict": predict, "run": run, "analyse": analyse}[sys.argv[1]]()
