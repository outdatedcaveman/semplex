"""Spike 288: negation gadgets and the codimension law in the AND/XOR basis at m = 3.

python -m experiments.spike288 run        compile experiments/c/spike288_xor3.c and count s = 1..7 (4 shards at 7)
python -m experiments.spike288 analyse    -> experiments/results/spike288.json
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

import sympy as sp

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike288_raw"
OUT = ROOT / "experiments" / "results" / "spike288.json"
CSRC = ROOT / "experiments" / "c" / "spike288_xor3.c"
M, SMAX = 3, 7
u = sp.Symbol("u")


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike288_xor3"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(CSRC)], check=True)
    for s in range(1, SMAX + 1):
        f = RAW / f"s{s}.txt"
        if f.exists() and f.stat().st_size > 0:
            continue
        if s < SMAX:
            f.write_text(subprocess.run([str(exe), str(s)], check=True, capture_output=True, text=True).stdout)
        else:
            procs = [subprocess.Popen([str(exe), str(s), str(k), "4"], stdout=subprocess.PIPE, text=True) for k in range(4)]
            tot = {}
            for p in procs:
                for line in p.communicate()[0].split("\n"):
                    if line.strip():
                        ss, ff, nf, c = map(int, line.split())
                        tot[(ff, nf)] = tot.get((ff, nf), 0) + c
            f.write_text("".join(f"{s} {ff} {nf} {c}\n" for (ff, nf), c in sorted(tot.items())))


def complexities(rmax=9):
    rows = 1 << M
    full = (1 << rows) - 1
    lit = set()
    for v in range(M):
        tt = sum(1 << x for x in range(rows) if (x >> v) & 1)
        lit |= {tt, full ^ tt}
    out = {}
    for negfree in (False, True):
        S = {1: set(lit)}
        L = {f: 1 for f in lit}
        for r in range(2, rmax + 1):
            cur = set()
            for a in range(1, r):
                for g in S[a]:
                    for h in S[r - a]:
                        cur.add(g & h)
                        cur.add(g ^ h)
            if negfree:
                cur |= {full ^ x for x in cur}
            S[r] = cur
            for f in cur:
                L.setdefault(f, r)
        out[negfree] = L
    return out[False], out[True]


def logconcave(seq):
    seq = [abs(int(x)) for x in seq]
    while seq and seq[0] == 0:
        seq.pop(0)
    while seq and seq[-1] == 0:
        seq.pop()
    if any(x == 0 for x in seq):
        return False
    return all(seq[i] ** 2 >= seq[i - 1] * seq[i + 1] for i in range(1, len(seq) - 1))


def analyse():
    Lx, Ln = complexities()
    full = (1 << (1 << M)) - 1
    a = {}
    for s in range(1, SMAX + 1):
        for line in (RAW / f"s{s}.txt").read_text().split("\n"):
            if line.strip():
                ss, f, nf, c = map(int, line.split())
                a.setdefault(s, {}).setdefault(f, {})[nf] = c
    # cross-check L_xor against counts
    Lcount = {}
    for f in range(256):
        ss = [s for s in a if a[s].get(f, {}).get(0, 0) > 0]
        if ss:
            Lcount[f] = min(ss)
    mism = [f for f in Lcount if f not in (0, full) and Lx.get(f) != Lcount[f]]
    deg = {}
    rows, neg, pos_n, lcf, lc_n = [], [], 0, [], 0
    for s in sorted(a):
        for f, co in a[s].items():
            P = sp.Poly(sp.expand(sum(c * 2 ** i * sp.ff(u, i) for i, c in co.items())), u)
            deg[(s, f)] = P.degree()
            mono = list(reversed(P.all_coeffs()))
            nz = [c for c in mono if c != 0]
            if len(nz) >= 2:
                pos_n += 1
                if any(c < 0 for c in mono):
                    neg.append((s, f))
            if len(nz) >= 3:
                lc_n += 1
                if not logconcave(mono):
                    lcf.append((s, f))
            rows.append({"s": s, "f": f, "poly_u": str(P.as_expr()), "deg_u": P.degree()})
    gadget = [f for f in range(256) if f not in (0, full) and Lx.get(f) == 5 and Ln.get(f) == 3]
    h1 = {f: deg.get((7, f)) for f in gadget}
    n_viol = sum(1 for d in h1.values() if d is not None and d >= 2)
    n_obey = sum(1 for d in h1.values() if d == 1)
    v1 = "HELD" if n_viol == len(gadget) == 8 else ("BROKEN" if n_obey >= 4 else "NEITHER")
    cheap_pairs, cheap_fail = 0, []
    for f in range(256):
        if f in (0, full) or f not in Lx or f not in Ln or Lx[f] - Ln[f] > 1:
            continue
        for s in range(Lx[f] + 2, SMAX + 1):
            cheap_pairs += 1
            if deg.get((s, f)) != s - 1 - Lx[f]:
                cheap_fail.append((s, f, deg.get((s, f)), s - 1 - Lx[f]))
    fr2 = len(cheap_fail) / cheap_pairs if cheap_pairs else None
    v2 = "HELD" if cheap_pairs and not cheap_fail else ("BROKEN" if fr2 is not None and fr2 >= 0.05 else "NEITHER")
    frlc = len(lcf) / lc_n if lc_n else None
    v3 = "BROKEN" if (neg or (frlc is not None and frlc >= 0.05)) else ("HELD" if not lcf else "NEITHER")
    out = {"L_xor": {str(k): v for k, v in Lx.items()}, "L_neg": {str(k): v for k, v in Ln.items()},
           "L_xor_vs_counts_mismatch": mism, "gadget_functions": gadget, "gadget_deg_s7": {str(k): v for k, v in h1.items()},
           "cheap_pairs": cheap_pairs, "cheap_fail": cheap_fail,
           "positivity": {"tested": pos_n, "negative": neg}, "logconcave": {"tested": lc_n, "fail": lcf},
           "rows": rows, "verdicts": {"H288.1": v1, "H288.2": v2, "H288.3": v3}}
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ("L_xor_vs_counts_mismatch", "gadget_functions", "gadget_deg_s7", "cheap_pairs",
                                          "verdicts")}, indent=1, default=str))
    print("cheap failures:", cheap_fail[:10], "positivity neg:", neg[:5], "lc fail:", len(lcf), "of", lc_n)


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
