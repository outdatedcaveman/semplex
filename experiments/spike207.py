"""Spike 207 (pre-registered in SPIKE_207_REPORT.md): does momentum or weight decay in the flow remove its ReLU bias?

  python -m experiments.spike207 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import pearsonr

from experiments import spike36 as S36
from experiments import spike177 as S177
from experiments import spike185 as S185

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike207_raw"
OUT = ROOT / "experiments" / "results" / "spike207.json"
VARIANTS = {"base": {}, "momentum": {"beta": 0.9}, "decay": {"decay": 0.03 * 0.05}, "both": {"beta": 0.9, "decay": 0.03 * 0.05}}


def flow(n, a, TK, m, seed, beta=0.0, decay=0.0, steps=300, eta=0.05, refit=10):
    K = 1 << n; XT = np.c_[(2 * S36.pts(n) - 1).astype(float), np.ones(K)]; MS = S177.MS
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(MS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(MS)], float)
    B = len(Y); rng = np.random.default_rng(seed)
    W = np.concatenate([rng.normal(0, 0.5, (B, m, n)), rng.normal(0, 0.5, (B, m, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    v = np.zeros_like(W)
    for t in range(steps):
        H, D = S177.act(np.einsum("bhn,xn->bxh", W, XT), a)
        if t % refit == 0:
            w, F = S177.readout(H, Y, C); A = w[:, :m]
        F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        lc = np.sign(A)[:, :, None] * np.einsum("bx,bxh,xn->bhn", (Y - p) * C, D, XT)
        d = lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12)
        v = beta * v + (1 - beta) * d if beta else d                     # momentum on the normalised direction
        W = W + eta * v * nrm
        nrm = nrm * (1 - decay)                                          # weight decay shrinks the step scale
    H, _ = S177.act(np.einsum("bhn,xn->bxh", W, XT), a); w, F = S177.readout(H, Y, C)
    return np.einsum("bxf,bf->bx", F, w) >= 0


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, kw in VARIANTS.items():
        f = RAW / f"{name}.json"
        if f.exists():
            continue
        res = {}
        for n, a, m in S185.CELLS:
            TK, occ = S185.tasks(n, *S185.FRESH); ok = S177.occam_kernel(n, a, TK, occ)
            fo = flow(n, a, TK, m, 18_500 + 10 * n + (a == "relu") + m, **kw)
            fr, per = S185.per_run_fraction(fo, TK, ok, n); res[f"n{n}_{a}_m{m}"] = {"pred": fr, "per_task": per}
        f.write_text(json.dumps(res)); print(name, {k: round(v["pred"], 3) for k, v in res.items()}, flush=True)


def analyse():
    act = json.loads(S185.OUT.read_text())["cells"]; out = {}
    for name in VARIANTS:
        V = json.loads((RAW / f"{name}.json").read_text()); br, bt, pp, aa = [], [], [], []
        for n, a, m in S185.CELLS:
            key = f"n{n}_{a}_m{m}"; b = V[key]["pred"] - act[key]["actual"]; (br if a == "relu" else bt).append(b)
            TK, occ = S185.tasks(n, *S185.FRESH); ok = S177.occam_kernel(n, a, TK, occ)
            D = json.loads((S185.RAW / f"nets_{key}.json").read_text()); _, per = S185.actual(n, a, TK, ok, np.array(D["out"]).astype(bool), np.array(D["fit"]))
            for (pd, ps), (d, s) in zip(V[key]["per_task"], per):
                if pd >= 3 and d >= 3:
                    pp.append(ps / pd); aa.append(s / d)
        out[name] = {"bias_relu": float(np.mean(br)), "bias_tanh": float(np.mean(bt)), "r": float(pearsonr(pp, aa)[0])}
    b0 = out["base"]["bias_relu"]
    good = [k for k, v in out.items() if k != "base" and abs(v["bias_relu"]) <= abs(b0) / 2 and abs(v["bias_tanh"]) <= 0.01 and v["r"] >= 0.9]
    res = {"variants": out, "fixing_variants": good, "verdicts": {"H207.1": "HELD" if good else "BROKEN"}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
