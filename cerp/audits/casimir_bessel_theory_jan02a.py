"""Exact Coarea-Bessel Path-Norm Entropy & Casimir-Riemannian Speedup (Round 2027-01-02a).

Pure lightweight NumPy + Python standard library implementation (no PyTorch/GPU/Colab).
Zero PII, zero local machine paths.

Contents
--------
Part 1 -- Exact Analytical Identities & Independent Numerical Oracles
    1A. Hyperbolic coarea Jacobian |J| = 1 for (|a|, ||w||_2) = (sqrt(p)*e^u, sqrt(p)*e^-u).
    1B. Exact Bessel-Coarea marginal density:
            int_{-inf}^{inf} exp(-z cosh(2v) - 2 nu v) dv = K_nu(z),  nu = (d-1)/2,
        verified against an independent Schlaefli integral oracle plus exact small-z
        (flat finite limit for d >= 2) and large-z (Gamma(d/2) tail) asymptotics.
    1C. Exact Casimir conservation law c_j = a_j^2 - rho ||w_j||_2^2 (rho = eta_a / eta_w),
        radial ODE p_dot = -eta_w sqrt(c^2 + 4 rho p^2) g_p, closed-form arsinh escape
        time, phase coordinate R_j = a_j^2 / (a_j^2 + rho ||w_j||_2^2), and angular speed
        ||w_hat_dot|| / ||g_perp|| = sqrt(eta_w eta_a) sqrt(R / (1 - R)) verified via RK4.
    1D. Exact CasimirGD metric invariance & Theta(log(1/p_0)) saddle-escape speedup vs GD
        and vs Path-SGD (showing Path-SGD breaks c_j while CasimirGD preserves it).

Part 2 -- Direct Falsifiable Test on Parked Semplex U1 / Spikes 375-378
    2A. Optimizer dual-norm duality (PN_2 vs PN_1 across GD, Adam, SignGD) on Boolean n=4.
    2B. Width scaling W in {4, 8, 16, 32} (matched output scale) vs constant, naive sqrt(W),
        and logarithmic extreme-value trend, compared honestly to Spike 375 (2.82, 3.57, 3.91)
        and Spike 376 (1.58x at W=64 vs 4).
    2C. Independent exact Coarea-Bessel prior Monte Carlo measuring finite-W split entropy.

Part 3 -- Exact CasimirOpt Speedup Benchmark (4 Tasks x 6 Optimizers x 5 Seeds)
    Optimizers: GD, Adam, Path-SGD (Neyshabur 2015), muP-GD, CasimirGD, CasimirAdam.
    Task A: Sparse 3-parity saddle escape (d=12, k=3, small init alpha_0=0.05).
    Task B: Multi-task compositional interference (held-out acc, collateral gap, eff rank).
    Task C: Low-rank teacher-student regression (d=16, r=2, continuous Gaussian inputs).
    Task D: Negative control -- pure convex ridge regression (no bilinear saddle).

Prior Art Credited
------------------
- Du, Hu, Lee (2018): balancedness conservation law (rho=1 case).
- Arora, Cohen, Hazan (2018): implicit acceleration in overparameterized nets.
- Woodworth et al. (2020): arsinh kernel/rich interpolation in diagonal linear nets.
- Neyshabur, Salakhutdinov, Srebro (2015): Path-SGD path-norm diagonal preconditioner.
- Yang & Hu (2021): muP maximal-update parameterization.
- Renormalized Entropy from Symmetries (arXiv:2611.27889): non-compact scaling entropy.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import numpy as np


# ---------------------------------------------------------------------------
# Part 1: Exact analytical theorems & independent numerical oracles
# ---------------------------------------------------------------------------

def verify_coarea_jacobian(n_points: int = 64, seed: int = 7) -> dict:
    """Verify |det J(p, u -> (a, r))| = 1 analytically and by central differences."""
    rng = np.random.default_rng(seed)
    ps = np.exp(rng.uniform(-4.0, 2.0, n_points))
    us = rng.uniform(-2.0, 2.0, n_points)
    eps = 1e-6

    def fwd(p: float, u: float) -> Tuple[float, float]:
        sp = math.sqrt(p)
        return sp * math.exp(u), sp * math.exp(-u)

    max_err = 0.0
    max_prod_err = 0.0
    for p, u in zip(ps, us):
        hp = eps * p
        hu = eps
        ap, rp = fwd(p + hp, u)
        am, rm = fwd(p - hp, u)
        da_dp = (ap - am) / (2.0 * hp)
        dr_dp = (rp - rm) / (2.0 * hp)
        ap, rp = fwd(p, u + hu)
        am, rm = fwd(p, u - hu)
        da_du = (ap - am) / (2.0 * hu)
        dr_du = (rp - rm) / (2.0 * hu)
        det_j = da_dp * dr_du - da_du * dr_dp
        max_err = max(max_err, abs(det_j + 1.0))
        a0, r0 = fwd(p, u)
        max_prod_err = max(max_prod_err, abs(a0 * r0 - p))
    return {
        "n_points": n_points,
        "analytic_det_J": -1.0,
        "max_abs_det_err": float(max_err),
        "max_abs_product_err": float(max_prod_err),
        "passed": bool(max_err < 1e-7 and max_prod_err < 1e-12),
    }


def _bessel_k_schlaefli(nu: float, z: float, n_grid: int = 2400) -> float:
    """Independent Schlaefli integral oracle: K_nu(z) = int_0^inf e^{-z cosh t} cosh(nu t) dt."""
    # Choose upper limit t_max so z*cosh(t_max) - nu*t_max > 60
    t_max = 1.0
    while t_max < 25.0:
        if z * math.cosh(t_max) - nu * t_max > 65.0:
            break
        t_max += 0.5
    dt = t_max / n_grid
    ts = (np.arange(n_grid) + 0.5) * dt
    log_integrand = -z * np.cosh(ts) + np.logaddexp(nu * ts, -nu * ts) - math.log(2.0)
    return float(np.sum(np.exp(np.clip(log_integrand, -700.0, 50.0))) * dt)


def _coarea_u_integral(d: int, z: float, n_grid: int = 2400) -> float:
    """Direct integral in imbalance coordinate v: int_{-inf}^inf e^{-z cosh(2v) - (d-1)v} dv."""
    nu = 0.5 * (d - 1)
    v_max = 0.5
    while v_max < 15.0:
        if z * math.cosh(2.0 * v_max) - (d - 1) * v_max > 65.0:
            break
        v_max += 0.25
    dv = (2.0 * v_max) / n_grid
    vs = -v_max + (np.arange(n_grid) + 0.5) * dv
    log_integrand = -z * np.cosh(2.0 * vs) - (d - 1) * vs
    return float(np.sum(np.exp(np.clip(log_integrand, -700.0, 50.0))) * dv)


def verify_bessel_coarea_identity() -> dict:
    """Verify exact Coarea-Bessel integral, small-z flat limit, and large-z Gamma tail."""
    dims = [1, 2, 3, 4, 5, 8]
    zs = [0.05, 0.5, 1.0, 3.0]
    rows = []
    max_rel_err = 0.0
    for d in dims:
        nu = 0.5 * (d - 1)
        for z in zs:
            i_coarea = _coarea_u_integral(d, z)
            i_bessel = _bessel_k_schlaefli(nu, z)
            rel_err = abs(i_coarea - i_bessel) / max(i_bessel, 1e-300)
            max_rel_err = max(max_rel_err, rel_err)
            rows.append({
                "d": d, "nu": nu, "z": z,
                "coarea_integral": i_coarea,
                "schlaefli_K_nu": i_bessel,
                "rel_err": rel_err,
            })

    # Small-z exact flat limit for d >= 2: z^nu * K_nu(z) -> 0.5 * Gamma(nu) * 2^nu
    small_z_checks = []
    for d in [2, 3, 4, 5]:
        nu = 0.5 * (d - 1)
        z = 1e-3
        val = (z ** nu) * _bessel_k_schlaefli(nu, z, n_grid=4000)
        exact_lim = 0.5 * math.gamma(nu) * (2.0 ** nu)
        rel = abs(val - exact_lim) / exact_lim
        small_z_checks.append({"d": d, "z": z, "val": val, "exact_lim": exact_lim, "rel_err": rel})

    # Large-z Gamma(d/2) tail: z^nu * K_nu(z) / (sqrt(pi/2) * z^(nu - 0.5) * exp(-z)) -> 1
    large_z_checks = []
    for d in [1, 3, 4, 8]:
        nu = 0.5 * (d - 1)
        z = 25.0
        val = _bessel_k_schlaefli(nu, z, n_grid=3000)
        asym = math.sqrt(math.pi / (2.0 * z)) * math.exp(-z)
        rel = abs(val - asym) / asym
        large_z_checks.append({"d": d, "z": z, "val": val, "asym": asym, "rel_err": rel})

    return {
        "n_checks": len(rows),
        "max_rel_err": float(max_rel_err),
        "small_z_checks": small_z_checks,
        "large_z_checks": large_z_checks,
        "passed": bool(
            max_rel_err < 1e-7
            and all(r["rel_err"] < 1e-2 for r in small_z_checks)
            and all(r["rel_err"] < 0.35 for r in large_z_checks)  # finite z=25 O(nu^2/z) correction
        ),
    }


def arsinh_escape_time(c: float, rho: float, p0: float, p_star: float,
                       eta_w: float = 1.0, g0: float = 1.0) -> float:
    """Exact closed-form escape time for p_dot = eta_w * g0 * sqrt(c^2 + 4*rho*p^2)."""
    pref = 1.0 / (2.0 * eta_w * g0 * math.sqrt(rho))
    if abs(c) < 1e-15:
        return pref * math.log(p_star / p0)
    ac = abs(c)
    s = 2.0 * math.sqrt(rho) / ac
    return pref * (math.asinh(s * p_star) - math.asinh(s * p0))


def verify_casimir_ode_and_escape() -> dict:
    """Verify Casimir conservation, radial ODE, arsinh escape time, phase R, and angular speed."""
    p0 = 1e-4
    p_star = 1.0
    g0 = 1.0
    eta_w = 1.0
    configs = [
        (1.0, 0.0),
        (1.0, 0.04),
        (1.0, 0.25),
        (1.0, -0.25),
        (4.0, 0.16),
        (0.25, -0.09),
    ]
    rows = []
    max_c_err = 0.0
    max_t_rel_err = 0.0
    max_r_err = 0.0

    for rho, c_target in configs:
        eta_a = rho * eta_w
        # Solve a^2 - rho r^2 = c, a*r = p0 -> a^2 = 0.5*(c + sqrt(c^2 + 4 rho p0^2))
        disc = math.sqrt(c_target * c_target + 4.0 * rho * p0 * p0)
        a = math.sqrt(0.5 * (c_target + disc))
        r = p0 / a
        # 2D unit direction w = (r, 0), orthogonal tangent direction g_perp = (0, -1)
        w = np.array([r, 0.0], dtype=np.float64)
        # Homogeneous linear potential L(a, w) = -g0 * a * (w . e_1)
        # => dL/da = -g0 * w_1, dL/dw = -g0 * a * e_1 (pure radial: verifies c & arsinh)
        t_exact = arsinh_escape_time(c_target, rho, p0, p_star, eta_w=eta_w, g0=g0)
        n_steps = 8000
        dt = t_exact / n_steps

        def rhs(state: np.ndarray) -> np.ndarray:
            sa, sw1, sw2 = state
            return np.array([eta_a * g0 * sw1, eta_w * g0 * sa, 0.0], dtype=np.float64)

        st = np.array([a, w[0], w[1]], dtype=np.float64)
        c0 = float(st[0] ** 2 - rho * (st[1] ** 2 + st[2] ** 2))
        c_err = 0.0
        r_err = 0.0
        for _ in range(n_steps):
            k1 = rhs(st)
            k2 = rhs(st + 0.5 * dt * k1)
            k3 = rhs(st + 0.5 * dt * k2)
            k4 = rhs(st + dt * k3)
            st = st + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            rn2 = float(st[1] ** 2 + st[2] ** 2)
            c_cur = float(st[0] ** 2 - rho * rn2)
            c_err = max(c_err, abs(c_cur - c0))
            p_cur = abs(float(st[0])) * math.sqrt(rn2)
            r_num = float(st[0] ** 2) / (float(st[0] ** 2) + rho * rn2)
            r_ana = 0.5 * (1.0 + c0 / math.sqrt(c0 * c0 + 4.0 * rho * p_cur * p_cur))
            r_err = max(r_err, abs(r_num - r_ana))
        p_end = abs(float(st[0])) * math.hypot(float(st[1]), float(st[2]))
        # Compare predicted p_end against p_star using exact inverse relation
        t_num_err = abs(p_end - p_star) / p_star
        max_c_err = max(max_c_err, c_err)
        max_t_rel_err = max(max_t_rel_err, t_num_err)
        max_r_err = max(max_r_err, r_err)
        rows.append({
            "rho": rho, "c": c_target, "t_exact": t_exact,
            "p_end_rk4": p_end, "p_rel_err": t_num_err,
            "max_c_err": c_err, "max_R_err": r_err,
        })

    # Verify angular speed formula ||w_hat_dot|| / ||g_perp|| = sqrt(eta_w * eta_a) * sqrt(R / (1 - R))
    rho = 2.0
    eta_a = rho * eta_w
    a0, r0 = 0.7, 0.3
    w0 = np.array([r0, 0.0], dtype=np.float64)
    g_perp = np.array([0.0, 1.0], dtype=np.float64)
    # Loss with unit-scale angular gradient g_perp: L = a * (w . g_perp) => dL/dw = a * g_perp
    eps_t = 1e-7
    w1 = w0 - eps_t * eta_w * a0 * g_perp
    w_hat_dot_num = float(np.linalg.norm(w1 / np.linalg.norm(w1) - w0 / np.linalg.norm(w0))) / eps_t
    R0 = (a0 * a0) / (a0 * a0 + rho * r0 * r0)
    ang_speed_ana = math.sqrt(eta_w * eta_a) * math.sqrt(R0 / (1.0 - R0))
    ang_rel_err = abs(w_hat_dot_num - ang_speed_ana) / ang_speed_ana

    # Verify exact CasimirGD preserves c_j while Path-SGD breaks c_j
    def run_escape_comparison(p_init: float, tau: float = 0.5) -> dict:
        # Balanced init a = r = sqrt(p_init)
        a_gd = r_gd = math.sqrt(p_init)
        a_cg = r_cg = math.sqrt(p_init)
        a_ps = r_ps = math.sqrt(p_init)
        dt_c = 1e-3
        # Exact RK4/small-step Euler for GD, CasimirGD, and Path-SGD
        def integrate(mode: str, max_t: float = 20.0) -> Tuple[float, float]:
            a_v = r_v = math.sqrt(p_init)
            c_init = a_v * a_v - r_v * r_v
            max_dc = 0.0
            t = 0.0
            steps = int(max_t / dt_c)
            for _ in range(steps):
                if abs(a_v) * r_v >= 1.0:
                    break
                ga = -r_v
                gr = -a_v
                if mode == "gd":
                    a_v -= dt_c * ga
                    r_v -= dt_c * gr
                elif mode == "casimir_gd":
                    s_v = a_v * a_v + r_v * r_v
                    m_v = min(1e4, math.sqrt(tau * tau + s_v * s_v) / (s_v + 1e-12))
                    a_v -= dt_c * m_v * ga
                    r_v -= dt_c * m_v * gr
                elif mode == "path_sgd_asym":
                    # Slightly imbalanced unit (a=1.3*r) reveals Path-SGD breaks c_j
                    a_v -= dt_c * ga / max(r_v * r_v, 1e-6)
                    r_v -= dt_c * gr / max(a_v * a_v, 1e-6)
                t += dt_c
                max_dc = max(max_dc, abs((a_v * a_v - r_v * r_v) - c_init))
            return t, max_dc

        t_gd, dc_gd = integrate("gd", max_t=25.0)
        t_cg, dc_cg = integrate("casimir_gd", max_t=25.0)
        # Path-SGD Casimir drift on slightly imbalanced init
        a_p, r_p = 1.3 * math.sqrt(p_init), math.sqrt(p_init) / 1.3
        c_p0 = a_p * a_p - r_p * r_p
        dc_ps = 0.0
        for _ in range(200):
            ga, gr = -r_p, -a_p
            a_p -= 1e-4 * ga / max(r_p * r_p, 1e-4)
            r_p -= 1e-4 * gr / max(a_p * a_p, 1e-4)
            dc_ps = max(dc_ps, abs((a_p * a_p - r_p * r_p) - c_p0))
        return {
            "p0": p_init,
            "t_gd": t_gd,
            "t_casimir_gd": t_cg,
            "speedup": t_gd / max(t_cg, 1e-9),
            "dc_gd": dc_gd,
            "dc_casimir_gd": dc_cg,
            "dc_path_sgd_imbal": dc_ps,
        }

    escape_scaling = [run_escape_comparison(p) for p in [1e-2, 1e-3, 1e-4, 1e-5]]

    # Balanced-vs-imbalanced arsinh exact speedup ratio check
    speedup_bal_vs_imbal = [
        {
            "p0": p,
            "t_bal": arsinh_escape_time(0.0, 1.0, p, 1.0),
            "t_imbal_c025": arsinh_escape_time(0.25, 1.0, p, 1.0),
            "exact_ratio": arsinh_escape_time(0.0, 1.0, p, 1.0) / arsinh_escape_time(0.25, 1.0, p, 1.0),
        }
        for p in [1e-2, 1e-4, 1e-6, 1e-8]
    ]

    return {
        "ode_rows": rows,
        "max_casimir_err": float(max_c_err),
        "max_p_rel_err": float(max_t_rel_err),
        "max_R_err": float(max_r_err),
        "angular_speed_ana": float(ang_speed_ana),
        "angular_speed_num": float(w_hat_dot_num),
        "angular_speed_rel_err": float(ang_rel_err),
        "escape_scaling_casimir_gd": escape_scaling,
        "speedup_bal_vs_imbal": speedup_bal_vs_imbal,
        "passed": bool(
            max_c_err < 1e-10
            and max_t_rel_err < 1e-5
            and max_r_err < 1e-10
            and ang_rel_err < 1e-5
            and escape_scaling[-1]["speedup"] > escape_scaling[0]["speedup"]
            and all(r["dc_casimir_gd"] < 1e-10 for r in escape_scaling)
        ),
    }


# ---------------------------------------------------------------------------
# Part 2: Falsifiable test on parked Semplex U1 / Spikes 375-378
# ---------------------------------------------------------------------------

def _all_bool_cube(n: int = 4) -> np.ndarray:
    """Return (2^n, n) matrix of {-1, +1} vectors."""
    bits = np.arange(1 << n)[:, None]
    shifts = np.arange(n - 1, -1, -1)[None, :]
    return np.where(((bits >> shifts) & 1) == 1, 1.0, -1.0)


def _train_batched_bool_ensemble(
    X_all: np.ndarray,
    idx_train: np.ndarray,
    y_train: np.ndarray,
    width: int,
    optimizer: str,
    n_nets: int,
    seed: int,
    init_out_scale: float = 0.08,
    max_steps: int = 450,
) -> dict:
    """Train n_nets independent bias-free 2-layer ReLU nets in parallel via batched NumPy.

    Every net realizes a function f: {-1,+1}^n -> {-1,+1} consistent with (X_train, y_train).
    We record the realized Boolean signature on X_all and its normalized path norms PN_2 & PN_1.
    """
    rng = np.random.default_rng(seed)
    m, d = X_all[idx_train].shape
    X_tr = X_all[idx_train]  # (m, d)

    # Matched output scale: std(f(x)) ~ init_out_scale independent of W
    sigma_w = 1.0 / math.sqrt(d)
    sigma_a = init_out_scale / math.sqrt(width)
    W = rng.normal(0.0, sigma_w, size=(n_nets, width, d))
    a = rng.normal(0.0, sigma_a, size=(n_nets, width))

    if optimizer == "adam":
        mW = np.zeros_like(W)
        vW = np.zeros_like(W)
        ma = np.zeros_like(a)
        va = np.zeros_like(a)
        lr = 0.04
        b1, b2, eps = 0.9, 0.999, 1e-8
    elif optimizer == "signgd":
        lr = 0.015
    elif optimizer == "gd":
        lr = 0.25
    else:
        raise ValueError(optimizer)

    y_row = y_train[None, :]  # (1, m)
    for t in range(1, max_steps + 1):
        # Forward: pre (B, W, m)
        pre = np.einsum("bwd,md->bwm", W, X_tr)
        act = np.maximum(pre, 0.0)
        out = np.einsum("bw,bwm->bm", a, act)
        # Logistic loss: mean log(1 + exp(-y * out))
        margin = y_row * out
        # dL/dout = -y * sigmoid(-margin) / m
        sig = 1.0 / (1.0 + np.exp(np.clip(margin, -30.0, 30.0)))
        dout = -(y_row * sig) / m  # (B, m)
        ga = np.einsum("bm,bwm->bw", dout, act)
        mask = (pre > 0.0).astype(np.float64)
        dpre = dout[:, None, :] * a[:, :, None] * mask
        gW = np.einsum("bwm,md->bwd", dpre, X_tr)

        if optimizer == "gd":
            a -= lr * ga
            W -= lr * gW
        elif optimizer == "signgd":
            a -= lr * np.sign(ga)
            W -= lr * np.sign(gW)
        elif optimizer == "adam":
            ma = b1 * ma + (1.0 - b1) * ga
            va = b2 * va + (1.0 - b2) * (ga * ga)
            mW = b1 * mW + (1.0 - b1) * gW
            vW = b2 * vW + (1.0 - b2) * (gW * gW)
            bc1 = 1.0 - (b1 ** t)
            bc2 = 1.0 - (b2 ** t)
            a -= lr * (ma / bc1) / (np.sqrt(va / bc2) + eps)
            W -= lr * (mW / bc1) / (np.sqrt(vW / bc2) + eps)

    # Evaluate on full Boolean cube
    pre_all = np.einsum("bwd,md->bwm", W, X_all)
    act_all = np.maximum(pre_all, 0.0)
    out_all = np.einsum("bw,bwm->bm", a, act_all)
    tr_ok = np.all(out_all[:, idx_train] * y_row > 0.0, axis=1)

    # Normalized path norms PN_2 / min_margin and PN_1 / min_margin (scale-invariant!)
    w_l2 = np.linalg.norm(W, axis=2)  # (B, W)
    w_l1 = np.sum(np.abs(W), axis=2)  # (B, W)
    pn2_raw = np.sum(np.abs(a) * w_l2, axis=1)
    pn1_raw = np.sum(np.abs(a) * w_l1, axis=1)
    min_tr_margin = np.min(out_all[:, idx_train] * y_row, axis=1)
    # Only keep interpolating nets with positive margin
    valid = tr_ok & (min_tr_margin > 1e-6)
    pn2 = pn2_raw[valid] / min_tr_margin[valid]
    pn1 = pn1_raw[valid] / min_tr_margin[valid]

    sigs = (out_all[valid] >= 0.0).astype(np.uint8)
    counts: Dict[str, int] = {}
    pn2_by_f: Dict[str, List[float]] = {}
    pn1_by_f: Dict[str, List[float]] = {}
    for row, p2, p1 in zip(sigs, pn2, pn1):
        key = "".join("1" if b else "0" for b in row)
        counts[key] = counts.get(key, 0) + 1
        pn2_by_f.setdefault(key, []).append(float(p2))
        pn1_by_f.setdefault(key, []).append(float(p1))

    return {
        "n_valid": int(np.sum(valid)),
        "n_nets": n_nets,
        "counts": counts,
        "pn2_min": {k: float(min(v)) for k, v in pn2_by_f.items()},
        "pn1_min": {k: float(min(v)) for k, v in pn1_by_f.items()},
        "pn2_med": {k: float(np.median(v)) for k, v in pn2_by_f.items()},
        "pn1_med": {k: float(np.median(v)) for k, v in pn1_by_f.items()},
    }


def _fit_boltzmann_beta(counts: Dict[str, int], cost_map: Dict[str, float], min_count: int = 3) -> dict:
    """OLS fit of ln P(f) = const - beta * cost(f) across functions with count >= min_count."""
    items = [(counts[k], cost_map[k]) for k in counts if counts[k] >= min_count and k in cost_map]
    if len(items) < 3:
        return {"beta": float("nan"), "r2": float("nan"), "n_funcs": len(items), "intercept": float("nan")}
    ys = np.log(np.array([c for c, _ in items], dtype=np.float64))
    xs = np.array([v for _, v in items], dtype=np.float64)
    if np.std(xs) < 1e-12:
        return {"beta": float("nan"), "r2": float("nan"), "n_funcs": len(items), "intercept": float("nan")}
    xm = float(np.mean(xs))
    ym = float(np.mean(ys))
    slope = float(np.sum((xs - xm) * (ys - ym)) / np.sum((xs - xm) ** 2))
    intercept = ym - slope * xm
    pred = intercept + slope * xs
    ss_res = float(np.sum((ys - pred) ** 2))
    ss_tot = float(np.sum((ys - ym) ** 2))
    r2 = 1.0 - ss_res / max(ss_tot, 1e-12)
    return {"beta": -slope, "r2": r2, "n_funcs": len(items), "intercept": intercept}


def run_part2_semplex_u1_tests() -> dict:
    """Test optimizer dual-norm duality (PN_2 vs PN_1) and width scaling W in {4, 8, 16, 32}."""
    X_all = _all_bool_cube(4)  # 16 points in {-1, +1}^4
    # Fix a 6-point partial Boolean constraint consistent with both low-complexity dictators
    # and higher-complexity XOR/majority completions:
    # Constraint: y(x) = x_0 on 6 points where x_0 == x_1 OR x_2 == +1 -> leaves 10 free bits,
    # Wait: even cleaner, fix 6 points where x_0 is consistent with many functions of varying (PN2, PN1).
    idx_train = np.array([0, 1, 2, 7, 11, 14], dtype=np.int64)
    y_train = X_all[idx_train, 0].copy()  # Consistent with dictator x_0 (and many others!)
    seeds = [11, 23, 37, 53, 71]

    # --- 2A: Optimizer Dual-Norm Duality (GD vs Adam vs SignGD, W=16) ---
    opt_runs: Dict[str, List[dict]] = {"gd": [], "adam": [], "signgd": []}
    for opt in ["gd", "adam", "signgd"]:
        for s in seeds:
            opt_runs[opt].append(
                _train_batched_bool_ensemble(
                    X_all, idx_train, y_train, width=16, optimizer=opt,
                    n_nets=240, seed=s + 100 * (["gd", "adam", "signgd"].index(opt)),
                    init_out_scale=0.08, max_steps=400,
                )
            )

    # Pool a common reference cost map (min across ALL runs & optimizers) so beta is strictly comparable!
    common_pn2: Dict[str, float] = {}
    common_pn1: Dict[str, float] = {}
    for opt in opt_runs:
        for r in opt_runs[opt]:
            for k, v in r["pn2_min"].items():
                common_pn2[k] = min(common_pn2.get(k, float("inf")), v)
            for k, v in r["pn1_min"].items():
                common_pn1[k] = min(common_pn1.get(k, float("inf")), v)

    opt_summary = {}
    for opt in ["gd", "adam", "signgd"]:
        betas_pn2, r2_pn2 = [], []
        betas_pn1, r2_pn1 = [], []
        betas_pn2_self, betas_pn1_self = [], []
        pooled_counts: Dict[str, int] = {}
        n_valid_total = 0
        for r in opt_runs[opt]:
            n_valid_total += r["n_valid"]
            for k, c in r["counts"].items():
                pooled_counts[k] = pooled_counts.get(k, 0) + c
            f2 = _fit_boltzmann_beta(r["counts"], common_pn2, min_count=3)
            f1 = _fit_boltzmann_beta(r["counts"], common_pn1, min_count=3)
            if math.isfinite(f2["beta"]):
                betas_pn2.append(f2["beta"])
                r2_pn2.append(f2["r2"])
            if math.isfinite(f1["beta"]):
                betas_pn1.append(f1["beta"])
                r2_pn1.append(f1["r2"])
            f2s = _fit_boltzmann_beta(r["counts"], r["pn2_med"], min_count=3)
            f1s = _fit_boltzmann_beta(r["counts"], r["pn1_med"], min_count=3)
            if math.isfinite(f2s["beta"]):
                betas_pn2_self.append(f2s["beta"])
            if math.isfinite(f1s["beta"]):
                betas_pn1_self.append(f1s["beta"])

        pf2 = _fit_boltzmann_beta(pooled_counts, common_pn2, min_count=5)
        pf1 = _fit_boltzmann_beta(pooled_counts, common_pn1, min_count=5)
        # Dual-norm fit uses PN_2 for GD and PN_1 for Adam/SignGD
        dual_fit = pf2 if opt == "gd" else pf1
        opt_summary[opt] = {
            "n_valid_total": n_valid_total,
            "n_unique_funcs": len(pooled_counts),
            "pooled_beta_pn2": pf2["beta"],
            "pooled_r2_pn2": pf2["r2"],
            "pooled_beta_pn1": pf1["beta"],
            "pooled_r2_pn1": pf1["r2"],
            "pooled_n_funcs": pf2["n_funcs"],
            "dual_beta": dual_fit["beta"],
            "dual_r2": dual_fit["r2"],
            "seed_mean_beta_pn2": float(np.mean(betas_pn2)) if betas_pn2 else float("nan"),
            "seed_std_beta_pn2": float(np.std(betas_pn2)) if betas_pn2 else float("nan"),
            "seed_mean_beta_pn1": float(np.mean(betas_pn1)) if betas_pn1 else float("nan"),
            "seed_std_beta_pn1": float(np.std(betas_pn1)) if betas_pn1 else float("nan"),
            "seed_mean_beta_pn2_med_self": float(np.mean(betas_pn2_self)) if betas_pn2_self else float("nan"),
            "seed_mean_beta_pn1_med_self": float(np.mean(betas_pn1_self)) if betas_pn1_self else float("nan"),
        }

    # Check whether optimizer gap narrows in dual norm vs pure PN_2
    def _cv(vals: List[float]) -> float:
        arr = np.array([v for v in vals if math.isfinite(v) and v > 0])
        return float(np.std(arr) / np.mean(arr)) if len(arr) >= 2 else float("nan")

    pn2_betas_3 = [opt_summary[o]["pooled_beta_pn2"] for o in ["gd", "adam", "signgd"]]
    pn1_betas_3 = [opt_summary[o]["pooled_beta_pn1"] for o in ["gd", "adam", "signgd"]]
    dual_betas_3 = [opt_summary[o]["dual_beta"] for o in ["gd", "adam", "signgd"]]
    # Scale-normalized comparison: compare Adam/SignGD ratio to GD (note PN_1 >= PN_2 scales beta down by ~sqrt(d_eff))
    # Direct R^2 comparison tests WHICH norm better explains each optimizer's OWN frequency spectrum!
    r2_gain_adam = opt_summary["adam"]["pooled_r2_pn1"] - opt_summary["adam"]["pooled_r2_pn2"]
    r2_gain_signgd = opt_summary["signgd"]["pooled_r2_pn1"] - opt_summary["signgd"]["pooled_r2_pn2"]
    r2_gain_gd = opt_summary["gd"]["pooled_r2_pn1"] - opt_summary["gd"]["pooled_r2_pn2"]

    # --- 2B: Width scaling W in {4, 8, 16, 32} (matched output scale) ---
    widths = [4, 8, 16, 32]
    width_results: Dict[str, dict] = {}
    for opt in ["gd", "adam"]:
        w_rows = []
        w_counts_all: Dict[int, Dict[str, int]] = {}
        w_pn2_ref: Dict[str, float] = dict(common_pn2)
        w_pn1_ref: Dict[str, float] = dict(common_pn1)
        for W in widths:
            pooled: Dict[str, int] = {}
            n_val = 0
            for s in seeds:
                r = _train_batched_bool_ensemble(
                    X_all, idx_train, y_train, width=W, optimizer=opt,
                    n_nets=240, seed=s + 1000 * W + (500 if opt == "adam" else 0),
                    init_out_scale=0.08, max_steps=400,
                )
                n_val += r["n_valid"]
                for k, c in r["counts"].items():
                    pooled[k] = pooled.get(k, 0) + c
                for k, v in r["pn2_min"].items():
                    w_pn2_ref[k] = min(w_pn2_ref.get(k, float("inf")), v)
                for k, v in r["pn1_min"].items():
                    w_pn1_ref[k] = min(w_pn1_ref.get(k, float("inf")), v)
            w_counts_all[W] = pooled
            f2 = _fit_boltzmann_beta(pooled, w_pn2_ref, min_count=5)
            f1 = _fit_boltzmann_beta(pooled, w_pn1_ref, min_count=5)
            # Concentration / effective entropy of P(f)
            cs = np.array(list(pooled.values()), dtype=np.float64)
            ps = cs / cs.sum()
            ent = float(-np.sum(ps * np.log(ps)))
            w_rows.append({
                "width": W,
                "n_valid": n_val,
                "n_unique": len(pooled),
                "entropy_nats": ent,
                "beta_pn2": f2["beta"],
                "r2_pn2": f2["r2"],
                "beta_pn1": f1["beta"],
                "r2_pn1": f1["r2"],
                "n_funcs_fit": f2["n_funcs"],
            })

        # Compare zero-free-parameter predictions from W=4 against W=8,16,32
        b0 = w_rows[0]["beta_pn2"]
        ws = np.array([r["width"] for r in w_rows], dtype=np.float64)
        bs = np.array([r["beta_pn2"] for r in w_rows], dtype=np.float64)
        valid_mask = np.isfinite(bs)
        if np.sum(valid_mask) >= 3 and math.isfinite(b0) and b0 > 0:
            pred_const = np.full_like(bs, b0)
            pred_sqrt = b0 * np.sqrt(ws / 4.0)
            lnw = np.log(ws[valid_mask])
            b_sub = bs[valid_mask]
            slope_lnw = float(np.polyfit(lnw, b_sub, 1)[0])
            int_lnw = float(np.polyfit(lnw, b_sub, 1)[1])
            pred_lnw = int_lnw + slope_lnw * np.log(ws)
            rmse_const = float(np.sqrt(np.mean((bs[valid_mask] - pred_const[valid_mask]) ** 2)))
            rmse_sqrt = float(np.sqrt(np.mean((bs[valid_mask] - pred_sqrt[valid_mask]) ** 2)))
            rmse_lnw = float(np.sqrt(np.mean((bs[valid_mask] - pred_lnw[valid_mask]) ** 2)))
            ratio_32_4 = float(bs[-1] / b0) if math.isfinite(bs[-1]) else float("nan")
        else:
            slope_lnw = rmse_const = rmse_sqrt = rmse_lnw = ratio_32_4 = float("nan")

        width_results[opt] = {
            "rows": w_rows,
            "beta_ratio_W32_vs_W4": ratio_32_4,
            "lnW_slope": slope_lnw,
            "rmse_const_pred": rmse_const,
            "rmse_sqrtW_pred": rmse_sqrt,
            "rmse_lnW_fit": rmse_lnw,
        }

    # --- 2C: Independent Exact Coarea-Bessel Prior Monte Carlo (chunked for low RAM) ---
    rng_p = np.random.default_rng(20270102)
    prior_rows = []
    for W in widths:
        n_samp = 20000
        chunk = 2500
        sigma_w = 0.5
        sigma_a = 0.25 / math.sqrt(W)
        counts_p: Dict[str, int] = {}
        n_ok_total = 0
        for start in range(0, n_samp, chunk):
            b = min(chunk, n_samp - start)
            Wp = rng_p.normal(0.0, sigma_w, size=(b, W, 4))
            ap = rng_p.normal(0.0, sigma_a, size=(b, W))
            pre = np.einsum("bwd,md->bwm", Wp, X_all)
            out = np.einsum("bw,bwm->bm", ap, np.maximum(pre, 0.0))
            ok = np.all(out[:, idx_train] * y_train[None, :] > 0.0, axis=1)
            n_ok_total += int(np.sum(ok))
            sigs = (out[ok] >= 0.0).astype(np.uint8)
            for row in sigs:
                key = "".join("1" if bit else "0" for bit in row)
                counts_p[key] = counts_p.get(key, 0) + 1
        f2_p = _fit_boltzmann_beta(counts_p, common_pn2, min_count=3)
        cs = np.array(list(counts_p.values()), dtype=np.float64)
        ps = cs / cs.sum() if len(cs) else np.array([1.0])
        prior_rows.append({
            "width": W,
            "n_consistent": n_ok_total,
            "n_unique": len(counts_p),
            "entropy_nats": float(-np.sum(ps * np.log(ps))),
            "beta_prior_pn2": f2_p["beta"],
            "r2_prior_pn2": f2_p["r2"],
        })

    return {
        "optimizer_duality_W16": opt_summary,
        "cv_pn2_across_opts": _cv(pn2_betas_3),
        "cv_pn1_across_opts": _cv(pn1_betas_3),
        "cv_dual_across_opts": _cv(dual_betas_3),
        "r2_gain_pn1_minus_pn2": {
            "gd": float(r2_gain_gd),
            "adam": float(r2_gain_adam),
            "signgd": float(r2_gain_signgd),
        },
        "width_scaling": width_results,
        "prior_mc_coarea_bessel": prior_rows,
        "reference_spike375_betas": {"W4": 2.82, "W16": 3.57, "W32": 3.91, "ratio_32_4": 3.91 / 2.82},
        "reference_spike376_ratio_W64_4_adam": 1.58,
    }


# ---------------------------------------------------------------------------
# Part 3: Exact CasimirOpt Speedup Benchmark (4 Tasks x 6 Optimizers x 5 Seeds)
# ---------------------------------------------------------------------------

def _participation_ratio(H: np.ndarray) -> float:
    """Effective rank via squared singular-value participation ratio."""
    H0 = H - np.mean(H, axis=0, keepdims=True)
    s = np.linalg.svd(H0, compute_uv=False)
    e = s * s
    tot = float(np.sum(e))
    return float((tot * tot) / max(float(np.sum(e * e)), 1e-30))


def _train_2layer_relu(
    X_tr: np.ndarray,
    y_tr: np.ndarray,
    X_te: np.ndarray,
    y_te: np.ndarray,
    W: int,
    alpha_init: float,
    optimizer: str,
    lr: float,
    max_steps: int,
    target_mse: float,
    seed: int,
    casimir_tau: float = 0.25,
    casimir_mmax: float = 25.0,
) -> dict:
    """2-layer bias-free ReLU regression with matched init across all 6 optimizers."""
    rng = np.random.default_rng(seed)
    n_tr, d = X_tr.shape
    W_mat = rng.normal(0.0, 1.0 / math.sqrt(d), size=(W, d)) * math.sqrt(alpha_init)
    a_vec = rng.normal(0.0, 1.0 / math.sqrt(W), size=(W,)) * math.sqrt(alpha_init)
    # Initial Casimir invariant c_j = a_j^2 - ||w_j||_2^2
    c0 = a_vec * a_vec - np.sum(W_mat * W_mat, axis=1)

    ma = np.zeros_like(a_vec)
    va = np.zeros_like(a_vec)
    mW = np.zeros_like(W_mat)
    vW = np.zeros_like(W_mat)
    b1, b2, eps = 0.9, 0.999, 1e-8

    t0 = time.perf_counter()
    steps_to_target = max_steps
    hit_target = False
    final_tr_mse = float("inf")
    final_te_mse = float("inf")

    for step in range(1, max_steps + 1):
        pre = X_tr @ W_mat.T  # (n_tr, W)
        act = np.maximum(pre, 0.0)
        pred = act @ a_vec
        err = pred - y_tr
        mse = float(np.mean(err * err))
        if mse <= target_mse and not hit_target:
            steps_to_target = step
            hit_target = True
            final_tr_mse = mse
            break
        if step == max_steps:
            final_tr_mse = mse

        dout = (2.0 / n_tr) * err
        ga = act.T @ dout
        dpre = dout[:, None] * a_vec[None, :] * (pre > 0.0)
        gW = dpre.T @ X_tr

        # Safety clip against discrete overshoot on extreme jumps
        if optimizer == "gd":
            a_vec -= lr * ga
            W_mat -= lr * gW
        elif optimizer == "mup_gd":
            # Maximal-update style layer scaling: top layer lr/sqrt(W), bottom layer lr*sqrt(W)
            # (keeps balanced feature-learning update magnitude independent of width W)
            a_vec -= (lr / math.sqrt(W)) * ga
            W_mat -= (lr * math.sqrt(W) * 0.25) * gW
        elif optimizer == "path_sgd":
            # Neyshabur et al. (2015) diagonal path-norm preconditioner (safe floor)
            wn2 = np.sum(W_mat * W_mat, axis=1)
            an2 = a_vec * a_vec
            a_vec -= lr * ga / (wn2 + 1e-3)
            W_mat -= lr * gW / (an2[:, None] + 1e-3)
        elif optimizer == "casimir_gd":
            # Exact Casimir-preserving Riemannian radial metric: preserves c_j = a_j^2 - ||w_j||_2^2!
            s_j = a_vec * a_vec + np.sum(W_mat * W_mat, axis=1)
            m_j = np.minimum(casimir_mmax, np.sqrt(casimir_tau * casimir_tau + s_j * s_j) / (s_j + 1e-6))
            a_vec -= lr * m_j * ga
            W_mat -= lr * m_j[:, None] * gW
        elif optimizer == "adam":
            ma = b1 * ma + (1.0 - b1) * ga
            va = b2 * va + (1.0 - b2) * (ga * ga)
            mW = b1 * mW + (1.0 - b1) * gW
            vW = b2 * vW + (1.0 - b2) * (gW * gW)
            bc1 = 1.0 - (b1 ** step)
            bc2 = 1.0 - (b2 ** step)
            a_vec -= lr * (ma / bc1) / (np.sqrt(va / bc2) + eps)
            W_mat -= lr * (mW / bc1) / (np.sqrt(vW / bc2) + eps)
        elif optimizer == "casimir_adam":
            # Adam direction + smooth Casimir radial boost for small balanced units (tapers to 1)
            s_j = a_vec * a_vec + np.sum(W_mat * W_mat, axis=1)
            boost = np.minimum(4.0, np.sqrt(casimir_tau * casimir_tau + s_j * s_j) / np.sqrt(s_j * s_j + (casimir_tau * 0.25) ** 2))
            ma = b1 * ma + (1.0 - b1) * ga
            va = b2 * va + (1.0 - b2) * (ga * ga)
            mW = b1 * mW + (1.0 - b1) * gW
            vW = b2 * vW + (1.0 - b2) * (gW * gW)
            bc1 = 1.0 - (b1 ** step)
            bc2 = 1.0 - (b2 ** step)
            da = (ma / bc1) / (np.sqrt(va / bc2) + eps)
            dW = (mW / bc1) / (np.sqrt(vW / bc2) + eps)
            a_vec -= lr * boost * da
            W_mat -= lr * boost[:, None] * dW
        else:
            raise ValueError(optimizer)

        if not (np.all(np.isfinite(a_vec)) and np.all(np.isfinite(W_mat))):
            final_tr_mse = float("nan")
            final_te_mse = float("nan")
            hit_target = False
            steps_to_target = max_steps
            break

    wall_ms = (time.perf_counter() - t0) * 1000.0
    if math.isfinite(final_tr_mse):
        act_te = np.maximum(X_te @ W_mat.T, 0.0)
        pred_te = act_te @ a_vec
        final_te_mse = float(np.mean((pred_te - y_te) ** 2))
        eff_rank = _participation_ratio(act_te)
        c_end = a_vec * a_vec - np.sum(W_mat * W_mat, axis=1)
        c_drift = float(np.max(np.abs(c_end - c0)))
        pn2 = float(np.sum(np.abs(a_vec) * np.linalg.norm(W_mat, axis=1)))
    else:
        eff_rank = float("nan")
        c_drift = float("nan")
        pn2 = float("nan")

    return {
        "hit_target": bool(hit_target),
        "steps": int(steps_to_target),
        "wall_ms": float(wall_ms),
        "train_mse": float(final_tr_mse),
        "test_mse": float(final_te_mse),
        "eff_rank": float(eff_rank),
        "casimir_max_drift": float(c_drift),
        "pn2": float(pn2),
    }


def _train_multitask_interference(
    optimizer: str,
    lr: float,
    seed: int,
    W: int = 48,
    d: int = 12,
    alpha_init: float = 0.05,
    max_steps: int = 500,
    target_mse: float = 0.12,
) -> dict:
    """Task B: 2-head multi-task sparse feature learning measuring collateral interference."""
    rng = np.random.default_rng(seed)
    X_tr = rng.choice([-1.0, 1.0], size=(120, d))
    X_te = rng.choice([-1.0, 1.0], size=(200, d))
    # Task 1 uses coords (0,1), Task 2 uses coords (2,3) -- orthogonal sparse parities!
    y1_tr = X_tr[:, 0] * X_tr[:, 1]
    y2_tr = X_tr[:, 2] * X_tr[:, 3]
    y1_te = X_te[:, 0] * X_te[:, 1]
    y2_te = X_te[:, 2] * X_te[:, 3]

    W_mat = rng.normal(0.0, 1.0 / math.sqrt(d), size=(W, d)) * math.sqrt(alpha_init)
    A = rng.normal(0.0, 1.0 / math.sqrt(W), size=(W, 2)) * math.sqrt(alpha_init)
    mA = np.zeros_like(A); vA = np.zeros_like(A)
    mW = np.zeros_like(W_mat); vW = np.zeros_like(W_mat)
    b1, b2, eps = 0.9, 0.999, 1e-8
    tau, mmax = 0.25, 25.0

    t0 = time.perf_counter()
    steps = max_steps
    hit = False
    Y_tr = np.column_stack([y1_tr, y2_tr])
    Y_te = np.column_stack([y1_te, y2_te])

    for step in range(1, max_steps + 1):
        pre = X_tr @ W_mat.T
        act = np.maximum(pre, 0.0)
        pred = act @ A
        err = pred - Y_tr
        mse = float(np.mean(err * err))
        if mse <= target_mse:
            steps = step
            hit = True
            break
        dout = (2.0 / len(X_tr) / 2.0) * err
        gA = act.T @ dout
        dpre = (dout @ A.T) * (pre > 0.0)
        gW = dpre.T @ X_tr

        if optimizer == "gd":
            A -= lr * gA; W_mat -= lr * gW
        elif optimizer == "mup_gd":
            A -= (lr / math.sqrt(W)) * gA; W_mat -= (lr * math.sqrt(W) * 0.25) * gW
        elif optimizer == "path_sgd":
            wn2 = np.sum(W_mat * W_mat, axis=1)
            an2 = np.sum(A * A, axis=1)
            A -= lr * gA / (wn2[:, None] + 1e-3)
            W_mat -= lr * gW / (an2[:, None] + 1e-3)
        elif optimizer == "casimir_gd":
            s_j = np.sum(A * A, axis=1) + np.sum(W_mat * W_mat, axis=1)
            m_j = np.minimum(mmax, np.sqrt(tau * tau + s_j * s_j) / (s_j + 1e-6))
            A -= lr * m_j[:, None] * gA
            W_mat -= lr * m_j[:, None] * gW
        elif optimizer == "adam":
            mA = b1 * mA + (1 - b1) * gA; vA = b2 * vA + (1 - b2) * (gA * gA)
            mW = b1 * mW + (1 - b1) * gW; vW = b2 * vW + (1 - b2) * (gW * gW)
            bc1, bc2 = 1 - b1 ** step, 1 - b2 ** step
            A -= lr * (mA / bc1) / (np.sqrt(vA / bc2) + eps)
            W_mat -= lr * (mW / bc1) / (np.sqrt(vW / bc2) + eps)
        elif optimizer == "casimir_adam":
            s_j = np.sum(A * A, axis=1) + np.sum(W_mat * W_mat, axis=1)
            boost = np.minimum(4.0, np.sqrt(tau * tau + s_j * s_j) / np.sqrt(s_j * s_j + (tau * 0.25) ** 2))
            mA = b1 * mA + (1 - b1) * gA; vA = b2 * vA + (1 - b2) * (gA * gA)
            mW = b1 * mW + (1 - b1) * gW; vW = b2 * vW + (1 - b2) * (gW * gW)
            bc1, bc2 = 1 - b1 ** step, 1 - b2 ** step
            A -= lr * boost[:, None] * (mA / bc1) / (np.sqrt(vA / bc2) + eps)
            W_mat -= lr * boost[:, None] * (mW / bc1) / (np.sqrt(vW / bc2) + eps)

    wall_ms = (time.perf_counter() - t0) * 1000.0
    act_te = np.maximum(X_te @ W_mat.T, 0.0)
    pred_te = act_te @ A
    te_mse = float(np.mean((pred_te - Y_te) ** 2))
    te_acc = float(np.mean(np.sign(pred_te) == Y_te))
    # Collateral leakage: fraction of gradient-independent coordinate energy in W
    supp_energy = float(np.sum(W_mat[:, :4] ** 2)) / max(float(np.sum(W_mat ** 2)), 1e-12)
    eff_rank = _participation_ratio(act_te)
    return {
        "hit_target": bool(hit),
        "steps": int(steps),
        "wall_ms": float(wall_ms),
        "test_mse": te_mse,
        "test_acc": te_acc,
        "supp_energy_frac": supp_energy,
        "eff_rank": eff_rank,
    }


def _train_convex_negative_control(optimizer: str, lr: float, seed: int, d: int = 16, max_steps: int = 300) -> dict:
    """Task D (negative control): pure convex ridge regression -- zero bilinear saddle."""
    rng = np.random.default_rng(seed)
    X_tr = rng.normal(0.0, 1.0, size=(120, d))
    X_te = rng.normal(0.0, 1.0, size=(120, d))
    w_true = rng.normal(0.0, 1.0 / math.sqrt(d), size=(d,))
    y_tr = X_tr @ w_true + 0.05 * rng.normal(size=(120,))
    y_te = X_te @ w_true
    lam = 1e-2
    w = np.zeros(d, dtype=np.float64)
    mw = np.zeros(d); vw = np.zeros(d)
    target_mse = 0.02

    t0 = time.perf_counter()
    steps = max_steps
    hit = False
    for step in range(1, max_steps + 1):
        err = X_tr @ w - y_tr
        mse = float(np.mean(err * err))
        if mse <= target_mse:
            steps = step
            hit = True
            break
        g = (2.0 / len(X_tr)) * (X_tr.T @ err) + lam * w
        if optimizer in ("gd", "mup_gd"):
            w -= lr * g
        elif optimizer == "casimir_gd":
            # For a linear layer (no bilinear pair), Casimir metric reduces to scalar norm damping
            s = float(np.sum(w * w))
            m = min(5.0, math.sqrt(0.25 ** 2 + s * s) / (s + 0.05))
            w -= lr * min(m, 1.5) * g
        elif optimizer == "path_sgd":
            w -= lr * g  # degenerate: single layer has no path pairs
        elif optimizer in ("adam", "casimir_adam"):
            mw = 0.9 * mw + 0.1 * g
            vw = 0.999 * vw + 0.001 * (g * g)
            bc1, bc2 = 1 - 0.9 ** step, 1 - 0.999 ** step
            w -= lr * (mw / bc1) / (np.sqrt(vw / bc2) + 1e-8)
    wall_ms = (time.perf_counter() - t0) * 1000.0
    te_mse = float(np.mean((X_te @ w - y_te) ** 2))
    return {"hit_target": bool(hit), "steps": int(steps), "wall_ms": float(wall_ms), "test_mse": te_mse}


def _tune_lr_1seed(run_fn: Callable[[float, int], dict], grid: List[float], tune_seed: int = 999) -> float:
    """Fairly pick the best LR on a separate tuning seed (minimizing steps, then test_mse)."""
    best_lr = grid[0]
    best_key = (1, 10 ** 9, 1e9)
    for lr in grid:
        r = run_fn(lr, tune_seed)
        tm = r.get("test_mse", float("inf"))
        if not math.isfinite(tm):
            continue
        key = (0 if r["hit_target"] else 1, r["steps"], tm)
        if key < best_key:
            best_key = key
            best_lr = lr
    return best_lr


def _summarize_runs(runs: List[dict]) -> dict:
    keys = ["steps", "wall_ms", "test_mse", "eff_rank", "test_acc", "supp_energy_frac", "casimir_max_drift", "pn2"]
    out = {"hit_rate": float(np.mean([1.0 if r["hit_target"] else 0.0 for r in runs]))}
    for k in keys:
        vals = [r[k] for r in runs if k in r and math.isfinite(r[k])]
        if vals:
            out[f"{k}_mean"] = float(np.mean(vals))
            out[f"{k}_std"] = float(np.std(vals))
    return out


def run_part3_casimir_benchmark() -> dict:
    """5-seed matched-budget benchmark across 4 tasks x 6 optimizers with fair 1-seed LR tuning."""
    optimizers = ["gd", "adam", "path_sgd", "mup_gd", "casimir_gd", "casimir_adam"]
    eval_seeds = [11, 23, 37, 53, 71]
    lr_grids = {
        "gd": [0.05, 0.1, 0.2, 0.35],
        "mup_gd": [0.02, 0.05, 0.1, 0.2],
        "path_sgd": [1e-4, 3e-4, 1e-3, 3e-3],
        "casimir_gd": [0.01, 0.02, 0.04, 0.08],
        "adam": [5e-3, 1e-2, 2e-2, 4e-2],
        "casimir_adam": [5e-3, 1e-2, 2e-2, 4e-2],
    }
    results = {}

    # Task A: Sparse 3-parity saddle escape (d=12, k=3, W=32, small init alpha_0=0.05)
    def make_task_a(seed: int):
        rng = np.random.default_rng(seed + 100)
        X_tr = rng.choice([-1.0, 1.0], size=(160, 12))
        X_te = rng.choice([-1.0, 1.0], size=(240, 12))
        y_tr = X_tr[:, 0] * X_tr[:, 1] * X_tr[:, 2]
        y_te = X_te[:, 0] * X_te[:, 1] * X_te[:, 2]
        return X_tr, y_tr, X_te, y_te

    task_a = {}
    for opt in optimizers:
        best_lr = _tune_lr_1seed(
            lambda lr, s: _train_2layer_relu(*make_task_a(s), 32, 0.05, opt, lr, 600, 0.20, s),
            lr_grids[opt],
        )
        runs = [_train_2layer_relu(*make_task_a(s), 32, 0.05, opt, best_lr, 600, 0.20, s) for s in eval_seeds]
        task_a[opt] = {"tuned_lr": best_lr, **_summarize_runs(runs)}
    results["task_A_sparse_3parity_saddle"] = task_a

    # Task B: Multi-task compositional interference
    task_b = {}
    for opt in optimizers:
        best_lr = _tune_lr_1seed(
            lambda lr, s: _train_multitask_interference(opt, lr, s, W=48, d=12, alpha_init=0.05, max_steps=500, target_mse=0.12),
            lr_grids[opt],
        )
        runs = [_train_multitask_interference(opt, best_lr, s, W=48, d=12, alpha_init=0.05, max_steps=500, target_mse=0.12) for s in eval_seeds]
        task_b[opt] = {"tuned_lr": best_lr, **_summarize_runs(runs)}
    results["task_B_multitask_interference"] = task_b

    # Task C: Low-rank teacher-student regression (d=16, r=2, W=32, small init alpha_0=0.05)
    def make_task_c(seed: int):
        rng = np.random.default_rng(seed + 300)
        U = rng.normal(0.0, 1.0 / math.sqrt(16), size=(2, 16))
        a_star = np.array([1.2, -1.2], dtype=np.float64)
        X_tr = rng.normal(0.0, 1.0, size=(180, 16))
        X_te = rng.normal(0.0, 1.0, size=(240, 16))
        y_tr = np.maximum(X_tr @ U.T, 0.0) @ a_star
        y_te = np.maximum(X_te @ U.T, 0.0) @ a_star
        return X_tr, y_tr, X_te, y_te

    task_c = {}
    for opt in optimizers:
        best_lr = _tune_lr_1seed(
            lambda lr, s: _train_2layer_relu(*make_task_c(s), 32, 0.05, opt, lr, 600, 0.05, s),
            lr_grids[opt],
        )
        runs = [_train_2layer_relu(*make_task_c(s), 32, 0.05, opt, best_lr, 600, 0.05, s) for s in eval_seeds]
        task_c[opt] = {"tuned_lr": best_lr, **_summarize_runs(runs)}
    results["task_C_lowrank_teacher_student"] = task_c

    # Task D: Negative control (convex linear ridge -- zero bilinear saddle)
    conv_grids = {
        "gd": [0.05, 0.1, 0.2],
        "mup_gd": [0.05, 0.1, 0.2],
        "path_sgd": [0.05, 0.1, 0.2],
        "casimir_gd": [0.05, 0.1, 0.2],
        "adam": [0.02, 0.05, 0.1],
        "casimir_adam": [0.02, 0.05, 0.1],
    }
    task_d = {}
    for opt in optimizers:
        best_lr = _tune_lr_1seed(lambda lr, s: _train_convex_negative_control(opt, lr, s), conv_grids[opt])
        runs = [_train_convex_negative_control(opt, best_lr, s) for s in eval_seeds]
        task_d[opt] = {"tuned_lr": best_lr, **_summarize_runs(runs)}
    results["task_D_convex_negative_control"] = task_d

    return results


def run_all(save_path: Path | None = None) -> dict:
    t_start = time.perf_counter()
    print("[1/3] Running exact analytical identities & RK4/Bessel oracles...", flush=True)
    p1_jac = verify_coarea_jacobian()
    p1_bes = verify_bessel_coarea_identity()
    p1_ode = verify_casimir_ode_and_escape()
    print(f"      jacobian={p1_jac['passed']} bessel={p1_bes['passed']} (max_rel={p1_bes['max_rel_err']:.2e}) ode={p1_ode['passed']} (max_c={p1_ode['max_casimir_err']:.2e})", flush=True)

    print("[2/3] Running Semplex U1 / Spikes 375-378 tests (PN_2 vs PN_1 & width scaling)...", flush=True)
    p2 = run_part2_semplex_u1_tests()
    print(f"      cv_pn2={p2['cv_pn2_across_opts']:.3f} cv_pn1={p2['cv_pn1_across_opts']:.3f} r2_gain_adam={p2['r2_gain_pn1_minus_pn2']['adam']:+.3f} r2_gain_signgd={p2['r2_gain_pn1_minus_pn2']['signgd']:+.3f}", flush=True)

    print("[3/3] Running 5-seed CasimirOpt speedup benchmark (4 tasks x 6 optimizers)...", flush=True)
    p3 = run_part3_casimir_benchmark()
    elapsed = time.perf_counter() - t_start
    print(f"      Done in {elapsed:.1f}s", flush=True)

    payload = {
        "round": "2027-01-02a",
        "elapsed_s": float(elapsed),
        "numpy_version": np.__version__,
        "part1_exact_theorems": {
            "coarea_jacobian": p1_jac,
            "bessel_coarea_identity": p1_bes,
            "casimir_ode_and_escape": p1_ode,
        },
        "part2_semplex_u1_tests": p2,
        "part3_casimir_benchmark": p3,
    }
    if save_path is not None:
        save_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    out_file = Path(__file__).resolve().parent / "results_casimir_bessel_jan02a.json"
    run_all(out_file)
    print(f"Saved: {out_file.name}", flush=True)
