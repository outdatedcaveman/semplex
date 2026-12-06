"""Spike 153 (pre-registered in SPIKE_153_REPORT.md): the reduced flow started from each net's own initialisation.

  python -m experiments.spike153 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike132 as S132
from experiments import spike145 as S145

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike153_raw"
OUT = ROOT / "experiments" / "results" / "spike153.json"
n, K, XT = 6, 64, S132.XT


def flow_from(W, Y, C, chunk=600):
    """Spike 132's flow, width from W, started at W (B, M, n+1)."""
    outs = []
    for a in range(0, len(W), chunk):
        w0 = W[a:a + chunk].astype(np.float64).copy(); y = Y[a:a + chunk]; c = C[a:a + chunk]; B, M = w0.shape[:2]
        nrm = np.linalg.norm(w0, axis=2, keepdims=True)
        for t in range(S132.STEPS):
            H = np.tanh(np.einsum("bhn,xn->bxh", w0, XT)); D = 1 - H * H
            if t % S132.REFIT == 0:
                w, F = S132.readout(H, y, c); A = w[:, :M]
            F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
            lc = np.sign(A)[:, :, None] * np.einsum("bx,bxh,xn->bhn", (y - p) * c, D, XT)
            w0 = w0 + S132.ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
        H = np.tanh(np.einsum("bhn,xn->bxh", w0, XT)); w, F = S132.readout(H, y, c)
        outs.append(np.einsum("bxf,bf->bx", F, w) >= 0); print("flow", a, flush=True)
    return np.concatenate(outs)


def YC(TK, reps):
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(reps)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(reps)], float)
    return Y, C


def run():
    RAW.mkdir(parents=True, exist_ok=True); tasks = S36.tasks(6)
    if not (RAW / "partA.json").exists():
        B = len(tasks) * 10; rng = np.random.default_rng(3_720)
        W1 = rng.normal(0, 0.5, (B, 8, n)).astype(np.float32); b1 = rng.normal(0, 0.5, (B, 8)).astype(np.float32)
        Y, C = YC(tasks, 10)
        (RAW / "partA.json").write_text(json.dumps(flow_from(np.concatenate([W1, b1[..., None]], 2), Y, C).astype(int).tolist()))
    for a in (1, 3):
        f = RAW / f"partB_alpha{a}.json"
        if f.exists():
            continue
        outs = []
        for s0 in range(0, len(tasks), 50):
            TK = tasks[s0:s0 + 50]; B = len(TK) * 10; rng = np.random.default_rng(14_500 + s0)
            W1 = rng.normal(0, 0.5, (B, S145.M, n)); b1 = rng.normal(0, 0.5, (B, S145.M))
            Y, C = YC(TK, 10); outs.append(flow_from(np.concatenate([W1, b1[..., None]], 2), Y, C))
        f.write_text(json.dumps(np.concatenate(outs).astype(int).tolist()))


def measure(out, fit, flow, tasks, extra=None):
    occ = json.loads((S36.RAW / "occam_n6.json").read_text()); m = {k: [] for k in ("matched", "unmatched", "ceiling", "dissent", "lin")}
    for i, ((f, c), o) in enumerate(zip(tasks, occ)):
        if o["cost"] is None:
            continue
        held = np.array([not (c >> x) & 1 for x in range(K)]); idx = [i * 10 + j for j in range(10) if fit[i * 10 + j]]
        if len(idx) < 6:
            continue
        N = out[idx][:, held]; Fm = flow[idx][:, held]
        for r, k in enumerate(idx):
            m["matched"].append(float((N[r] == Fm[r]).mean())); m["unmatched"].append(float((N[r] == Fm[(r + 1) % len(idx)]).mean()))
            others = np.delete(N, r, 0); m["ceiling"].append(float((N[r] == (others[:5].mean(0) > 0.5)).mean()))
            dis = N[r] != (others.mean(0) > 0.5)
            if dis.any():
                m["dissent"].append(float((Fm[r][dis] == N[r][dis]).mean()))
            if extra is not None:
                m["lin"].append(float((N[r] == extra[k][held]).mean()))
    return {k: float(np.mean(v)) for k, v in m.items() if v} | {"n_dissent_nets": len(m["dissent"])}


def analyse():
    tasks = S36.tasks(6); res = {}
    N_ = json.loads((S36.RAW / "nets_n6_tanh.json").read_text())
    res["A_adamw"] = measure(np.array(N_["out"], bool), np.array(N_["fit"], bool), np.array(json.loads((RAW / "partA.json").read_text()), bool), tasks)
    for a in (1, 3):
        D = json.loads(((S145.RAW if a == 1 else ROOT / "experiments" / "results" / "spike149_raw") / f"alpha_{a}.json").read_text())
        res[f"B_gd_alpha{a}"] = measure(np.array(D["out"], bool), np.array(D["fit"], bool),
                                        np.array(json.loads((RAW / f"partB_alpha{a}.json").read_text()), bool), tasks, np.array(D["lin"], bool))
    A = res["A_adamw"]; B3 = res["B_gd_alpha3"]
    res["verdicts"] = {"H153.1": "HELD" if A["matched"] >= A["ceiling"] + 0.01 else "BROKEN" if A["matched"] <= A["unmatched"] else "NEITHER",
                       "H153.2": "HELD" if A["dissent"] >= 0.5 else "BROKEN" if A["dissent"] <= 0.3 else "NEITHER",
                       "H153.3": "HELD" if B3["matched"] >= B3["lin"] - 0.01 else "BROKEN" if B3["lin"] - B3["matched"] >= 0.03 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
