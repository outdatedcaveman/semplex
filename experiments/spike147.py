"""Spike 147 (pre-registered in SPIKE_147_REPORT.md): replication of Spike 37's H-B at n = 3 (P131), with a permutation null.
Follows experiments/spike11_hb_hd.py:run_hb_n3 with the seed and seed count as parameters.

  python -m experiments.spike147 run | analyse
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys

import numpy as np

from cerp import atlas, geometry as geom, learnrules as lr
from experiments.spike11_hb_hd import _effective_width_n, _pearson, _spearman

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike147_raw"
OUT = ROOT / "experiments" / "results" / "spike147.json"
SEEDS, BASE, NULL_SEED, NULL_DRAWS = 1000, 14_700, 14_750, 2000


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    tb3 = atlas.build_all(3)[3]
    exs = [int(tb3.exhibit[c]) for c in tb3.classes() if int(tb3.hi[tb3.exhibit[c]]) == 3]
    ph = geom.phenotype_grid(3, 2, 1); ph_flat = ph.reshape(81, 81, 27)
    vals = np.arange(-1, 2); X3 = np.array([[(i >> j) & 1 for j in range(3)] for i in range(8)])
    params = np.array(list(itertools.product(vals, repeat=4)))
    act = ((params[:, :3] @ X3.T + params[:, 3:]) >= 0).astype(np.int64)
    ubits = (act * (1 << np.arange(8))).sum(1); ucanon = np.minimum(ubits, 255 ^ ubits)
    XS3 = lr.inputs(3); rows = []
    for f in exs:
        grid = {}
        for i1, i2, _ in np.argwhere(ph_flat == f):
            u1, u2 = int(ucanon[i1]), int(ucanon[i2])
            if u1 == 0 or u2 == 0 or u1 == u2:
                continue
            k = (min(u1, u2), max(u1, u2)); grid[k] = grid.get(k, 0) + 1
        p = lr.init(SEEDS, 4, 3, np.random.default_rng(BASE + f), scale=0.5)
        T = np.array([[(f >> x) & 1 for x in range(8)]] * SEEDS, dtype=float)
        p, _ = lr.train(p, XS3, T, np.ones_like(T), steps=300, rule="backprop", lr=0.05)
        pre, _, z = lr.forward(p, XS3); g = lr.bits(z >= 0); units = lr.bits(np.transpose(pre >= 0, (0, 2, 1)))
        tr = {}; nfit = 0
        for b in range(SEEDS):
            if int(g[b]) != f:
                continue
            nfit += 1; w, iso = _effective_width_n(units[b], f, 8)
            if w == 2:
                tr[str(tuple(iso))] = tr.get(str(tuple(iso)), 0) + 1
        rows.append({"f": f, "n_fit": nfit, "grid": {str(k): v for k, v in grid.items()}, "train": tr})
        print(f, nfit, len(grid), len(tr), flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    rows = json.loads((RAW / "rows.json").read_text()); rng = np.random.default_rng(NULL_SEED)
    per = []; G, Tn = [], []
    for r in rows:
        union = sorted(set(r["grid"]) | set(r["train"]))
        gv = np.array([r["grid"].get(k, 0) for k in union], float); tv = np.array([r["train"].get(k, 0) for k in union], float)
        if len(union) < 2 or gv.sum() == 0 or tv.sum() == 0:
            continue
        per.append({"f": r["f"], "n_fit": r["n_fit"], "n_isomers": len(union), "pearson": _pearson(list(gv), list(tv)),
                    "spearman": _spearman(list(gv), list(tv)), "top_match": bool(np.argmax(gv) == np.argmax(tv))})
        G.append(gv / gv.sum()); Tn.append(tv / tv.sum())
    obs = _pearson(list(np.concatenate(G)), list(np.concatenate(Tn)))
    null = np.array([_pearson(list(np.concatenate(G)), list(np.concatenate([rng.permutation(t) for t in Tn]))) for _ in range(NULL_DRAWS)])
    res = {"n_elements": len(per), "pooled_pearson": obs, "pooled_spearman": _spearman(list(np.concatenate(G)), list(np.concatenate(Tn))),
           "null_median": float(np.median(null)), "null_p95": float(np.percentile(null, 95)), "p_upper": float((1 + (null >= obs).sum()) / (1 + len(null))),
           "top_match_rate": float(np.mean([p["top_match"] for p in per])), "per_element": per}
    v = {"H147.1": "HELD" if obs >= 0.5 else "BROKEN" if obs <= 0.2 else "NEITHER",
         "H147.2": "HELD" if obs > res["null_p95"] and obs - res["null_median"] >= 0.3 else "BROKEN" if obs <= res["null_p95"] else "NEITHER",
         "H147.3": "HELD" if res["top_match_rate"] >= 0.6 else "BROKEN" if res["top_match_rate"] <= 0.2 else "NEITHER"}
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "per_element"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
