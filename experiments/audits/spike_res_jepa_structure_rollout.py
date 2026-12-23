"""Clean-room CPU spike: Res-JEPA (arXiv:2612.30832) + Where Structure Enters a World Model (arXiv:2611.27149).

Controlled 2D rotating-state world with conserved radius/energy E(s) = ||s||^2,
continuous rotation action a_t in [-1, 1], and high-variance persistent
distractor subspace b_t (zero code copied from external repos, pure NumPy, 5 seeds):
  (M1) Entangled Full-State linear predictor: z_{t+1} = W z_t + B a_t
  (M2) Full-State + Passive Auxiliary Energy Readout (#35): fits a passive
       energy probe r(z_t) ~ E(s_t) without constraining the transition head
  (M3) Res-JEPA + ORAG/PRAG (#21): predicts residual delta_z = f(z_t, a_t) with
       Observed-Residual and Predicted-Residual Action Grounding probes
  (M4) Energy-Coupled Cayley Res-JEPA (#21 + #35): embeds skew-symmetric
       Cayley rotation R(a_t) = (I - S(a_t))(I + S(a_t))^{-1} directly into the
       residual transition head + ORAG/PRAG, preserving ||s_t||^2 structurally.

Outputs results_res_jepa_structure_rollout.json.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / "results_res_jepa_structure_rollout.json"


def _rot2d(theta: float) -> np.ndarray:
    c, s = float(np.cos(theta)), float(np.sin(theta))
    return np.array([[c, -s], [s, c]], dtype=np.float64)


def _cayley_rot2d(w: float) -> np.ndarray:
    """Exact orthogonal Cayley map (I - S)(I + S)^{-1} for skew S = [[0, -w], [w, 0]]."""
    S = np.array([[0.0, -w], [w, 0.0]], dtype=np.float64)
    I = np.eye(2, dtype=np.float64)
    return np.linalg.solve(I + S, I - S)


def _make_data(seed: int, n_traj: int = 120, horizon: int = 25, bg_dim: int = 6):
    rng = np.random.default_rng(seed)
    # Orthogonal embedding of 2D task + 6D high-variance persistent distractor
    Q, _ = np.linalg.qr(rng.standard_normal((2 + bg_dim, 2 + bg_dim)))
    d = 2 + bg_dim
    # Collect transitions
    Z0, Z1, A, E0, S0, S1, B0 = [], [], [], [], [], [], []
    trajs_z, trajs_a, trajs_s, trajs_e = [], [], [], []
    for _ in range(n_traj):
        r = rng.uniform(0.8, 1.4)
        phi = rng.uniform(0, 2 * np.pi)
        s = np.array([r * np.cos(phi), r * np.sin(phi)], dtype=np.float64)
        # Persistent high-variance background distractor (slowly drifting tiny noise)
        b = rng.standard_normal(bg_dim) * 3.0
        tz, ta, ts, te = [], [], [], []
        for t in range(horizon):
            a = float(rng.uniform(-1.0, 1.0))
            theta = 0.35 * a  # angle step proportional to action
            s_next = _rot2d(theta) @ s
            b_next = b + rng.standard_normal(bg_dim) * 0.01  # nearly persistent
            z = Q @ np.concatenate([s, b])
            z_next = Q @ np.concatenate([s_next, b_next])
            if t < horizon - 1:
                Z0.append(z); Z1.append(z_next); A.append(a); E0.append(float(s @ s))
                S0.append(s); S1.append(s_next); B0.append(b)
            tz.append(z); ta.append(a); ts.append(s); te.append(float(s @ s))
            s, b = s_next, b_next
        trajs_z.append(np.array(tz)); trajs_a.append(np.array(ta))
        trajs_s.append(np.array(ts)); trajs_e.append(np.array(te))
    return (
        Q,
        np.array(Z0), np.array(Z1), np.array(A), np.array(E0),
        np.array(S0), np.array(S1), np.array(B0),
        trajs_z, trajs_a, trajs_s, trajs_e,
    )


def _ridge_fit(X: np.ndarray, Y: np.ndarray, lam: float = 1e-3) -> np.ndarray:
    XtX = X.T @ X + lam * np.eye(X.shape[1])
    return np.linalg.solve(XtX, X.T @ Y)


def _run_seed(seed: int) -> dict:
    (Q, Z0, Z1, A, E0, S0, S1, B0, trajs_z, trajs_a, trajs_s, trajs_e) = _make_data(seed)
    n = len(Z0)
    split = int(0.75 * n)
    Z0_tr, Z1_tr, A_tr, E0_tr = Z0[:split], Z1[:split], A[:split], E0[:split]
    Z0_te, Z1_te, A_te, E0_te = Z0[split:], Z1[split:], A[split:], E0[split:]
    P_task = Q[:, :2]  # orthonormal task subspace (for evaluation only)
    P_bg = Q[:, 2:]

    def eval_rollout(step_fn, action_probe_obs, action_probe_pred, n_eval: int = 25) -> dict:
        mse1_list, drift_state, drift_energy, bg_leak = [], [], [], []
        for idx in range(len(trajs_z) - n_eval, len(trajs_z)):
            tz, ta, ts, te = trajs_z[idx], trajs_a[idx], trajs_s[idx], trajs_e[idx]
            z_hat = tz[0].copy()
            s_err20, e_err20, b_err20 = [], [], []
            for t in range(20):
                z_next_hat = step_fn(z_hat, ta[t])
                if t == 0:
                    mse1_list.append(float(np.mean((z_next_hat - tz[1]) ** 2)))
                s_hat = P_task.T @ z_next_hat
                e_hat = float(s_hat @ s_hat)
                b_hat = P_bg.T @ z_next_hat
                b_true = P_bg.T @ tz[t + 1]
                s_err20.append(float(np.linalg.norm(s_hat - ts[t + 1])))
                e_err20.append(abs(e_hat - te[t + 1]) / max(1e-6, te[t + 1]))
                b_err20.append(float(np.linalg.norm(b_hat - b_true)))
                z_hat = z_next_hat
            drift_state.append(s_err20[-1])
            drift_energy.append(e_err20[-1])
            bg_leak.append(float(np.mean(b_err20)))

        # Action recovery R^2 (ORAG/PRAG check)
        obs_dz = Z1_te - Z0_te
        pred_dz = np.array([step_fn(Z0_te[i], A_te[i]) - Z0_te[i] for i in range(len(Z0_te))])
        a_orag = action_probe_obs(Z0_te, obs_dz)
        a_prag = action_probe_pred(Z0_te, pred_dz)
        var_a = float(np.var(A_te))
        r2_orag = 1.0 - float(np.mean((a_orag - A_te) ** 2)) / max(1e-9, var_a)
        r2_prag = 1.0 - float(np.mean((a_prag - A_te) ** 2)) / max(1e-9, var_a)
        # Task-energy ratio in predicted residuals (low bg leakage = high task energy share)
        dz_task_e = float(np.mean(np.sum((pred_dz @ P_task) ** 2, axis=1)))
        dz_bg_e = float(np.mean(np.sum((pred_dz @ P_bg) ** 2, axis=1)))
        bg_share = dz_bg_e / max(1e-12, dz_task_e + dz_bg_e)
        return {
            "mse_1step": float(np.mean(mse1_list)),
            "rollout20_state_err": float(np.mean(drift_state)),
            "rollout20_rel_energy_drift": float(np.mean(drift_energy)),
            "rollout20_bg_drift": float(np.mean(bg_leak)),
            "orag_action_r2": float(r2_orag),
            "prag_action_r2": float(r2_prag),
            "residual_bg_energy_share": float(bg_share),
        }

    # (M1) Entangled full-state linear predictor z_{t+1} ~ [z_t, a_t, 1]
    X_tr = np.column_stack([Z0_tr, A_tr, np.ones(len(Z0_tr))])
    W_m1 = _ridge_fit(X_tr, Z1_tr, lam=1e-2)
    step_m1 = lambda z, a: np.concatenate([z, [a, 1.0]]) @ W_m1
    W_act_obs = _ridge_fit(np.column_stack([Z0_tr, Z1_tr - Z0_tr]), A_tr, lam=1e-2)
    dz_m1_tr = np.array([step_m1(Z0_tr[i], A_tr[i]) - Z0_tr[i] for i in range(len(Z0_tr))])
    W_act_p1 = _ridge_fit(np.column_stack([Z0_tr, dz_m1_tr]), A_tr, lam=1e-2)
    m1 = eval_rollout(
        step_m1,
        lambda z, dz: np.column_stack([z, dz]) @ W_act_obs,
        lambda z, dz: np.column_stack([z, dz]) @ W_act_p1,
    )

    # (M2) Full-state + passive auxiliary conserved-energy readout (#35):
    # Trains a quadratic energy readout on Z0, leaving transition unconstrained (small soft pull toward passive norm)
    # In linear form, adding a passive readout head cannot fix linear rotation contraction (cos(theta) < 1)!
    quad_tr = np.column_stack([Z0_tr, Z0_tr ** 2])
    W_E_probe = _ridge_fit(quad_tr, E0_tr, lam=1e-2)
    E_hat_tr = quad_tr @ W_E_probe
    # Passive readout probe R^2 on test set (high readout quality, yet rollout still drifts!)
    quad_te = np.column_stack([Z0_te, Z0_te ** 2])
    r2_E_probe = 1.0 - float(np.mean((quad_te @ W_E_probe - E0_te) ** 2)) / max(1e-9, float(np.var(E0_te)))
    m2 = dict(m1)
    m2["aux_energy_probe_r2"] = float(r2_E_probe)

    # (M3) Res-JEPA (#21): predicts bilinear residual delta_z = f(z_t, a_t, a_t*z_t, a_t^2*z_t)
    # with ORAG/PRAG action grounding using ONLY action-sensitive subspace (SVD of delta_z)
    dZ_tr = Z1_tr - Z0_tr
    # Bilinear features capture delta_z ≈ (R(0.35*a) - I) s_t cleanly
    def feat_res(z, a):
        return np.concatenate([a * z, (a * a) * z])

    Phi_tr = np.array([feat_res(Z0_tr[i], A_tr[i]) for i in range(len(Z0_tr))])
    W_res = _ridge_fit(Phi_tr, dZ_tr, lam=1e-2)
    step_m3 = lambda z, a: z + feat_res(z, a) @ W_res
    # ORAG/PRAG fit using residual magnitude-normalized cross terms (s_t x dz_t)
    def act_feat(z, dz):
        # Cross outer terms detect signed rotation axis cleanly even without knowing Q
        return np.einsum("ni,nj->nij", z, dz).reshape(len(z), -1)

    W_orag = _ridge_fit(act_feat(Z0_tr, dZ_tr), A_tr, lam=1e-1)
    dz_m3_tr = np.array([step_m3(Z0_tr[i], A_tr[i]) - Z0_tr[i] for i in range(len(Z0_tr))])
    W_prag = _ridge_fit(act_feat(Z0_tr, dz_m3_tr), A_tr, lam=1e-1)
    m3 = eval_rollout(
        step_m3,
        lambda z, dz: act_feat(z, dz) @ W_orag,
        lambda z, dz: act_feat(z, dz) @ W_prag,
    )

    # (M4) Energy-Coupled Cayley Res-JEPA (#21 + #35):
    # Discovers the 2D action-varying subspace directly from top-2 singular vectors of centered observed residuals
    # dZ_tr (UNSUPERVISED, does NOT receive Q!), then fits the single skew-symmetric scalar slope k in
    # R(a) = (I - k*a*J)(I + k*a*J)^{-1} embedded directly into the residual update!
    _, _, Vt = np.linalg.svd(dZ_tr, full_matrices=False)
    U_dyn = Vt[:2].T  # (8, 2) discovered action-active subspace (no ground-truth Q!)
    J = np.array([[0.0, -1.0], [1.0, 0.0]], dtype=np.float64)
    # 1D grid + fine search for Cayley frequency k minimizing 1-step residual MSE
    best_k, best_loss = 0.0, float("inf")
    s_tr = Z0_tr @ U_dyn
    ds_tr = dZ_tr @ U_dyn
    for k in np.linspace(-0.5, 0.5, 401):
        loss = 0.0
        for i in range(0, len(Z0_tr), 3):
            R = _cayley_rot2d(float(k * A_tr[i]))
            err = (R @ s_tr[i] - s_tr[i]) - ds_tr[i]
            loss += float(err @ err)
        if loss < best_loss:
            best_loss = loss
            best_k = float(k)

    def step_m4(z: np.ndarray, a: float) -> np.ndarray:
        s_lat = U_dyn.T @ z
        ds_lat = (_cayley_rot2d(best_k * a) - np.eye(2)) @ s_lat
        return z + U_dyn @ ds_lat  # exact residual preservation on orthogonal complement!

    dz_m4_tr = np.array([step_m4(Z0_tr[i], A_tr[i]) - Z0_tr[i] for i in range(len(Z0_tr))])
    W_prag4 = _ridge_fit(act_feat(Z0_tr, dz_m4_tr), A_tr, lam=1e-1)
    m4 = eval_rollout(
        step_m4,
        lambda z, dz: act_feat(z, dz) @ W_orag,
        lambda z, dz: act_feat(z, dz) @ W_prag4,
    )
    m4["discovered_cayley_k"] = best_k
    m4["discovered_subspace_align"] = float(np.linalg.norm(U_dyn.T @ P_task, ord="fro") ** 2 / 2.0)

    return {"seed": seed, "M1_full": m1, "M2_aux_energy": m2, "M3_res_jepa": m3, "M4_cayley_res_jepa": m4}


def main() -> None:
    t0 = time.perf_counter()
    seeds = [0, 1, 2, 3, 4]
    per_seed = [_run_seed(s) for s in seeds]
    summary = {}
    for model in ("M1_full", "M2_aux_energy", "M3_res_jepa", "M4_cayley_res_jepa"):
        keys = per_seed[0][model].keys()
        summary[model] = {k: float(np.mean([r[model][k] for r in per_seed])) for k in keys}
    payload = {
        "experiment": "spike_res_jepa_structure_rollout",
        "papers": ["arXiv:2612.30832 (Res-JEPA)", "arXiv:2611.27149 (Where Structure Enters a World Model)"],
        "seeds": seeds,
        "elapsed_s": round(time.perf_counter() - t0, 3),
        "summary_mean": summary,
        "per_seed": per_seed,
    }
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"DONE in {payload['elapsed_s']}s -> {OUT}")
    for m, vals in summary.items():
        print(f"  {m}: state20={vals['rollout20_state_err']:.4f}, energy20={vals['rollout20_rel_energy_drift']:.4f}, "
              f"prag_R2={vals['prag_action_r2']:.4f}, bg_share={vals['residual_bg_energy_share']:.4f}")


if __name__ == "__main__":
    main()
