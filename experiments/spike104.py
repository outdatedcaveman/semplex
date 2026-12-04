"""Spike 104 (pre-registered in SPIKE_104_REPORT.md): prequential epiplexity (Finzi et al., arXiv:2601.03220) as an
atlas coordinate and as an account of Spike 101's kernel-like datasets.

  python -m experiments.spike104 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import rankdata, spearmanr

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike104_raw"
OUT = ROOT / "experiments" / "results" / "spike104.json"
M, SEEDS, STEPS, LR = 8, 5, 3000, 0.01


def online(X, Y, idx, seed):
    """Online (batch 1) training of B independent width-8 tanh nets; X (B, K, n) inputs in +-1, Y (B, K) labels,
    idx (B, STEPS) the sampled stream. Returns the prequential code length S (nats, area of the online loss above the
    final model's loss on the same stream) and the final model's total loss H on the stream."""
    B, K, n = X.shape
    rng = np.random.default_rng(seed)
    W1 = rng.normal(0, 0.5, (B, M, n)); b1 = rng.normal(0, 0.5, (B, M)); W2 = rng.normal(0, 0.5, (B, M)); b2 = np.zeros(B)
    ps = [W1, b1, W2, b2]; mo = [np.zeros_like(p) for p in ps]; ve = [np.zeros_like(p) for p in ps]
    bi = np.arange(B); online_loss = np.zeros((B, STEPS))
    for t in range(STEPS):
        x = X[bi, idx[:, t]]; y = Y[bi, idx[:, t]]
        pre = np.einsum("bhn,bn->bh", W1, x) + b1; h = np.tanh(pre); z = (h * W2).sum(1) + b2
        p = 1 / (1 + np.exp(-np.clip(z, -60, 60)))
        online_loss[:, t] = -(y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12))
        dz = p - y
        g = [np.einsum("bh,bn->bhn", dz[:, None] * W2 * (1 - h * h), x), dz[:, None] * W2 * (1 - h * h), dz[:, None] * h, dz]
        for k in range(4):
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            ps[k] -= LR * (mo[k] / (1 - 0.9 ** (t + 1))) / (np.sqrt(ve[k] / (1 - 0.999 ** (t + 1))) + 1e-8)
        W1, b1, W2, b2 = ps
    pre = np.einsum("bhn,bkn->bkh", W1, X) + b1[:, None, :]; z = (np.tanh(pre) * W2[:, None, :]).sum(2) + b2[:, None]
    p = 1 / (1 + np.exp(-np.clip(z, -60, 60))); fl = -(Y * np.log(p + 1e-12) + (1 - Y) * np.log(1 - p + 1e-12))
    final = fl[bi[:, None], idx]
    return (online_loss - final).sum(1), final.sum(1)


def atlas_part():
    from cerp import atlas
    T = atlas.build_all(4)[4]
    reps = sorted({int(c) for c in np.unique(T.canon)})
    reps = [r for r in reps if r not in (0, (1 << 16) - 1)]
    P = np.array([[(x >> i) & 1 for i in range(4)] for x in range(16)]); Xs = 2.0 * P - 1
    Y = np.array([[(f >> x) & 1 for x in range(16)] for f in reps for _ in range(SEEDS)], float)
    X = np.broadcast_to(Xs, (len(Y), 16, 4)).copy()
    idx = np.random.default_rng(10_400).integers(0, 16, (len(Y), STEPS))
    S, H = online(X, Y, idx, 10_401)
    rows = [{"f": f, "neurons": int(T.hi[f]), "ones": bin(f).count("1"),
             "S": float(np.median(S[i * SEEDS:(i + 1) * SEEDS])), "H": float(np.median(H[i * SEEDS:(i + 1) * SEEDS]))} for i, f in enumerate(reps)]
    return rows


def real_part():
    from experiments import spike101 as S101
    rows = {}
    for di, name in enumerate(S101.DATASETS):
        Xr, yr = S101.load(name)
        _, _, top = S101.real_function(Xr, yr)
        B = (Xr[:, top] > np.median(Xr[:, top], 0)).astype(float) * 2 - 1
        N = len(yr)
        X = np.broadcast_to(B, (SEEDS, N, 6)).copy(); Y = np.broadcast_to(yr.astype(float), (SEEDS, N)).copy()
        idx = np.random.default_rng(10_410 + di).integers(0, N, (SEEDS, STEPS))
        S, H = online(X, Y, idx, 10_420 + di)
        rows[name] = {"S": float(np.median(S)), "H": float(np.median(H)), "struct_frac": float(np.median(S / (S + H)))}
    return rows


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "atlas.json").write_text(json.dumps(atlas_part()))
    (RAW / "real.json").write_text(json.dumps(real_part()))
    print("done")


def analyse():
    A = json.loads((RAW / "atlas.json").read_text()); R = json.loads((RAW / "real.json").read_text())
    S = np.array([r["S"] for r in A]); C = np.array([r["neurons"] for r in A]); bal = np.array([abs(r["ones"] - 8) for r in A])
    rho = float(spearmanr(S, C)[0])
    def resid(v, c):
        rv, rc = rankdata(v), rankdata(c); beta = np.polyfit(rc, rv, 1); return rv - np.polyval(beta, rc)
    rho_part = float(spearmanr(resid(S, bal), resid(C, bal))[0])
    order = sorted(R, key=lambda k: R[k]["struct_frac"])
    kl = {"breast_cancer", "diabetes"}
    v3 = "HELD" if set(order[:2]) == kl else "BROKEN" if not (kl & set(order[:3])) else "NEITHER"
    tri = lambda v, hi, lo: "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    res = {"n_classes": len(A), "rho_epiplexity_cost": rho, "rho_partial_balance": rho_part,
           "mean_S_by_cost": {int(c): float(S[C == c].mean()) for c in np.unique(C)},
           "real": R, "real_order_low_to_high_struct_frac": order,
           "verdicts": {"H104.1": tri(rho, 0.5, 0.2), "H104.2": tri(rho_part, 0.4, 0.1), "H104.3": v3}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
