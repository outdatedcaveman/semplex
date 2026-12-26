"""Spike 122 (pre-registered in SPIKE_122_REPORT.md): the dynamics of the Occam pull. During training, when do
hidden units lock onto the minimum circuit's hyperplanes, in which order, and does locking precede the pull?

  python -m experiments.spike122 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr, rankdata

from experiments import spike36 as S36
from experiments import spike103 as S103

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike122_raw"
OUT = ROOT / "experiments" / "results" / "spike122.json"
n, K, M, SEEDS = 6, 64, 8, 10
CKPT = (0, 3, 10, 30, 60, 100, 200, 300, 600, 1000, 2000, 3000)
P01 = S36.pts(n)


def train_ckpt(TK, seed):
    """Spike 36 recipe (identical to spike103.train), recording hidden activations and outputs at checkpoints."""
    XS = (2 * P01 - 1).astype(np.float32)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], np.float32)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], np.float32)
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, M)).astype(np.float32),
         "W2": rng.normal(0, 0.5, (B, M)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; lr = 0.03
    Hs, Os = {}, {}
    def snap(t):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; h = np.tanh(pre)
        Hs[t] = h.copy(); Os[t] = (np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]) >= 0
    snap(0)
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, "tanh"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
        if t in CKPT:
            snap(t)
    fit = ((Os[3000] == Y.astype(bool)) | (C == 0)).all(1)
    return Hs, Os, fit


def unit_lock(H, u):
    """max over net units of |corr| with circuit unit profile u (all 64 inputs)."""
    return float(S103._corrs(H, np.array(u)).max())


def first_reach(series, frac):
    final = series[-1]
    if final <= 1e-9:
        return None
    for t, v in zip(CKPT, series):
        if v >= frac * final:
            return t
    return None


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK = S103.tasks(); circ = json.loads((S103.RAW / "circuits.json").read_text())
    occ = json.loads((S36.RAW / "occam_n6.json").read_text()); occ = [o for o in occ if o["cost"] == 3][:len(TK)]
    Hs, Os, fit = train_ckpt(TK, 12_200)
    Th = S36.ntk(n, "tanh"); rows = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        if not circ[i]:
            continue
        held = np.array([not (c >> x) & 1 for x in range(K)]); seen = ~held
        kp = S36.kpred(Th, n, f, c)[held]; pm = np.array(o["preds"], float).mean(0)[held]
        op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        y = np.array([(f >> x) & 1 for x in range(K)], float)
        for j in range(SEEDS):
            b = i * SEEDS + j
            if not fit[b]:
                continue
            best = max(circ[i], key=lambda cc: np.mean([unit_lock(Hs[3000][b], u) for u in cc]))
            locks = [[unit_lock(Hs[t][b], u) for t in CKPT] for u in best]
            pull = [float((Os[t][b][held] == op).mean() - (Os[t][b][held] == kp).mean()) for t in CKPT]
            labcorr = [abs(float(np.corrcoef(np.array(u)[seen], y[seen])[0, 1])) if np.std(np.array(u)[seen]) > 0 else 0.0 for u in best]
            rows.append({"task": i, "seed": j, "locks": locks, "pull": pull, "agree_occam_final": float((Os[3000][b][held] == op).mean()),
                         "label_corr": labcorr})
    (RAW / "rows.json").write_text(json.dumps({"ckpt": CKPT, "fit": float(fit.mean()), "rows": rows}))
    print("rows", len(rows), "fit", float(fit.mean()))


def analyse():
    D = json.loads((RAW / "rows.json").read_text()); R = D["rows"]
    before, order_ok, order_n, staged = 0, 0, 0, 0; n_both = 0
    lock_final, occ_final, task = [], [], []
    for r in R:
        L = np.array(r["locks"]); mean_lock = L.mean(0)
        tL = first_reach(mean_lock - mean_lock[0], 0.9) if mean_lock[-1] > mean_lock[0] else None
        pull = np.array(r["pull"]); tO = first_reach(pull - min(pull[0], 0), 0.5) if pull[-1] > 0 else None
        if tL is not None and tO is not None:
            n_both += 1; before += int(tL <= tO)
        t1 = [first_reach(L[k] - L[k][0], 0.9) if L[k][-1] > L[k][0] else None for k in range(2)]
        if None not in t1 and t1[0] != t1[1]:
            order_n += 1
            first = int(np.argmin(t1)); pred = int(np.argmax(r["label_corr"]))
            order_ok += int(first == pred)
            lo, hi = sorted(t1); staged += int(hi >= 2 * max(lo, 1))
        lock_final.append(mean_lock[-1]); occ_final.append(r["agree_occam_final"]); task.append(r["task"])
    lock_final, occ_final, task = map(np.array, (lock_final, occ_final, task))
    rl, ro = np.zeros(len(task)), np.zeros(len(task))
    for t in np.unique(task):
        s = task == t; rl[s] = rankdata(lock_final[s]) / s.sum(); ro[s] = rankdata(occ_final[s]) / s.sum()
    rho = float(spearmanr(rl, ro)[0])
    curve_lock = np.mean([np.mean(r["locks"], 0) for r in R], 0).tolist(); curve_pull = np.mean([r["pull"] for r in R], 0).tolist()
    res = {"n_nets": len(R), "fit": D["fit"], "ckpt": D["ckpt"],
           "share_lock_before_pull": before / max(n_both, 1), "n_with_both": n_both,
           "n_ordered": order_n, "share_first_unit_predicted_by_label_corr": order_ok / max(order_n, 1),
           "share_staged_x2": staged / max(order_n, 1), "rho_final_lock_vs_occam_within_task": rho,
           "mean_lock_curve": [round(x, 3) for x in curve_lock], "mean_pull_curve": [round(x, 4) for x in curve_pull]}
    v1 = "HELD" if res["share_lock_before_pull"] >= 0.7 else "BROKEN" if res["share_lock_before_pull"] <= 0.5 else "NEITHER"
    s2a, s2b = res["share_staged_x2"], res["share_first_unit_predicted_by_label_corr"]
    v2 = "HELD" if s2a >= 0.6 and s2b >= 0.65 else "BROKEN" if s2b <= 0.5 else "NEITHER"
    v3 = "HELD" if rho >= 0.3 else "BROKEN" if rho <= 0 else "NEITHER"
    res["verdicts"] = {"H122.1": v1, "H122.2": v2, "H122.3": v3}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
