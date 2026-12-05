"""Spike 133 (pre-registered in SPIKE_133_REPORT.md): ceiling and ablations for the reduced mechanism (P255).
Ceiling: majority of 5 other trained seeds. Ablations: no locality (sigma' -> 1), no residual (y - 1/2 instead of y - p).

  python -m experiments.spike133 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike132 as S132

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike133_raw"
OUT = ROOT / "experiments" / "results" / "spike133.json"
n, K, M = 6, 64, 8
XT = S132.XT


def run_variant(Y, C, seed, local=True, residual=True):
    B = len(Y); rng = np.random.default_rng(seed)
    W = np.concatenate([rng.normal(0, 0.5, (B, M, n)), rng.normal(0, 0.5, (B, M, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    for t in range(S132.STEPS):
        H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); D = (1 - H * H) if local else np.ones_like(H)
        if t % S132.REFIT == 0:
            w, F = S132.readout(H, Y, C); a = w[:, :M]
        F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        r = ((Y - p) if residual else (Y - 0.5)) * C
        lc = np.sign(a)[:, :, None] * np.einsum("bx,bxh,xn->bhn", r, D, XT)
        W = W + S132.ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); w, F = S132.readout(H, Y, C)
    out = np.einsum("bxf,bf->bx", F, w) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    tasks = S36.tasks(6)
    nets = json.loads((S36.RAW / "nets_n6_tanh.json").read_text()); out = np.array(nets["out"], bool); fit = np.array(nets["fit"], bool); S = nets["seeds"]
    occ = json.loads((S36.RAW / "occam_n6.json").read_text())
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in tasks for _ in range(S132.MSEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in tasks for _ in range(S132.MSEEDS)], float)
    V = {"full": S132.run_model(Y, C, 13_200), "no_local": run_variant(Y, C, 13_200, local=False), "no_residual": run_variant(Y, C, 13_200, residual=False)}
    rows = []
    for i, ((f, c), o) in enumerate(zip(tasks, occ)):
        if o["cost"] is None:
            continue
        held = np.array([not (c >> x) & 1 for x in range(K)])
        idx = [i * S + j for j in range(S) if fit[i * S + j]]
        if len(idx) < 6:
            continue
        N = out[idx][:, held]
        # ceiling: each of the first 5 nets against the majority of 5 others (leave-one-out over a disjoint half)
        ceil = float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(min(5, len(N)))]))
        r = {"task": i, "ceiling": ceil}
        for v, (mo, mf) in V.items():
            Mo = [mo[i * S132.MSEEDS + j] for j in range(S132.MSEEDS) if mf[i * S132.MSEEDS + j]]
            r[v] = float((N == (np.array(Mo)[:, held].mean(0) > 0.5)).mean()) if Mo else None
            r[f"{v}_fitshare"] = len(Mo) / S132.MSEEDS
        rows.append(r)
    (RAW / "rows.json").write_text(json.dumps(rows)); print("rows", len(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text())
    m = lambda k: float(np.mean([r[k] for r in R if r[k] is not None]))
    res = {"n_tasks": len(R), "ceiling": m("ceiling"), **{v: m(v) for v in ("full", "no_local", "no_residual")},
           **{f"{v}_fitshare": m(f"{v}_fitshare") for v in ("full", "no_local", "no_residual")}}
    res["full_over_ceiling"] = res["full"] / res["ceiling"]
    res["verdicts"] = {"H133.1": "HELD" if res["full_over_ceiling"] >= 0.98 else "BROKEN" if res["full_over_ceiling"] <= 0.93 else "NEITHER",
                       "H133.2": "HELD" if res["full"] - res["no_local"] >= 0.02 else "BROKEN" if res["full"] - res["no_local"] <= 0 else "NEITHER",
                       "H133.3": "HELD" if res["full"] - res["no_residual"] >= 0.05 else "BROKEN" if res["full"] - res["no_residual"] <= 0 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
