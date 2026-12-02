"""WP-8: Numerical audits for remaining & tangential Semplex 2026-12-02 leads.

Covers 8 lightweight, deterministic CPU probes across the remaining batch:
  1. Lexotomy Softmax KL Identity & Interface vs Interior (paper:lexotomy-2026)
  2. Language-Statistics Cyclic Symmetry (2602.15029) & Architecture-as-Prior (2611.34816)
  3. Forward-Only Weight-Space Programming (2611.34612) & Bezier Connectivity (2611.33353)
  4. Extra-Info Bandit Regret (2611.33479) & Measurement Noise Scaling Ceiling (s42256/2611.35517)
  5. Looped Banach Contraction (2611.33896/Loopers) & Counterfactual Trajectory Reuse (2611.29259)
  6. Diffusion Guidance Variance Matching (2611.34801), Masked vs AR (2507.15857) & Coarse Detour (2611.34782)
  7. Geometric MDL Rank Selection (1905.11027/2611.36674) & Thermodynamic Doxastic Abstention (zenodo:24448374)
  8. Field Sphere Net (ThisIsNotUltron) & Model Carving Sparsity (model-carving)

Run:
  python -m experiments.audits.tangential_leads_suite_audit
"""

from __future__ import annotations

import json
import math
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "experiments" / "results" / "tangential_leads_suite_audit.json"


def _softmax(logits: np.ndarray) -> np.ndarray:
    z = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(z)
    return e / np.sum(e, axis=-1, keepdims=True)


def _kl(p: np.ndarray, q: np.ndarray) -> float:
    p_c = np.clip(p, 1e-12, 1.0)
    q_c = np.clip(q, 1e-12, 1.0)
    return float(np.mean(np.sum(p_c * np.log(p_c / q_c), axis=-1)))


def _cos(A: np.ndarray, B: np.ndarray) -> float:
    na = float(np.linalg.norm(A))
    nb = float(np.linalg.norm(B))
    if na < 1e-12 or nb < 1e-12:
        return 0.0
    return float(np.sum(A * B) / (na * nb))


def part1_lexotomy_kl_identity(seed: int = 20261202) -> dict:
    rng = np.random.default_rng(seed)
    H = rng.normal(size=(16, 10))
    W_U = rng.normal(size=(10, 6))
    logits = H @ W_U
    # Row-wise constant shift (pure interface gauge) preserves softmax exactly
    shift = rng.normal(size=(16, 1)) * 2.5
    p_orig = _softmax(logits)
    p_shift = _softmax(logits + shift)
    kl_row_shift = _kl(p_orig, p_shift)

    # Interior representation perturbation breaks output distribution unless conjugated
    H_pert = H + 0.35 * rng.normal(size=H.shape)
    kl_interior = _kl(p_orig, _softmax(H_pert @ W_U))
    return {
        "kl_under_logit_shift": kl_row_shift,
        "kl_under_interior_perturbation": kl_interior,
        "softmax_shift_invariant": bool(kl_row_shift < 1e-12 and kl_interior > 0.05),
    }


def part2_symmetry_circle_and_arch_prior(seed: int = 20261202) -> dict:
    # Cyclic Z_12 smoothed transition matrix -> top nontrivial eigenvectors lie on S^1
    n = 12
    P = np.zeros((n, n), dtype=float)
    for i in range(n):
        P[i, (i + 1) % n] = 0.45
        P[i, (i - 1) % n] = 0.45
        P[i, i] = 0.10
    evals, evecs = np.linalg.eigh(0.5 * (P + P.T))
    # Skip stationary vector (last), take top pair (indices -3, -2)
    coords = evecs[:, -3:-1]
    radii = np.linalg.norm(coords, axis=1)
    radius_cv = float(np.std(radii) / max(np.mean(radii), 1e-12))

    # Architecture-as-prior: compare initial hidden Gram alignment across MLP vs SkipNet
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(40, 8))
    Y_target = X @ rng.normal(size=(8, 4))
    G_target = Y_target @ Y_target.T

    W1 = rng.normal(scale=0.5, size=(8, 8))
    W2 = rng.normal(scale=0.5, size=(8, 8))
    H_mlp = np.tanh(np.tanh(X @ W1) @ W2)
    H_res = X + 0.5 * np.tanh(X @ W1) + 0.5 * np.tanh((X + 0.5 * np.tanh(X @ W1)) @ W2)
    cos_mlp = _cos(H_mlp @ H_mlp.T, G_target)
    cos_res = _cos(H_res @ H_res.T, G_target)
    return {
        "z12_circle_radius_cv": radius_cv,
        "init_gram_cos_mlp": cos_mlp,
        "init_gram_cos_residual": cos_res,
        "arch_prior_shifts_init_geometry": bool(radius_cv < 1e-10 and abs(cos_res - cos_mlp) > 0.05),
    }


