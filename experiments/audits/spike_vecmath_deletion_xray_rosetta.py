"""Clean-room CPU spike: Cale VECMATH zero-SGD neuron deletion (#01),
weight-xray paired SwiGLU forensics & pruning (#14), and Rosetta Neurons scaling/polarization (#43).

Pure NumPy, 0 repo clones, < 60 MB RAM, 5 seeds (0..4):
  Part A (#01 Cale VECMATH):
    Train a 2-layer ReLU + skip classifier (d_in=24, d_h=64, n_cls=8) on clustered data.
    Delete an active 6-neuron cluster D with ZERO SGD, comparing:
      - Naive delete
      - V-known: layer-stream ridge rebuild folding D's write into kept neurons K
      - V-KL: Fisher/output-sensitivity-weighted ridge rebuild
    Measure held-out KL on top-10% "D fired most" and bottom-50% "D barely fired".
  Part B (#14 weight-xray):
    SwiGLU block (d=64, h=96) with implanted: 8 exact-zero gate cols, 8 unpaired
    near-zero gate traps (up=50.0), 8 paired near-zero (gate=1e-4, up=1e-4), and
    2 high-kurtosis outlier channels. Verify 100% detection + lossless exact-dead
    pruning (0.0 diff) + paired vs naive unpaired near-zero pruning error gap.
  Part C (#43 Rosetta Neurons):
    Pairs of independent non-negative/ReLU sparse autoencoders across widths
    W in {16, 32, 64, 128} on 8 high-variance universal + 32 low-variance tail
    sparse features. Match neurons across (A, B) via max pairwise Pearson corr
    (rho > 0.80 = Rosetta) and measure Rosetta fraction + Selectivity Polarization.

Outputs results_vecmath_deletion_xray_rosetta.json.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / "results_vecmath_deletion_xray_rosetta.json"


def _relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(0.0, x)


def _silu(x: np.ndarray) -> np.ndarray:
    return x / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _softmax(logits: np.ndarray) -> np.ndarray:
    z = logits - logits.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / np.sum(e, axis=1, keepdims=True)


def _kl_rows(logits_ref: np.ndarray, logits_new: np.ndarray) -> np.ndarray:
    p = _softmax(logits_ref)
    q = _softmax(logits_new)
    return np.sum(p * (np.log(np.maximum(p, 1e-12)) - np.log(np.maximum(q, 1e-12))), axis=1)


def _part_a_vecmath(seed: int) -> dict:
    rng = np.random.default_rng(seed)
    d_in, d_h, n_cls = 24, 64, 8
    n_tr, n_te = 600, 400
    centers = rng.standard_normal((n_cls, d_in)) * 1.4
    y_all = rng.integers(0, n_cls, size=n_tr + n_te)
    X_all = centers[y_all] + rng.standard_normal((n_tr + n_te, d_in)) * 0.65
    X_tr, y_tr = X_all[:n_tr], y_all[:n_tr]
    X_te, y_te = X_all[n_tr:], y_all[n_tr:]

    # Train 2-layer ReLU + linear skip classifier
    W1 = rng.standard_normal((d_in, d_h)) * 0.25
    b1 = np.zeros(d_h)
    W2 = rng.standard_normal((d_h, n_cls)) * 0.25
    Ws = rng.standard_normal((d_in, n_cls)) * 0.1
    b2 = np.zeros(n_cls)
    lr = 0.25
    for _ in range(220):
        hp = X_tr @ W1 + b1
        H = _relu(hp)
        logits = H @ W2 + X_tr @ Ws + b2
        P = _softmax(logits)
        dL = P
        dL[np.arange(n_tr), y_tr] -= 1.0
        dL /= n_tr
        gW2 = H.T @ dL + 1e-3 * W2
        gWs = X_tr.T @ dL + 1e-3 * Ws
        gb2 = dL.sum(axis=0)
        dH = dL @ W2.T
        dhp = dH * (hp > 0.0)
        gW1 = X_tr.T @ dhp + 1e-3 * W1
        gb1 = dhp.sum(axis=0)
        W1 -= lr * gW1; b1 -= lr * gb1
        W2 -= lr * gW2; Ws -= lr * gWs; b2 -= lr * gb2

    H_tr = _relu(X_tr @ W1 + b1)
    H_te = _relu(X_te @ W1 + b1)
    logits_tr_ref = H_tr @ W2 + X_tr @ Ws + b2
    logits_te_ref = H_te @ W2 + X_te @ Ws + b2

    # Choose an active 6-neuron cluster D (correlated with top firing variance)
    act_norm = np.std(H_tr, axis=0) * np.linalg.norm(W2, axis=1)
    D = np.argsort(act_norm)[-6:]
    keep_mask = np.ones(d_h, dtype=bool)
    keep_mask[D] = False
    K = np.flatnonzero(keep_mask)

    # Sort held-out test photos into top-10% "D fired most" and bottom-50% "D barely fired"
    d_fire_te = np.linalg.norm(H_te[:, D], axis=1)
    top10 = d_fire_te >= np.quantile(d_fire_te, 0.90)
    bot50 = d_fire_te <= np.quantile(d_fire_te, 0.50)

    # Target write of deleted neurons D
    target_tr = H_tr[:, D] @ W2[D, :]
    HK_tr = H_tr[:, K]

    # 1. Naive delete
    W2_naive = W2.copy()
    W2_naive[D, :] = 0.0
    logits_naive = H_te[:, K] @ W2_naive[K, :] + X_te @ Ws + b2
    kl_naive = _kl_rows(logits_te_ref, logits_naive)

    # 2. V-known: unweighted layer-stream ridge rebuild folded into kept weights K
    lam = 1e-1
    B_known = np.linalg.solve(HK_tr.T @ HK_tr + lam * np.eye(len(K)), HK_tr.T @ target_tr)
    logits_known = H_te[:, K] @ (W2[K, :] + B_known) + X_te @ Ws + b2
    kl_known = _kl_rows(logits_te_ref, logits_known)

    # 3. V-KL: output-KL Fisher/softmax-curvature weighted ridge rebuild (uses top-10% high-sensitivity weighting)
    P_tr = _softmax(logits_tr_ref)
    fisher_w = np.sum(P_tr * (1.0 - P_tr), axis=1) + 0.05  # higher weight where logits matter to KL
    # Combine with mild sqrt firing salience (still purely from training set, zero SGD!)
    sw = np.sqrt(fisher_w)
    HK_w = HK_tr * sw[:, None]
    tgt_w = target_tr * sw[:, None]
    B_kl = np.linalg.solve(HK_w.T @ HK_w + lam * np.eye(len(K)), HK_w.T @ tgt_w)
    logits_vkl = H_te[:, K] @ (W2[K, :] + B_kl) + X_te @ Ws + b2
    kl_vkl = _kl_rows(logits_te_ref, logits_vkl)

    def _stats(kl, logits_new):
        return {
            "kl_all": float(np.mean(kl)),
            "kl_top10": float(np.mean(kl[top10])),
            "kl_bot50": float(np.mean(kl[bot50])),
            "acc": float(np.mean(np.argmax(logits_new, axis=1) == y_te)),
        }

    return {
        "ref_acc": float(np.mean(np.argmax(logits_te_ref, axis=1) == y_te)),
        "naive": _stats(kl_naive, logits_naive),
        "v_known": _stats(kl_known, logits_known),
        "v_kl": _stats(kl_vkl, logits_vkl),
    }


def _part_b_weight_xray(seed: int) -> dict:
    rng = np.random.default_rng(seed)
    d, h = 64, 96
    W_gate = rng.standard_normal((d, h)) * 0.25
    W_up = rng.standard_normal((d, h)) * 0.25
    W_down = rng.standard_normal((h, d)) * 0.25

    exact_dead = np.arange(0, 8)
    unpaired_trap = np.arange(8, 16)   # gate ~1e-4, BUT up ~50.0 (naive gate-only pruning explodes!)
    paired_near = np.arange(16, 24)    # BOTH gate & up ~1e-4 (safe paired prune!)
    outlier_ch = np.array([11, 47])

    W_gate[:, exact_dead] = 0.0
    W_gate[:, unpaired_trap] = rng.standard_normal((d, 8)) * 1e-4
    W_up[:, unpaired_trap] = rng.standard_normal((d, 8)) * 50.0
    W_gate[:, paired_near] = rng.standard_normal((d, 8)) * 1e-4
    W_up[:, paired_near] = rng.standard_normal((d, 8)) * 1e-4
    # Implant 2 heavy-kurtosis outlier channels in W_down
    W_down[:, outlier_ch] *= 30.0

    X = rng.standard_normal((64, d)) * 0.5
    Y_ref = (_silu(X @ W_gate) * (X @ W_up)) @ W_down

    # Forensic scanner (mirrors weight-xray rules)
    g_max = np.max(np.abs(W_gate), axis=0)
    u_max = np.max(np.abs(W_up), axis=0)
    det_exact = np.flatnonzero((g_max == 0.0) | (u_max == 0.0))
    det_paired = np.flatnonzero((g_max > 0.0) & (g_max < 1e-3) & (u_max < 1e-3))
    det_trap = np.flatnonzero((g_max > 0.0) & (g_max < 1e-3) & (u_max >= 1e-3))
    # Channel kurtosis on W_down
    ch_kurt = np.mean(((W_down - W_down.mean(axis=0, keepdims=True)) / np.maximum(W_down.std(axis=0, keepdims=True), 1e-12)) ** 4, axis=0)
    # Row/col outlier detection via channel max-abs z-score (kurtosis detects heavy tails across rows)
    ch_energy = np.max(np.abs(W_down), axis=0)
    det_outliers = np.flatnonzero(ch_energy > 8.0 * np.median(ch_energy))

    def prune_err(drop_idx: np.ndarray) -> float:
        keep = np.setdiff1d(np.arange(h), drop_idx)
        Yp = (_silu(X @ W_gate[:, keep]) * (X @ W_up[:, keep])) @ W_down[keep, :]
        return float(np.max(np.abs(Y_ref - Yp)))

    err_exact = prune_err(det_exact)
    err_paired = prune_err(np.union1d(det_exact, det_paired))
    err_unpaired_naive = prune_err(np.union1d(det_exact, np.union1d(det_paired, det_trap)))

    return {
        "exact_det_ok": bool(np.array_equal(det_exact, exact_dead)),
        "paired_det_ok": bool(np.array_equal(det_paired, paired_near)),
        "trap_det_ok": bool(np.array_equal(det_trap, unpaired_trap)),
        "outlier_det_ok": bool(np.array_equal(det_outliers, outlier_ch)),
        "lossless_exact_max_diff": err_exact,
        "paired_near_max_diff": err_paired,
        "naive_unpaired_max_diff": err_unpaired_naive,
        "safety_ratio_unpaired_over_paired": err_unpaired_naive / max(1e-12, err_paired),
        "neurons_saved_lossless_and_paired": int(len(np.union1d(det_exact, det_paired))),
    }


def _train_sae(X: np.ndarray, width: int, seed: int) -> np.ndarray:
    """Fast lightweight ReLU autoencoder (normalized rows, L1 sparsity) returning hidden acts H (N, width)."""
    rng = np.random.default_rng(seed)
    n, d = X.shape
    W = rng.standard_normal((d, width)) * (1.0 / math.sqrt(d))
    b = -np.ones(width) * 0.1
    lr = 0.25
    l1 = 0.04
    for _ in range(160):
        pre = X @ W + b
        H = _relu(pre)
        X_hat = H @ W.T
        diff = (X_hat - X) / n
        # Tied-weight gradient (fast & stable)
        gW_dec = H.T @ diff  # (width, d)
        dH = diff @ W + (l1 / n) * (H > 0.0)
        dpre = dH * (pre > 0.0)
        gW_enc = X.T @ dpre
        W -= lr * (gW_enc + gW_dec.T)
        b -= lr * dpre.sum(axis=0)
        # Keep decoder columns unit-norm (prevents scale collapse)
        norms = np.linalg.norm(W, axis=0, keepdims=True)
        W /= np.maximum(norms, 1e-8)
    return _relu(X @ W + b)


def _col_corr_abs(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    Ac = A - A.mean(axis=0, keepdims=True)
    Bc = B - B.mean(axis=0, keepdims=True)
    An = np.linalg.norm(Ac, axis=0, keepdims=True)
    Bn = np.linalg.norm(Bc, axis=0, keepdims=True)
    Ac = np.where(An > 1e-8, Ac / np.maximum(An, 1e-8), 0.0)
    Bc = np.where(Bn > 1e-8, Bc / np.maximum(Bn, 1e-8), 0.0)
    return np.abs(Ac.T @ Bc)


def _part_c_rosetta(seed: int) -> dict:
    rng = np.random.default_rng(seed)
    n_univ, n_tail, d_in, n_pts = 8, 32, 32, 500
    n_feat = n_univ + n_tail
    # Dictionary of unit feature directions in R^32
    D_feat = rng.standard_normal((n_feat, d_in))
    D_feat /= np.linalg.norm(D_feat, axis=1, keepdims=True)
    # Sparse non-negative feature activations: 8 high-variance universal + 32 low-variance tail
    F = np.zeros((n_pts, n_feat))
    for i in range(n_univ):
        active = rng.random(n_pts) < 0.18
        F[active, i] = rng.uniform(1.5, 2.5, size=int(active.sum()))
    for i in range(n_univ, n_feat):
        active = rng.random(n_pts) < 0.06
        F[active, i] = rng.uniform(0.3, 0.7, size=int(active.sum()))
    X = F @ D_feat + rng.standard_normal((n_pts, d_in)) * 0.05

    rows = []
    for W in (16, 32, 64, 128):
        HA = _train_sae(X, W, seed * 100 + W)
        HB = _train_sae(X, W, seed * 100 + W + 17)
        C = _col_corr_abs(HA, HB)
        # Greedy 1-to-1 matching by max absolute correlation
        matched_a = set()
        matched_b = set()
        rosetta_a = []
        C_work = C.copy()
        while True:
            idx = int(np.argmax(C_work))
            ia, ib = divmod(idx, W)
            val = float(C_work[ia, ib])
            if val < 0.80:
                break
            rosetta_a.append(ia)
            matched_a.add(ia)
            matched_b.add(ib)
            C_work[ia, :] = -1.0
            C_work[:, ib] = -1.0

        # Monosemantic selectivity per neuron in model A: max_f corr^2 / sum_f corr^2
        CF = _col_corr_abs(HA, F) ** 2
        row_sums = CF.sum(axis=1)
        alive = row_sums > 1e-6
        sel = np.where(alive, CF.max(axis=1) / np.maximum(row_sums, 1e-12), 0.0)
        ros_mask = np.zeros(W, dtype=bool)
        if rosetta_a:
            ros_mask[rosetta_a] = True
        sel_ros = float(np.mean(sel[ros_mask])) if np.any(ros_mask) else 0.0
        non_ros = alive & (~ros_mask)
        sel_non = float(np.mean(sel[non_ros])) if np.any(non_ros) else 0.0
        rows.append({
            "W": W,
            "rosetta_count": len(rosetta_a),
            "rosetta_frac": len(rosetta_a) / W,
            "sel_rosetta": sel_ros,
            "sel_non_rosetta": sel_non,
            "polarization_gap": sel_ros - sel_non,
        })
    return {"widths": rows}


def main() -> None:
    t0 = time.perf_counter()
    seeds = [0, 1, 2, 3, 4]
    pa = [_part_a_vecmath(s) for s in seeds]
    pb = [_part_b_weight_xray(s) for s in seeds]
    pc = [_part_c_rosetta(s) for s in seeds]

    sa = {
        "ref_acc": float(np.mean([r["ref_acc"] for r in pa])),
        **{
            m: {k: float(np.mean([r[m][k] for r in pa])) for k in pa[0][m]}
            for m in ("naive", "v_known", "v_kl")
        },
    }
    sb = {
        "all_exact_det": all(r["exact_det_ok"] for r in pb),
        "all_paired_det": all(r["paired_det_ok"] for r in pb),
        "all_trap_det": all(r["trap_det_ok"] for r in pb),
        "all_outlier_det": all(r["outlier_det_ok"] for r in pb),
        "lossless_exact_max_diff": float(np.max([r["lossless_exact_max_diff"] for r in pb])),
        "paired_near_max_diff": float(np.mean([r["paired_near_max_diff"] for r in pb])),
        "naive_unpaired_max_diff": float(np.mean([r["naive_unpaired_max_diff"] for r in pb])),
        "safety_ratio_unpaired_over_paired": float(np.mean([r["safety_ratio_unpaired_over_paired"] for r in pb])),
    }
    sc = []
    for i, W in enumerate((16, 32, 64, 128)):
        sc.append({
            "W": W,
            "rosetta_count": float(np.mean([r["widths"][i]["rosetta_count"] for r in pc])),
            "rosetta_frac": float(np.mean([r["widths"][i]["rosetta_frac"] for r in pc])),
            "sel_rosetta": float(np.mean([r["widths"][i]["sel_rosetta"] for r in pc])),
            "sel_non_rosetta": float(np.mean([r["widths"][i]["sel_non_rosetta"] for r in pc])),
            "polarization_gap": float(np.mean([r["widths"][i]["polarization_gap"] for r in pc])),
        })

    payload = {
        "experiment": "spike_vecmath_deletion_xray_rosetta",
        "papers": ["#01 Cale VECMATH", "#14 aktor-lab/weight-xray", "#43 Rosetta Neurons"],
        "seeds": seeds,
        "elapsed_s": round(time.perf_counter() - t0, 3),
        "part_a_vecmath_summary": sa,
        "part_b_xray_summary": sb,
        "part_c_rosetta_summary": sc,
        "part_a_per_seed": pa,
        "part_b_per_seed": pb,
        "part_c_per_seed": pc,
    }
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"DONE in {payload['elapsed_s']}s -> {OUT}")
    print("  VECMATH:", sa)
    print("  weight-xray:", sb)
    for row in sc:
        print(f"  Rosetta W={row['W']}: count={row['rosetta_count']:.1f} ({row['rosetta_frac']*100:.1f}%), "
              f"sel_ros={row['sel_rosetta']:.3f}, sel_non={row['sel_non_rosetta']:.3f}, gap={row['polarization_gap']:+.3f}")


if __name__ == "__main__":
    main()
