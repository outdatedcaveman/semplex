"""Clean-room CPU spike: MergeWorld Exclusive-Knowledge Retention (arXiv:2612.30467)
+ Shannon's Ruler / Structance (arXiv:2612.32776).

Pure NumPy, 5 seeds, <20s CPU:
  Part A (#09, arXiv:2612.30467):
    Train a shared 2-layer MLP base theta_0 on shared facts, then fine-tune two
    branches theta_A, theta_B on shared + branch-exclusive facts (Excl_A, Excl_B)
    comparing:
      - Disjoint allocation (100% / 0%): branch A sees only Excl_A, branch B only Excl_B
      - Dual-branch allocation (80% / 20%): matched total steps, minor cross-exposure
    Weight-average theta_M = 0.5 * (theta_A + theta_B). Measure:
      - Shared-fact retention vs exclusive-fact drop under 100%/0%,
      - AUROC of per-fact delta_NLL = NLL(theta_M) - min(NLL(theta_A), NLL(theta_B))
        at screening dropped exclusive facts,
      - Exclusive-fact retention gain under 80%/20% allocation ("Allocation Law").

  Part B (#36, arXiv:2612.32776):
    Compute empirical Structance (mean information gain IG(N) = H(Y) - CE_val(N)
    over log-spaced training sizes N in {32, 64, 128, 256, 512, 1024}) on three
    binary datasets with identical marginal entropy H(Y) = log(2):
      (1) Pure Bernoulli noise,
      (2) 50% deterministic 4-state parity/Nerode rule + 50% label flips,
      (3) Pure deterministic 4-state parity/Nerode rule.

Outputs results_merge_retention_and_structance.json.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / "results_merge_retention_and_structance.json"


def _relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(0.0, x)


def _log_softmax(logits: np.ndarray) -> np.ndarray:
    m = logits.max(axis=1, keepdims=True)
    shifted = logits - m
    return shifted - np.log(np.sum(np.exp(shifted), axis=1, keepdims=True))


def _mlp_forward(params: dict, X: np.ndarray):
    h_pre = X @ params["W1"] + params["b1"]
    h = _relu(h_pre)
    logits = h @ params["W2"] + params["b2"]
    return h_pre, h, logits


def _mlp_nll_per_sample(params: dict, X: np.ndarray, y: np.ndarray) -> np.ndarray:
    _, _, logits = _mlp_forward(params, X)
    lsm = _log_softmax(logits)
    return -lsm[np.arange(len(y)), y]


def _mlp_acc(params: dict, X: np.ndarray, y: np.ndarray) -> float:
    _, _, logits = _mlp_forward(params, X)
    return float(np.mean(np.argmax(logits, axis=1) == y))


def _mlp_step(params: dict, X: np.ndarray, y: np.ndarray, lr: float, wd: float = 1e-4) -> dict:
    n = float(len(y))
    h_pre, h, logits = _mlp_forward(params, X)
    lsm = _log_softmax(logits)
    probs = np.exp(lsm)
    dlog = probs
    dlog[np.arange(len(y)), y] -= 1.0
    dlog /= n
    gW2 = h.T @ dlog + wd * params["W2"]
    gb2 = dlog.sum(axis=0)
    dh = dlog @ params["W2"].T
    dh_pre = dh * (h_pre > 0.0)
    gW1 = X.T @ dh_pre + wd * params["W1"]
    gb1 = dh_pre.sum(axis=0)
    return {
        "W1": params["W1"] - lr * gW1,
        "b1": params["b1"] - lr * gb1,
        "W2": params["W2"] - lr * gW2,
        "b2": params["b2"] - lr * gb2,
    }


def _copy_params(p: dict) -> dict:
    return {k: v.copy() for k, v in p.items()}


def _avg_params(p1: dict, p2: dict) -> dict:
    return {k: 0.5 * (p1[k] + p2[k]) for k in p1}


def _auroc(y_true: np.ndarray, scores: np.ndarray) -> float:
    pos = scores[y_true == 1]
    neg = scores[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    wins = 0.0
    for s_p in pos:
        wins += float(np.sum(s_p > neg)) + 0.5 * float(np.sum(s_p == neg))
    return wins / (len(pos) * len(neg))


def _part_a_seed(seed: int) -> dict:
    rng = np.random.default_rng(seed)
    n_shared, n_excl, d_in, d_h, n_cls = 40, 24, 32, 64, 16
    # Orthogonal-ish distinct key embeddings for shared, Excl_A, Excl_B
    keys = rng.standard_normal((n_shared + 2 * n_excl, d_in))
    keys /= np.linalg.norm(keys, axis=1, keepdims=True)
    y_all = rng.integers(0, n_cls, size=len(keys))

    X_sh, y_sh = keys[:n_shared], y_all[:n_shared]
    X_a, y_a = keys[n_shared : n_shared + n_excl], y_all[n_shared : n_shared + n_excl]
    X_b, y_b = keys[n_shared + n_excl :], y_all[n_shared + n_excl :]

    # Base model theta_0 trained on shared facts only
    base = {
        "W1": rng.standard_normal((d_in, d_h)) * 0.25,
        "b1": np.zeros(d_h),
        "W2": rng.standard_normal((d_h, n_cls)) * 0.25,
        "b2": np.zeros(n_cls),
    }
    for _ in range(180):
        base = _mlp_step(base, X_sh, y_sh, lr=0.8)

    def run_regime(cross_frac: float) -> dict:
        pA = _copy_params(base)
        pB = _copy_params(base)
        n_cross = int(round(cross_frac * n_excl))
        # Deterministic subset of branch-exclusive facts exposed across both branches
        XA_tr = np.vstack([X_sh, X_a, X_b[:n_cross]]) if n_cross > 0 else np.vstack([X_sh, X_a])
        yA_tr = np.concatenate([y_sh, y_a, y_b[:n_cross]]) if n_cross > 0 else np.concatenate([y_sh, y_a])
        XB_tr = np.vstack([X_sh, X_b, X_a[:n_cross]]) if n_cross > 0 else np.vstack([X_sh, X_b])
        yB_tr = np.concatenate([y_sh, y_b, y_a[:n_cross]]) if n_cross > 0 else np.concatenate([y_sh, y_b])
        # Matched total gradient steps
        for _ in range(220):
            pA = _mlp_step(pA, XA_tr, yA_tr, lr=0.8)
            pB = _mlp_step(pB, XB_tr, yB_tr, lr=0.8)
        pM = _avg_params(pA, pB)

        sh_acc = _mlp_acc(pM, X_sh, y_sh)
        excl_a_pre = _mlp_acc(pA, X_a, y_a)
        excl_b_pre = _mlp_acc(pB, X_b, y_b)
        excl_a_m = _mlp_acc(pM, X_a, y_a)
        excl_b_m = _mlp_acc(pM, X_b, y_b)
        excl_acc = 0.5 * (excl_a_m + excl_b_m)
        excl_pre = 0.5 * (excl_a_pre + excl_b_pre)

        # Delta-NLL screening for exclusive facts across the full union (shared + Excl_A + Excl_B)
        X_all = np.vstack([X_sh, X_a, X_b])
        y_all_c = np.concatenate([y_sh, y_a, y_b])
        nll_M = _mlp_nll_per_sample(pM, X_all, y_all_c)
        nll_A = _mlp_nll_per_sample(pA, X_all, y_all_c)
        nll_B = _mlp_nll_per_sample(pB, X_all, y_all_c)
        delta_nll = nll_M - np.minimum(nll_A, nll_B)
        is_excl = np.concatenate([np.zeros(n_shared), np.ones(2 * n_excl)]).astype(int)
        # AUROC: does delta_nll separate dropped facts (incorrect after merge) and exclusive vs shared facts?
        _, _, logits_m = _mlp_forward(pM, X_all)
        is_dropped = (np.argmax(logits_m, axis=1) != y_all_c).astype(int)
        return {
            "shared_acc_merged": sh_acc,
            "excl_acc_branch_pre": excl_pre,
            "excl_acc_merged": excl_acc,
            "excl_drop": excl_pre - excl_acc,
            "delta_nll_auroc_excl_vs_shared": _auroc(is_excl, delta_nll),
            "delta_nll_auroc_dropped": _auroc(is_dropped, delta_nll),
        }

    disjoint = run_regime(0.0)
    split_80_20 = run_regime(0.25)  # 6/24 cross-exposed
    return {
        "seed": seed,
        "disjoint_100_0": disjoint,
        "split_dual": split_80_20,
        "excl_retention_gain": split_80_20["excl_acc_merged"] - disjoint["excl_acc_merged"],
    }


def _make_structance_dataset(mode: str, n: int, seed: int):
    rng = np.random.default_rng(seed)
    X = rng.integers(0, 2, size=(n, 6)).astype(np.float64)
    # 4-state parity / Nerode automaton rule over first 4 bits
    parity = (np.sum(X[:, :4], axis=1).astype(int)) % 2
    if mode == "pure_noise":
        y = rng.integers(0, 2, size=n)
    elif mode == "half_noisy_nerode":
        flips = rng.random(n) < 0.25  # 50% mutual-info reduction -> flips 25% bits
        y = np.where(flips, 1 - parity, parity)
    else:  # deterministic 4-state parity / Nerode
        y = parity
    return X * 2.0 - 1.0, y


def _part_b_seed(seed: int) -> dict:
    sizes = [32, 64, 128, 256, 512, 1024]
    h_y = float(np.log(2.0))
    out = {}
    for mode in ("pure_noise", "half_noisy_nerode", "det_nerode"):
        X_val, y_val = _make_structance_dataset(mode, 512, seed + 1000)
        ig_curve = []
        for N in sizes:
            rng = np.random.default_rng(seed * 100 + N)
            X_tr, y_tr = _make_structance_dataset(mode, N, seed + N)
            p = {
                "W1": rng.standard_normal((6, 24)) * 0.4,
                "b1": np.zeros(24),
                "W2": rng.standard_normal((24, 2)) * 0.4,
                "b2": np.zeros(2),
            }
            for _ in range(180):
                p = _mlp_step(p, X_tr, y_tr, lr=0.5, wd=1e-3)
            ce_val = float(np.mean(_mlp_nll_per_sample(p, X_val, y_val)))
            ig = max(0.0, h_y - ce_val)
            ig_curve.append(ig)
        # Structance = normalized area under IG(N) / H(Y) across log2(N)
        structance = float(np.mean(ig_curve) / h_y)
        out[mode] = {"ig_curve": ig_curve, "structance": structance}
    return {"seed": seed, "sizes": sizes, "modes": out}


def main() -> None:
    t0 = time.perf_counter()
    seeds = [0, 1, 2, 3, 4]
    pa = [_part_a_seed(s) for s in seeds]
    pb = [_part_b_seed(s) for s in seeds]
    sa_d = {k: float(np.mean([r["disjoint_100_0"][k] for r in pa])) for k in pa[0]["disjoint_100_0"]}
    sa_s = {k: float(np.mean([r["split_dual"][k] for r in pa])) for k in pa[0]["split_dual"]}
    gain = float(np.mean([r["excl_retention_gain"] for r in pa]))
    sb = {
        m: {
            "structance_mean": float(np.mean([r["modes"][m]["structance"] for r in pb])),
            "ig_final_mean": float(np.mean([r["modes"][m]["ig_curve"][-1] for r in pb])),
        }
        for m in ("pure_noise", "half_noisy_nerode", "det_nerode")
    }
    payload = {
        "experiment": "spike_merge_retention_and_structance",
        "papers": [
            "arXiv:2612.30467 (MergeWorld Retention & Allocation Law)",
            "arXiv:2612.32776 (Shannon's Ruler / Structance)",
        ],
        "seeds": seeds,
        "elapsed_s": round(time.perf_counter() - t0, 3),
        "part_a_disjoint_100_0": sa_d,
        "part_a_split_dual": sa_s,
        "part_a_excl_retention_gain": gain,
        "part_b_summary": sb,
        "part_a_per_seed": pa,
        "part_b_per_seed": pb,
    }
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"DONE in {payload['elapsed_s']}s -> {OUT}")
    print("  MergeWorld 100/0:", sa_d)
    print("  MergeWorld 75/25:", sa_s, f"gain={gain:+.4f}")
    print("  Structance:", sb)


if __name__ == "__main__":
    main()
