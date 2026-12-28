"""Spike 326: free-unit slack-region formula vs unseen direct counts (m = 3, W = 1, u = 4).

python -m experiments.spike326 run      -> experiments/results/spike326_raw.txt (frozen spike291_thresh output)
python -m experiments.spike326 analyse  -> experiments/results/spike326.json
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"
PRED = {0: 30966712776, 128: 356648, 232: 348680, 170: 350008, 22: 8, 6: 32, 30: 0, 60: 16, 105: 0}


def run():
    exe = pathlib.Path(tempfile.gettempdir()) / "spike326_thresh"
    subprocess.run(["gcc", "-O3", "-o", str(exe), str(ROOT / "experiments/c/spike291_thresh.c")], check=True)
    (RES / "spike326_raw.txt").write_text(subprocess.run([str(exe), "3", "4", "1"], check=True, capture_output=True, text=True).stdout)


def analyse():
    c = {}
    for l in (RES / "spike326_raw.txt").read_text().split("\n"):
        if l.strip():
            _, _, f, n = l.split(); c[int(f)] = int(n)
    got = {f: c.get(f, 0) for f in PRED}
    bad = [f for f in PRED if got[f] != PRED[f]]
    out = {"pred": PRED, "direct": got, "mismatch": bad, "verdicts": {"H326.1": "HELD" if not bad else "BROKEN"}}
    (RES / "spike326.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
