"""Spike 329: exponential-polynomial law for one-unit functions at m = 3, W = 1.

python -m experiments.spike329 run      -> experiments/results/spike329_raw.json (slackfree2, u = 5, 6)
python -m experiments.spike329 analyse  -> experiments/results/spike329.json
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"
REPS = [1, 3, 15, 23]


def run():
    sys.path.insert(0, str(ROOT / "experiments"))
    from slackfree2 import count_all
    raw = RES / "spike329_raw.json"
    data = json.loads(raw.read_text()) if raw.exists() else {}
    for u in (5, 6):
        if str(u) not in data:
            data[str(u)] = {str(k): v for k, v in count_all(3, 1, u, REPS).items()}
            raw.write_text(json.dumps(data, indent=1))
            print("done", u, flush=True)


def analyse():
    pred = json.loads((RES / "spike329_pred.json").read_text())
    d4 = {}
    for l in (RES / "spike326_raw.txt").read_text().split("\n"):
        if l.strip():
            _, _, f, c = l.split(); d4[f] = int(c)
    bad1 = [f for f in pred if d4.get(f, 0) != pred[f]["N"][4]]
    raw = json.loads((RES / "spike329_raw.json").read_text())
    bad2 = [(f, u) for f in map(str, REPS) for u in ("5", "6") if raw[u][f] != pred[f]["N"][int(u)]]
    out = {"n_functions": len(pred), "mismatch_u4": bad1, "mismatch_u56": bad2,
           "verdicts": {"H329.1": "HELD" if not bad1 else "BROKEN", "H329.2": "HELD" if not bad2 else "BROKEN"}}
    (RES / "spike329.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
