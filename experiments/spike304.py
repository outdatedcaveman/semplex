"""Spike 304: Theorem 10 at m = 2, s = 8 (theory-first).

python -m experiments.spike304 run      -> experiments/results/spike304_raw/s{s}.txt
python -m experiments.spike304 analyse  -> experiments/results/spike304.json
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike304_raw"
CSRC = ROOT / "experiments" / "c" / "spike304_xor2.c"
SMAX = 8


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike304_xor2"
    subprocess.run(["gcc", "-O3", "-march=native", "-o", str(exe), str(CSRC)], check=True)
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
        print("done s", s, flush=True)


def read(path):
    d = {}
    for line in path.read_text().split("\n"):
        if line.strip():
            s, f, nf, c = map(int, line.split())
            if c:
                d[(s, f, nf)] = c
    return d


def analyse():
    from experiments.spike299 import lk_table, sharp
    L, full = lk_table(2)
    mism0 = []
    for s in range(1, SMAX):
        a = read(RAW / f"s{s}.txt")
        b = read(ROOT / "experiments" / "results" / "spike286_raw" / f"s{s}.txt")
        if a != b:
            mism0.append(s)
    d8 = read(RAW / f"s{SMAX}.txt")
    rows, mism1 = [], []
    for f in range(16):
        if f in (0, full):
            continue
        nfs = [nf for (s, ff, nf) in d8 if ff == f]
        deg = max(nfs) if nfs else None
        pred = sharp(SMAX, f, L)
        rows.append({"f": f, "deg": deg, "pred": pred})
        if deg != pred:
            mism1.append((f, deg, pred))
    out = {"s_le_7_mismatch": mism0, "rows_s8": rows, "s8_mismatch": mism1,
           "verdicts": {"H304.0": "HELD" if not mism0 else "BROKEN", "H304.1": "HELD" if not mism1 else "BROKEN"}}
    (ROOT / "experiments" / "results" / "spike304.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
