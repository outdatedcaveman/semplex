"""Spike 139 (pre-registered in SPIKE_139_REPORT.md): does the reduced flow select minimum-cost completions? n = 4, exhaustive.

  python -m experiments.spike139 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike139_raw"
OUT = ROOT / "experiments" / "results" / "spike139.json"
n, K, M, SEEDS, MSEEDS, ETA, REFIT = 4, 16, 8, 10, 5, 0.05, 10
XS = (2 * S36.pts(n) - 1).astype(np.float64); XT = np.concatenate([XS, np.ones((K, 1))], 1)


def table():
    from cerp import atlas
    return np.asarray(atlas.build_all(4)[4].hi).astype(int)


def make_tasks(hi):
    rng = np.random.default_rng(13_900); T = []
    for cost in (3, 4):
        fs = rng.choice(np.flatnonzero(hi == cost), 100, replace=False)
        for f in fs:
            r = np.random.default_rng(13_901 + len(T)); seen = r.choice(K, 12, replace=False)
            T.append((int(f), int(sum(1 << int(x) for x in seen)), cost))
    return T


def readout(H, Y, C, iters=25, lam=1e-3):
    B = H.shape[0]; F = np.concatenate([H, np.ones((B, K, 1))], 2); w = np.zeros((B, F.shape[2]))
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        g = np.einsum("bx,bxf->bf", (p - Y) * C, F) + lam * w
        Hs = np.einsum("bx,bxf,bxg->bfg", p * (1 - p) * C, F, F) + lam * np.eye(F.shape[2])
        w = w - np.linalg.solve(Hs, g[..., None])[..., 0]
    return w, F


def flow(Y, C, seed, checkpoints=(300, 3000)):
    B = len(Y); rng = np.random.default_rng(seed)
    W = np.concatenate([rng.normal(0, 0.5, (B, M, n)), rng.normal(0, 0.5, (B, M, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    res = {}
    for t in range(max(checkpoints) + 1):
        H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); D = 1 - H * H
        if t in checkpoints:
            w, F = readout(H, Y, C); o = np.einsum("bxf,bf->bx", F, w) >= 0
            res[t] = (o, ((o == Y.astype(bool)) | (C == 0)).all(1))
            if t == max(checkpoints):
                break
        if t % REFIT == 0:
            w, F = readout(H, Y, C); a = w[:, :M]
        F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        lc = np.sign(a)[:, :, None] * np.einsum("bx,bxh,xn->bhn", (Y - p) * C, D, XT)
        W = W + ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    return res


def bits(o):
    return (o.astype(np.int64) << np.arange(K)).sum(1)


def run():
    RAW.mkdir(parents=True, exist_ok=True); hi = table(); T = make_tasks(hi); TK = [(f, c) for f, c, _ in T]
    out, fit = S36.train(n, TK, "tanh", SEEDS, M, 0.03, 0.5, 13_910)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(MSEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(MSEEDS)], float)
    R = flow(Y, C, 13_920)
    (RAW / "runs.json").write_text(json.dumps({"tasks": T, "nets": bits(out).tolist(), "nets_fit": fit.tolist(),
        "flow300": bits(R[300][0]).tolist(), "fit300": R[300][1].tolist(), "flow3000": bits(R[3000][0]).tolist(), "fit3000": R[3000][1].tolist()}))
    print("nets fit", float(fit.mean()), "flow fit", float(R[300][1].mean()), float(R[3000][1].mean()))


def analyse():
    hi = table(); D = json.loads((RAW / "runs.json").read_text()); T = D["tasks"]
    acc = {k: [] for k in ("nets", "flow300", "flow3000")}; exc = {k: [] for k in acc}; base = []; stab = []; agree = []
    for i, (f, c, cost) in enumerate(T):
        held = [x for x in range(K) if not (c >> x) & 1]
        comps = [(f & c) | sum(((s >> j) & 1) << x for j, x in enumerate(held)) for s in range(16)]
        cc = np.array([hi[g] for g in comps]); m = cc.min(); base.append(float((cc == m).mean()))
        sets = {"nets": [D["nets"][i * SEEDS + j] for j in range(SEEDS) if D["nets_fit"][i * SEEDS + j]],
                "flow300": [D["flow300"][i * MSEEDS + j] for j in range(MSEEDS) if D["fit300"][i * MSEEDS + j]],
                "flow3000": [D["flow3000"][i * MSEEDS + j] for j in range(MSEEDS) if D["fit3000"][i * MSEEDS + j]]}
        for k, L in sets.items():
            if L:
                acc[k].append(float(np.mean([hi[g] == m for g in L]))); exc[k].append(float(np.mean([hi[g] - m for g in L])))
        for j in range(MSEEDS):
            if D["fit300"][i * MSEEDS + j] and D["fit3000"][i * MSEEDS + j]:
                stab.append(D["flow300"][i * MSEEDS + j] == D["flow3000"][i * MSEEDS + j])
        if sets["nets"] and sets["flow300"]:
            fm = np.array([[(g >> x) & 1 for x in held] for g in sets["flow300"]]).mean(0) > 0.5
            agree.append(float(np.mean([[((g >> x) & 1) == fm[t] for t, x in enumerate(held)] for g in sets["nets"]])))
    res = {"n_tasks": len(T), "baseline": float(np.mean(base)), **{f"occ_{k}": float(np.mean(v)) for k, v in acc.items()},
           **{f"excess_{k}": float(np.mean(v)) for k, v in exc.items()}, "stable": float(np.mean(stab)), "agree_flow_nets": float(np.mean(agree)),
           "fit": {"nets": float(np.mean(D["nets_fit"])), "flow300": float(np.mean(D["fit300"])), "flow3000": float(np.mean(D["fit3000"]))}}
    b = res["baseline"]; o = res["occ_flow300"]; dn = abs(o - res["occ_nets"])
    res["verdicts"] = {"H139.1": "HELD" if o >= b + 0.30 else "BROKEN" if o <= b + 0.05 else "NEITHER",
                       "H139.2": "HELD" if dn <= 0.05 else "BROKEN" if dn >= 0.15 else "NEITHER",
                       "H139.3": "HELD" if res["stable"] >= 0.95 else "BROKEN" if res["stable"] < 0.80 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