def part3_fwsp_and_bezier_connectivity(seed: int = 20261202) -> dict:
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(60, 4))
    y = (X[:, 0] + 0.7 * X[:, 1] > 0).astype(float)
    w = np.zeros(5)

    def bce(theta: np.ndarray) -> float:
        z = X @ theta[:4] + theta[4]
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -20.0, 20.0)))
        return float(-np.mean(y * np.log(p + 1e-9) + (1.0 - y) * np.log(1.0 - p + 1e-9)))

    loss0 = bce(w)
    best_loss = loss0
    for step in range(250):
        u = rng.normal(size=5)
        u /= max(np.linalg.norm(u), 1e-12)
        eps = 0.25 * (0.992 ** step)
        cand_plus = w + eps * u
        cand_minus = w - eps * u
        lp, lm = bce(cand_plus), bce(cand_minus)
        if lp < best_loss and lp <= lm:
            w, best_loss = cand_plus, lp
        elif lm < best_loss:
            w, best_loss = cand_minus, lm

    # Marauder's Map: linear interpolation vs quadratic Bezier path between symmetric 2-hidden-unit XOR optima
    pts = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
    tgt = np.array([0, 1, 1, 0], dtype=float)

    def xor_loss(params: np.ndarray) -> float:
        # 2x2 W1 (4) + b1 (2) + W2 (2) + b2 (1) = 9 params
        W1 = params[:4].reshape(2, 2)
        b1 = params[4:6]
        W2 = params[6:8]
        b2 = params[8]
        h = np.tanh(pts @ W1 + b1)
        pred = 1.0 / (1.0 + np.exp(-np.clip(h @ W2 + b2, -20.0, 20.0)))
        return float(-np.mean(tgt * np.log(pred + 1e-9) + (1.0 - tgt) * np.log(1.0 - pred + 1e-9)))

    theta_a = np.array([4.0, 4.0, 4.0, 4.0, -2.0, -6.0, 5.0, -5.0, -2.5])
    # Permute hidden neurons (swap cols of W1, entries of b1, entries of W2) -> distinct point, identical optimum
    theta_b = np.array([4.0, 4.0, 4.0, 4.0, -6.0, -2.0, -5.0, 5.0, -2.5])
    linear_mid_loss = xor_loss(0.5 * (theta_a + theta_b))

    # Search low-loss quadratic Bezier midpoint theta_ctrl
    theta_ctrl = 0.5 * (theta_a + theta_b)
    best_mid = linear_mid_loss
    for t_step in range(300):
        cand = theta_ctrl + 0.35 * rng.normal(size=9)
        vals = [xor_loss(((1 - t) ** 2) * theta_a + 2 * (1 - t) * t * cand + (t ** 2) * theta_b) for t in (0.25, 0.5, 0.75)]
        peak = max(vals)
        if peak < best_mid:
            theta_ctrl, best_mid = cand, peak

    return {
        "fwsp_loss_init": loss0,
        "fwsp_loss_final": best_loss,
        "fwsp_drop": float(loss0 - best_loss),
        "xor_endpoint_loss": xor_loss(theta_a),
        "linear_mid_loss": linear_mid_loss,
        "bezier_max_barrier_loss": best_mid,
        "fwsp_and_bezier_verified": bool((loss0 - best_loss) > 0.25 and best_mid < linear_mid_loss),
    }


