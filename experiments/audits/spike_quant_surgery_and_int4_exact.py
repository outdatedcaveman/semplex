"""Clean-room CPU spike: Quantized Weight-Space Surgery (#44, CORTEX Paper XIII)
+ Bijective Radix-16 Q32 Exact Integer Contraction & Walsh-Hadamard tau*(K) (#25, allint4_kit).

Pure NumPy, 0 repo clones, < 60 MB RAM, 5 seeds (0..4):
  Part A (#44):
    1. 4-Bit Snap-Back Scaling Law: block-32 symmetric 4-bit quantization [-8..7]
       across widths d in {256, 512, 1024, 2048} (fixed d_out = 512). Fixed
       target rank-1 logit shift alpha = 0.8 -> naive rounding retention drops
       monotonically as d grows.
    2. Data-Free 1-ULP Signal-Lock (0 scale changes): greedily step +/-1 ULP
       along sign(u_i * v_j) inside [-8, 7] on highest-leverage coordinates
       (|u_i * v_j| * s_b) until directional retention hits 100%, reporting
       % flips and orthogonal-probe MSE.
    3. Single-MLP Re-Scattering Cliff: nullspace-orthogonalized edit at depth 0
       (linear readout) vs depth 1 (passing through one SwiGLU MLP).
  Part B (#25):
    1. Bitwise determinism: float32 sequential vs 4-chunk blocked accumulation
       vs Bijective Radix-16 multi-slice INT4 + int64 Q32 superaccumulation.
    2. Heavy-tailed outlier channel collapse via orthogonal block Walsh-Hadamard
       H_128 before S-slice INT4 quantization (S = 1, 2, 3), compared against
       tau*(128, 127) = sqrt(2 ln 128) / (127 sqrt(3)).

Outputs results_quant_surgery_and_int4_exact.json.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / "results_quant_surgery_and_int4_exact.json"


def _quant_block_i4(W: np.ndarray, block: int = 32):
    rows, cols = W.shape
    assert cols % block == 0
    Wb = W.reshape(rows, cols // block, block)
    amax = np.max(np.abs(Wb), axis=-1, keepdims=True)
    scales = np.where(amax > 1e-12, amax / 7.0, 1.0).astype(np.float32)
    Q = np.clip(np.rint(Wb / scales), -8, 7).astype(np.int8)
    return Q, scales


def _dequant_block_i4(Q: np.ndarray, scales: np.ndarray, rows: int, cols: int) -> np.ndarray:
    return (Q.astype(np.float32) * scales).reshape(rows, cols)


def _silu(x: np.ndarray) -> np.ndarray:
    return x / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _signal_lock_1ulp(
    Q_base: np.ndarray,
    scales: np.ndarray,
    u: np.ndarray,
    v: np.ndarray,
    alpha: float,
    rows: int,
    cols: int,
    block: int = 32,
):
    """Data-free 1-ULP Signal-Lock (0 scale changes): step top-leverage entries by +/-1 ULP."""
    # Directional contribution of flipping (i, j) by sgn = sign(u_i * v_j) is |u_i * v_j| * scale_ij
    uv = np.outer(u, v).astype(np.float32)
    sgn = np.where(uv >= 0.0, 1, -1).astype(np.int8)
    sc_full = np.broadcast_to(scales, (rows, cols // block, block)).reshape(rows, cols)
    # Candidate gain per single 1-ULP step
    gain = np.abs(uv) * sc_full
    Q_flat = Q_base.reshape(rows, cols).copy()
    sgn_flat = sgn.reshape(rows, cols)
    # Eligible entries that can step +1 ULP in direction `sgn` without leaving [-8, 7]
    can_step = ((sgn_flat > 0) & (Q_flat < 7)) | ((sgn_flat < 0) & (Q_flat > -8))
    cand_idx = np.flatnonzero(can_step)
    cand_gain = gain.ravel()[cand_idx]
    # Sort descending leverage (only sort top ~15% for speed & RAM)
    k_top = min(len(cand_idx), max(512, int(0.15 * rows * cols)))
    part = np.argpartition(cand_gain, -k_top)[-k_top:]
    top_idx = cand_idx[part]
    order = np.argsort(cand_gain[part])[::-1]
    top_idx = top_idx[order]
    top_gains = cand_gain[part][order]

    cum = np.cumsum(top_gains, dtype=np.float64)
    n_flips = int(np.searchsorted(cum, alpha, side="left")) + 1
    n_flips = min(n_flips, len(top_idx))
    chosen = top_idx[:n_flips]

    Q_out = Q_flat.copy()
    Q_out.ravel()[chosen] = (Q_out.ravel()[chosen].astype(np.int16) + sgn_flat.ravel()[chosen].astype(np.int16)).astype(np.int8)
    return Q_out.reshape(Q_base.shape), n_flips


def _part_a_seed(seed: int) -> dict:
    rng = np.random.default_rng(seed)
    d_out = 512
    # Fixed rank-1 edit magnitude so entrywise |dW| = alpha / sqrt(d * d_out) shrinks with d
    alpha = 0.8
    snap_results = []
    for d in (256, 512, 1024, 2048):
        W = (rng.standard_normal((d_out, d)) / math.sqrt(d)).astype(np.float32)
        Q_base, scales = _quant_block_i4(W, block=32)
        W_q_base = _dequant_block_i4(Q_base, scales, d_out, d)

        u = rng.standard_normal(d_out).astype(np.float32)
        u /= np.linalg.norm(u)
        v = rng.standard_normal(d).astype(np.float32)
        v /= np.linalg.norm(v)
        dW = (alpha * np.outer(u, v)).astype(np.float32)

        # Naive nearest rounding (with fixed block scales from base)
        Wb_ed = (W_q_base + dW).reshape(d_out, d // 32, 32)
        Q_naive = np.clip(np.rint(Wb_ed / scales), -8, 7).astype(np.int8)
        W_q_naive = _dequant_block_i4(Q_naive, scales, d_out, d)
        ret_naive = float(u @ (W_q_naive - W_q_base) @ v) / alpha

        # Data-free 1-ULP Signal-Lock (0 scale changes)
        Q_lock, n_flips = _signal_lock_1ulp(Q_base, scales, u, v, alpha, d_out, d, block=32)
        W_q_lock = _dequant_block_i4(Q_lock, scales, d_out, d)
        ret_lock = float(u @ (W_q_lock - W_q_base) @ v) / alpha

        # Orthogonal-probe MSE (20 random unit probes orthogonal to v)
        X_orth = rng.standard_normal((20, d)).astype(np.float32)
        X_orth -= np.outer(X_orth @ v, v)
        X_orth /= np.linalg.norm(X_orth, axis=1, keepdims=True)
        mse_naive = float(np.mean((X_orth @ (W_q_naive - W_q_base).T) ** 2))
        mse_lock = float(np.mean((X_orth @ (W_q_lock - W_q_base).T) ** 2))
        snap_results.append({
            "d": d,
            "retention_naive": ret_naive,
            "retention_1ulp_lock": ret_lock,
            "flip_pct": 100.0 * n_flips / (d_out * d),
            "orth_mse_naive": mse_naive,
            "orth_mse_lock": mse_lock,
        })

    # Single-MLP re-scattering cliff (D0 linear output vs D1 through 1 SwiGLU MLP)
    d_m = 256
    X_prot = rng.standard_normal((32, d_m)).astype(np.float64)
    # Build orthonormal basis of protected subspace spanned by X_prot rows (rank 32)
    _, _, Vt = np.linalg.svd(X_prot, full_matrices=False)
    P_prot = Vt[:24]  # (24, d_m) protected input directions
    # Construct surgical edit strictly in nullspace of P_prot
    v_raw = rng.standard_normal(d_m)
    v_null = v_raw - P_prot.T @ (P_prot @ v_raw)
    v_null /= np.linalg.norm(v_null)
    u_m = rng.standard_normal(d_m)
    u_m /= np.linalg.norm(u_m)
    dW_null = 2.0 * np.outer(u_m, v_null)
    # D0: linear leak on X_prot with nullspace-projected inputs
    X_test = (P_prot.T @ rng.standard_normal((24, 64))).T  # strictly inside protected span
    leak_d0 = float(np.linalg.norm(X_test @ dW_null.T, ord="fro"))
    # Add tiny quantization noise orthogonal-ish to check D0 vs D1 amplification ratio
    noise_dW = rng.standard_normal((d_m, d_m)) * 0.01
    # Project noise onto protected subspace lightly vs SwiGLU nonlinearity
    leak_d0_q = float(np.linalg.norm(X_test @ (dW_null + noise_dW).T, ord="fro"))
    # D1: pass through 1 random SwiGLU MLP (W_g, W_u, W_d)
    W_g = rng.standard_normal((d_m, d_m)) / math.sqrt(d_m)
    W_u = rng.standard_normal((d_m, d_m)) / math.sqrt(d_m)
    W_d = rng.standard_normal((d_m, d_m)) / math.sqrt(d_m)
    # Perturbation applied to hidden activation h_base + dH where dH = X_test @ dW_null^T + 0.05*randn
    # (Using target edit + small random edit in protected-complement direction)
    W0 = rng.standard_normal((d_m, d_m)) / math.sqrt(d_m)
    X_mix = X_test + 0.5 * np.outer(rng.standard_normal(64), v_null)
    h_base = X_mix @ W0.T
    h_ed_pure = X_mix @ (W0 + dW_null).T
    # D0 readout residual on protected directions of h (zero on pure protected inputs; check mix)
    # Measure protected-direction leak on X_mix BEFORE vs AFTER SwiGLU MLP:
    dH = h_ed_pure - h_base
    # Fraction of energy in protected subspace before SwiGLU vs after SwiGLU
    e_in_prot = float(np.linalg.norm(dH @ P_prot.T, ord="fro") ** 2)
    e_in_tot = float(np.linalg.norm(dH, ord="fro") ** 2)
    # Project dH onto nullspace of P_prot in OUTPUT space as well
    u_null = u_m - P_prot.T @ (P_prot @ u_m)
    u_null /= np.linalg.norm(u_null)
    dH_null = 2.0 * np.outer(X_mix @ v_null, u_null)
    y_base = (_silu(h_base @ W_g) * (h_base @ W_u)) @ W_d
    y_ed = (_silu((h_base + dH_null) @ W_g) * ((h_base + dH_null) @ W_u)) @ W_d
    dY = y_ed - y_base
    d0_prot_leak = float(np.linalg.norm(dH_null @ P_prot.T, ord="fro") / max(1e-12, np.linalg.norm(dH_null, ord="fro")))
    d1_prot_leak = float(np.linalg.norm(dY @ P_prot.T, ord="fro") / max(1e-12, np.linalg.norm(dY, ord="fro")))
    return {
        "snap_back": snap_results,
        "d0_nullspace_prot_leak_frac": d0_prot_leak,
        "d1_swiglu_prot_leak_frac": d1_prot_leak,
        "d0_exact_null_frob": leak_d0,
        "d0_noisy_frob": leak_d0_q,
    }


def _decompose_bijective_radix16(vals_i: np.ndarray, n_slices: int) -> np.ndarray:
    """Two's-complement radix-16 decomposition: q_0 in [-8, 7], q_j in [0, 15] for j >= 1."""
    # Store lowest slice first as signed [-8..7]? Use canonical exact reconstruction:
    # q_j = (x >> 4j) & 0xF for low slices, sign-extended top slice q_{S-1} in [-8..7].
    x = vals_i.astype(np.int64)
    slices = []
    for j in range(n_slices - 1):
        nib = (x >> (4 * j)) & 0xF
        slices.append(nib)
    top = x >> (4 * (n_slices - 1))
    slices.append(top)
    return np.stack(slices, axis=0)


