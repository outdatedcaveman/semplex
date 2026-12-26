"""Spike 274: exact And/Or formula counts as point counts (CF1, CF2, CF9).

python -m experiments.spike274 run [smax]   compile experiments/c/spike274_formulas.c, count s = 1..smax
                                            (raw counts cached in experiments/results/spike274_raw/)
python -m experiments.spike274 analyse      -> experiments/results/spike274.json
See experiments/SPIKE_274_REPORT.md.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
from fractions import Fraction

import sympy as sp

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike274_raw"
OUT = ROOT / "experiments" / "results" / "spike274.json"
CSRC = ROOT / "experiments" / "c" / "spike274_formulas.c"
SMAX = 7
u = sp.Symbol("u")


def run(smax=SMAX):
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike274_formulas"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(CSRC)], check=True)
    for s in range(1, smax + 1):
        f = RAW / f"s{s}.txt"
        if f.exists() and f.stat().st_size > 0:
            continue
        out = subprocess.run([str(exe), str(s)], check=True, capture_output=True, text=True)
        f.write_text(out.stdout)
        print("s", s, "done", flush=True)


def load():
    a = {}
    for s in range(1, SMAX + 1):
        for line in (RAW / f"s{s}.txt").read_text().split("\n"):
            if not line.strip():
                continue
            ss, f, nf, c = map(int, line.split())
            a.setdefault(s, {}).setdefault(f, {})[nf] = c
    return a


def poly(coeffs):
    """coeffs: {i: a_i}; P(u) = sum a_i 2^i (u)_i."""
    P = sp.Integer(0)
    for i, c in coeffs.items():
        P += c * 2 ** i * sp.ff(u, i)
    return sp.Poly(sp.expand(P), u)


def logconcave(seq):
    seq = [abs(int(x)) for x in seq]
    # strip leading/trailing zeros, require no internal zeros
    while seq and seq[0] == 0:
        seq.pop(0)
    while seq and seq[-1] == 0:
        seq.pop()
    if any(x == 0 for x in seq):
        return False
    return all(seq[i] ** 2 >= seq[i - 1] * seq[i + 1] for i in range(1, len(seq) - 1))


def analyse():
    a = load()
    consts = (0, 15)
    L = {}
    nmin = {}
    for f in range(16):
        if f in consts:
            L[f] = 0
            nmin[f] = sum(a.get(2, {}).get(f, {}).values())   # canonical count at the smallest size (pre-declared)
            continue
        s0 = min(s for s in a if a[s].get(f, {}).get(0, 0) > 0)
        L[f] = s0
        nmin[f] = a[s0][f][0]
    rows = []
    h1_fail, h1_n = [], 0
    groups = {}
    pos_fail, pos_n = [], 0
    lc_fail, lc_n = [], 0
    lcff_fail, lcff_n = 0, 0
    posq_fail, posq_n = 0, 0
    for s in sorted(a):
        for f in range(16):
            co = a[s].get(f)
            if not co:
                continue
            P = poly(co)
            deg = P.degree()
            mono = list(reversed(P.all_coeffs()))          # c_0 .. c_deg
            nz = [c for c in mono if c != 0]
            lead = P.LC()
            row = {"s": s, "f": f, "L": L[f], "falling": {str(k): v for k, v in co.items()},
                   "poly_u": str(P.as_expr()), "deg_u": deg}
            if L[f] + 2 <= s:
                h1_n += 1
                if deg != s - 1 - L[f]:
                    h1_fail.append((s, f, deg, s - 1 - L[f]))
                groups.setdefault((L[f], s), {})[f] = Fraction(int(lead), nmin[f])
            if len(nz) >= 2:
                pos_n += 1
                if any(c < 0 for c in mono):
                    pos_fail.append((s, f))
                Pq = sp.Poly(sp.expand(P.as_expr().subs(u, sp.Symbol("q") - 2)), sp.Symbol("q"))
                posq_n += 1
                if any(c < 0 for c in Pq.all_coeffs()):
                    posq_fail += 1
            if len(nz) >= 3:
                lc_n += 1
                if not logconcave(mono):
                    lc_fail.append((s, f))
            ff = [co.get(i, 0) * 2 ** i for i in range(max(co) + 1)]
            if sum(1 for x in ff if x) >= 3:
                lcff_n += 1
                if not logconcave(ff):
                    lcff_fail += 1
            rows.append(row)
    h2_bad = {f"L{k[0]}_s{k[1]}": {str(f): str(r) for f, r in g.items()}
              for k, g in groups.items() if len(g) >= 2 and len(set(g.values())) > 1}
    h2_tested = sum(1 for g in groups.values() if len(g) >= 2)
    v1 = "HELD" if not h1_fail else "BROKEN"
    v2 = "HELD" if not h2_bad else "BROKEN"
    v3 = "HELD" if not pos_fail else "BROKEN"
    frac_lc = len(lc_fail) / lc_n if lc_n else None
    v4 = "HELD" if lc_n and not lc_fail else ("BROKEN" if frac_lc is not None and frac_lc >= 0.05 else "NEITHER")
    out = {"smax": SMAX, "L": L, "nmin": nmin, "rows": rows,
           "H274_1": {"tested": h1_n, "failures": h1_fail},
           "H274_2": {"groups_tested": h2_tested, "bad_groups": h2_bad,
                      "ratios": {f"L{k[0]}_s{k[1]}": {str(f): str(r) for f, r in g.items()} for k, g in groups.items()}},
           "H274_3": {"tested": pos_n, "negative": pos_fail},
           "H274_4": {"tested": lc_n, "fail": lc_fail, "frac_fail": frac_lc},
           "secondary": {"falling_logconcave_fail": lcff_fail, "falling_tested": lcff_n,
                         "q_basis_negative": posq_fail, "q_basis_tested": posq_n},
           "verdicts": {"H274.1": v1, "H274.2": v2, "H274.3": v3, "H274.4": v4}}
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ("L", "nmin", "H274_1", "H274_3", "H274_4", "secondary", "verdicts")},
                     indent=1, default=str))
    print("H274.2 groups tested", h2_tested, "bad", len(h2_bad))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else SMAX)
    else:
        analyse()