def part4_bandit_extra_info_and_noise_ceiling(seed: int = 20261202) -> dict:
    # Confounded exogenous extra samples on suboptimal arm 1 (mean 0.4) falsely inflate early pull estimates vs optimal arm 0 (mean 0.6)
    rng = np.random.default_rng(seed)
    means = (0.60, 0.40)

    def sim_greedy(extra_biased_arm1: int) -> float:
        regrets = []
        for ep in range(80):
            r_loc = np.random.default_rng(seed + ep)
            counts = [1, 1 + extra_biased_arm1]
            # Exogenous selection-biased historical pulls on arm 1 average 0.85
            sums = [float(r_loc.random() < means[0]), float(r_loc.random() < means[1]) + 0.85 * extra_biased_arm1]
            tot_reg = 0.0
            for _ in range(40):
                est0 = sums[0] / counts[0]
                est1 = sums[1] / counts[1]
                arm = 0 if est0 >= est1 else 1
                rw = 1.0 if r_loc.random() < means[arm] else 0.0
                counts[arm] += 1
                sums[arm] += rw
                tot_reg += means[0] - means[arm]
            regrets.append(tot_reg)
        return float(np.mean(regrets))

    reg_clean = sim_greedy(extra_biased_arm1=0)
    reg_extra = sim_greedy(extra_biased_arm1=12)

    # Measurement noise scaling ceiling on centered Gramian recovery
    Z = rng.normal(size=(32, 6))
    Zc = Z - Z.mean(axis=0, keepdims=True)
    G_true = Zc @ Zc.T
    sigmas = (0.05, 0.25, 0.75, 1.50)
    cos_by_sigma = {}
    for sig in sigmas:
        vals = []
        for rep in range(16):
            Zn = Z + sig * rng.normal(size=Z.shape)
            Znc = Zn - Zn.mean(axis=0, keepdims=True)
            vals.append(_cos(Znc @ Znc.T, G_true))
        cos_by_sigma[str(sig)] = float(np.mean(vals))
    monotone = cos_by_sigma["0.05"] > cos_by_sigma["0.25"] > cos_by_sigma["0.75"] > cos_by_sigma["1.5"]
    return {
        "bandit_regret_clean": reg_clean,
        "bandit_regret_with_extra_exog": reg_extra,
        "noise_ceiling_gram_cos": cos_by_sigma,
        "extra_info_hurts_and_noise_scales": bool(reg_extra > reg_clean and monotone),
    }


def part5_looped_contraction_and_counterfactual_reuse(seed: int = 20261202) -> dict:
    rng = np.random.default_rng(seed)
    W = rng.normal(scale=0.15, size=(10, 10))
    # Guarantee Banach contraction Lipschitz constant < 0.75
    u, s, vt = np.linalg.svd(W)
    W = u @ np.diag(np.minimum(s, 0.65)) @ vt
    x = rng.normal(size=10)
    h = np.zeros(10)
    deltas = []
    states = []
    for _ in range(10):
        h_next = 0.55 * np.tanh(W @ h) + x
        deltas.append(float(np.linalg.norm(h_next - h)))
        h = h_next
        states.append(h.copy())
    shallow_deep_cos = float(np.dot(states[2], states[-1]) / (np.linalg.norm(states[2]) * np.linalg.norm(states[-1])))

    # Counterfactual action relabeling coverage on an 8-state 3-action automaton
    D = np.array([
        [1, 2, 3, 4, 5, 6, 7, 0],
        [0, 0, 1, 1, 2, 2, 3, 3],
        [2, 4, 6, 0, 1, 3, 5, 7],
    ], dtype=int)
    seen_raw = set()
    q = 0
    for _ in range(16):
        a = int(rng.integers(0, 3))
        nxt = int(D[a, q])
        seen_raw.add((q, a, nxt))
        q = nxt
    visited_states = {s for s, _, _ in seen_raw}
    seen_cf = set(seen_raw)
    for s in visited_states:
        for a in range(3):
            seen_cf.add((s, a, int(D[a, s])))
    return {
        "loop_delta_step1": deltas[0],
        "loop_delta_step10": deltas[-1],
        "shallow_loop3_deep_loop10_cos": shallow_deep_cos,
        "raw_transition_coverage": len(seen_raw) / 24.0,
        "counterfactual_transition_coverage": len(seen_cf) / 24.0,
        "contraction_and_cf_verified": bool(deltas[-1] < 1e-3 * deltas[0] and shallow_deep_cos > 0.99 and len(seen_cf) > len(seen_raw)),
    }


