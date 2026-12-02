"""Spike 101 (pre-registered in SPIKE_101_REPORT.md): graded consensus of minimum circuits on six real datasets.

  python -m experiments.spike101 tasks | occam DATASET | nets DATASET | analyse
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import spearmanr

from cerp import kernel, netsolve
from experiments import spike36 as S36
from experiments import spike45 as S45

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike101_raw"
OUT = ROOT / "experiments" / "results" / "spike101.json"
OPENML_HOME = pathlib.Path.home() / ".cache" / "semplex_openml"
n, K = 6, 64
P = S36.pts(n)
DATASETS = ("breast_cancer", "wine", "digits", "diabetes", "credit_g", "pima")
SPLITS, SEEDS, NS = 40, 10, 20


def load(name):
    if name in ("breast_cancer", "wine", "digits", "diabetes"):
        from sklearn import datasets as D
        d = {"breast_cancer": D.load_breast_cancer, "wine": D.load_wine, "digits": D.load_digits, "diabetes": D.load_diabetes}[name]()
        X = np.asarray(d.data, float)
        t = d.target
        y = {"breast_cancer": t == 0, "wine": t == 1, "digits": t >= 5, "diabetes": t > np.median(t)}[name]
        return X, np.asarray(y, bool)
    from sklearn.datasets import fetch_openml
    oid, pos = {"credit_g": ("credit-g", "bad"), "pima": ("diabetes", "tested_positive")}[name]
    d = fetch_openml(oid, version=1, as_frame=False, parser="liac-arff", data_home=str(OPENML_HOME))
    return np.asarray(d.data, float), np.asarray(d.target == pos, bool)


def real_function(X, y):
    """Spike 45's construction, applied to (X, y)."""
    sd = X.std(0); ok = sd > 0
    corr = np.zeros(X.shape[1]); corr[ok] = np.abs([np.corrcoef(X[:, j], y)[0, 1] for j in np.where(ok)[0]])
    top = np.argsort(-corr, kind="stable")[:n]
    B = (X[:, top] > np.median(X[:, top], 0)).astype(int); code = B @ (1 << np.arange(n))
    f = obs = 0; cells = {}
    for c, lab in zip(code, y):
        cells.setdefault(int(c), []).append(bool(lab))
    for c, labs in cells.items():
        pos = sum(labs)
        if 2 * pos == len(labs):
            continue
        obs |= 1 << c
        if 2 * pos > len(labs):
            f |= 1 << c
    return f, obs, [int(t) for t in top]


def tasks():
    cache = RAW / "tasks.json"
    if cache.exists():
        return json.loads(cache.read_text())
    out, meta = {}, {}
    for di, name in enumerate(DATASETS):
        X, y = load(name)
        f, obs, top = real_function(X, y)
        cells = [x for x in range(K) if (obs >> x) & 1]
        rng = np.random.default_rng(10_100 + di); T = []
        while len(T) < SPLITS:
            k = int(round(0.75 * len(cells))); s = rng.choice(cells, k, replace=False)
            care = sum(1 << int(x) for x in s); held = obs & ~care
            lab = lambda m: {(f >> x) & 1 for x in range(K) if (m >> x) & 1}
            if len(lab(care)) < 2 or len(lab(held)) < 2:
                continue
            T.append({"f": f & obs, "care": care, "held": held})
        out[name] = T
        meta[name] = {"rows": int(len(y)), "observed_cells": len(cells), "ones": sum((f >> x) & 1 for x in cells), "features": top,
                      "sha256_X": hashlib.sha256(np.ascontiguousarray(X).tobytes()).hexdigest(),
                      "sha256_y": hashlib.sha256(np.ascontiguousarray(y).tobytes()).hexdigest()}
        print(name, {k: v for k, v in meta[name].items() if not k.startswith("sha")}, flush=True)
    out["_meta"] = meta
    RAW.mkdir(parents=True, exist_ok=True); cache.write_text(json.dumps(out))
    return out


def _ev(a):
    return np.array([kernel.evaluate(a, {f"x{i}": int(P[x, i]) for i in range(n)}) for x in range(K)], dtype=bool)


def occam_one(t):
    f, care = t["f"], t["care"]
    r = netsolve.compile_partial(f, n, care, W=4, time_limit=60, workers=1)
    if r["status"] != "sat":
        return {"cost": None}
    spec = netsolve.layered(n, [] if r["cost"] == 1 else [r["cost"] - 1])
    lab = np.array([(f >> x) & 1 for x in range(K)], bool); cm = np.array([(care >> x) & 1 for x in range(K)], bool)
    preds = []
    for s in range(NS):
        st, a = netsolve.solve(f & care, n, spec, W=4, care=care, time_limit=3, rand_obj=s, workers=1)
        if a is None:
            continue
        y = _ev(a)
        if (y == lab)[cm].all():
            preds.append(y)
    Y = np.array(preds) if preds else np.zeros((0, K), bool)
    return {"cost": r["cost"], "samples": len(preds), "p": (Y.mean(0) if len(Y) else np.zeros(K)).round(4).tolist(),
            "occam3": (Y[:3].mean(0) if len(Y) else np.zeros(K)).round(4).tolist()}


def run_occam(ds):
    T = tasks()[ds]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(occam_one, T))
    (RAW / f"occam_{ds}.json").write_text(json.dumps(res))
    print("occam", ds, "compiled", float(np.mean([r["cost"] is not None for r in res])),
          "mean samples", float(np.mean([r.get("samples", 0) for r in res])), flush=True)


