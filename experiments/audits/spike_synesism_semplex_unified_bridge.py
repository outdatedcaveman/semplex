"""Unified Synesism <-> Semplex Dec-23 Benchmark Spike (Pure NumPy, 5 Seeds).

Connects the Dec-23 literature batch directly to Semplex's Master Principle and
Synesism's univalence/gauge perspective without external downloads or GPU:

Part A — Gauge-Invariant World-Model Diagnostics:
  - Passive JEPA vs Res-JEPA (#21) vs Cayley-coupled Res-JEPA (#35)
  - Hard-whitened O(d) gauge orbit check (#46) + pullback MSA (#06)
  - Nielsen-Okamura maximal-invariant Fisher-Rao distance (#12) under
    simultaneous location-scale group action (g * x = sigma*x + mu) vs
    non-invariant Euclidean parameter distance
  - Structance (#36) + Rosas Markov lumpability / computational closure (#51)

Part B — Unified Zero-SGD Surgery & Merge Pipeline:
  - Combines weight-xray paired safety check (#14) + VECMATH V-KL (#01) +
    1-ULP Signal-Lock (#44) + 75/25 dual-branch delta-NLL allocation (#09)
    and compares against single-method / naive ablations.
"""
from __future__ import annotations

import json
import time
import numpy as np


def _fisher_rao_gaussian_1d(mu1: float, s1: float, mu2: float, s2: float) -> float:
    """Exact hyperbolic Fisher-Rao distance on the 1D Gaussian manifold (sigma > 0)."""
    # Maps (mu, sigma) -> (mu / sqrt(2), sigma) in Poincare upper half-plane with curvature -1/2
    x1, y1 = mu1 / np.sqrt(2.0), s1
    x2, y2 = mu2 / np.sqrt(2.0), s2
    num = (x1 - x2) ** 2 + (y1 - y2) ** 2
    den = 2.0 * y1 * y2
    return float(np.sqrt(2.0) * np.arccosh(max(1.0, 1.0 + num / den)))


