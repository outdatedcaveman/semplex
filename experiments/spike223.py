"""Spike 223 (pre-registered in SPIKE_223_REPORT.md): functional form of the selection cost.

  python -m experiments.spike223 analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike214 as S214
from experiments import spike215 as S215
from experiments import spike221 as S221
from experiments import spike222 as S222

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike223.json"
RES = ROOT / "experiments" / "results"


def sets():
    out = {"adam_tanh": (None, "tanh", True)}
    for w in S215.WIDTHS:
        out[f"gd_w{w}"] = (S215.RAW / f"width_{w}.json", "tanh", True)
    for a in (1, 3, 10, 30):
        out[f"gd_alpha{a}"] = (S214.RAW / f"alpha_{a}.json", "tanh", a == 1)
    out["adam_relu"] = (S221.RAW / "relu_nets.json", "relu", True)
    for a in S222.SCALES:
        out[f"init_{a}"] = (S222.RAW / f"a_{a}.json", "tanh", a <= 0.5)
    return out


def analyse():
    pn = {"tanh": {int(k): v for k, v in json.loads((RES / "spike217_raw" / "pn.json").read_text()).items()},
          "relu": {int(k): v for k, v in json.loads((S221.RAW / "pn_relu.json").read_text()).items()}}
    S210.FEATS.update({"F_PN": lambda c, m: [-c.get("P", 0.0)], "F_M": lambda c, m: [1.0 / max(c.get("P", 1.0), 1e-9)],
                       "F_LOG": lambda c, m: [-np.log(max(c.get("P", 1.0), 1e-9))]})
    res = {"sets": {}}
    for name, (path, act, rich) in sets().items():
        rows = json.loads((S210.RAW / "rows.json").read_text()) if path is None else S215.rows_from(path)
        rows = S221.attach(rows, pn[act])
        ll = {f: S210.heldout(rows, f)[0] for f in ("F_PN", "F_M", "F_LOG")}
        best = max(ll, key=ll.get)
        res["sets"][name] = {"ll": ll, "best": best, "rich": rich,
                             "near_best": [f for f in ll if ll[best] - ll[f] <= 0.005]}
    R = [v for v in res["sets"].values() if v["rich"]]
    m_win = sum(v["ll"]["F_M"] >= v["ll"]["F_PN"] + 0.01 for v in R); p_win = sum(v["ll"]["F_PN"] >= v["ll"]["F_M"] + 0.01 for v in R)
    counts = {f: sum(f in v["near_best"] for v in res["sets"].values()) for f in ("F_PN", "F_M", "F_LOG")}
    bests = {f: sum(v["best"] == f for v in res["sets"].values()) for f in ("F_PN", "F_M", "F_LOG")}
    n = len(res["sets"]); nr = len(R)
    res.update({"n_sets": n, "n_rich": nr, "margin_wins_rich": m_win, "pn_wins_rich": p_win, "near_best_counts": counts, "best_counts": bests})
    res["verdicts"] = {"H223.1": "HELD" if m_win >= 2 * nr / 3 else ("BROKEN" if p_win >= 2 * nr / 3 else "NEITHER"),
                       "H223.2": "HELD" if max(counts.values()) >= 14 else ("BROKEN" if min(bests.values()) >= 3 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if k != "sets"}, indent=1, default=float))
    for k, v in res["sets"].items():
        print(k, v["best"], {f: round(x, 3) for f, x in v["ll"].items()})


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
