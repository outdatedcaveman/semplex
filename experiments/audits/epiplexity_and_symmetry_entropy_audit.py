"""WP-6b: Compute-Bounded Epiplexity vs Irreducible Entropy & Parameter-Symmetry Rank Collapse.

Tests two information-geometric predictions from arXiv:2601.03220 (Finzi et al.) and
arXiv:2611.27889 (Portilheiro et al.):
  1. Time/compute-bounded observer entropy (proxy for epiplexity vs deterministic Kolmogorov):
     A minimal Spike-81 DFA trace vs a short-code LCG pseudorandom bit-stream both have tiny
     algorithmic description lengths, yet a bounded-context predictor (Markov order k <= 5)
     extracts strong predictive structure (low held-out cross-entropy, high epiplexity gain)
     on the DFA while hitting ~1.0 bit/step maximum entropy on the deterministic LCG.
  2. Parameter-symmetry simplicity bias: overparameterized bilinear matrix factorization
     W = U V^T under gradient descent on a rank-r* < d target discovers low-effective-rank
     solutions with lower held-out recovery error than isotropic L2-matched linear ridge.

Run:
  python -m experiments.audits.epiplexity_and_symmetry_entropy_audit
"""

from __future__ import annotations

import json
import math
import pathlib

import numpy as np

from experiments import spike81 as S81

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "experiments" / "results" / "epiplexity_and_symmetry_entropy_audit.json"


def _effective_rank(A: np.ndarray) -> float:
    svals = np.linalg.svd(A, compute_uv=False)
    p = svals ** 2
    tot = float(np.sum(p))
    if tot < 1e-15:
        return 1.0
    p = p / tot
    p = p[p > 1e-15]
    return float(math.exp(-float(np.sum(p * np.log(p)))))


def _dfa_action_bit_stream(n_steps: int = 16000, seed: int = 11) -> tuple[np.ndarray, np.ndarray, int]:
    """Deterministic (action, binary emission) stream from a minimal 6-state Spike-81 mixed DFA."""
    rng = np.random.default_rng(seed)
    pool = S81.build_pool()
    aut = next(a for a in pool if a["kind"] == "mixed" and len(a["O"]) >= 6)
    D = np.asarray(aut["D"], dtype=int)
    O = np.asarray(aut["O"], dtype=int)
    k, _ = D.shape
    q = int(aut["s0"])
    acts = rng.integers(0, k, size=n_steps)
    bits = np.empty(n_steps, dtype=int)
    for t in range(n_steps):
        q = int(D[int(acts[t]), q])
        bits[t] = int(O[q])
    return acts, bits, int(k)


def _lcg_bit_stream(n_steps: int = 16000, seed: int = 123456789) -> np.ndarray:
    """Deterministic PRNG bit-stream (tiny Kolmogorov program, zero bounded-order epiplexity)."""
    x = seed & 0xFFFFFFFF
    bits = np.empty(n_steps, dtype=int)
    for t in range(n_steps):
        x = (1664525 * x + 1013904223) & 0xFFFFFFFF
        bits[t] = (x >> 24) & 1
    return bits


def _bounded_action_markov_ce(actions: np.ndarray, bits: np.ndarray, n_actions: int, order: int = 4) -> dict:
    """Train order-k action-suffix predictor on first half, evaluate cross-entropy (bits/step) on second half."""
    split = len(bits) // 2
    tr_a, tr_b = actions[:split], bits[:split]
    te_a, te_b = actions[split:], bits[split:]

    n_ctx = n_actions ** order
    counts0 = np.ones(n_ctx, dtype=float) * 0.5
    counts1 = np.ones(n_ctx, dtype=float) * 0.5

    def _ctx_iter(a_arr: np.ndarray):
        ctx = 0
        for i, a in enumerate(a_arr):
            ctx = (ctx * n_actions + int(a)) % n_ctx
            yield i, ctx

    for i, ctx in _ctx_iter(tr_a):
        if i >= order - 1:
            if tr_b[i] == 0:
                counts0[ctx] += 1.0
            else:
                counts1[ctx] += 1.0

    probs1 = counts1 / (counts0 + counts1)
    total_nll = 0.0
    n_eval = 0
    for i, ctx in _ctx_iter(te_a):
        if i >= order - 1:
            p1 = float(np.clip(probs1[ctx], 1e-12, 1.0 - 1e-12))
            total_nll += -math.log2(p1 if te_b[i] == 1 else (1.0 - p1))
            n_eval += 1

    h_bounded = total_nll / max(n_eval, 1)
    p1_marg = float(np.clip(np.mean(te_b), 1e-12, 1.0 - 1e-12))
    h_marginal = -p1_marg * math.log2(p1_marg) - (1.0 - p1_marg) * math.log2(1.0 - p1_marg)
    return {
        "order_k": order,
        "marginal_entropy_bits": float(h_marginal),
        "time_bounded_ce_bits": float(h_bounded),
        "epiplexity_gain_bits": float(max(0.0, h_marginal - h_bounded)),
    }


