"""Spike 296: inert-weight suppression and weight decay vs minimal live width (follows Spike 293).

python -m experiments.spike296 run LAMBDA U   -> experiments/results/spike296_l{LAMBDA}_u{U}.json
python -m experiments.spike296 analyse        -> experiments/results/spike296.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"
H, LR, STEPS, INIT, SEEDS, M = 8, 0.05, 30000, 0.05, 3, 4
WSTAR = {1: 1, 3: 2, 4: 3}
CELLS = [(0.0, 4), (0.001, 4), (0.0, 6), (0.001, 6)]


def tasks():
    table = json.loads((ROOT / "atlas" / "table_n4.json").read_text())
    by = {1: [], 2: [], 3: []}
    for e in table:
        if e["neurons_lo"] == e["neurons_hi"] and e["neurons_hi"] in WSTAR:
            by[WSTAR[e["neurons_hi"]]].append(int(e["class_rep"]))
    rng = np.random.default_rng(296)
    out = []
    for w in (1, 2, 3):
        lst = sorted(by[w])
        pick = lst if len(lst) <= 20 else sorted(rng.choice(lst, 20, replace=False).tolist())
        out += [(f, w) for f in pick]
    return out


def path(lam, u):
    return RES / f"spike296_l{lam:g}_u{u}.json"


def run(lam, u):
    tk = tasks()
    n = M + u
    rows = np.array([[1.0 if (r >> j) & 1 else -1.0 for j in range(n)] for r in range(1 << n)])
    xidx = np.arange(1 << n) & ((1 << M) - 1)
    runs = [(f, w, s) for (f, w) in tk for s in range(SEEDS)]
    R = len(runs)
    T = np.array([[1.0 if (f >> int(x)) & 1 else -1.0 for x in xidx] for f, w, s in runs])
    rng = np.random.default_rng(29600 + u)
    W1 = rng.normal(0, INIT, (R, H, n)); b1 = np.zeros((R, H))
    W2 = rng.normal(0, INIT, (R, H)); b2 = np.zeros(R)
    init_inert = np.linalg.norm(W1[:, :, M:], axis=2)
    init_rel = np.linalg.norm(W1[:, :, :M], axis=2)
    NR = rows.shape[0]
    for _ in range(STEPS):
        Z = np.einsum("rhi,ni->rnh", W1, rows) + b1[:, None, :]
        Hh = np.tanh(Z)
        out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
        err = (out - T) / NR
        gW2 = np.einsum("rn,rnh->rh", err, Hh) + 2 * lam * W2; gb2 = err.sum(axis=1)
        dZ = err[:, :, None] * W2[:, None, :] * (1 - Hh ** 2)
        gW1 = np.einsum("rnh,ni->rhi", dZ, rows) + 2 * lam * W1; gb1 = dZ.sum(axis=1)
        W1 -= LR * gW1; b1 -= LR * gb1; W2 -= LR * gW2; b2 -= LR * gb2
    Hh = np.tanh(np.einsum("rhi,ni->rnh", W1, rows) + b1[:, None, :])
    out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
    fin_inert = np.linalg.norm(W1[:, :, M:], axis=2)
    fin_rel = np.linalg.norm(W1[:, :, :M], axis=2)
    res = []
    for r, (f, w, s) in enumerate(runs):
        live = []
        for i in range(H):
            Ha = Hh[r].copy(); Ha[:, i] = Ha[:, i].mean()
            live.append(bool(np.any(np.sign(Ha @ W2[r] + b2[r]) != np.sign(out[r]))))
        res.append({"task": f, "w_star": w, "seed": s, "converged": bool(np.all(np.sign(out[r]) == T[r])),
                    "live": live, "live_width": int(sum(live)),
                    "init_inert": init_inert[r].tolist(), "init_rel": init_rel[r].tolist(),
                    "fin_inert": fin_inert[r].tolist(), "fin_rel": fin_rel[r].tolist()})
    path(lam, u).write_text(json.dumps({"lambda": lam, "u": u, "H": H, "lr": LR, "steps": STEPS,
                                        "init": INIT, "runs": res}, indent=0))


def cell_stats(d):
    conv = [x for x in d["runs"] if x["converged"]]
    st = {"n": len(d["runs"]), "n_conv": len(conv)}
    if not conv:
        return st
    st["frac_live_eq_wstar"] = float(np.mean([x["live_width"] == x["w_star"] for x in conv]))
    st["mean_live_by_wstar"] = {w: float(np.mean([x["live_width"] for x in conv if x["w_star"] == w]))
                                for w in (1, 2, 3) if any(x["w_star"] == w for x in conv)}
    sup_l, sup_d, rat_l, rat_d = [], [], [], []
    for x in conv:
        for i, lv in enumerate(x["live"]):
            s = x["fin_inert"][i] / max(x["init_inert"][i], 1e-12)
            q = x["fin_inert"][i] / max(x["fin_rel"][i], 1e-12)
            (sup_l if lv else sup_d).append(s); (rat_l if lv else rat_d).append(q)
    med = lambda v: float(np.median(v)) if v else None
    st.update({"median_suppression_live": med(sup_l), "median_suppression_dead": med(sup_d),
               "median_ratio_live": med(rat_l), "median_ratio_dead": med(rat_d)})
    return st


def analyse():
    cells = {}
    for lam, u in CELLS:
        p = path(lam, u)
        if p.exists():
            cells[f"l{lam:g}_u{u}"] = cell_stats(json.loads(p.read_text()))
    c1 = cells.get("l0_u4", {}); c2 = cells.get("l0_u6", {}); c3 = cells.get("l0.001_u4", {})
    s = c1.get("median_suppression_live")
    v1 = "NO VERDICT" if s is None else "HELD" if s <= 0.5 else "BROKEN" if s >= 0.9 else "NEITHER"
    q = c2.get("median_ratio_live")
    v2 = "NO VERDICT" if q is None else "HELD" if q <= 0.10 else "BROKEN" if q >= 0.30 else "NEITHER"
    if not c3 or c3.get("n_conv", 0) < c3.get("n", 1) / 2:
        v3 = "NO VERDICT"
    else:
        fr = c3["frac_live_eq_wstar"]
        v3 = "HELD" if fr >= 0.6 else "BROKEN" if fr <= 0.25 else "NEITHER"
    out = {"cells": cells, "verdicts": {"H296.1": v1, "H296.2": v2, "H296.3": v3}}
    (RES / "spike296.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(float(sys.argv[2]), int(sys.argv[3]))
    else:
        analyse()
