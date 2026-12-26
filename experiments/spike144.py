"""Spike 144 (pre-registered in SPIKE_144_REPORT.md): self-consistency of the flow's completion with its feature kernel.

  python -m experiments.spike144 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike139 as S139

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike144_raw"
OUT = ROOT / "experiments" / "results" / "spike144.json"
n, K, M, MS = 4, 16, 8, 5
TIMES = (0, 30, 100, 300)
XS, XT = S139.XS, S139.XT


def kernel_pred(H, D, a, Y, C):
    B = H.shape[0]; G = XT @ XT.T
    Kn = np.einsum("bxh,byh->bxy", H, H) + 1 + np.einsum("bxh,byh,bh->bxy", D, D, a ** 2) * G[None]
    out = np.zeros((B, K), bool)
    for b in range(B):
        s = C[b].astype(bool); Ks = Kn[b][np.ix_(s, s)]; lam = 1e-6 * np.mean(np.diag(Ks))
        out[b] = Kn[b][:, s] @ np.linalg.solve(Ks + lam * np.eye(s.sum()), 2 * Y[b, s] - 1) >= 0
    return out


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    T = S139.make_tasks(S139.table()); TK = [(f, c) for f, c, _ in T]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(MS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(MS)], float)
    B = len(Y); rng = np.random.default_rng(13_920)
    W = np.concatenate([rng.normal(0, 0.5, (B, M, n)), rng.normal(0, 0.5, (B, M, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    rec = {}
    for t in range(max(TIMES) + 1):
        H = np.tanh(np.einsum("bhn,xn->bxh", W, XT)); D = 1 - H * H
        if t in TIMES:
            w, F = S139.readout(H, Y, C); o = np.einsum("bxf,bf->bx", F, w) >= 0
            rec[t] = {"kpred": kernel_pred(H, D, w[:, :M], Y, C), "out": o, "fit": ((o == Y.astype(bool)) | (C == 0)).all(1)}
            if t == max(TIMES):
                break
        if t % S139.REFIT == 0:
            w, F = S139.readout(H, Y, C); a = w[:, :M]
        F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        lc = np.sign(a)[:, :, None] * np.einsum("bx,bxh,xn->bhn", (Y - p) * C, D, XT)
        W = W + S139.ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    (RAW / "rec.json").write_text(json.dumps({str(t): {k: v.astype(int).tolist() for k, v in r.items()} for t, r in rec.items()}))
    print("fit300", float(rec[300]["fit"].mean()))


def analyse():
    hi = S139.table(); T = S139.make_tasks(hi); R = json.loads((RAW / "rec.json").read_text())
    S139D = json.loads((S139.RAW / "runs.json").read_text())
    fin = np.array(R["300"]["out"], bool); fit = np.array(R["300"]["fit"], bool)
    same_as_139 = float(np.mean(np.array(S139D["flow300"]) == (fin.astype(np.int64) << np.arange(K)).sum(1)))
    held = np.array([[not (c >> x) & 1 for x in range(K)] for f, c, _ in T for _ in range(MS)])
    res = {"identical_to_spike139": same_as_139, "fit300": float(fit.mean())}
    for t in TIMES:
        kp = np.array(R[str(t)]["kpred"], bool)
        ok = np.array([(kp[b][held[b]] == fin[b][held[b]]).all() for b in range(len(fin))])
        res[f"self_{t}"] = float(ok[fit].mean())
        if t == 300:
            comp = (fin.astype(np.int64) << np.arange(K)).sum(1)
            mins = []
            for i, (f, c, _) in enumerate(T):
                hl = [x for x in range(K) if not (c >> x) & 1]
                m = min(hi[(f & c) | sum(((s >> j) & 1) << x for j, x in enumerate(hl))] for s in range(16))
                mins += [m] * MS
            nonmin = np.array([hi[g] > m for g, m in zip(comp, mins)])
            res["self_300_nonminimal_runs"] = float(ok[fit & nonmin].mean()) if (fit & nonmin).any() else None
            res["n_nonminimal_runs"] = int((fit & nonmin).sum())
    res["verdicts"] = {"H144.1": "HELD" if res["self_300"] >= 0.95 else "BROKEN" if res["self_300"] < 0.80 else "NEITHER",
                       "H144.2": "HELD" if res["self_100"] >= 0.85 else "BROKEN" if res["self_100"] <= 0.60 else "NEITHER",
                       "H144.3": "HELD" if res["self_0"] <= 0.70 else "BROKEN" if res["self_0"] >= 0.90 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
