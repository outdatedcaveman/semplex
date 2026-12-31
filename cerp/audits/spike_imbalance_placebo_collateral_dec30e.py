"""Semplex Breakthrough Attack 3 — Round 2026-12-30e (CPU-only NumPy, <100 MB RAM).

Tests two cross-repo hypotheses simultaneously:
  Part A — Function-preserving layer imbalance (SGD+WD vs Adam+WD, alpha in {1, 2, 4}, 5 seeds):
    Compares balanced vs imbalanced 64-64-64 ReLU MLP (zero biases at init so scaling
    (W1*a, W2/a, W3*a, W4/a) preserves exact initial logits f_0(x) to < 1e-12) trained
    jointly on 4-bit binary addition (math, 180 train / 76 held-out), 32 arbitrary facts
    (mem), and 4 explicit zero-label Gaussian distractor input columns (for directly
    measuring P550 unsupported-feature relative weight share).
    Measures: base accuracies, |W1|/|W2| ratio, unsupported weight share, hidden-layer
    SVD participation ratio (effective rank, cf. P238), and 6.25% (12/192) circuit
    targeted vs cross-task collateral ablation drops (cf. 7cdba6c).

  Part B — Unbiased exact-match MMD^2 + permutation placebo + BH FDR vs plug-in JS:
    Implements the unbiased exact-match kernel MMD^2 estimator, exact permutation
    placebo p-value, and Benjamini-Hochberg FDR (q=0.05) on:
      (1) Calibrated null/signal oracle: 30 pure null steps across K in {2, 4, 8}
          uniform classes (m=n=6 probes/arm) + 10 true shifted steps, plus a 100%
          pure-null FWER/FDR check (30 null steps across K in {2, 4, 8}).
      (2) MLP neuron attribution control (alpha=1.0, seed 11, split/bootstrap probe
          draws on held-out math examples) comparing BH-FDR-selected neurons against
          naive top-12 accuracy-drop ranking.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np


def _relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(0.0, x)


def _softmax(z: np.ndarray) -> np.ndarray:
    zc = z - z.max(axis=1, keepdims=True)
    e = np.exp(zc)
    return e / e.sum(axis=1, keepdims=True)


def _participation_ratio(acts: np.ndarray) -> float:
    centered = acts - acts.mean(axis=0, keepdims=True)
    sv = np.linalg.svd(centered, compute_uv=False)
    e = sv ** 2
    s = float(e.sum())
    if s <= 0.0:
        return 0.0
    p = e / s
    p = p[p > 1e-15]
    return float(np.exp(-np.sum(p * np.log(p))))


def _make_dataset(seed: int, n_bits: int = 4, n_facts: int = 32, n_noise: int = 4):
    rng = np.random.default_rng(seed)
    d_core = 2 * n_bits + n_facts + 1  # 41 core inputs
    d_in = d_core + n_noise            # 45 inputs (last 4 are distractor noise columns)
    d_out_math = 2 * (1 << n_bits) - 1  # 31 classes
    d_out_mem = n_facts                 # 32 classes
    d_out = d_out_math + d_out_mem

    all_pairs = [(a, b) for a in range(1 << n_bits) for b in range(1 << n_bits)]
    perm = rng.permutation(len(all_pairs))
    math_tr = [all_pairs[i] for i in perm[:180]]
    math_te = [all_pairs[i] for i in perm[180:]]

    def make_math_xy(pairs: List[Tuple[int, int]]):
        X = np.zeros((len(pairs), d_in), dtype=np.float64)
        y = np.zeros(len(pairs), dtype=np.int64)
        for i, (a, b) in enumerate(pairs):
            for k in range(n_bits):
                X[i, k] = (a >> k) & 1
                X[i, n_bits + k] = (b >> k) & 1
            X[i, d_core - 1] = 1.0
            y[i] = a + b
        X[:, d_core:] = rng.normal(0.0, 1.0, size=(len(pairs), n_noise))
        return X, y

    Xm_tr, ym_tr = make_math_xy(math_tr)
    Xm_te, ym_te = make_math_xy(math_te)

    yf = rng.integers(0, d_out_mem, size=n_facts)
    Xf = np.zeros((n_facts, d_in), dtype=np.float64)
    for i in range(n_facts):
        Xf[i, 2 * n_bits + i] = 1.0
    Xf[:, d_core:] = rng.normal(0.0, 1.0, size=(n_facts, n_noise))
    return Xm_tr, ym_tr, Xm_te, ym_te, Xf, yf, d_in, d_core, d_out_math, d_out_mem, d_out, rng


def _init_params(rng: np.random.Generator, d_in: int, d_out: int, alpha: float,
                 h1: int = 64, h2: int = 64, h3: int = 64):
    # Exact He init with zero biases so (W1*a, W2/a, W3*a, W4/a) preserves ReLU MLP logits identically!
    W1 = rng.normal(0.0, math.sqrt(2.0 / d_in), (d_in, h1)) * alpha
    b1 = np.zeros(h1)
    W2 = rng.normal(0.0, math.sqrt(2.0 / h1), (h1, h2)) / alpha
    b2 = np.zeros(h2)
    W3 = rng.normal(0.0, math.sqrt(2.0 / h2), (h2, h3)) * alpha
    b3 = np.zeros(h3)
    W4 = rng.normal(0.0, math.sqrt(2.0 / h3), (h3, d_out)) / alpha
    b4 = np.zeros(d_out)
    return [W1, b1, W2, b2, W3, b3, W4, b4]


def _forward(params, X: np.ndarray, masks: List[np.ndarray] | None = None):
    W1, b1, W2, b2, W3, b3, W4, b4 = params
    a1 = _relu(X @ W1 + b1)
    if masks is not None:
        a1 = a1 * masks[0]
    a2 = _relu(a1 @ W2 + b2)
    if masks is not None:
        a2 = a2 * masks[1]
    a3 = _relu(a2 @ W3 + b3)
    if masks is not None:
        a3 = a3 * masks[2]
    return a1, a2, a3, a3 @ W4 + b4


def _verify_init_invariance(seed: int = 11, alphas=(1.0, 2.0, 4.0)) -> float:
    Xm_tr, _, Xm_te, _, Xf, _, d_in, _, _, _, d_out, _ = _make_dataset(seed)
    X_all = np.vstack([Xm_tr[:16], Xm_te[:16], Xf[:16]])
    base_rng = np.random.default_rng(seed + 1000)
    p1 = _init_params(base_rng, d_in, d_out, 1.0)
    _, _, _, lg1 = _forward(p1, X_all)
    max_diff = 0.0
    for a in alphas:
        r_a = np.random.default_rng(seed + 1000)
        pa = _init_params(r_a, d_in, d_out, a)
        _, _, _, lga = _forward(pa, X_all)
        max_diff = max(max_diff, float(np.max(np.abs(lg1 - lga))))
    return max_diff


def _train_and_eval(seed: int, opt: str, alpha: float, wd: float = 5e-4):
    Xm_tr, ym_tr, Xm_te, ym_te, Xf, yf, d_in, d_core, d_out_math, d_out_mem, d_out, _ = _make_dataset(seed)
    h1 = h2 = h3 = 64
    p_rng = np.random.default_rng(seed + 1000)
    params = _init_params(p_rng, d_in, d_out, alpha, h1, h2, h3)
    init_w1_noise_share = float(np.linalg.norm(params[0][d_core:, :]) / np.linalg.norm(params[0]))

    def backprop(X, a1, a2, a3, d_lg):
        W1, _, W2, _, W3, _, W4, _ = params
        gW4 = a3.T @ d_lg
        gb4 = d_lg.sum(axis=0)
        da3 = (d_lg @ W4.T) * (a3 > 0)
        gW3 = a2.T @ da3
        gb3 = da3.sum(axis=0)
        da2 = (da3 @ W3.T) * (a2 > 0)
        gW2 = a1.T @ da2
        gb2 = da2.sum(axis=0)
        da1 = (da2 @ W2.T) * (a1 > 0)
        gW1 = X.T @ da1
        gb1 = da1.sum(axis=0)
        return [gW1, gb1, gW2, gb2, gW3, gb3, gW4, gb4]

    if opt == "adam":
        steps, lr = 700, 0.015
        m_adam = [np.zeros_like(q) for q in params]
        v_adam = [np.zeros_like(q) for q in params]
    elif opt == "sgd":
        steps, lr = 1200, 0.08
    else:
        raise ValueError(opt)

    for step in range(1, steps + 1):
        a1m, a2m, a3m, lgm = _forward(params, Xm_tr)
        pm = _softmax(lgm[:, :d_out_math])
        pm[np.arange(len(ym_tr)), ym_tr] -= 1.0
        dm = np.zeros_like(lgm)
        dm[:, :d_out_math] = pm / len(ym_tr)

        a1f, a2f, a3f, lgf = _forward(params, Xf)
        pf = _softmax(lgf[:, d_out_math:])
        pf[np.arange(len(yf)), yf] -= 1.0
        df = np.zeros_like(lgf)
        df[:, d_out_math:] = pf / len(yf)

        gm = backprop(Xm_tr, a1m, a2m, a3m, dm)
        gf = backprop(Xf, a1f, a2f, a3f, df)
        grads = [gm[i] + gf[i] + (wd * params[i] if params[i].ndim == 2 else 0.0) for i in range(len(params))]
        if opt == "adam":
            b1a, b2a, eps = 0.9, 0.999, 1e-8
            for i, q in enumerate(params):
                m_adam[i] = b1a * m_adam[i] + (1.0 - b1a) * grads[i]
                v_adam[i] = b2a * v_adam[i] + (1.0 - b2a) * (grads[i] ** 2)
                mh = m_adam[i] / (1.0 - b1a ** step)
                vh = v_adam[i] / (1.0 - b2a ** step)
                q -= lr * mh / (np.sqrt(vh) + eps)
        else:
            for i, q in enumerate(params):
                g = grads[i]
                gn = float(np.linalg.norm(g))
                if gn > 10.0:
                    g = g * (10.0 / gn)
                q -= lr * g

    def acc_math(masks=None) -> float:
        _, _, _, lg = _forward(params, Xm_te, masks)
        return float(np.mean(np.argmax(lg[:, :d_out_math], axis=1) == ym_te))

    def acc_mem(masks=None) -> float:
        _, _, _, lg = _forward(params, Xf, masks)
        return float(np.mean(np.argmax(lg[:, d_out_math:], axis=1) == yf))

    base_math = acc_math()
    base_mem = acc_mem()
    _, _, a3_all, _ = _forward(params, np.vstack([Xm_te, Xf]))
    eff_rank_a3 = _participation_ratio(a3_all)

    w1_norm = float(np.linalg.norm(params[0]))
    w2_norm = float(np.linalg.norm(params[2]))
    unsup_share = float(np.linalg.norm(params[0][d_core:, :]) / max(1e-12, w1_norm))

    layers = [h1, h2, h3]
    total_neurons = h1 + h2 + h3
    k_circuit = 12
    full_masks = [np.ones(h1), np.ones(h2), np.ones(h3)]
    d_math = np.zeros(total_neurons)
    d_mem = np.zeros(total_neurons)
    layer_of = np.zeros(total_neurons, dtype=np.int64)
    idx = 0
    for li, width in enumerate(layers):
        for ni in range(width):
            ms = [m.copy() for m in full_masks]
            ms[li][ni] = 0.0
            d_math[idx] = base_math - acc_math(ms)
            d_mem[idx] = base_mem - acc_mem(ms)
            layer_of[idx] = li
            idx += 1

    s_math = d_math - d_mem
    s_mem = d_mem - d_math
    math_circuit = list(map(int, np.argsort(-s_math)[:k_circuit]))
    math_set = set(math_circuit)
    mem_circuit = [int(i) for i in np.argsort(-s_mem) if int(i) not in math_set][:k_circuit]

    def build_masks(indices: List[int]):
        ms = [np.ones(h1), np.ones(h2), np.ones(h3)]
        offsets = [0, h1, h1 + h2]
        for g in indices:
            li = int(layer_of[g])
            ms[li][g - offsets[li]] = 0.0
        return ms

    mm = build_masks(math_circuit)
    fm = build_masks(mem_circuit)
    res = {
        "seed": seed,
        "opt": opt,
        "alpha": alpha,
        "base_math_acc": round(base_math, 4),
        "base_mem_acc": round(base_mem, 4),
        "w1_over_w2_ratio": round(w1_norm / max(1e-12, w2_norm), 4),
        "init_unsupported_share": round(init_w1_noise_share, 4),
        "final_unsupported_share": round(unsup_share, 4),
        "eff_rank_a3": round(eff_rank_a3, 4),
        "ablate_math_on_math_drop": round(base_math - acc_math(mm), 4),
        "ablate_math_on_mem_drop": round(base_mem - acc_mem(mm), 4),
        "ablate_mem_on_mem_drop": round(base_mem - acc_mem(fm), 4),
        "ablate_mem_on_math_drop": round(base_math - acc_math(fm), 4),
    }
    return res, (params, Xm_te, ym_te, Xf, yf, d_out_math, d_math, layer_of, base_math, base_mem)


# ─────────────────────────────────────────────────────────────────────────
# Part B — Unbiased exact-match MMD^2 + permutation placebo + BH FDR
# ─────────────────────────────────────────────────────────────────────────
def plugin_js_exact(x: np.ndarray, y: np.ndarray) -> float:
    """Plug-in Jensen-Shannon divergence (bits) on discrete samples (biased >0 on null!)."""
    vals = np.unique(np.concatenate([x, y]))
    p = np.array([np.mean(x == v) for v in vals], dtype=np.float64)
    q = np.array([np.mean(y == v) for v in vals], dtype=np.float64)
    m = 0.5 * (p + q)
    def _kl(a, b):
        mask = a > 0
        return float(np.sum(a[mask] * np.log2(a[mask] / b[mask])))
    return 0.5 * (_kl(p, m) + _kl(q, m))


def unbiased_mmd2_exact(x: np.ndarray, y: np.ndarray) -> float:
    """Exact unbiased MMD^2 with exact-match kernel k(a,b) = 1[a == b]."""
    m, n = len(x), len(y)
    if m < 2 or n < 2:
        raise ValueError("need at least 2 probes per arm")
    xx = (x[:, None] == x[None, :]).astype(np.float64)
    yy = (y[:, None] == y[None, :]).astype(np.float64)
    xy = (x[:, None] == y[None, :]).astype(np.float64)
    term_xx = (xx.sum() - m) / (m * (m - 1))
    term_yy = (yy.sum() - n) / (n * (n - 1))
    term_xy = xy.sum() / (m * n)
    return float(term_xx + term_yy - 2.0 * term_xy)


def permutation_placebo_p(x: np.ndarray, y: np.ndarray, rng: np.random.Generator, n_perm: int = 200) -> Tuple[float, float]:
    obs = unbiased_mmd2_exact(x, y)
    pooled = np.concatenate([x, y])
    m = len(x)
    ge = 0
    for _ in range(n_perm):
        perm = rng.permutation(len(pooled))
        val = unbiased_mmd2_exact(pooled[perm[:m]], pooled[perm[m:]])
        if val >= obs - 1e-12:
            ge += 1
    return obs, float((ge + 1) / (n_perm + 1))


def bh_select(pvals: List[float], q: float = 0.05) -> List[int]:
    m = len(pvals)
    if m == 0:
        return []
    order = np.argsort(pvals)
    max_k = -1
    for rank, idx in enumerate(order, start=1):
        if pvals[idx] <= q * rank / m:
            max_k = rank
    if max_k < 0:
        return []
    return sorted(int(order[i]) for i in range(max_k))


def run_placebo_oracle(seed: int = 2026) -> dict:
    rng = np.random.default_rng(seed)
    m = n = 6
    by_k = {}
    null_pvals_all: List[float] = []
    null_js_all: List[float] = []
    null_mmd_all: List[float] = []

    for K in (2, 4, 8):
        js_list, mmd_list, p_list = [], [], []
        for _ in range(10):
            x = rng.integers(0, K, size=m)
            y = rng.integers(0, K, size=n)
            js_list.append(plugin_js_exact(x, y))
            obs, pv = permutation_placebo_p(x, y, rng, n_perm=200)
            mmd_list.append(obs)
            p_list.append(pv)
        null_js_all.extend(js_list)
        null_mmd_all.extend(mmd_list)
        null_pvals_all.extend(p_list)
        by_k[f"K{K}"] = {
            "mean_plugin_js": round(float(np.mean(js_list)), 4),
            "mean_unbiased_mmd2": round(float(np.mean(mmd_list)), 4),
            "plugin_js_fp_rate_gt_0_1": round(float(np.mean(np.array(js_list) > 0.1)), 4),
        }

    # Pure-null BH check (30 pure-null tests)
    pure_null_sel = bh_select(null_pvals_all, q=0.05)
    pure_null_fdr = float(len(pure_null_sel) > 0)

    # Mixed 40-step benchmark: 30 null + 10 true shifted steps (K=4, shifted mass onto class 0)
    sig_pvals, sig_js, sig_mmd = [], [], []
    for _ in range(10):
        x = rng.integers(0, 4, size=m)
        y = np.zeros(n, dtype=np.int64)
        sig_js.append(plugin_js_exact(x, y))
        obs, pv = permutation_placebo_p(x, y, rng, n_perm=200)
        sig_mmd.append(obs)
        sig_pvals.append(pv)

    mixed_p = null_pvals_all + sig_pvals
    mixed_js = null_js_all + sig_js
    sel_bh = bh_select(mixed_p, q=0.05)
    fp_bh = sum(1 for i in sel_bh if i < 30)
    tp_bh = sum(1 for i in sel_bh if i >= 30)
    sel_js = [i for i, v in enumerate(mixed_js) if v > 0.1]
    fp_js = sum(1 for i in sel_js if i < 30)
    tp_js = sum(1 for i in sel_js if i >= 30)

    return {
        "m_probes_per_arm": m,
        "by_entropy_null": by_k,
        "mean_plugin_js_null_all": round(float(np.mean(null_js_all)), 4),
        "mean_unbiased_mmd2_null_all": round(float(np.mean(null_mmd_all)), 4),
        "pure_null_bh_discoveries": len(pure_null_sel),
        "pure_null_bh_fwer": pure_null_fdr,
        "mixed_40_plugin_js_gt_0_1": {
            "selected": len(sel_js),
            "false_positives": fp_js,
            "true_positives": tp_js,
            "empirical_fdr": round(fp_js / max(1, len(sel_js)), 4),
            "power": round(tp_js / 10.0, 4),
        },
        "mixed_40_placebo_bh_q05": {
            "selected": len(sel_bh),
            "false_positives": fp_bh,
            "true_positives": tp_bh,
            "empirical_fdr": round(fp_bh / max(1, len(sel_bh)), 4),
            "power": round(tp_bh / 10.0, 4),
        },
    }


def run_mlp_neuron_placebo_control(ctx) -> dict:
    """Compare BH-FDR placebo-selected neurons vs naive top-12 accuracy drop on alpha=1.0, seed 11."""
    params, Xm_te, ym_te, Xf, yf, d_out_math, d_math, layer_of, base_math, base_mem = ctx
    h1 = h2 = h3 = 64
    rng = np.random.default_rng(777)

    _, _, _, lg_base = _forward(params, Xm_te)
    pred_base = np.argmax(lg_base[:, :d_out_math], axis=1)

    # Probe 48 candidate neurons: top-24 by math drop + 24 random remaining neurons
    top_idx = list(map(int, np.argsort(-d_math)[:24]))
    rest = [i for i in range(h1 + h2 + h3) if i not in set(top_idx)]
    ctrl_idx = list(map(int, rng.choice(rest, size=24, replace=False)))
    cand = top_idx + ctrl_idx

    offsets = [0, h1, h1 + h2]
    pvals = []
    mmds = []
    for g in cand:
        ms = [np.ones(h1), np.ones(h2), np.ones(h3)]
        li = int(layer_of[g])
        ms[li][g - offsets[li]] = 0.0
        _, _, _, lg_a = _forward(params, Xm_te, ms)
        pred_a = np.argmax(lg_a[:, :d_out_math], axis=1)
        # Disjoint split probe draws (16 per arm) to mimic finite probing on held-out math
        idx_perm = rng.permutation(len(pred_base))
        obs, pv = permutation_placebo_p(pred_base[idx_perm[:16]], pred_a[idx_perm[16:32]], rng, n_perm=200)
        mmds.append(obs)
        pvals.append(pv)

    sel_pos = bh_select(pvals, q=0.05)
    bh_neurons = [cand[i] for i in sel_pos]
    naive_top12 = list(map(int, np.argsort(-d_math)[:12]))

    def eval_set(indices: List[int]):
        if not indices:
            return {"count": 0, "math_drop": 0.0, "mem_drop": 0.0}
        ms = [np.ones(h1), np.ones(h2), np.ones(h3)]
        for g in indices:
            li = int(layer_of[g])
            ms[li][g - offsets[li]] = 0.0
        _, _, _, lgm = _forward(params, Xm_te, ms)
        _, _, _, lgf = _forward(params, Xf, ms)
        md = base_math - float(np.mean(np.argmax(lgm[:, :d_out_math], axis=1) == ym_te))
        fd = base_mem - float(np.mean(np.argmax(lgf[:, d_out_math:], axis=1) == yf))
        return {"count": len(indices), "math_drop": round(md, 4), "mem_drop": round(fd, 4)}

    return {
        "candidates_tested": len(cand),
        "probe_draws_per_arm": 16,
        "bh_selected_count": len(bh_neurons),
        "bh_selected_from_top24": sum(1 for i in sel_pos if i < 24),
        "bh_selected_from_ctrl24": sum(1 for i in sel_pos if i >= 24),
        "bh_selected_eval": eval_set(bh_neurons),
        "naive_top12_eval": eval_set(naive_top12),
    }


def main() -> None:
    t0 = time.time()
    max_init_diff = _verify_init_invariance(seed=11, alphas=(1.0, 2.0, 4.0))
    seeds = [11, 23, 37, 41, 53]
    runs = []
    ctx_seed11 = None

    for opt in ("sgd", "adam"):
        for alpha in (1.0, 2.0, 4.0):
            for s in seeds:
                r, ctx = _train_and_eval(s, opt, alpha)
                runs.append(r)
                if opt == "adam" and alpha == 1.0 and s == 11:
                    ctx_seed11 = ctx

    summary = {}
    for opt in ("sgd", "adam"):
        for alpha in (1.0, 2.0, 4.0):
            sub = [r for r in runs if r["opt"] == opt and r["alpha"] == alpha]
            key = f"{opt}_alpha_{int(alpha)}"
            summary[key] = {
                "mean_base_math_acc": round(float(np.mean([r["base_math_acc"] for r in sub])), 4),
                "mean_base_mem_acc": round(float(np.mean([r["base_mem_acc"] for r in sub])), 4),
                "mean_w1_over_w2_ratio": round(float(np.mean([r["w1_over_w2_ratio"] for r in sub])), 4),
                "mean_init_unsupported_share": round(float(np.mean([r["init_unsupported_share"] for r in sub])), 4),
                "mean_final_unsupported_share": round(float(np.mean([r["final_unsupported_share"] for r in sub])), 4),
                "mean_eff_rank_a3": round(float(np.mean([r["eff_rank_a3"] for r in sub])), 4),
                "mean_ablate_math_on_math_drop": round(float(np.mean([r["ablate_math_on_math_drop"] for r in sub])), 4),
                "mean_ablate_math_on_mem_drop": round(float(np.mean([r["ablate_math_on_mem_drop"] for r in sub])), 4),
                "mean_ablate_mem_on_mem_drop": round(float(np.mean([r["ablate_mem_on_mem_drop"] for r in sub])), 4),
                "mean_ablate_mem_on_math_drop": round(float(np.mean([r["ablate_mem_on_math_drop"] for r in sub])), 4),
            }

    oracle = run_placebo_oracle(seed=2026)
    mlp_placebo = run_mlp_neuron_placebo_control(ctx_seed11)

    out = {
        "spike": "dec30e_imbalance_placebo_collateral",
        "elapsed_sec": round(time.time() - t0, 3),
        "seeds": seeds,
        "max_init_logit_diff": max_init_diff,
        "part_a_summary": summary,
        "part_a_runs": runs,
        "part_b_oracle": oracle,
        "part_b_mlp_neuron_control": mlp_placebo,
    }
    res_path = Path(__file__).with_name("results_imbalance_placebo_collateral_dec30e.json")
    with open(res_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(f"DONE in {out['elapsed_sec']}s max_init_logit_diff={max_init_diff:.3e}")
    print("PART_A:", json.dumps(summary, indent=2))
    print("PART_B_ORACLE:", json.dumps(oracle, indent=2))
    print("PART_B_MLP:", json.dumps(mlp_placebo, indent=2))


if __name__ == "__main__":
    main()
