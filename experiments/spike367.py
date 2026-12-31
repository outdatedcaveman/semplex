"""Spike 367 (pre-registered in SPIKE_367_REPORT.md): does the clean unified law predict noisy-label nets? (gap A8)
  python -m experiments.spike367 run | analyse
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from cerp import loglin
from experiments import spike36 as S36, spike139 as S139, spike354 as S354
from experiments.spike210 import kernel_matrix, kernel_completion
from experiments.spike348 import anf_stats

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike367_raw"
OUT = ROOT / "experiments" / "results" / "spike367.json"
PRIOR8 = ROOT / "experiments" / "results" / "spike352_prior.npy"
n, K, SEEDS, M = 4, 16, 10, 8
KS = (1, 2)


def noisy_tasks():
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]; rng = np.random.default_rng(36_700); out = {k: [] for k in KS}
    for f, mask, cost in T:
        seen = [x for x in range(K) if (mask >> x) & 1]; order = rng.permutation(seen)
        for k in KS:
            fk = f
            for x in order[:k]:
                fk ^= 1 << int(x)
            out[k].append((int(fk), int(mask), int(f)))
    return out


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    for k, tasks in noisy_tasks().items():
        fp = RAW / f"k{k}.json"
        if fp.exists():
            continue
        out, fit = S36.train(n, [(fk, m) for fk, m, _ in tasks], "tanh", SEEDS, M, 0.03, 0.5, 36_710 + k)
        fp.write_text(json.dumps({"tasks": tasks, "nets": S139.bits(out).tolist(), "fit": fit.tolist()}))
        print("k", k, "fit", float(fit.mean()), flush=True)


def build_rows(tasks, nets, fit, hi, prior, Kxx):
    rows = []
    for i, (fk, mask, f) in enumerate(tasks):
        seen = [x for x in range(K) if (mask >> x) & 1]; held = [x for x in range(K) if not (mask >> x) & 1]
        base = fk & ~sum(1 << x for x in held); kc = kernel_completion(Kxx, fk, seen); comps = []
        for b in range(1 << len(held)):
            g = base | sum(1 << x for t, x in enumerate(held) if (b >> t) & 1)
            comps.append({"g": g, "C": int(hi[g]), "K": int(sum(((g >> x) & 1) != kc[x] for x in held)), "nv": anf_stats(g)[2]})
        p = np.array([prior[c["g"]] + 1.0 for c in comps]); p /= p.sum()
        for c, q in zip(comps, p):
            c["lp"] = float(np.log(q))
        idx = {c["g"]: t for t, c in enumerate(comps)}; cn = np.zeros(len(comps))
        for j in range(SEEDS):
            g = nets[i * SEEDS + j]
            if fit[i * SEEDS + j] and g in idx:
                cn[idx[g]] += 1
        rows.append({"task": i, "comps": comps, "nets": cn.tolist(), "held": held, "kc": kc})
    return rows


def agreements(rows, th):
    acc = {"law": [], "circuit": [], "kernel": []}; w = []
    for r in rows:
        X = np.array([S354.FEATS["TV"](c) for c in r["comps"]]); s = X @ th; p = np.exp(s - s.max()); p /= p.sum()
        bits = np.array([[(c["g"] >> x) & 1 for x in r["held"]] for c in r["comps"]])
        law = (p @ bits > 0.5).astype(int)
        m = min(c["C"] for c in r["comps"]); mins = bits[[c["C"] == m for c in r["comps"]]]
        kern = np.array([r["kc"][x] for x in r["held"]])
        mv = mins.mean(0); circ = np.where(mv > 0.5, 1, np.where(mv < 0.5, 0, kern))
        for t, cnt in enumerate(r["nets"]):
            if cnt:
                for name, pred in (("law", law), ("circuit", circ), ("kernel", kern)):
                    acc[name].append(float((pred == bits[t]).mean()))
                w.append(cnt)
    return {k: float(np.average(v, weights=w)) for k, v in acc.items()}, float(sum(w))


def plugin(rows, th):
    tot = 0.0; nr = 0.0
    for r in rows:
        X = np.array([S354.FEATS["TV"](c) for c in r["comps"]]); s = X @ th; lp = s - np.log(np.exp(s - s.max()).sum()) - s.max()
        tot += float(np.dot(r["nets"], lp)); nr += sum(r["nets"])
    return tot / nr


def analyse():
    clean = S354.rows_for(8); th = np.asarray(loglin.fit(S354.groups(clean, "TV"), 4)[0], float)
    hi = S139.table(); prior = np.load(PRIOR8).astype(float); Kxx = kernel_matrix()
    T = json.loads((S139.RAW / "runs.json").read_text())
    res = {"theta_clean": th.tolist(), "k": {}}
    # descriptive k = 0 on Spike 139's own nets
    t0 = [(f, m, f) for f, m, _ in T["tasks"]]
    r0 = build_rows(t0, T["nets"], T["nets_fit"], hi, prior, Kxx)
    a0, n0 = agreements(r0, th); res["k"]["0"] = {"agree": a0, "runs": n0, "plugin_clean_law": plugin(r0, th)}
    for k in KS:
        A = json.loads((RAW / f"k{k}.json").read_text()); tasks = [tuple(t) for t in A["tasks"]]
        rows = build_rows(tasks, A["nets"], A["fit"], hi, prior, Kxx)
        ag, nr = agreements(rows, th); pl = plugin(rows, th); ho = S354.heldout(rows, "TV")
        res["k"][str(k)] = {"agree": ag, "runs": nr, "fit_frac": float(np.mean(A["fit"])), "plugin_clean_law": pl,
                            "heldout_refit": ho, "gap": ho - pl}
        print(k, ag, pl, ho, flush=True)
    kk = [res["k"][str(k)] for k in KS]
    law = [x["agree"]["law"] for x in kk]; best = [max(x["agree"]["circuit"], x["agree"]["kernel"]) for x in kk]
    gaps = [x["gap"] for x in kk]
    v = {"H367.1": "HELD" if min(law) >= 0.85 else ("BROKEN" if min(law) < 0.75 else "NEITHER"),
         "H367.2": "HELD" if min(l - b for l, b in zip(law, best)) >= 0.03 else ("BROKEN" if min(l - b for l, b in zip(law, best)) <= 0 else "NEITHER"),
         "H367.3": "HELD" if max(gaps) <= 0.10 else ("BROKEN" if max(gaps) > 0.30 else "NEITHER")}
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    import sys
    {"run": run, "analyse": analyse}[sys.argv[1]]()
