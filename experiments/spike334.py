"""Spike 334: out-of-sample test (u = 9) of the revised W = 2 law.

python -m experiments.spike334 run      -> experiments/results/spike334_raw.json
python -m experiments.spike334 analyse  -> experiments/results/spike334.json
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"
PRED = {"1": 513906743504, "3": 512109856208}


def run():
    sys.path.insert(0, str(ROOT / "experiments"))
    from slackfree2 import count_all
    r = count_all(2, 2, 9, [1, 3])
    (RES / "spike334_raw.json").write_text(json.dumps({str(k): v for k, v in r.items()}, indent=1))


def analyse():
    raw = json.loads((RES / "spike334_raw.json").read_text())
    bad = [f for f in PRED if raw[f] != PRED[f]]
    out = {"pred": PRED, "counted": raw, "verdicts": {"H334.1": "HELD" if not bad else "BROKEN"}}
    (RES / "spike334.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
