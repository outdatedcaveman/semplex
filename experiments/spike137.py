"""Spike 137 (pre-registered in SPIKE_137_REPORT.md): the reduced mechanism at width 32 and 128.

  python -m experiments.spike137 nets | model | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike132 as S132

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike137_raw"
OUT = ROOT / "experiments" / "results" / "spike137.json"
n, K, SEEDS = 6, 64, 10
WIDTHS = (32, 128)
XT = S132.XT


def sig(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def run_model(Y, C, seed, M, chunk=300):
    outs, fits = [], []
    for s0 in range(0, len(Y), chunk):
        y, c = Y[s0:s0 + chunk], C[s0:s0 + chunk]; B = len(y); rng = np.random.default_rng(seed + s0)
        W = np.concatenate([rng.normal(0, 0.5, (B, M, n)), rng.normal(0, 0.5, (B, M, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
        for t in range(S132.STEPS):
            H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); D = 1 - H * H
            if t % S132.REFIT == 0:
                w, F = S132.readout(H, y, c); a = w[:, :M]
            F = np.concatenate([H, np.ones((B, K, 1))], 2); p = sig(np.einsum("bxf,bf->bx", F, w))
            lc = np.sign(a)[:, :, None] * np.einsum("bx,bxh,xn->bhn", (y - p) * c, D, XT)
            W = W + S132.ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
        H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); w, F = S132.readout(H, y, c)
        o = np.einsum("bxf,bf->bx", F, w) >= 0
        outs.append(o); fits.append(((o == y.astype(bool)) | (c == 0)).all(1))
    return np.concatenate(outs), np.concatenate(fits)


def YC(tasks, reps):
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in tasks for _ in range(reps)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in tasks for _ in range(reps)], float)
    return Y, C


def nets():
    RAW.mkdir(parents=True, exist_ok=True); tasks = S36.tasks(6)
    for m in WIDTHS:
        f = RAW / f"nets_m{m}.json"
        if f.exists():
            continue
        outs, fits = [], []
        for s0 in range(0, len(tasks), 50):
            o, ft = S36.train(n, tasks[s0:s0 + 50], "tanh", SEEDS, m, 0.03, 0.5, 13_700 + m + s0)
            outs.append(o); fits.append(ft); print("nets", m, s0, float(ft.mean()), flush=True)
        o, ft = np.concatenate(outs), np.concatenate(fits)
        f.write_text(json.dumps({"out": o.astype(int).tolist(), "fit": ft.tolist(), "seeds": SEEDS}))


def model():
    RAW.mkdir(parents=True, exist_ok=True); tasks = S36.tasks(6); Y, C = YC(tasks, S132.MSEEDS)
    for m in WIDTHS:
        f = RAW / f"model_m{m}.json"
        if f.exists():
            continue
        o, ft = run_model(Y, C, 13_750 + m, m)
        f.write_text(json.dumps({"out": o.astype(int).tolist(), "fit": ft.tolist()})); print("model", m, float(ft.mean()), flush=True)


def analyse():
    tasks = S36.tasks(6); occ = json.loads((S36.RAW / "occam_n6.json").read_text()); Th = S36.ntk(n, "tanh"); MS = S132.MSEEDS
    res = {"widths": {}}
    for m in WIDTHS:
        N_ = json.loads((RAW / f"nets_m{m}.json").read_text()); Mo_ = json.loads((RAW / f"model_m{m}.json").read_text())
        out = np.array(N_["out"], bool); fit = np.array(N_["fit"], bool); mo = np.array(Mo_["out"], bool); mf = np.array(Mo_["fit"], bool)
        rows = []
        for i, ((f, c), o) in enumerate(zip(tasks, occ)):
            if o["cost"] is None:
                continue
            held = np.array([not (c >> x) & 1 for x in range(K)])
            N = out[[i * SEEDS + j for j in range(SEEDS) if fit[i * SEEDS + j]]][:, held]
            M = mo[[i * MS + j for j in range(MS) if mf[i * MS + j]]][:, held]
            if len(N) < 6 or len(M) == 0:
                continue
            kp = S36.kpred(Th, n, f, c)[held]; pm = np.array(o["preds"], float).mean(0)[held]
            op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
            rows.append({"model": float((N == (M.mean(0) > 0.5)).mean()), "occam": float((N == op).mean()), "kernel": float((N == kp).mean()),
                         "ceiling": float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)]))})
        r = {k: float(np.mean([x[k] for x in rows])) for k in ("model", "occam", "kernel", "ceiling")}
        r.update({"n_tasks": len(rows), "net_fit": float(fit.mean()), "model_fit": float(mf.mean()), "over_ceiling": r["model"] / r["ceiling"]})
        res["widths"][str(m)] = r
    W = res["widths"]; hv = lambda x: "HELD" if x >= 0.98 else "BROKEN" if x <= 0.93 else "NEITHER"
    d = [W[str(m)]["model"] - W[str(m)]["occam"] for m in WIDTHS]
    res["verdicts"] = {"H137.1": hv(W["32"]["over_ceiling"]), "H137.2": hv(W["128"]["over_ceiling"]),
                       "H137.3": "HELD" if all(x >= 0.01 for x in d) else "BROKEN" if any(x <= 0 for x in d) else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"nets": nets, "model": model, "analyse": analyse}[sys.argv[1]]()
