"""Spike 146 (pre-registered in SPIKE_146_REPORT.md): parity targets at depth 3 vs depth 2, nets and flows.

  python -m experiments.spike146 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike132 as S132
from experiments import spike140 as S140

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike146_raw"
OUT = ROOT / "experiments" / "results" / "spike146.json"
n, K, SEEDS, MS = 6, 64, 10, 5


def tasks():
    rng = np.random.default_rng(14_600); P = S36.pts(n); T = []
    for k in (3, 4, 5):
        made = 0
        while made < 34:
            vars_ = rng.choice(n, k, replace=False); y = P[:, vars_].sum(1) % 2
            f = int(sum(int(y[x]) << x for x in range(K)))
            seen = rng.choice(K, 48, replace=False)
            if len(set(y[seen])) < 2:
                continue
            T.append((f, int(sum(1 << int(x) for x in seen)), k)); made += 1
    return T


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = tasks(); TK = [(f, c) for f, c, _ in T]
    if not (RAW / "nets.json").exists():
        Y, C = S140.YC(TK, SEEDS)
        o3, f3 = S140.train_nets(Y, C, 14_610)
        o2, f2 = S36.train(n, TK, "tanh", SEEDS, 8, 0.03, 0.5, 14_620)
        (RAW / "nets.json").write_text(json.dumps({"o3": o3.astype(int).tolist(), "f3": f3.tolist(), "o2": o2.astype(int).tolist(), "f2": f2.tolist()}))
        print("nets fit d3", float(f3.mean()), "d2", float(f2.mean()), flush=True)
    if not (RAW / "flows.json").exists():
        Y, C = S140.YC(TK, MS)
        a, fa = S140.run_flow(Y, C, 14_650, True); b, fb = S132.run_model(Y, C, 14_650)
        (RAW / "flows.json").write_text(json.dumps({"flow3": a.astype(int).tolist(), "fit3": fa.tolist(), "flow2": b.astype(int).tolist(), "fit2": fb.tolist()}))
        print("flow fit 3", float(fa.mean()), "2", float(fb.mean()), flush=True)


def analyse():
    T = tasks(); N = json.loads((RAW / "nets.json").read_text()); Fl = json.loads((RAW / "flows.json").read_text())
    rows = []; cross = []
    for i, (f, c, k) in enumerate(T):
        held = np.array([not (c >> x) & 1 for x in range(K)])
        n3 = np.array([N["o3"][i * SEEDS + j] for j in range(SEEDS) if N["f3"][i * SEEDS + j]], bool)
        n2 = np.array([N["o2"][i * SEEDS + j] for j in range(SEEDS) if N["f2"][i * SEEDS + j]], bool)
        m = {}
        for nm, fk in (("flow3", "fit3"), ("flow2", "fit2")):
            L = [Fl[nm][i * MS + j] for j in range(MS) if Fl[fk][i * MS + j]]
            m[nm] = (np.array(L, bool)[:, held].mean(0) > 0.5) if L else None
        if len(n3) >= 1 and len(n2) >= 1:
            cross.append(float(((n3[:, held].mean(0) > 0.5) == (n2[:, held].mean(0) > 0.5)).mean()))
        if len(n3) < 6 or m["flow3"] is None or m["flow2"] is None:
            continue
        A = n3[:, held]
        rows.append({"k": k, "f3": float((A == m["flow3"]).mean()), "f2": float((A == m["flow2"]).mean()),
                     "ceiling3": float(np.mean([(A[j] == (np.delete(A, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)]))})
    mean = lambda key, R=rows: float(np.mean([r[key] for r in R])) if R else None
    res = {"n_tasks_valid": len(rows), "agree_nets3_flow3": mean("f3"), "agree_nets3_flow2": mean("f2"), "ceiling3": mean("ceiling3"),
           "cross": float(np.mean(cross)) if cross else None, "fit": {"nets3": float(np.mean(N["f3"])), "nets2": float(np.mean(N["f2"])),
           "flow3": float(np.mean(Fl["fit3"])), "flow2": float(np.mean(Fl["fit2"]))},
           "by_k": {str(k): {"n": len([r for r in rows if r["k"] == k]), "f3": mean("f3", [r for r in rows if r["k"] == k]),
                             "f2": mean("f2", [r for r in rows if r["k"] == k]), "ceiling3": mean("ceiling3", [r for r in rows if r["k"] == k])} for k in (3, 4, 5)}}
    v = {}
    if len(rows) < 50:
        v["H146.1"] = v["H146.2"] = "NO VERDICT"
    else:
        q = res["agree_nets3_flow3"] / res["ceiling3"]; res["flow3_over_ceiling"] = q
        v["H146.1"] = "HELD" if q >= 0.98 else "BROKEN" if q <= 0.93 else "NEITHER"
        d = res["agree_nets3_flow3"] - res["agree_nets3_flow2"]
        v["H146.2"] = "NO VERDICT" if res["cross"] >= 0.97 else "HELD" if d >= 0.02 else "BROKEN" if d <= 0 else "NEITHER"
    v["H146.3"] = "HELD" if res["cross"] <= 0.90 else "BROKEN" if res["cross"] >= 0.97 else "NEITHER"
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