def part6_guidance_masked_and_coarse_detour(seed: int = 20261202) -> dict:
    # 1. Guidance as variance sharpening on 1D asymmetric mixture
    xs = np.linspace(-5.0, 5.0, 1001)
    p1 = 0.75 * np.exp(-0.5 * ((xs - 1.4) / 0.7) ** 2) + 0.25 * np.exp(-0.5 * ((xs + 1.8) / 0.9) ** 2)
    p0 = 0.5 * np.exp(-0.5 * (xs / 1.8) ** 2)
    p1 /= np.sum(p1)
    p0 /= np.sum(p0)
    gamma = 2.0
    pg = (p1 ** gamma) / np.maximum(p0 ** (gamma - 1.0), 1e-12)
    pg /= np.sum(pg)
    mean1 = float(np.sum(xs * p1))
    var1 = float(np.sum(((xs - mean1) ** 2) * p1))
    meang = float(np.sum(xs * pg))
    varg = float(np.sum(((xs - meang) ** 2) * pg))

    # 2. Scarce data: masked multi-position supervision recovers fixed pattern bits faster per sequence
    rng = np.random.default_rng(seed)
    L_seq = 8
    pattern = np.array([1, 0, 1, 1, 0, 0, 1, 0], dtype=float)
    # 16 scarce noisy copies; AR updates only 1 token per single-step sample vs all L_seq positions per masked pass
    logits_ar = np.zeros(L_seq)
    logits_md = np.zeros(L_seq)
    for ep in range(25):
        obs = (pattern if rng.random() > 0.1 else 1.0 - pattern)
        # Single next-token slot sampled per trajectory vs multi-token masked update (4 positions)
        pos_ar = ep % L_seq
        p_ar = 1.0 / (1.0 + np.exp(-logits_ar[pos_ar]))
        logits_ar[pos_ar] += 0.35 * (obs[pos_ar] - p_ar)

        mask_idx = rng.choice(L_seq, size=4, replace=False)
        p_md = 1.0 / (1.0 + np.exp(-logits_md[mask_idx]))
        logits_md[mask_idx] += 0.35 * (obs[mask_idx] - p_md)

    def seq_bce(logits):
        p = 1.0 / (1.0 + np.exp(-logits))
        return float(-np.mean(pattern * np.log(p + 1e-9) + (1.0 - pattern) * np.log(1.0 - p + 1e-9)))

    loss_ar, loss_md = seq_bce(logits_ar), seq_bce(logits_md)

    # 3. Coarse semantic detour: denoised coarse rank-2 flow beats overfit high-dim direct noisy regression
    n_tot, n_tr, d_hi = 100, 24, 16
    z_true = rng.normal(size=(n_tot, 2))
    basis = rng.normal(size=(2, d_hi))
    x_fine = z_true @ basis + 0.05 * rng.normal(size=(n_tot, d_hi))
    x_noisy = x_fine + 0.85 * rng.normal(size=(n_tot, d_hi))
    W_dir = np.linalg.lstsq(x_noisy[:n_tr], x_fine[:n_tr], rcond=None)[0]
    # Coarse detour predicts clean low-dim semantic flow z_true first, then lifts back
    W_enc = np.linalg.lstsq(x_noisy[:n_tr], z_true[:n_tr], rcond=None)[0]
    W_dec = np.linalg.lstsq(x_noisy[:n_tr] @ W_enc, x_fine[:n_tr], rcond=None)[0]
    mse_direct = float(np.mean((x_noisy[n_tr:] @ W_dir - x_fine[n_tr:]) ** 2))
    mse_detour = float(np.mean(((x_noisy[n_tr:] @ W_enc) @ W_dec - x_fine[n_tr:]) ** 2))
    return {
        "guidance_base_var": var1,
        "guidance_sharpened_var": varg,
        "ar_scarce_bce": loss_ar,
        "masked_scarce_bce": loss_md,
        "direct_noisy_mse": mse_direct,
        "coarse_detour_mse": mse_detour,
        "all_three_verified": bool(varg < var1 and loss_md < loss_ar and mse_detour < mse_direct),
    }


def part7_mdl_rank_and_doxastic_abstention(seed: int = 20261202) -> dict:
    rng = np.random.default_rng(seed)
    n, d, r_true = 40, 10, 2
    U = rng.normal(size=(n, r_true))
    V = rng.normal(size=(d, r_true))
    X = U @ V.T + 0.08 * rng.normal(size=(n, d))
    u, s, vt = np.linalg.svd(X, full_matrices=False)
    mdl_scores = {}
    n_obs = n * d
    for k in (1, 2, 3, 6):
        X_k = (u[:, :k] * s[:k]) @ vt[:k, :]
        rss = float(np.sum((X - X_k) ** 2))
        n_params = k * (n + d - k)
        mdl = n_obs * math.log(max(rss / n_obs, 1e-12)) + n_params * math.log(n_obs)
        mdl_scores[str(k)] = mdl
    best_k = min(mdl_scores, key=mdl_scores.get)

    # Thermodynamic doxastic cost: expected Bayes gain vs decision commitment cost c=0.35
    cost_commit = 0.35
    def optimal_doxastic_state(post_p: float) -> str:
        ev_believe = (1.0 if post_p >= 0.5 else 0.0) * post_p - cost_commit
        ev_act = max(post_p, 1.0 - post_p) - cost_commit
        return "commit" if ev_act > 0.5 else "suspend"

    low_snr_action = optimal_doxastic_state(0.62)   # 0.62 - 0.35 = 0.27 < 0.50 -> suspend
    high_snr_action = optimal_doxastic_state(0.95)  # 0.95 - 0.35 = 0.60 > 0.50 -> commit
    return {
        "mdl_by_rank": mdl_scores,
        "mdl_selected_rank": int(best_k),
        "low_snr_doxastic": low_snr_action,
        "high_snr_doxastic": high_snr_action,
        "mdl_and_doxastic_verified": bool(int(best_k) == 2 and low_snr_action == "suspend" and high_snr_action == "commit"),
    }


