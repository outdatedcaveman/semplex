"""Spike 123 (pre-registered in SPIKE_123_REPORT.md): is the Occam pull kernel adaptation at the exit from the lazy
phase? (a) Does the empirical NTK at step t predict the circuit majority and the trained net? (b) Causal: freeze the
first layer at step t and train only the readout; does the frozen-at-kernel-exit feature map already carry the pull?

  python -m experiments.spike123 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike103 as S103

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike123_raw"
OUT = ROOT / "experiments" / "results" / "spike123.json"
n, K, M, SEEDS = 6, 64, 8, 10
CKPT = (0, 10, 30, 60, 100, 200, 300, 1000, 3000)
FREEZE = (0, 30, 100, 300)
P01 = S36.pts(n); XS = (2 * P01 - 1).astype(np.float64)


def train(TK, seed, freeze_at=None, init=None):
    """Spike 36 recipe; records params at CKPT. If freeze_at is set, W1/b1 stop updating after that step."""
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; lr = 0.03
    snaps = {0: {k: v.copy() for k, v in p.items()}}
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h = np.tanh(pre); d = 1 - h * h; z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            if freeze_at is not None and t > freeze_at and k in ("W1", "b1"):
                continue
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
        if t in CKPT:
            snaps[t] = {k: v.copy() for k, v in p.items()}
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    out = (np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    return snaps, out, fit


def entk(p, b):
    """Empirical NTK of net b on all 64 inputs: J J^T with J = d logit / d params."""
    pre = XS @ p["W1"][b].T + p["b1"][b]; h = np.tanh(pre); d = 1 - h * h
    gW1 = (p["W2"][b] * d)[:, :, None] * XS[:, None, :]
    J = np.concatenate([gW1.reshape(K, -1), p["W2"][b] * d, h, np.ones((K, 1))], axis=1)
    return J @ J.T


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK = S103.tasks(); occ = json.loads((S36.RAW / "occam_n6.json").read_text()); occ = [o for o in occ if o["cost"] == 3][:len(TK)]
    snaps, out, fit = train(TK, 12_300)
    frozen = {fa: train(TK, 12_300, freeze_at=fa) for fa in FREEZE}
    Th = S36.ntk(n, "tanh"); rows = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        held = np.array([not (c >> x) & 1 for x in range(K)])
        kp = S36.kpred(Th, n, f, c)[held]; pm = np.array(o["preds"], float).mean(0)[held]
        op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        for j in range(SEEDS):
            b = i * SEEDS + j
            if not fit[b]:
                continue
            net = out[b][held]; r = {"task": i, "seed": j, "net_occam": float((net == op).mean()), "net_kernel": float((net == kp).mean()),
                                    "entk": {}, "freeze": {}}
            for t in CKPT:
                pk = S36.kpred(entk(snaps[t], b), n, f, c)[held]
                r["entk"][str(t)] = {"occam": float((pk == op).mean()), "net": float((pk == net).mean())}
            for fa in FREEZE:
                _, fo, ff = frozen[fa]
                r["freeze"][str(fa)] = {"fit": bool(ff[b]), "occam": float((fo[b][held] == op).mean()), "kernel": float((fo[b][held] == kp).mean())}
            rows.append(r)
    (RAW / "rows.json").write_text(json.dumps(rows)); print("rows", len(rows), "fit", float(fit.mean()))


def analyse():
    R = json.loads((RAW / "rows.json").read_text())
    m = lambda xs: float(np.mean(xs))
    ek = {t: {"occam": m([r["entk"][str(t)]["occam"] for r in R]), "net": m([r["entk"][str(t)]["net"] for r in R])} for t in CKPT}
    full_pull = m([r["net_occam"] - r["net_kernel"] for r in R])
    fz = {}
    for fa in FREEZE:
        ok = [r for r in R if r["freeze"][str(fa)]["fit"]]
        fz[fa] = {"n_fit": len(ok), "occam": m([r["freeze"][str(fa)]["occam"] for r in ok]), "kernel": m([r["freeze"][str(fa)]["kernel"] for r in ok]),
                  "pull": m([r["freeze"][str(fa)]["occam"] - r["freeze"][str(fa)]["kernel"] for r in ok])}
    res = {"n_nets": len(R), "net_occam": m([r["net_occam"] for r in R]), "net_kernel": m([r["net_kernel"] for r in R]), "full_pull": full_pull,
           "entk": ek, "freeze": fz}
    d1 = ek[100]["net"] - ek[0]["net"]; d2 = ek[100]["occam"] - ek[0]["occam"]
    gain = ek[3000]["net"] - ek[0]["net"]; frac = (ek[100]["net"] - ek[0]["net"]) / gain if gain > 1e-9 else None
    rec100 = fz[100]["pull"] / full_pull if full_pull > 1e-9 else None; rec0 = fz[0]["pull"] / full_pull if full_pull > 1e-9 else None
    res.update({"d_entk100_net": d1, "d_entk100_occam": d2, "frac_adaptation_by_100": frac, "recovery_freeze100": rec100, "recovery_freeze0": rec0})
    tri = lambda v, hi, lo: "NO VERDICT" if v is None else "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    v4 = "NO VERDICT" if rec100 is None else "HELD" if rec100 >= 0.8 and rec0 <= 0.2 else "BROKEN" if rec100 <= 0.3 else "NEITHER"
    res["verdicts"] = {"H123.1": tri(d1, 0.05, 0.0), "H123.2": tri(d2, 0.05, 0.0), "H123.3": tri(frac, 0.9, 0.5), "H123.4": v4}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
