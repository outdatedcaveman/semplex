"""Semplex Matched-Loss SGD Decoupling Control & 5-Seed Placebo FDR Check (Round 2026-12-31a).

Follows directly from Round 2026-12-30f (1532c939):
  - Includes stdout heartbeat per (seed, alpha) and statistical guardrail
    `assert_placebo_budget(m_tests, q, n_perm, probes_per_arm)`.
  - Trains each clean 41-dim zero-bias 64-64-64 ReLU MLP under SGD+WD (lr=0.08, wd=5e-4)
    across alpha in {1.0, 2.0, 4.0} (seeds [11, 23, 37]) until MATCHED train loss
    (math CE <= 0.05 AND mem CE <= 0.05, capped at max_steps=3000), separating true
    modular circuit separation (selectivity ratios) from redundant spreading.
  - Runs a 5-seed multi-draw check of m=12, n_perm=1200 BH placebo empirical FDR
    (q=0.05, M=40 mixed oracle) vs plug-in JS divergence (> 0.1).
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Dict, List

import numpy as np

from cerp.audits import spike_imbalance_placebo_collateral_dec30e as E
from cerp.audits import spike_clean_imbalance_placebo_dec30f as F


def assert_placebo_budget(m_tests: int, q: float, n_perm: int, probes_per_arm: int) -> None:
    """Enforce discrete permutation floor and minimum probe count for BH FDR."""
    min_perm = math.ceil(m_tests / q)
    if n_perm < min_perm:
        raise ValueError(
            f"permutation floor trap: n_perm={n_perm} < ceil(M/q)={min_perm} "
            f"(p_min={1/(n_perm+1):.5f} > q/M={q/m_tests:.5f})"
        )
    if probes_per_arm < 8:
        raise ValueError(f"probes_per_arm={probes_per_arm} < 8 risks near-zero BH power")


def _ce_loss(logits: np.ndarray, y: np.ndarray) -> float:
    p = E._softmax(logits)
    idx = np.arange(len(y))
    return float(-np.mean(np.log(np.clip(p[idx, y], 1e-12, 1.0))))


def _train_matched_loss(seed: int, alpha: float, target_loss: float = 0.05,
                        max_steps: int = 3000, lr: float = 0.08, wd: float = 5e-4) -> dict:
    Xm_tr, ym_tr, Xm_te, ym_te, Xf, yf, d_in, d_out_math, d_out_mem, d_out = F._make_clean_dataset(seed)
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

    steps_done = max_steps
    m_loss = f_loss = float("inf")
    matched = False
    for step in range(1, max_steps + 1):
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

        if step % 50 == 0 or step == max_steps:
            m_loss = _ce_loss(lgm[:, :d_out_math], ym_tr)
            f_loss = _ce_loss(lgf[:, d_out_math:], yf)
            if m_loss <= target_loss and f_loss <= target_loss:
                steps_done = step
                matched = True
                break

        gm = backprop(Xm_tr, a1m, a2m, a3m, dm)
        gf = backprop(Xf, a1f, a2f, a3f, df)
        grads = [gm[i] + gf[i] + (wd * params[i] if params[i].ndim == 2 else 0.0) for i in range(len(params))]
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
    m_on_m = base_math - acc_math(mm)
    m_on_f = base_mem - acc_mem(mm)
    f_on_f = base_mem - acc_mem(fm)
    f_on_m = base_math - acc_math(fm)

    row = {
        "seed": seed,
        "alpha": alpha,
        "matched_target": matched,
        "steps_to_match": steps_done,
        "final_math_train_loss": round(m_loss, 5),
        "final_mem_train_loss": round(f_loss, 5),
        "base_math_acc": round(base_math, 4),
        "base_mem_acc": round(base_mem, 4),
        "w1_over_w2_ratio": round(w1_norm / max(1e-12, w2_norm), 4),
        "eff_rank_a3": round(eff_rank_a3, 4),
        "ablate_math_on_math_drop": round(m_on_m, 4),
        "ablate_math_on_mem_drop": round(m_on_f, 4),
        "ablate_mem_on_mem_drop": round(f_on_f, 4),
        "ablate_mem_on_math_drop": round(f_on_m, 4),
        "math_sel_ratio": round(m_on_m / max(0.01, abs(m_on_f)), 4),
        "mem_sel_ratio": round(f_on_f / max(0.01, abs(f_on_m)), 4),
    }
    print(
        f"[heartbeat] seed={seed} alpha={alpha} matched={matched} steps={steps_done} "
        f"m_loss={m_loss:.4f} math={base_math:.3f} rank={eff_rank_a3:.2f} "
        f"m_sel={row['math_sel_ratio']:.2f} f_sel={row['mem_sel_ratio']:.2f}",
        flush=True,
    )
    return row


def _run_bh_5seed(seeds=(2026, 2027, 2028, 2029, 2030), m: int = 12, n_perm: int = 1200) -> dict:
    assert_placebo_budget(m_tests=40, q=0.05, n_perm=n_perm, probes_per_arm=m)
    per_seed = []
    for sd in seeds:
        r = F._run_placebo_m12(seed=sd, m=m, n_perm=n_perm)
        bh = r["mixed_40_placebo_bh_q05"]
        js = r["mixed_40_plugin_js_gt_0_1"]
        per_seed.append({
            "seed": sd,
            "bh_fdr": bh["empirical_fdr"],
            "bh_power": bh["power"],
            "bh_fp": bh["false_positives"],
            "bh_tp": bh["true_positives"],
            "js_fdr": js["empirical_fdr"],
            "js_fp": js["false_positives"],
        })
        print(f"[heartbeat] bh_seed={sd} bh_fdr={bh['empirical_fdr']:.3f} power={bh['power']:.2f} js_fdr={js['empirical_fdr']:.3f}", flush=True)
    return {
        "seeds": list(seeds),
        "m_probes_per_arm": m,
        "n_perm": n_perm,
        "mean_bh_empirical_fdr": round(float(np.mean([r["bh_fdr"] for r in per_seed])), 4),
        "mean_bh_power": round(float(np.mean([r["bh_power"] for r in per_seed])), 4),
        "mean_js_empirical_fdr": round(float(np.mean([r["js_fdr"] for r in per_seed])), 4),
        "per_seed": per_seed,
    }


def main() -> None:
    t0 = time.time()
    max_init_diff = F._verify_clean_init_invariance(seed=11, alphas=(1.0, 2.0, 4.0))
    seeds = [11, 23, 37]
    runs = []
    for alpha in (1.0, 2.0, 4.0):
        for s in seeds:
            runs.append(_train_matched_loss(s, alpha))

    summary = {}
    for alpha in (1.0, 2.0, 4.0):
        sub = [r for r in runs if r["alpha"] == alpha]
        summary[f"sgd_alpha_{int(alpha)}"] = {
            "all_matched": all(r["matched_target"] for r in sub),
            **{
                k: round(float(np.mean([r[k] for r in sub])), 4)
                for k in (
                    "steps_to_match", "final_math_train_loss", "final_mem_train_loss",
                    "base_math_acc", "base_mem_acc", "w1_over_w2_ratio", "eff_rank_a3",
                    "ablate_math_on_math_drop", "ablate_math_on_mem_drop",
                    "ablate_mem_on_mem_drop", "ablate_mem_on_math_drop",
                    "math_sel_ratio", "mem_sel_ratio",
                )
            },
        }

    bh5 = _run_bh_5seed()
    out = {
        "spike": "dec31a_matched_loss_decoupling",
        "elapsed_sec": round(time.time() - t0, 3),
        "seeds": seeds,
        "target_loss": 0.05,
        "max_steps": 3000,
        "max_init_logit_diff": max_init_diff,
        "matched_loss_summary": summary,
        "matched_loss_runs": runs,
        "bh_5seed_m12": bh5,
    }
    res_path = Path(__file__).with_name("results_matched_loss_decoupling_dec31a.json")
    with open(res_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(f"DONE in {out['elapsed_sec']}s max_init_logit_diff={max_init_diff:.3e}")
    print("SUMMARY:", json.dumps(summary, indent=2))
    print("BH_5SEED:", json.dumps({k: v for k, v in bh5.items() if k != "per_seed"}, indent=2))


if __name__ == "__main__":
    main()
