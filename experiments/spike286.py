"""Spike 286: And/Xor formula counts: positivity and log-concavity (OC1 kill test).

python -m experiments.spike286 run        compile experiments/c/spike286_xor.c, count s = 1..7
python -m experiments.spike286 analyse    -> experiments/results/spike286.json
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

import sympy as sp

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike286_raw"
OUT = ROOT / "experiments" / "results" / "spike286.json"
CSRC = ROOT / "experiments" / "c" / "spike286_xor.c"
SMAX = 7
u = sp.Symbol("u")


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike286_xor"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(CSRC)], check=True)
    for s in range(1, SMAX + 1):
        f = RAW / f"s{s}.txt"
        if not (f.exists() and f.stat().st_size > 0):
            f.write_text(subprocess.run([str(exe), str(s)], check=True, capture_output=True, text=True).stdout)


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
    a = {}
    for s in range(1, SMAX + 1):
        for line in (RAW / f"s{s}.txt").read_text().split("\n"):
            if line.strip():
                ss, f, nf, c = map(int, line.split())
                a.setdefault(s, {}).setdefault(f, {})[nf] = c
    Lx = {}
    for f in range(16):
        ss = [s for s in a if a[s].get(f, {}).get(0, 0) > 0]
        Lx[f] = min(ss) if ss else None
    rows, neg, pos_n, lcf, lc_n, degs = [], [], 0, [], 0, []
    for s in sorted(a):
        for f, co in a[s].items():
            P = sp.Poly(sp.expand(sum(c * 2 ** i * sp.ff(u, i) for i, c in co.items())), u)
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
            if Lx[f] is not None:
                degs.append((s, f, P.degree(), s - 1 - Lx[f]))
            rows.append({"s": s, "f": f, "poly_u": str(P.as_expr()), "deg_u": P.degree(), "L_xor": Lx[f]})
    fr = len(lcf) / lc_n if lc_n else None
    v1 = "HELD" if not neg else "BROKEN"
    v2 = "HELD" if lc_n and not lcf else ("BROKEN" if fr is not None and fr >= 0.05 else "NEITHER")
    deg_match = sum(1 for s, f, d, p in degs if s >= p + 1 + 2 - 1 and d == p)
    out = {"L_xor": Lx, "rows": rows, "H286_1": {"tested": pos_n, "negative": neg},
           "H286_2": {"tested": lc_n, "fail": lcf, "frac_fail": fr},
           "degree_vs_s_minus_1_minus_L": [list(x) for x in degs],
           "verdicts": {"H286.1": v1, "H286.2": v2}}
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({"L_xor": Lx, "H286_1": out["H286_1"], "H286_2": {"tested": lc_n, "n_fail": len(lcf), "frac": fr},
                      "verdicts": out["verdicts"]}, indent=1, default=str))
    print("degree check (s, f, deg, s-1-L):", [x for x in degs if x[0] == 7])


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
