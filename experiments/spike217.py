"""Spike 217 (pre-registered in SPIKE_217_REPORT.md): exact path norm as the selection law's cost (n = 4).

  python -m experiments.spike217 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike155 as S155
from experiments import spike210 as S210

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike217_raw"
OUT = ROOT / "experiments" / "results" / "spike217.json"
FULL = (1 << 16) - 1


def run():
    RAW.mkdir(parents=True, exist_ok=True); fp = RAW / "pn.json"
    PN = json.loads(fp.read_text()) if fp.exists() else {}
    Phi, cost = S155.dictionary(2000); rows = json.loads((S210.RAW / "rows.json").read_text())
    gs = sorted({c["g"] for r in rows for c in r["comps"]} - {int(k) for k in PN})
    for t, g in enumerate(gs):
        _, val = S155.lp_predict(g, FULL, Phi, cost); PN[str(g)] = val
        if t % 100 == 0:
            fp.write_text(json.dumps(PN)); print(t, len(gs), val, flush=True)
    fp.write_text(json.dumps(PN))


def analyse():
    PN = {int(k): v for k, v in json.loads((RAW / "pn.json").read_text()).items()}
    rows = json.loads((S210.RAW / "rows.json").read_text()); n_fail = 0
    for r in rows:
        vals = [PN[c["g"]] for c in r["comps"] if PN[c["g"]] is not None]; top = max(vals) + 1 if vals else 1.0
        for c in r["comps"]:
            v = PN[c["g"]]
            if v is None:
                n_fail += 1
            c["P"] = float(v) if v is not None else float(top)
    S210.FEATS.update({"MP": lambda c, m: [-c.get("P", 0.0)], "MPK": lambda c, m: [-c.get("P", 0.0), -float(c["K"])],
                       "M3": lambda c, m: [-float(c["C"]), -c.get("P", 0.0), -float(c["K"])]})
    ll = {}; th = {}
    for mdl in ("M2", "MP", "M4", "MPK", "M3"):
        ll[mdl], th[mdl] = S210.heldout(rows, mdl)
    d1 = ll["MP"] - ll["M2"]; d2 = ll["M3"] - ll["M4"]; d3 = ll["MPK"] - ll["M4"]
    res = {"ll": ll, "theta": th, "n_lp_fail": n_fail, "d_MP_M2": d1, "d_M3_M4": d2, "d_MPK_M4": d3,
           "corr_C_PN": float(np.corrcoef([c["C"] for r in rows for c in r["comps"]], [c["P"] for r in rows for c in r["comps"]])[0, 1])}
    res["verdicts"] = {"H217.1": "HELD" if d1 >= 0.02 else ("BROKEN" if d1 <= -0.05 else "NEITHER"),
                       "H217.2": "HELD" if d2 >= 0.02 else ("BROKEN" if d2 <= 0 else "NEITHER"),
                       "H217.3": "HELD" if d3 >= 0.01 else ("BROKEN" if d3 <= -0.03 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
