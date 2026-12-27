"""Spike 312: XOR count ratios at weight resolution W = 3 (frozen Spike 291 counter).

python -m experiments.spike312 run [UMAX]  -> experiments/results/spike312_raw/W3_u{u}.txt
python -m experiments.spike312 analyse     -> experiments/results/spike312.json
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "experiments" / "results" / "spike312_raw"
CSRC = ROOT / "experiments" / "c" / "spike291_thresh.c"
F = 6  # XOR on 2 inputs


def run(umax=3):
    RAW.mkdir(parents=True, exist_ok=True)
    exe = pathlib.Path(tempfile.gettempdir()) / "spike312_thresh"
    subprocess.run(["gcc", "-O3", "-o", str(exe), str(CSRC)], check=True)
    for u in range(umax + 1):
        f = RAW / f"W3_u{u}.txt"
        if not (f.exists() and f.stat().st_size > 0):
            f.write_text(subprocess.run([str(exe), "2", str(u), "3"], check=True, capture_output=True, text=True).stdout)
            print("done u", u, flush=True)


def count(path):
    for line in path.read_text().split("\n"):
        if line.strip():
            m, u, f, c = line.split()
            if int(f) == F:
                return int(c)
    return 0


def analyse():
    src = {1: ROOT / "experiments/results/spike290_raw/m2_u{u}.txt", 2: ROOT / "experiments/results/spike291_raw/B_u{u}.txt",
           3: RAW / "W3_u{u}.txt"}
    N = {W: {u: count(pathlib.Path(str(p).format(u=u))) for u in range(5) if pathlib.Path(str(p).format(u=u)).exists()}
         for W, p in src.items()}
    r = {W: {u: N[W][u] / N[W][u - 1] for u in N[W] if u >= 1 and u - 1 in N[W] and N[W][u - 1] > 0} for W in N}
    ok1 = all(r[1][u] < r[2][u] < r[3][u] for u in (1, 2, 3))
    bad1 = any(r[3][u] <= r[2][u] for u in (1, 2, 3))
    v1 = "HELD" if ok1 else "BROKEN" if bad1 else "NEITHER"
    ok2 = r[3][1] > r[3][2] > r[3][3]
    bad2 = r[3][1] <= r[3][2] <= r[3][3]
    v2 = "HELD" if ok2 else "BROKEN" if bad2 else "NEITHER"
    out = {"N": N, "ratio": r, "verdicts": {"H312.1": v1, "H312.2": v2}}
    (ROOT / "experiments" / "results" / "spike312.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    else:
        analyse()
