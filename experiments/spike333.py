"""Spike 333: exponential-polynomial law at W = 2 (m = 2, one-unit functions).

python -m experiments.spike333 run      -> experiments/results/spike333_raw.json
python -m experiments.spike333 analyse  -> experiments/results/spike333.json
"""
from __future__ import annotations

import json
import pathlib
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"


def run():
    sys.path.insert(0, str(ROOT / "experiments"))
    from slackfree2 import count_all
    raw = RES / "spike333_raw.json"
    data = json.loads(raw.read_text()) if raw.exists() else {}
    for u in (6, 7, 8):
        if str(u) not in data:
            data[str(u)] = {str(k): v for k, v in count_all(2, 2, u, [1, 3]).items()}
            raw.write_text(json.dumps(data, indent=1))
            print("done", u, flush=True)


def analyse():
    pred = json.loads((RES / "spike333_pred.json").read_text())
    raw = json.loads((RES / "spike333_raw.json").read_text())
    bad = [(f, u) for f in ("1", "3") for u in ("6", "7", "8") if Fraction(pred[f]["N"][int(u)]) != raw[u][f]]
    out = {"pred": {f: pred[f]["N"][6:] for f in pred}, "counted": raw, "mismatch": bad,
           "verdicts": {"H333.1": "HELD" if not bad else "BROKEN"}}
    (RES / "spike333.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