def run_nets(ds):
    TK = [(t["f"], t["care"]) for t in tasks()[ds]]
    out, fit = S36.train(n, TK, "tanh", SEEDS, 8, 0.03, 0.5, 10_170 + DATASETS.index(ds))
    (RAW / f"nets_{ds}.json").write_text(json.dumps({"out": out.astype(int).tolist(), "fit": fit.tolist()}))
    print("nets", ds, "fit", float(fit.mean()), flush=True)


def _tie(p, kp):
    return np.where(p > 0.5, True, np.where(p < 0.5, False, kp))


def verdict(vals, held_bar, broken_bar, need_held, need_broken, ok):
    nh = sum(1 for v, g in zip(vals, ok) if g and v is not None and v >= held_bar)
    nb = sum(1 for v, g in zip(vals, ok) if g and v is not None and v <= broken_bar)
    return ("HELD" if nh >= need_held else "BROKEN" if nb >= need_broken else "NEITHER"), nh, nb


def analyse():
    T = tasks(); Th = S36.ntk(n, "tanh"); res = {"datasets": {}, "meta": T["_meta"]}
    for ds in DATASETS:
        occ = json.loads((RAW / f"occam_{ds}.json").read_text()); N = json.loads((RAW / f"nets_{ds}.json").read_text())
        out = np.array(N["out"], bool); fit = np.array(N["fit"], bool)
        a = {"g": 0, "k": 0, "o3": 0}; tot = dis = 0; PP, QQ = [], []; bg, bk, bo, bn, tr = [], [], [], [], []
        good_split = 0
        for i, (t, o) in enumerate(zip(T[ds], occ)):
            if o["cost"] is None or o["samples"] < 10:
                continue
            good_split += 1
            h = np.array([(t["held"] >> x) & 1 for x in range(K)], bool)
            kp = S36.kpred(Th, n, t["f"], t["care"])[h]; p = np.array(o["p"])[h]
            gp = _tie(p, kp); o3 = _tie(np.array(o["occam3"])[h], kp)
            truth = np.array([(t["f"] >> x) & 1 for x in range(K)], bool)[h]
            nets = [out[i * SEEDS + j][h] for j in range(SEEDS) if fit[i * SEEDS + j]]
            if not nets:
                continue
            Nn = np.array(nets); q = Nn.mean(0)
            a["g"] += (Nn == gp).sum(); a["k"] += (Nn == kp).sum(); a["o3"] += (Nn == o3).sum(); tot += Nn.size
            dis += (Nn != kp).sum()
            mixed = (p > 0) & (p < 1); PP += p[mixed].tolist(); QQ += q[mixed].tolist()
            bg.append(gp); bk.append(kp); bo.append(o3); bn.append(Nn[0]); tr.append(truth)
        Tr = np.concatenate(tr)
        r = {"compiled_ok": good_split / len(T[ds]), "fit": float(fit.mean()),
             "mean_cost": float(np.mean([o["cost"] for o in occ if o["cost"] is not None])),
             "mean_samples": float(np.mean([o.get("samples", 0) for o in occ])),
             "agree_graded": a["g"] / tot, "agree_kernel": a["k"] / tot, "agree_occam3": a["o3"] / tot,
             "disagreements_net_kernel": int(dis), "n_mixed": len(PP),
             "rho": float(spearmanr(PP, QQ)[0]) if len(PP) > 2 else None,
             "bal_graded": float(S36.bal(np.concatenate(bg), Tr)), "bal_kernel": float(S36.bal(np.concatenate(bk), Tr)),
             "bal_occam3": float(S36.bal(np.concatenate(bo), Tr)), "bal_net_seed0": float(S36.bal(np.concatenate(bn), Tr))}
        r["d_graded_kernel"] = r["agree_graded"] - r["agree_kernel"]
        r["d_graded_occam3"] = r["agree_graded"] - r["agree_occam3"]
        r["guard_agree"] = bool(r["compiled_ok"] >= 0.9 and r["fit"] >= 0.9 and dis >= 200)
        r["guard_rho"] = bool(r["compiled_ok"] >= 0.9 and r["fit"] >= 0.9 and len(PP) >= 100)
        res["datasets"][ds] = r
        print(ds, json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    D = [res["datasets"][d] for d in DATASETS]
    v1 = verdict([d["d_graded_kernel"] for d in D], 0.01, 0.0, 4, 3, [d["guard_agree"] for d in D])
    v2 = verdict([d["d_graded_occam3"] for d in D], 0.02, 0.0, 4, 3, [d["guard_agree"] for d in D])
    v3 = verdict([d["rho"] for d in D], 0.40, 0.10, 4, 3, [d["guard_rho"] for d in D])
    res["verdicts"] = {"H101.1": {"verdict": v1[0], "n_held": v1[1], "n_broken": v1[2]},
                       "H101.2": {"verdict": v2[0], "n_held": v2[1], "n_broken": v2[2]},
                       "H101.3": {"verdict": v3[0], "n_held": v3[1], "n_broken": v3[2]}}
    print(json.dumps(res["verdicts"]))
    OUT.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "tasks":
        tasks()
    elif cmd == "occam":
        run_occam(sys.argv[2])
    elif cmd == "nets":
        run_nets(sys.argv[2])
    elif cmd == "analyse":
        analyse()