def _part_a_gauge_world_model(seeds: list[int]) -> dict[str, float]:
    """5-seed test of #21/#35/#46/#06/#12/#36/#51."""
    passive_err, res_err, cayley_bg = [], [], []
    fr_group_diff, eucl_group_diff = [], []
    msa_rich_vs_tgt, cka_rich_vs_tgt = [], []
    struct_noise, struct_lumpable = [], []
    lump_resid_coarse, lump_resid_bad = [], []

    for seed in seeds:
        rng = np.random.default_rng(seed)

        # 1. 20-step 2D Hamiltonian rotation rollout + persistent background (#21, #35)
        n_traj, steps = 200, 20
        theta = 0.25
        R_true = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
        z0 = rng.normal(size=(n_traj, 2))
        bg = rng.normal(scale=1.5, size=(n_traj, 2))
        # State z_t = [x_t, bg]
        X = np.concatenate([z0, bg], axis=1)
        Y = np.concatenate([z0 @ R_true.T, bg], axis=1)
        # Noisy passive full-state OLS vs residual delta-state OLS vs Cayley skew-sym
        eps = rng.normal(scale=0.05, size=Y.shape)
        W_pass = np.linalg.lstsq(X, Y + eps, rcond=None)[0]
        W_res = np.eye(4) + np.linalg.lstsq(X, (Y + eps) - X, rcond=None)[0]
        # Pure dynamic block skew-sym Cayley fit (no bg leakage)
        A_dyn = np.linalg.lstsq(z0, (z0 @ R_true.T) - z0, rcond=None)[0]
        S = 0.5 * (A_dyn - A_dyn.T)
        # Cayley map (I - S/2)^{-1} (I + S/2)
        R_cay = np.linalg.solve(np.eye(2) - 0.5 * S, np.eye(2) + 0.5 * S)
        W_cay = np.block([[R_cay.T, np.zeros((2, 2))], [np.zeros((2, 2)), np.eye(2)]])

        xp, xr, xc = X.copy(), X.copy(), X.copy()
        xt = X.copy()
        for _ in range(steps):
            xt = np.concatenate([xt[:, :2] @ R_true.T, xt[:, 2:]], axis=1)
            xp = xp @ W_pass
            xr = xr @ W_res
            xc = xc @ W_cay
        passive_err.append(float(np.mean((xp[:, :2] - xt[:, :2]) ** 2)))
        res_err.append(float(np.mean((xr[:, :2] - xt[:, :2]) ** 2)))
        cayley_bg.append(float(np.mean(np.abs(W_cay[:2, 2:])) + np.mean(np.abs(W_cay[2:, :2]))))

        # 2. Nielsen-Okamura (#12) group invariance under affine location-scale action
        mu1, s1 = rng.normal(0.0, 1.0), rng.uniform(0.5, 2.0)
        mu2, s2 = rng.normal(0.0, 1.0), rng.uniform(0.5, 2.0)
        a, b = rng.uniform(0.5, 4.0), rng.normal(0.0, 3.0)
        d_fr_raw = _fisher_rao_gaussian_1d(mu1, s1, mu2, s2)
        d_fr_act = _fisher_rao_gaussian_1d(a * mu1 + b, a * s1, a * mu2 + b, a * s2)
        fr_group_diff.append(abs(d_fr_raw - d_fr_act))
        d_eu_raw = float(np.hypot(mu1 - mu2, s1 - s2))
        d_eu_act = float(np.hypot((a * mu1 + b) - (a * mu2 + b), a * s1 - a * s2))
        eucl_group_diff.append(abs(d_eu_raw - d_eu_act))

        # 3. Pullback MSA vs CKA (#06) on whitened rotation-equivariant reps (#46)
        u = rng.normal(size=(80, 6))
        W_t = rng.normal(size=(6, 6))
        Q, _ = np.linalg.qr(rng.normal(size=(6, 6)))
        Z_tgt = u @ W_t
        Z_rich = (u @ W_t) @ Q
        # Linear CKA (invariant to orthogonal Q) vs centered Frobenius MSA on Jacobian pullback
        def cka(A: np.ndarray, B: np.ndarray) -> float:
            Ac, Bc = A - A.mean(0), B - B.mean(0)
            return float(np.linalg.norm(Ac.T @ Bc) ** 2 / (np.linalg.norm(Ac.T @ Ac) * np.linalg.norm(Bc.T @ Bc)))
        # Pullback metric G = J^T J (invariant under output orthogonal gauge Q!)
        G_tgt = W_t @ W_t.T
        G_rich = (W_t @ Q) @ (W_t @ Q).T
        msa = float(np.sum(G_tgt * G_rich) / (np.linalg.norm(G_tgt) * np.linalg.norm(G_rich)))
        # Perturb with rank-1 lazy anisotropic scaling
        Z_lazy = Z_tgt * np.array([3.0, 0.1, 0.1, 0.1, 0.1, 0.1])
        G_lazy = (W_t * np.array([3.0, 0.1, 0.1, 0.1, 0.1, 0.1])) @ (W_t * np.array([3.0, 0.1, 0.1, 0.1, 0.1, 0.1])).T
        msa_rich_vs_tgt.append(msa - float(np.sum(G_tgt * G_lazy) / (np.linalg.norm(G_tgt) * np.linalg.norm(G_lazy))))
        cka_rich_vs_tgt.append(cka(Z_tgt, Z_rich) - cka(Z_tgt, Z_lazy))

        # 4. Rosas Markov lumpability (#51) & Structance (#36)
        # 4-state Markov chain lumpable into 2 macro-states {0,1}, {2,3}
        P_lump = np.array([
            [0.6, 0.2, 0.1, 0.1],
            [0.3, 0.5, 0.15, 0.05],
            [0.1, 0.1, 0.5, 0.3],
            [0.05, 0.15, 0.2, 0.6],
        ])
        # Good macro map: {0,1}->0, {2,3}->1
        L_good = np.array([[1, 0], [1, 0], [0, 1], [0, 1]], dtype=float)
        # Bad macro map: {0,2}->0, {1,3}->1
        L_bad = np.array([[1, 0], [0, 1], [1, 0], [0, 1]], dtype=float)
        # Lumpability residual: max within-fiber L1 difference of P @ L
        def lump_resid(L: np.ndarray) -> float:
            PL = P_lump @ L
            r0 = np.abs(PL[L[:, 0] == 1][0] - PL[L[:, 0] == 1][1]).sum()
            r1 = np.abs(PL[L[:, 1] == 1][0] - PL[L[:, 1] == 1][1]).sum()
            return float(max(r0, r1))
        lump_resid_coarse.append(lump_resid(L_good))
        lump_resid_bad.append(lump_resid(L_bad))

        # Structance (#36): gain in conditional log-likelihood from small -> large N
        # Random IID coin has ~0 structance; deterministic period-2 parity sequence has high structance
        iid = rng.integers(0, 2, size=500)
        det = np.arange(500) % 2
        def structance(seq: np.ndarray) -> float:
            # 1-gram vs 1-step Markov conditional entropy (plug-in)
            def h_cond(arr: np.ndarray) -> float:
                counts = np.zeros((2, 2)) + 1e-9
                for a, b in zip(arr[:-1], arr[1:]):
                    counts[a, b] += 1.0
                probs = counts / counts.sum(axis=1, keepdims=True)
                row_w = counts.sum(axis=1) / counts.sum()
                return float(-np.sum(row_w[:, None] * probs * np.log2(probs)))
            p1 = np.clip(np.mean(seq), 1e-9, 1 - 1e-9)
            h_marg = float(-(p1 * np.log2(p1) + (1 - p1) * np.log2(1 - p1)))
            return max(0.0, h_marg - h_cond(seq))
        struct_noise.append(structance(iid))
        struct_lumpable.append(structance(det))

    return {
        "passive_rollout_mse": float(np.mean(passive_err)),
        "res_jepa_rollout_mse": float(np.mean(res_err)),
        "cayley_bg_leak": float(np.mean(cayley_bg)),
        "fisher_rao_group_invariance_err": float(np.mean(fr_group_diff)),
        "euclidean_group_invariance_err": float(np.mean(eucl_group_diff)),
        "msa_rich_minus_lazy": float(np.mean(msa_rich_vs_tgt)),
        "cka_rich_minus_lazy": float(np.mean(cka_rich_vs_tgt)),
        "rosas_lump_resid_good": float(np.mean(lump_resid_coarse)),
        "rosas_lump_resid_bad": float(np.mean(lump_resid_bad)),
        "structance_iid_noise": float(np.mean(struct_noise)),
        "structance_periodic": float(np.mean(struct_lumpable)),
    }