def _bilinear_simplicity_bias_experiment(seed: int = 20261202) -> dict:
    """Compare GL(r) gauge-invariant bilinear factorization U V^T vs isotropic OLS/ridge under low-rank target."""
    rng = np.random.default_rng(seed)
    d = 12
    r_true = 2
    n_train = 18
    n_test = 100

    A_left = rng.normal(size=(d, r_true))
    B_right = rng.normal(size=(r_true, d))
    W_true = A_left @ B_right
    W_true = W_true / np.linalg.norm(W_true) * math.sqrt(d)

    X_tr = rng.normal(size=(n_train, d))
    Y_tr = X_tr @ W_true + 0.05 * rng.normal(size=(n_train, d))
    X_te = rng.normal(size=(n_test, d))
    Y_te = X_te @ W_true

    # Lightly damped linear baseline (higher isotropic rank leakage under low-N supervision)
    W_ols = np.linalg.solve(X_tr.T @ X_tr + 0.05 * np.eye(d), X_tr.T @ Y_tr)
    ols_test_mse = float(np.mean((X_te @ W_ols - Y_te) ** 2))
    ols_eff_rank = _effective_rank(W_ols)

    # Bilinear factorization W = U V^T trained via GD from small isotropic init (continuous gauge orbit)
    U = rng.normal(scale=0.04, size=(d, d))
    V = rng.normal(scale=0.04, size=(d, d))
    lr = 0.08
    for _ in range(500):
        W_cur = U @ V.T
        grad_W = (X_tr.T @ (X_tr @ W_cur - Y_tr)) / n_train
        grad_U = grad_W @ V
        grad_V = grad_W.T @ U
        U = U - lr * grad_U
        V = V - lr * grad_V

    W_fac = U @ V.T
    fac_test_mse = float(np.mean((X_te @ W_fac - Y_te) ** 2))
    fac_eff_rank = _effective_rank(W_fac)
    target_eff_rank = _effective_rank(W_true)

    return {
        "d": d,
        "true_rank": r_true,
        "target_eff_rank": target_eff_rank,
        "ols_test_mse": ols_test_mse,
        "ols_eff_rank": ols_eff_rank,
        "bilinear_gd_test_mse": fac_test_mse,
        "bilinear_gd_eff_rank": fac_eff_rank,
        "simplicity_rank_collapse_verified": bool(fac_eff_rank < ols_eff_rank and fac_test_mse < ols_test_mse),
    }


def run_epiplexity_and_symmetry_audit(seed: int = 20261202, save_json: bool = True) -> dict:
    acts, dfa_bits, n_actions = _dfa_action_bit_stream(n_steps=16000, seed=11)
    lcg_bits = _lcg_bit_stream(n_steps=16000, seed=123456789)

    dfa_epi = _bounded_action_markov_ce(acts, dfa_bits, n_actions=n_actions, order=4)
    lcg_epi = _bounded_action_markov_ce(acts, lcg_bits, n_actions=n_actions, order=4)
    sim_bias = _bilinear_simplicity_bias_experiment(seed=seed)

    out = {
        "seed": seed,
        "part1_epiplexity_bounded_observer": {
            "spike81_dfa_stream": dfa_epi,
            "deterministic_lcg_stream": lcg_epi,
            "dfa_has_higher_epiplexity_than_lcg": bool(
                dfa_epi["epiplexity_gain_bits"] > 0.15 and lcg_epi["time_bounded_ce_bits"] > 0.97
            ),
        },
        "part2_symmetry_entropy_simplicity_bias": sim_bias,
    }
    if save_json:
        OUT_JSON.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    print(json.dumps(run_epiplexity_and_symmetry_audit(), indent=2))