def part8_field_sphere_net_and_model_carving(seed: int = 20261202) -> dict:
    rng = np.random.default_rng(seed)
    n_pts = 120
    angles = rng.uniform(0, 2 * math.pi, size=n_pts)
    raw_lbl = (np.arange(n_pts) >= (n_pts // 2)).astype(float)
    radii = np.where(raw_lbl == 0.0, 0.5 + 0.10 * rng.normal(size=n_pts), 1.6 + 0.12 * rng.normal(size=n_pts))
    X = np.stack([radii * np.cos(angles), radii * np.sin(angles)], axis=1)
    perm = rng.permutation(n_pts)
    X, y = X[perm], raw_lbl[perm]

    # Linear baseline on non-linear concentric rings
    Xa = np.hstack([X, np.ones((n_pts, 1))])
    w_lin = np.linalg.lstsq(Xa[:80], y[:80], rcond=None)[0]
    lin_acc = float(np.mean(((Xa[80:] @ w_lin) > 0.5) == (y[80:] > 0.5)))

    # Radial Field Sphere Net (center anchors on 3D lifted sphere + bias, no dense edge matrix)
    centers = np.array([
        [0.0, 0.0, 0.0],
        [1.6, 0.0, 0.3],
        [-1.6, 0.0, 0.3],
        [0.0, 1.6, -0.3],
        [0.0, -1.6, -0.3],
    ])
    X3 = np.hstack([X, np.zeros((n_pts, 1))])
    Phi = np.hstack([np.exp(-1.5 * np.sum((X3[:, None, :] - centers[None, :, :]) ** 2, axis=-1)), np.ones((n_pts, 1))])
    w_sph = np.linalg.lstsq(Phi[:80], y[:80], rcond=None)[0]
    sph_acc = float(np.mean(((Phi[80:] @ w_sph) > 0.5) == (y[80:] > 0.5)))

    # Model carving: magnitude-gated pruning on an overparameterized 16-basis feature map
    F = np.column_stack([Phi, 0.01 * rng.normal(size=(n_pts, 10))])
    w_full = np.linalg.lstsq(F[:80], y[:80], rcond=None)[0]
    keep = np.abs(w_full) >= np.median(np.abs(w_full))
    w_carved = np.where(keep, w_full, 0.0)
    carved_acc = float(np.mean(((F[80:] @ w_carved) > 0.5) == (y[80:] > 0.5)))
    sparsity = float(1.0 - np.mean(keep))
    return {
        "linear_rings_acc": lin_acc,
        "sphere_field_rings_acc": sph_acc,
        "carved_sparsity": sparsity,
        "carved_rings_acc": carved_acc,
        "sphere_and_carving_verified": bool(sph_acc > 0.90 and sph_acc > lin_acc + 0.25 and sparsity >= 0.50 and carved_acc >= 0.90),
    }


def run_wp8_audit(seed: int = 20261202, save_json: bool = True) -> dict:
    out = {
        "seed": seed,
        "part1_lexotomy_kl": part1_lexotomy_kl_identity(seed),
        "part2_symmetry_arch_prior": part2_symmetry_circle_and_arch_prior(seed),
        "part3_fwsp_bezier": part3_fwsp_and_bezier_connectivity(seed),
        "part4_bandit_noise_ceiling": part4_bandit_extra_info_and_noise_ceiling(seed),
        "part5_loop_contraction_cf": part5_looped_contraction_and_counterfactual_reuse(seed),
        "part6_guidance_masked_detour": part6_guidance_masked_and_coarse_detour(seed),
        "part7_mdl_doxastic": part7_mdl_rank_and_doxastic_abstention(seed),
        "part8_sphere_and_carving": part8_field_sphere_net_and_model_carving(seed),
    }
    if save_json:
        OUT_JSON.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    print(json.dumps(run_wp8_audit(), indent=2))