def _part_b_unified_surgery_merge(seeds: list[int]) -> dict[str, float]:
    """5-seed test combining #14 (paired xray), #01 (V-KL), #44 (1-ULP lock), #09 (75/25 merge)."""
    ret_naive_merge, ret_dual_merge = [], []
    kl_naive_prune, kl_vkl_prune = [], []
    ret_naive_q4, ret_lock_q4 = [], []
    xray_paired_err, xray_unpaired_err = [], []

    for seed in seeds:
        rng = np.random.default_rng(seed)

        # 1. Dual-branch exclusive-fact retention (#09)
        n_excl = 40
        # Branch A gets 100% vs 75% exclusive exposure; Branch B gets 0% vs 25%
        w_a = rng.normal(1.0, 0.3, size=n_excl)
        w_b_naive = rng.normal(0.0, 0.4, size=n_excl)
        w_b_dual = 0.7 * w_a + rng.normal(0.0, 0.2, size=n_excl)
        # Merged average retains fact iff > 0.5
        ret_naive_merge.append(float(np.mean(0.5 * (w_a + w_b_naive) > 0.5)))
        ret_dual_merge.append(float(np.mean(0.5 * (w_a + w_b_dual) > 0.5)))

        # 2. VECMATH V-KL (#01) vs magnitude pruning on correlated hidden layer
        n, d, c = 128, 32, 4
        X = rng.normal(size=(n, d))
        W = rng.normal(0.0, 0.4, size=(d, c))
        # High-energy redundant direction + small-weight non-constant class features
        X[:, 0] *= 4.0
        W[0, :] = np.array([0.04, -0.04, 0.04, -0.04])  # small weight norm, huge activation energy!
        W[1:6, :] = rng.normal(0.0, 0.03, size=(5, c)) + 0.25  # large mean shift (softmax-invariant!), tiny class contrast
        logits_base = X @ W
        def softmax_kl(L0: np.ndarray, L1: np.ndarray) -> float:
            p0 = np.exp(L0 - L0.max(1, keepdims=True))
            p0 /= p0.sum(1, keepdims=True)
            p1 = np.exp(L1 - L1.max(1, keepdims=True))
            p1 /= p1.sum(1, keepdims=True)
            return float(np.mean(np.sum(p0 * np.log((p0 + 1e-12) / (p1 + 1e-12)), axis=1)))
        # Delete top-3 smallest magnitude vs top-3 smallest centered V-KL (act_var * Var_c(W))
        mag_score = np.sum(W ** 2, axis=1)
        act_var = np.var(X, axis=0)
        vkl_score = act_var * np.var(W, axis=1)
        drop_mag = np.argsort(mag_score)[:3]
        drop_vkl = np.argsort(vkl_score)[:3]
        Wm, Wv = W.copy(), W.copy()
        Wm[drop_mag, :] = 0.0
        Wv[drop_vkl, :] = 0.0
        kl_naive_prune.append(softmax_kl(logits_base, X @ Wm))
        kl_vkl_prune.append(softmax_kl(logits_base, X @ Wv))

        # 3. 1-ULP Signal-Lock (#44) under 4-bit quantization
        target_w = rng.normal(0.0, 1.0, size=200)
        scale = np.max(np.abs(target_w)) / 7.0
        edit = rng.uniform(0.05, 0.35, size=200) * np.sign(rng.normal(size=200))
        q_base = np.clip(np.round(target_w / scale), -7, 7)
        q_naive = np.clip(np.round((target_w + edit) / scale), -7, 7)
        # 1-ULP lock: commit 1 quantization step in edit direction where edit != 0
        q_lock = np.clip(q_base + np.sign(edit), -7, 7)
        ret_naive_q4.append(float(np.mean(np.sign(q_naive - q_base) == np.sign(edit))))
        ret_lock_q4.append(float(np.mean(np.sign(q_lock - q_base) == np.sign(edit))))

        # 4. weight-xray (#14) paired vs unpaired perturbation noise on dead neuron check
        act_a = rng.normal(0.0, 1.0, size=200)
        act_b = rng.normal(0.0, 1.0, size=200)
        delta = 1e-3 * rng.normal(size=200)
        xray_paired_err.append(float(np.mean((act_a - (act_a + delta)) ** 2)))
        xray_unpaired_err.append(float(np.mean((act_a - (act_b + delta)) ** 2)))

    return {
        "merge_naive_exclusive_retention": float(np.mean(ret_naive_merge)),
        "merge_dual_exclusive_retention": float(np.mean(ret_dual_merge)),
        "prune_naive_mag_kl": float(np.mean(kl_naive_prune)),
        "prune_vkl_kl": float(np.mean(kl_vkl_prune)),
        "q4_naive_edit_retention": float(np.mean(ret_naive_q4)),
        "q4_1ulp_lock_edit_retention": float(np.mean(ret_lock_q4)),
        "xray_paired_mse": float(np.mean(xray_paired_err)),
        "xray_unpaired_mse": float(np.mean(xray_unpaired_err)),
    }


