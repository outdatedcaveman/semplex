"""Semplex Clean-Input Imbalance & High-Power Placebo Follow-Up (Round 2026-12-30f).

Follows directly from Round 2026-12-30e (a7f4db42):
  1. Removes the 4 Gaussian distractor input columns (clean d_core=41) so math
     generalization stays alive and we can measure PURE P550 unsupported-task
     input weight share inside math- vs mem-selective neurons (and cross-task
     collateral drops) under SGD+WD vs Adam+WD across alpha in {1.0, 2.0, 4.0}.
  2. Raises probe count from m=n=6 -> m=n=12 (with n_perm=1200 >= M/q=800) on the
     mixed-40 oracle (30 null across K in {2,4,8} + 10 true K=4->class 0 shifts) to
     verify the power recovery predicted in Round e while keeping empirical FDR <= 0.05.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

from cerp.audits import spike_imbalance_placebo_collateral_dec30e as E


def _make_clean_dataset(seed: int, n_bits: int = 4, n_facts: int = 32):
    rng = np.random.default_rng(seed)
    d_in = 2 * n_bits + n_facts + 1  # 41 clean inputs (0 distractor cols)
    d_out_math = 2 * (1 << n_bits) - 1  # 31
    d_out_mem = n_facts                 # 32
    d_out = d_out_math + d_out_mem

    all_pairs = [(a, b) for a in range(1 << n_bits) for b in range(1 << n_bits)]
    perm = rng.permutation(len(all_pairs))
    math_tr = [all_pairs[i] for i in perm[:180]]
    math_te = [all_pairs[i] for i in perm[180:]]

    def make_math_xy(pairs):
        X = np.zeros((len(pairs), d_in), dtype=np.float64)
        y = np.zeros(len(pairs), dtype=np.int64)
        for i, (a, b) in enumerate(pairs):
            for k in range(n_bits):
                X[i, k] = (a >> k) & 1
                X[i, n_bits + k] = (b >> k) & 1
            X[i, -1] = 1.0
            y[i] = a + b
        return X, y

    Xm_tr, ym_tr = make_math_xy(math_tr)
    Xm_te, ym_te = make_math_xy(math_te)

    yf = rng.integers(0, d_out_mem, size=n_facts)
    Xf = np.zeros((n_facts, d_in), dtype=np.float64)
    for i in range(n_facts):
        Xf[i, 2 * n_bits + i] = 1.0
    return Xm_tr, ym_tr, Xm_te, ym_te, Xf, yf, d_in, d_out_math, d_out_mem, d_out


def _verify_clean_init_invariance(seed: int = 11, alphas=(1.0, 2.0, 4.0)) -> float:
    Xm_tr, _, Xm_te, _, Xf, _, d_in, _, _, d_out = _make_clean_dataset(seed)
    X_all = np.vstack([Xm_tr[:16], Xm_te[:16], Xf[:16]])
    p1 = E._init_params(np.random.default_rng(seed + 1000), d_in, d_out, 1.0)
    _, _, _, lg1 = E._forward(p1, X_all)
    max_diff = 0.0
    for a in alphas:
        pa = E._init_params(np.random.default_rng(seed + 1000), d_in, d_out, a)
        _, _, _, lga = E._forward(pa, X_all)
        max_diff = max(max_diff, float(np.max(np.abs(lg1 - lga))))
    return max_diff


def _train_clean(seed: int, opt: str, alpha: float, wd: float = 5e-4) -> dict:
    Xm_tr, ym_tr, Xm_te, ym_te, Xf, yf, d_in, d_out_math, d_out_mem, d_out = _make_clean_dataset(seed)
    h1 = h2 = h3 = 64
    params = E._init_params(np.random.default_rng(seed + 1000), d_in, d_out, alpha, h1, h2, h3)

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
        steps, lr = 600, 0.015
        m_adam = [np.zeros_like(q) for q in params]
        v_adam = [np.zeros_like(q) for q in params]
    else:
        steps, lr = 900, 0.08

    for step in range(1, steps + 1):
        a1m, a2m, a3m, lgm = E._forward(params, Xm_tr)
        pm = E._softmax(lgm[:, :d_out_math])
        pm[np.arange(len(ym_tr)), ym_tr] -= 1.0
        dm = np.zeros_like(lgm)
        dm[:, :d_out_math] = pm / len(ym_tr)

        a1f, a2f, a3f, lgf = E._forward(params, Xf)
        pf = E._softmax(lgf[:, d_out_math:])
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
        _, _, _, lg = E._forward(params, Xm_te, masks)
        return float(np.mean(np.argmax(lg[:, :d_out_math], axis=1) == ym_te))

    def acc_mem(masks=None) -> float:
        _, _, _, lg = E._forward(params, Xf, masks)
        return float(np.mean(np.argmax(lg[:, d_out_math:], axis=1) == yf))

    base_math = acc_math()
    base_mem = acc_mem()
    _, _, a3_all, _ = E._forward(params, np.vstack([Xm_te, Xf]))
    eff_rank_a3 = E._participation_ratio(a3_all)

    w1_norm = float(np.linalg.norm(params[0]))
    w2_norm = float(np.linalg.norm(params[2]))

    # Layer-1 selectivity: measure unsupported-task input weight share (P550 clean analogue!)
    # Inputs 0..7 = math bits; inputs 8..39 = 32 fact one-hots; input 40 = math task flag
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

    # Measure unsupported-task input weight share directly on layer-1 neurons
    W1 = params[0]  # (41, 64)
    l1_math_cols = [i for i in range(h1) if s_math[i] > 0]
    l1_mem_cols = [i for i in range(h1) if s_mem[i] > 0]
    fact_share_in_math_l1 = (
        float(np.linalg.norm(W1[8:40, l1_math_cols]) / max(1e-12, np.linalg.norm(W1[:, l1_math_cols])))
        if l1_math_cols else 0.0
    )
    math_share_in_mem_l1 = (
        float(np.linalg.norm(W1[0:8, l1_mem_cols]) / max(1e-12, np.linalg.norm(W1[:, l1_mem_cols])))
        if l1_mem_cols else 0.0
    )

    def build_masks(indices: List[int]):
        ms = [np.ones(h1), np.ones(h2), np.ones(h3)]
        offsets = [0, h1, h1 + h2]
        for g in indices:
            li = int(layer_of[g])
            ms[li][g - offsets[li]] = 0.0
        return ms

    mm = build_masks(math_circuit)
    fm = build_masks(mem_circuit)
    return {
        "seed": seed,
        "opt": opt,
        "alpha": alpha,
        "base_math_acc": round(base_math, 4),
        "base_mem_acc": round(base_mem, 4),
        "w1_over_w2_ratio": round(w1_norm / max(1e-12, w2_norm), 4),
        "fact_share_in_math_l1": round(fact_share_in_math_l1, 4),
        "math_share_in_mem_l1": round(math_share_in_mem_l1, 4),
        "eff_rank_a3": round(eff_rank_a3, 4),
        "ablate_math_on_math_drop": round(base_math - acc_math(mm), 4),
        "ablate_math_on_mem_drop": round(base_mem - acc_mem(mm), 4),
        "ablate_mem_on_mem_drop": round(base_mem - acc_mem(fm), 4),
        "ablate_mem_on_math_drop": round(base_math - acc_math(fm), 4),
    }


def _run_placebo_m12(seed: int = 2026, m: int = 12, n_perm: int = 1200) -> dict:
    rng = np.random.default_rng(seed)
    null_p, null_js, null_mmd = [], [], []
    by_k = {}
    for K in (2, 4, 8):
        js_l, mmd_l, p_l = [], [], []
        for _ in range(10):
            x = rng.integers(0, K, size=m)
            y = rng.integers(0, K, size=m)
            js_l.append(E.plugin_js_exact(x, y))
            obs, pv = E.permutation_placebo_p(x, y, rng, n_perm=n_perm)
            mmd_l.append(obs)
            p_l.append(pv)
        null_js.extend(js_l)
        null_mmd.extend(mmd_l)
        null_p.extend(p_l)
        by_k[f"K{K}"] = {
            "mean_plugin_js": round(float(np.mean(js_l)), 4),
            "mean_unbiased_mmd2": round(float(np.mean(mmd_l)), 4),
            "plugin_js_fp_rate_gt_0_1": round(float(np.mean(np.array(js_l) > 0.1)), 4),
        }
    sig_p, sig_js = [], []
    for _ in range(10):
        x = rng.integers(0, 4, size=m)
        y = np.zeros(m, dtype=np.int64)
        sig_js.append(E.plugin_js_exact(x, y))
        _, pv = E.permutation_placebo_p(x, y, rng, n_perm=n_perm)
        sig_p.append(pv)

    mixed_p = null_p + sig_p
    mixed_js = null_js + sig_js
    sel_bh = E.bh_select(mixed_p, q=0.05)
    fp_bh = sum(1 for i in sel_bh if i < 30)
    tp_bh = sum(1 for i in sel_bh if i >= 30)
    sel_js = [i for i, v in enumerate(mixed_js) if v > 0.1]
    fp_js = sum(1 for i in sel_js if i < 30)
    tp_js = sum(1 for i in sel_js if i >= 30)
    return {
        "m_probes_per_arm": m,
        "n_perm": n_perm,
        "by_entropy_null": by_k,
        "mixed_40_plugin_js_gt_0_1": {
            "selected": len(sel_js), "false_positives": fp_js, "true_positives": tp_js,
            "empirical_fdr": round(fp_js / max(1, len(sel_js)), 4),
            "power": round(tp_js / 10.0, 4),
        },
        "mixed_40_placebo_bh_q05": {
            "selected": len(sel_bh), "false_positives": fp_bh, "true_positives": tp_bh,
            "empirical_fdr": round(fp_bh / max(1, len(sel_bh)), 4),
            "power": round(tp_bh / 10.0, 4),
        },
    }


def main() -> None:
    t0 = time.time()
    max_init_diff = _verify_clean_init_invariance(seed=11, alphas=(1.0, 2.0, 4.0))
    seeds = [11, 23, 37]
    runs = []
    for opt in ("sgd", "adam"):
        for alpha in (1.0, 2.0, 4.0):
            for s in seeds:
                runs.append(_train_clean(s, opt, alpha))

    summary = {}
    for opt in ("sgd", "adam"):
        for alpha in (1.0, 2.0, 4.0):
            sub = [r for r in runs if r["opt"] == opt and r["alpha"] == alpha]
            summary[f"{opt}_alpha_{int(alpha)}"] = {
                k: round(float(np.mean([r[k] for r in sub])), 4)
                for k in (
                    "base_math_acc", "base_mem_acc", "w1_over_w2_ratio",
                    "fact_share_in_math_l1", "math_share_in_mem_l1",
                    "eff_rank_a3", "ablate_math_on_math_drop", "ablate_math_on_mem_drop",
                    "ablate_mem_on_mem_drop", "ablate_mem_on_math_drop",
                )
            }

    placebo_m6 = _run_placebo_m12(seed=2026, m=6, n_perm=1200)
    placebo_m12 = _run_placebo_m12(seed=2026, m=12, n_perm=1200)

    out = {
        "spike": "dec30f_clean_imbalance_placebo",
        "elapsed_sec": round(time.time() - t0, 3),
        "seeds": seeds,
        "max_init_logit_diff": max_init_diff,
        "part_a_clean_summary": summary,
        "part_a_clean_runs": runs,
        "part_b_m6_nperm1200": placebo_m6,
        "part_b_m12_nperm1200": placebo_m12,
    }
    res_path = Path(__file__).with_name("results_clean_imbalance_placebo_dec30f.json")
    with open(res_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(f"DONE in {out['elapsed_sec']}s max_init_logit_diff={max_init_diff:.3e}")
    print("PART_A_CLEAN:", json.dumps(summary, indent=2))
    print("PART_B_M6:", json.dumps(placebo_m6["mixed_40_placebo_bh_q05"]))
    print("PART_B_M12:", json.dumps(placebo_m12, indent=2))


if __name__ == "__main__":
    main()
