"""Spike 152 (pre-registered in SPIKE_152_REPORT.md): which objective predicts the flow's completion? n = 4, exhaustive.

  python -m experiments.spike152 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike139 as S139
from experiments import spike151 as S151

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike152_raw"
OUT = ROOT / "experiments" / "results" / "spike152.json"
n, K, M, MS, SPEED_T = 4, 16, 8, 5, 30


def completions(f, c):
    held = [x for x in range(K) if not (c >> x) & 1]
    return [(f & c) | sum(((s >> j) & 1) << x for j, x in enumerate(held)) for s in range(16)]


def speed(T, chunk=4000):
    """O2: loss at step SPEED_T of the flow on each full completion, from each run's own Spike 139 initialisation."""
    B0 = len(T) * MS; rng = np.random.default_rng(13_920)
    W0 = np.concatenate([rng.normal(0, 0.5, (B0, M, n)), rng.normal(0, 0.5, (B0, M, 1))], 2)
    comps = [completions(f, c) for f, c, _ in T]
    rows = [(i, j, s) for i in range(len(T)) for j in range(MS) for s in range(16)]
    loss = np.zeros(len(rows))
    for a in range(0, len(rows), chunk):
        R = rows[a:a + chunk]; B = len(R)
        W = W0[[i * MS + j for i, j, _ in R]].copy(); nrm = np.linalg.norm(W, axis=2, keepdims=True)
        Y = np.array([[(comps[i][s] >> x) & 1 for x in range(K)] for i, _, s in R], float); C = np.ones_like(Y)
        for t in range(SPEED_T + 1):
            H = np.tanh(np.einsum("bhn,xn->bxh", W, S139.XT)); D = 1 - H * H
            if t % S139.REFIT == 0:
                w, F = S139.readout(H, Y, C); a_ = w[:, :M]
            F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
            if t == SPEED_T:
                loss[a:a + B] = -(Y * np.log(p + 1e-12) + (1 - Y) * np.log(1 - p + 1e-12)).mean(1); break
            lc = np.sign(a_)[:, :, None] * np.einsum("bx,bxh,xn->bhn", (Y - p) * C, D, S139.XT)
            W = W + S139.ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
        print("speed", a, flush=True)
    return loss.reshape(len(T), MS, 16)


def norms(T, seeds=3):
    """O3: final weight norm of AdamW nets trained on each full completion."""
    XS = S139.XS; comps = [g for f, c, _ in T for g in completions(f, c)]
    Y = np.array([[(g >> x) & 1 for x in range(K)] for g in comps for _ in range(seeds)], float); B = len(Y)
    rng = np.random.default_rng(15_200)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; h = np.tanh(pre)
        z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) / K
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * (1 - h * h); g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - 0.03 * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - 0.03 * 0.03 * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    out = (np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]) >= 0
    fit = (out == Y.astype(bool)).all(1)
    nr = (p["W1"] ** 2).sum((1, 2)) + (p["b1"] ** 2).sum(1) + (p["W2"] ** 2).sum(1)
    nr = np.where(fit, nr, np.inf).reshape(len(T), 16, seeds)
    with np.errstate(invalid="ignore"):
        return np.where(np.isinf(nr).all(2), np.inf, np.nanmean(np.where(np.isinf(nr), np.nan, nr), 2))


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = S139.make_tasks(S139.table())
    if not (RAW / "speed.json").exists():
        (RAW / "speed.json").write_text(json.dumps(speed(T).tolist()))
    if not (RAW / "norms.json").exists():
        nr = norms(T); (RAW / "norms.json").write_text(json.dumps(np.where(np.isinf(nr), 1e9, nr).tolist()))


def credit(score, actual_idx):
    m = np.min(score); arg = np.flatnonzero(np.isclose(score, m))
    return (1 / len(arg)) if actual_idx in arg else 0.0


def analyse():
    hi = S139.table(); T = S139.make_tasks(hi); D = json.loads((S139.RAW / "runs.json").read_text())
    SP = np.array(json.loads((RAW / "speed.json").read_text())); NR = np.array(json.loads((RAW / "norms.json").read_text()))
    Th = S36.ntk(4, "tanh"); acc = {k: [] for k in ("O1", "O2", "O3", "O4")}; accn = {k: [] for k in ("O1", "O3", "O4")}
    conf = {"O1": [], "O2": []}
    for i, (f, c, _) in enumerate(T):
        comps = completions(f, c); O1 = np.array([hi[g] for g in comps], float); O3 = NR[i]
        O4 = []
        for g in comps:
            y = np.array([2 * ((g >> x) & 1) - 1 for x in range(K)], float)
            O4.append(y @ np.linalg.solve(Th + 1e-6 * np.trace(Th) / K * np.eye(K), y))
        O4 = np.array(O4)
        lp = S151.linear_pred(f, c); mins = [g for g in comps if hi[g] == O1.min()]
        is_conf = any(all(((g >> x) & 1) != int(lp[x]) for g in mins) for x in range(K) if not (c >> x) & 1)
        for j in range(MS):
            if not D["fit300"][i * MS + j]:
                continue
            idx = comps.index(D["flow300"][i * MS + j])
            for k, sc in (("O1", O1), ("O2", SP[i, j]), ("O3", O3), ("O4", O4)):
                acc[k].append(credit(sc, idx))
            if is_conf:
                conf["O1"].append(credit(O1, idx)); conf["O2"].append(credit(SP[i, j], idx))
        nets = [D["nets"][i * 10 + j] for j in range(10) if D["nets_fit"][i * 10 + j]]
        if nets:
            vals, cnt = np.unique(nets, return_counts=True); mode = comps.index(int(vals[np.argmax(cnt)]))
            for k, sc in (("O1", O1), ("O3", O3), ("O4", O4)):
                accn[k].append(credit(sc, mode))
    res = {"per_run": {k: float(np.mean(v)) for k, v in acc.items()}, "nets_mode": {k: float(np.mean(v)) for k, v in accn.items()},
           "conflict_runs": len(conf["O1"]), "conflict": {k: float(np.mean(v)) for k, v in conf.items()}}
    o2 = res["per_run"]["O2"]; dc = res["conflict"]["O2"] - res["conflict"]["O1"]; d3 = res["nets_mode"]["O3"] - res["nets_mode"]["O1"]
    res["verdicts"] = {"H152.1": "HELD" if o2 >= 0.8 else "BROKEN" if o2 <= 0.5 else "NEITHER",
                       "H152.2": "HELD" if dc >= 0.3 else "BROKEN" if dc <= 0 else "NEITHER",
                       "H152.3": "HELD" if d3 >= 0.03 else "BROKEN" if d3 < 0 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
