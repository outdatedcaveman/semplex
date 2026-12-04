"""Spike 136 (pre-registered in SPIKE_136_REPORT.md): cross-activation prediction by the reduced mechanism.

  python -m experiments.spike136 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike132 as S132

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike136_raw"
OUT = ROOT / "experiments" / "results" / "spike136.json"
n, K, M = 6, 64, 8
XT = S132.XT
ACTS = ("tanh", "relu")


def act(pre, s):
    if s == "tanh":
        h = np.tanh(pre); return h, 1 - h * h
    return np.maximum(pre, 0), (pre > 0).astype(float)


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def run_model(Y, C, seed, s):
    B = len(Y); rng = np.random.default_rng(seed)
    W = np.concatenate([rng.normal(0, 0.5, (B, M, n)), rng.normal(0, 0.5, (B, M, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    for t in range(S132.STEPS):
        H, D = act(np.einsum("bhn,xn->bxh", W, XT), s)
        if t % S132.REFIT == 0:
            w, F = S132.readout(H, Y, C); a = w[:, :M]
        F = np.concatenate([H, np.ones((B, K, 1))], 2); p = sig(np.einsum("bxf,bf->bx", F, w))
        r = (Y - p) * C
        lc = np.sign(a)[:, :, None] * np.einsum("bx,bxh,xn->bhn", r, D, XT)
        W = W + S132.ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    H, _ = act(np.einsum("bhn,xn->bxh", W, XT), s); w, F = S132.readout(H, Y, C)
    out = np.einsum("bxf,bf->bx", F, w) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    tasks = S36.tasks(6)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in tasks for _ in range(S132.MSEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in tasks for _ in range(S132.MSEEDS)], float)
    for s in ACTS:
        f = RAW / f"model_{s}.json"
        if f.exists():
            continue
        mo, mf = run_model(Y, C, 13_600, s)
        f.write_text(json.dumps({"out": mo.astype(int).tolist(), "fit": mf.tolist()}))
        print("model", s, "fit", float(mf.mean()), flush=True)


def analyse():
    tasks = S36.tasks(6); occ = json.loads((S36.RAW / "occam_n6.json").read_text())
    nets = {a: json.loads((S36.RAW / f"nets_n6_{a}.json").read_text()) for a in ACTS}
    mods = {s: json.loads((RAW / f"model_{s}.json").read_text()) for s in ACTS}
    MS = S132.MSEEDS
    acc = {a: {s: [] for s in ACTS} for a in ACTS}; ceil = {a: [] for a in ACTS}; cross_net = []; cross_model = []
    for i, ((f, c), o) in enumerate(zip(tasks, occ)):
        if o["cost"] is None:
            continue
        held = np.array([not (c >> x) & 1 for x in range(K)])
        N = {}
        for a in ACTS:
            S = nets[a]["seeds"]; out = nets[a]["out"]; fit = nets[a]["fit"]
            N[a] = np.array([out[i * S + j] for j in range(S) if fit[i * S + j]], bool)
        Mm = {}
        for s in ACTS:
            Mo = [mods[s]["out"][i * MS + j] for j in range(MS) if mods[s]["fit"][i * MS + j]]
            Mm[s] = (np.array(Mo, bool)[:, held].mean(0) > 0.5) if Mo else None
        if any(len(N[a]) < 6 for a in ACTS) or any(Mm[s] is None for s in ACTS):
            continue
        for a in ACTS:
            Na = N[a][:, held]
            ceil[a].append(float(np.mean([(Na[j] == (np.delete(Na, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)])))
            for s in ACTS:
                acc[a][s].append(float((Na == Mm[s]).mean()))
        cross_net.append(float(((N["tanh"][:, held].mean(0) > 0.5) == (N["relu"][:, held].mean(0) > 0.5)).mean()))
        cross_model.append(float((Mm["tanh"] == Mm["relu"]).mean()))
    res = {"n_tasks": len(cross_net), "agree": {a: {s: float(np.mean(acc[a][s])) for s in ACTS} for a in ACTS},
           "ceiling": {a: float(np.mean(ceil[a])) for a in ACTS}, "cross_net": float(np.mean(cross_net)),
           "cross_model": float(np.mean(cross_model)), "model_fit_rate": {s: float(np.mean(mods[s]["fit"])) for s in ACTS}}
    A = res["agree"]; d = {a: A[a][a] - A[a]["relu" if a == "tanh" else "tanh"] for a in ACTS}
    res["matched_minus_mismatched"] = d
    res["relu_over_ceiling"] = A["relu"]["relu"] / res["ceiling"]["relu"]
    res["tanh_over_ceiling"] = A["tanh"]["tanh"] / res["ceiling"]["tanh"]
    dn, dm = 1 - res["cross_net"], 1 - res["cross_model"]
    v = {}
    if dn < 0.03:
        v["H136.1"] = v["H136.3"] = "NO VERDICT"
    else:
        v["H136.1"] = "HELD" if all(x >= 0.01 for x in d.values()) else "BROKEN" if all(x <= 0 for x in d.values()) else "NEITHER"
        v["H136.3"] = "HELD" if dm >= 0.5 * dn else "BROKEN" if dm <= 0.2 * dn else "NEITHER"
    r = res["relu_over_ceiling"]
    v["H136.2"] = "HELD" if r >= 0.98 else "BROKEN" if r <= 0.93 else "NEITHER"
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