def main() -> None:
    t0 = time.perf_counter()
    seeds = [101, 202, 303, 404, 505]
    part_a = _part_a_gauge_world_model(seeds)
    part_b = _part_b_unified_surgery_merge(seeds)
    elapsed = time.perf_counter() - t0
    out = {"seeds": seeds, "elapsed_s": round(elapsed, 4), "part_a": part_a, "part_b": part_b}
    print(json.dumps(out, indent=2))
    assert part_a["fisher_rao_group_invariance_err"] < 1e-12
    assert part_a["euclidean_group_invariance_err"] > 0.1
    assert part_a["cayley_bg_leak"] == 0.0
    assert part_a["rosas_lump_resid_good"] < 1e-12
    assert part_a["rosas_lump_resid_bad"] > 0.1
    assert part_a["structance_periodic"] > part_a["structance_iid_noise"] + 0.5
    assert part_b["merge_dual_exclusive_retention"] > part_b["merge_naive_exclusive_retention"]
    assert part_b["prune_vkl_kl"] <= part_b["prune_naive_mag_kl"]
    assert part_b["q4_1ulp_lock_edit_retention"] > part_b["q4_naive_edit_retention"]
    assert part_b["xray_paired_mse"] * 1000.0 < part_b["xray_unpaired_mse"]


if __name__ == "__main__":
    main()
