"""Spike 132 (pre-registered in SPIKE_132_REPORT.md): a reduced model of the mechanism. Units move only by their
sigma'-weighted *residual* correlation (local Chow on the residual), the readout is refit by exact logistic
regression, with no co-training, no shared optimiser, no weight decay. Does it predict trained nets?

  python -m experiments.spike132 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike132_raw"
OUT = ROOT / "experiments" / "results" / "spike132.json"
n, K, M, MSEEDS, STEPS, ETA, REFIT = 6, 64, 8, 5, 300, 0.05, 10
XS = (2 * S36.pts(n) - 1).astype(np.float64); XT = np.concatenate([XS, np.ones((K, 1))], 1)


def readout(H, Y, C, iters=25, lam=1e-3):
    """Exact-ish logistic regression of Y on [H, 1] over the care set, batched Newton."""
    B = H.shape[0]; F = np.concatenate([H, np.ones((B, K, 1))], 2); w = np.zeros((B, F.shape[2]))
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        g = np.einsum("bx,bxf->bf", (p - Y) * C, F) + lam * w
        Hs = np.einsum("bx,bxf,bxg->bfg", p * (1 - p) * C, F, F) + lam * np.eye(F.shape[2])
        w = w - np.linalg.solve(Hs, g[..., None])[..., 0]
    return w, F


def run_model(Y, C, seed):
    B = len(Y); rng = np.random.default_rng(seed)
    W = np.concatenate([rng.normal(0, 0.5, (B, M, n)), rng.normal(0, 0.5, (B, M, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    for t in range(STEPS):
        H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); D = 1 - H * H
        if t % REFIT == 0:
            w, F = readout(H, Y, C); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30))); a = w[:, :M]
        else:
            F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        r = (Y - p) * C
        lc = np.sign(a)[:, :, None] * np.einsum("bx,bxh,xn->bhn", r, D, XT)              # local Chow on the residual
        W = W + ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); w, F = readout(H, Y, C)
    out = np.einsum("bxf,bf->bx", F, w) >= 0
    return out, ((out == Y.astype(bool)) | (C == 0)).all(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    tasks = S36.tasks(6)
    nets = json.loads((S36.RAW / "nets_n6_tanh.json").read_text()); out = np.array(nets["out"], bool); fit = np.array(nets["fit"], bool); S = nets["seeds"]
    occ = json.loads((S36.RAW / "occam_n6.json").read_text()); Th = S36.ntk(n, "tanh")
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in tasks for _ in range(MSEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in tasks for _ in range(MSEEDS)], float)
    mo, mf = run_model(Y, C, 13_200)
    g130 = {r["task"]: r for r in json.loads((ROOT / "experiments" / "results" / "spike130_raw" / "rows.json").read_text())["rows"]}
    rows = []
    for i, ((f, c), o) in enumerate(zip(tasks, occ)):
        if o["cost"] is None:
            continue
        held = np.array([not (c >> x) & 1 for x in range(K)])
        N = [out[i * S + j] for j in range(S) if fit[i * S + j]]
        Mo = [mo[i * MSEEDS + j] for j in range(MSEEDS) if mf[i * MSEEDS + j]]
        if not N or not Mo:
            continue
        N = np.array(N)[:, held]; Mo = np.array(Mo)[:, held]
        kp = S36.kpred(Th, n, f, c)[held]; pm = np.array(o["preds"], float).mean(0)[held]; op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        mmaj = Mo.mean(0) > 0.5
        rows.append({"task": i, "agree_model": float((N == mmaj).mean()), "agree_occam": float((N == op).mean()), "agree_kernel": float((N == kp).mean()),
                     "agree_greedy": g130[i]["agree_greedy"] if i in g130 else None, "model_fit_share": len(Mo) / MSEEDS})
    (RAW / "rows.json").write_text(json.dumps({"rows": rows, "model_fit_rate": float(mf.mean())})); print("rows", len(rows), "model fit", float(mf.mean()))


def analyse():
    D = json.loads((RAW / "rows.json").read_text()); R = D["rows"]; m = lambda k: float(np.mean([r[k] for r in R if r[k] is not None]))
    res = {"n_tasks": len(R), "model_fit_rate": D["model_fit_rate"], **{k: m(k) for k in ("agree_model", "agree_occam", "agree_kernel", "agree_greedy")}}
    res["share_of_gap"] = (res["agree_model"] - res["agree_kernel"]) / (res["agree_occam"] - res["agree_kernel"])
    d1 = res["agree_model"] - res["agree_occam"]; d2 = res["agree_model"] - res["agree_greedy"]
    res["verdicts"] = {"H132.1": "HELD" if d1 >= -0.01 else "BROKEN" if res["agree_model"] <= res["agree_kernel"] else "NEITHER",
                       "H132.2": "HELD" if d2 >= 0.02 else "BROKEN" if d2 <= 0 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
