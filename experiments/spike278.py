"""Spike 278: Lang-Weil constant of And/Or formula counts at m = 3 (CF2), plus replications.

python -m experiments.spike278 run        compile experiments/c/spike278_formulas.c, count s = 1..7 (4 shards at s = 7)
python -m experiments.spike278 analyse    -> experiments/results/spike278.json
"""
from __future__ import annotations

import itertools
import json
import pathlib
import subprocess
import sys
import tempfile
from fractions import Fraction

import sympy as sp

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike278_raw"
OUT = ROOT / "experiments" / "results" / "spike278.json"
CSRC = ROOT / "experiments" / "c" / "spike278_formulas.c"
M = 3
SMAX = 7
u = sp.Symbol("u")


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike278_formulas"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(CSRC)], check=True)
    for s in range(1, SMAX + 1):
        f = RAW / f"s{s}.txt"
        if f.exists() and f.stat().st_size > 0:
            continue
        if s < 7:
            f.write_text(subprocess.run([str(exe), str(s)], check=True, capture_output=True, text=True).stdout)
        else:
            procs = [subprocess.Popen([str(exe), str(s), str(k), "4"], stdout=subprocess.PIPE, text=True)
                     for k in range(4)]
            outs = [p.communicate()[0] for p in procs]
            tot = {}
            for o in outs:
                for line in o.split("\n"):
                    if line.strip():
                        ss, ff, nf, c = map(int, line.split())
                        tot[(ff, nf)] = tot.get((ff, nf), 0) + c
            f.write_text("".join(f"{s} {ff} {nf} {c}\n" for (ff, nf), c in sorted(tot.items())))
        print("s", s, "done", flush=True)


def load():
    a = {}
    for s in range(1, SMAX + 1):
        for line in (RAW / f"s{s}.txt").read_text().split("\n"):
            if line.strip():
                ss, f, nf, c = map(int, line.split())
                a.setdefault(s, {}).setdefault(f, {})[nf] = c
    return a


def npn_orbit_ids():
    rows = 1 << M
    trans = []
    for perm in itertools.permutations(range(M)):
        for neg in range(rows):
            idx = [sum((((r >> perm[j]) & 1) ^ ((neg >> j) & 1)) << j for j in range(M)) for r in range(rows)]
            trans.append(idx)
    oid = {}
    for f in range(1 << rows):
        if f in oid:
            continue
        orb = set()
        for idx in trans:
            g = sum(((f >> idx[r]) & 1) << r for r in range(rows))
            orb.add(g)
            orb.add(g ^ ((1 << rows) - 1))
        for g in orb:
            oid[g] = f
    return oid


def poly(co):
    P = sp.Integer(0)
    for i, c in co.items():
        P += c * 2 ** i * sp.ff(u, i)
    return sp.Poly(sp.expand(P), u)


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
    a = load()
    oid = npn_orbit_ids()
    full = (1 << (1 << M)) - 1
    L, nmin = {}, {}
    for f in range(1 << (1 << M)):
        if f in (0, full):
            L[f] = 0
            nmin[f] = sum(a.get(2, {}).get(f, {}).values())
            continue
        ss = [s for s in a if a[s].get(f, {}).get(0, 0) > 0]
        if ss:
            L[f] = min(ss)
            nmin[f] = a[L[f]][f][0]
    rows, h2_fail, h2_n, pos_fail, pos_n, lc_fail, lc_n = [], [], 0, [], 0, [], 0
    groups = {}
    for s in sorted(a):
        for f, co in a[s].items():
            P = poly(co)
            deg = P.degree()
            mono = list(reversed(P.all_coeffs()))
            nz = [c for c in mono if c != 0]
            rows.append({"s": s, "f": f, "L": L.get(f), "orbit": oid[f], "falling": {str(k): v for k, v in co.items()},
                         "poly_u": str(P.as_expr()), "deg_u": deg})
            if f in L and L[f] + 2 <= s:
                h2_n += 1
                if deg != s - 1 - L[f]:
                    h2_fail.append((s, f, deg, s - 1 - L[f]))
                groups.setdefault((L[f], s), {})[f] = (Fraction(int(P.LC()), nmin[f]), oid[f])
            if len(nz) >= 2:
                pos_n += 1
                if any(c < 0 for c in mono):
                    pos_fail.append((s, f))
            if len(nz) >= 3:
                lc_n += 1
                if not logconcave(mono):
                    lc_fail.append((s, f))
    scored, bad, single = {}, {}, {}
    for (Lv, s), g in groups.items():
        orbits = {o for _, o in g.values()}
        key = f"L{Lv}_s{s}"
        ratios = {}
        for f, (r, o) in g.items():
            ratios.setdefault(o, set()).add(r)
        summary = {str(o): sorted(str(x) for x in rs) for o, rs in ratios.items()}
        if len(orbits) >= 2:
            scored[key] = summary
            if len({r for r, _ in g.values()}) > 1:
                bad[key] = summary
        else:
            single[key] = summary
    v1 = "HELD" if scored and not bad else ("BROKEN" if bad else "NO VERDICT")
    v2 = "HELD" if not h2_fail else "BROKEN"
    v3 = "HELD" if not pos_fail else "BROKEN"
    fr = len(lc_fail) / lc_n if lc_n else None
    v4 = "HELD" if lc_n and not lc_fail else ("BROKEN" if fr is not None and fr >= 0.05 else "NEITHER")
    out = {"L": {str(k): v for k, v in L.items()}, "nmin": {str(k): v for k, v in nmin.items()},
           "H278_1": {"scored_groups": scored, "bad_groups": bad, "single_orbit_groups": single},
           "H278_2": {"tested": h2_n, "failures": h2_fail},
           "H278_3": {"tested": pos_n, "negative": pos_fail},
           "H278_4": {"tested": lc_n, "fail": lc_fail, "frac_fail": fr},
           "rows": rows,
           "verdicts": {"H278.1": v1, "H278.2": v2, "H278.3": v3, "H278.4": v4}}
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({"scored_groups": len(scored), "bad_groups": bad, "H278_2": out["H278_2"]["tested"],
                      "h2_fail": h2_fail[:5], "pos_fail": pos_fail[:5], "lc": (lc_n, len(lc_fail)),
                      "verdicts": out["verdicts"]}, indent=1, default=str))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