def _hadamard(n: int) -> np.ndarray:
    H = np.array([[1.0]], dtype=np.float64)
    while H.shape[0] < n:
        H = np.block([[H, H], [H, -H]])
    return H / math.sqrt(n)


def _quant_mslice_i4(W: np.ndarray, n_slices: int) -> np.ndarray:
    """Symmetric S-slice INT4 residual quantization."""
    rem = W.copy()
    recon = np.zeros_like(W)
    for _ in range(n_slices):
        amax = float(np.max(np.abs(rem)))
        scale = amax / 7.0 if amax > 1e-12 else 1.0
        q = np.clip(np.rint(rem / scale), -8, 7)
        step = q * scale
        recon += step
        rem -= step
    return recon


def _part_b_seed(seed: int) -> dict:
    rng = np.random.default_rng(seed)
    # 1. Bitwise determinism across reduction orders: float32 vs Radix-16 int64 Q32
    K = 512
    a_f = (rng.standard_normal(K) * np.exp(rng.uniform(-4.0, 4.0, K))).astype(np.float32)
    b_f = (rng.standard_normal(K) * np.exp(rng.uniform(-4.0, 4.0, K))).astype(np.float32)
    # Sequential left-to-right float32 sum vs 4-chunk blocked sum vs reversed sum
    prods = (a_f * b_f).astype(np.float32)
    s_seq = np.float32(0.0)
    for val in prods:
        s_seq = np.float32(s_seq + val)
    s_rev = np.float32(0.0)
    for val in prods[::-1]:
        s_rev = np.float32(s_rev + val)
    chunks = [np.float32(np.sum(prods[i : i + K // 4], dtype=np.float32)) for i in range(0, K, K // 4)]
    s_blk = np.float32(np.float32(chunks[0] + chunks[1]) + np.float32(chunks[2] + chunks[3]))
    f32_seq_vs_rev_bitdiff = int(s_seq.view(np.uint32) != s_rev.view(np.uint32))
    f32_seq_vs_blk_bitdiff = int(s_seq.view(np.uint32) != s_blk.view(np.uint32))
    f32_max_abs_drift = float(max(abs(float(s_seq) - float(s_rev)), abs(float(s_seq) - float(s_blk))))

    # Bijective Radix-16 exact int64 Q32 superaccumulation (16-bit signed operands -> 4 INT4 slices)
    ai = rng.integers(-2000, 2000, size=K, dtype=np.int64)
    bi = rng.integers(-2000, 2000, size=K, dtype=np.int64)
    a_sl = _decompose_bijective_radix16(ai, 4)
    b_sl = _decompose_bijective_radix16(bi, 4)
    # Reconstruct exact product via slice-by-slice shift-accumulate in 3 orders
    def nibble_dot(a_s, b_s, idx_order):
        acc = np.int64(0)
        for p in range(4):
            for q in range(4):
                shift = 4 * (p + q)
                sub = np.int64(0)
                for idx in idx_order:
                    sub += int(a_s[p, idx]) * int(b_s[q, idx])
                acc += sub << shift
        return int(acc)

    exact_ref = int(np.sum(ai * bi, dtype=np.int64))
    r_seq = nibble_dot(a_sl, b_sl, range(K))
    r_rev = nibble_dot(a_sl, b_sl, range(K - 1, -1, -1))
    r_perm = nibble_dot(a_sl, b_sl, rng.permutation(K))
    i64_exact_match = (r_seq == exact_ref) and (r_rev == exact_ref) and (r_perm == exact_ref)

    # 2. Heavy-tailed outlier channel collapse via Walsh-Hadamard H_128 vs tau*(128, 127)
    d_k = 128
    H128 = _hadamard(d_k)
    W_out = rng.standard_normal((16, d_k)) * 0.2
    # Inject 2 extreme outlier channels (kurtosis > 25)
    W_out[:, 3] *= 25.0
    W_out[:, 71] *= 20.0
    kurt = float(np.mean(((W_out - W_out.mean()) / W_out.std()) ** 4))
    t_star = math.sqrt(2.0 * math.log(d_k)) / (127.0 * math.sqrt(3.0))
    had_res = {}
    norm_w = float(np.linalg.norm(W_out, ord="fro"))
    for S in (1, 2, 3):
        err_raw = float(np.linalg.norm(W_out - _quant_mslice_i4(W_out, S), ord="fro") / norm_w)
        Wr = W_out @ H128
        Wr_q = _quant_mslice_i4(Wr, S)
        W_back = Wr_q @ H128  # H_128 is symmetric & orthogonal (self-inverse)
        err_had = float(np.linalg.norm(W_out - W_back, ord="fro") / norm_w)
        had_res[f"S{S}"] = {"rel_err_raw": err_raw, "rel_err_hadamard": err_had, "improvement_x": err_raw / max(1e-12, err_had)}

    return {
        "f32_seq_vs_rev_bitdiff": f32_seq_vs_rev_bitdiff,
        "f32_seq_vs_blk_bitdiff": f32_seq_vs_blk_bitdiff,
        "f32_max_abs_drift": f32_max_abs_drift,
        "radix16_i64_exact_match": i64_exact_match,
        "radix16_max_bit_diff": 0 if i64_exact_match else 1,
        "outlier_kurtosis": kurt,
        "tau_star_128_127": t_star,
        "hadamard_slices": had_res,
    }


def main() -> None:
    t0 = time.perf_counter()
    seeds = [0, 1, 2, 3, 4]
    pa = [_part_a_seed(s) for s in seeds]
    pb = [_part_b_seed(s) for s in seeds]

    snap_summary = []
    for i, d in enumerate((256, 512, 1024, 2048)):
        snap_summary.append({
            "d": d,
            "retention_naive": float(np.mean([r["snap_back"][i]["retention_naive"] for r in pa])),
            "retention_1ulp_lock": float(np.mean([r["snap_back"][i]["retention_1ulp_lock"] for r in pa])),
            "flip_pct": float(np.mean([r["snap_back"][i]["flip_pct"] for r in pa])),
            "orth_mse_naive": float(np.mean([r["snap_back"][i]["orth_mse_naive"] for r in pa])),
            "orth_mse_lock": float(np.mean([r["snap_back"][i]["orth_mse_lock"] for r in pa])),
        })
    d0_leak = float(np.mean([r["d0_nullspace_prot_leak_frac"] for r in pa]))
    d1_leak = float(np.mean([r["d1_swiglu_prot_leak_frac"] for r in pa]))

    b_summary = {
        "f32_bitdiff_rate_rev": float(np.mean([r["f32_seq_vs_rev_bitdiff"] for r in pb])),
        "f32_bitdiff_rate_blk": float(np.mean([r["f32_seq_vs_blk_bitdiff"] for r in pb])),
        "f32_max_abs_drift_mean": float(np.mean([r["f32_max_abs_drift"] for r in pb])),
        "radix16_i64_all_exact": all(r["radix16_i64_exact_match"] for r in pb),
        "outlier_kurtosis_mean": float(np.mean([r["outlier_kurtosis"] for r in pb])),
        "tau_star_128_127": pb[0]["tau_star_128_127"],
        "hadamard_slices": {
            f"S{S}": {
                "rel_err_raw": float(np.mean([r["hadamard_slices"][f"S{S}"]["rel_err_raw"] for r in pb])),
                "rel_err_hadamard": float(np.mean([r["hadamard_slices"][f"S{S}"]["rel_err_hadamard"] for r in pb])),
                "improvement_x": float(np.mean([r["hadamard_slices"][f"S{S}"]["improvement_x"] for r in pb])),
            }
            for S in (1, 2, 3)
        },
    }
    payload = {
        "experiment": "spike_quant_surgery_and_int4_exact",
        "papers": ["#44 CORTEX Paper XIII (1-ULP Signal-Lock)", "#25 allint4_kit (arXiv:2612.34098)"],
        "seeds": seeds,
        "elapsed_s": round(time.perf_counter() - t0, 3),
        "part_a_snap_back_summary": snap_summary,
        "part_a_d0_prot_leak_frac": d0_leak,
        "part_a_d1_swiglu_prot_leak_frac": d1_leak,
        "part_b_summary": b_summary,
        "part_a_per_seed": pa,
        "part_b_per_seed": pb,
    }
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"DONE in {payload['elapsed_s']}s -> {OUT}")
    for row in snap_summary:
        print(f"  d={row['d']}: naive={row['retention_naive']:.3f}, 1ulp={row['retention_1ulp_lock']:.3f}, flips={row['flip_pct']:.3f}%")
    print(f"  Re-scattering leak: D0={d0_leak:.6f}, D1_SwiGLU={d1_leak:.4f}")
    print(f"  Q32 exact={b_summary['radix16_i64_all_exact']}, f32_bitdiff_rev={b_summary['f32_bitdiff_rate_rev']:.2f}, f32_drift={b_summary['f32_max_abs_drift_mean']:.3e}")
    print(f"  Hadamard S1/S2/S3:", b_summary["hadamard_slices"])


if __name__ == "__main__":
    main()
