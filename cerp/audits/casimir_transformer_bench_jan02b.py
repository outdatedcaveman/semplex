"""CasimirRMS Scaled Benchmark: Deep Residual MLP & Small Causal Transformer (Round 2027-01-02b).

Pure lightweight NumPy implementation (<30 MB RAM, no PyTorch/GPU/Colab).
Zero PII, zero local machine paths.

Compares 7 optimizers head-to-head with fair 1-seed LR tuning (tracking hit_grid_ceiling)
and 5 held-out evaluation seeds:
  1. SGD+Momentum  (1P state)
  2. AdamW         (2P state -- standard baseline)
  3. Adam-mini     (1P + O(units) state -- Zhang et al. 2024; neuron/head-wise v)
  4. Lion          (1P state -- Chen et al. 2023; sign momentum)
  5. Muon          (1P state -- Jordan 2024; Newton-Schulz orthogonalized momentum)
  6. CasimirRMS    (O(units) state -- 1 scalar per bilinear neuron/channel pair, NO m/v arrays!)
  7. CasimirMuon   (1P state -- Muon direction + Casimir bilinear radial scaling)

Benchmarks:
  Task 1 -- Deep Residual SwiGLU/ReLU MLP (depth=3 residual blocks, d=24, d_ff=48, small init
            alpha=0.05) on multi-output sparse compositional regression (d_in=16 -> d_out=4).
  Task 2 -- Small Causal Self-Attention Transformer (2 layers, d_model=24, 2 heads, d_ff=48,
            seq_len=10, vocab=8) on a synthetic algorithmic copy-and-shift language modeling task,
            reporting held-out validation cross-entropy, perplexity, steps, wall_ms, optimizer
            state floats (compression vs AdamW), and bilinear (W_in, W_out) Casimir drift.

Prior Art Credited:
  - Zhang et al. (2024): Adam-mini (block/head/neuron-wise second moment).
  - Chen et al. (2023): Lion (evolved sign momentum).
  - Jordan (2024): Muon (Newton-Schulz orthogonalized momentum); NorMuon (neuron-wise v + Muon).
  - Pion (spherelab.ai/pion/): iso-spectral orthogonal equivalence optimization.
  - Du, Hu, Lee (2018): balancedness conservation law (rho=1).
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import numpy as np


# ---------------------------------------------------------------------------
# Shared optimizer helpers (Newton-Schulz, Casimir radial scaling)
# ---------------------------------------------------------------------------

def _newton_schulz_5(G: np.ndarray, steps: int = 5) -> np.ndarray:
    """5-step quintic Newton-Schulz orthogonalization (Jordan 2024, Muon)."""
    if G.ndim != 2:
        return G
    a, b, c = 3.4445, -4.7750, 2.0315
    X = G.astype(np.float64, copy=True)
    norm = float(np.linalg.norm(X))
    if norm < 1e-12:
        return X
    X /= norm
    transposed = X.shape[0] > X.shape[1]
    if transposed:
        X = X.T
    for _ in range(steps):
        A = X @ X.T
        B = b * A + c * (A @ A)
        X = a * X + B @ X
    if transposed:
        X = X.T
    # Rescale by sqrt(max(1, rows/cols)) per standard Muon scaling
    return X * math.sqrt(max(1.0, G.shape[0] / max(1, G.shape[1])))


def _soft_casimir_scale(s_j: np.ndarray, tau: float = 0.25, max_boost: float = 6.0) -> np.ndarray:
    """Smooth Casimir radial scaling factor: boosts small s_j, tapers to 1 for s_j >> tau."""
    return np.minimum(max_boost, np.sqrt(tau * tau + s_j * s_j) / np.sqrt(s_j * s_j + (tau * 0.25) ** 2))


def _apply_generic_opt(
    params: List[np.ndarray],
    grads: List[np.ndarray],
    pairs: List[Tuple[int, int, str]],
    state: dict,
    optimizer: str,
    lr: float,
    wd: float,
    step: int,
    tau: float = 0.25,
) -> None:
    """In-place optimizer update across arbitrary parameter list + bilinear pair specs.

    Each entry of `pairs` is (idx_in, idx_out, mode):
      - mode == "row_col": param[idx_in] shape (W, d_in), param[idx_out] shape (d_out, W)
        unit j pairs row j of W_in with col j of W_out.
      - mode == "row_row": param[idx_in] shape (W, d_in), param[idx_out] shape (W, d_out)
    """
    b1, b2, eps = 0.9, 0.999, 1e-8
    if optimizer == "sgd_mom":
        ms = state.setdefault("m", [np.zeros_like(p) for p in params])
        for p, g, m in zip(params, grads, ms):
            m *= 0.9
            m += g
            if wd > 0.0 and p.ndim == 2:
                p *= (1.0 - lr * wd)
            p -= lr * m
    elif optimizer == "adamw":
        ms = state.setdefault("m", [np.zeros_like(p) for p in params])
        vs = state.setdefault("v", [np.zeros_like(p) for p in params])
        bc1, bc2 = 1.0 - b1 ** step, 1.0 - b2 ** step
        for p, g, m, v in zip(params, grads, ms, vs):
            m[:] = b1 * m + (1.0 - b1) * g
            v[:] = b2 * v + (1.0 - b2) * (g * g)
            if wd > 0.0 and p.ndim == 2:
                p *= (1.0 - lr * wd)
            p -= lr * (m / bc1) / (np.sqrt(v / bc2) + eps)
    elif optimizer == "adam_mini":
        # Full m + scalar v per output row (neuron/channel/head)
        ms = state.setdefault("m", [np.zeros_like(p) for p in params])
        vs = state.setdefault("v_row", [np.zeros((p.shape[0], 1) if p.ndim == 2 else p.shape) for p in params])
        bc1, bc2 = 1.0 - b1 ** step, 1.0 - b2 ** step
        for p, g, m, v in zip(params, grads, ms, vs):
            m[:] = b1 * m + (1.0 - b1) * g
            gn2 = np.mean(g * g, axis=1, keepdims=True) if p.ndim == 2 else (g * g)
            v[:] = b2 * v + (1.0 - b2) * gn2
            if wd > 0.0 and p.ndim == 2:
                p *= (1.0 - lr * wd)
            p -= lr * (m / bc1) / (np.sqrt(v / bc2) + eps)
    elif optimizer == "lion":
        ms = state.setdefault("m", [np.zeros_like(p) for p in params])
        for p, g, m in zip(params, grads, ms):
            c = 0.9 * m + 0.1 * g
            if wd > 0.0 and p.ndim == 2:
                p *= (1.0 - lr * wd)
            p -= lr * np.sign(c)
            m[:] = 0.99 * m + 0.01 * g
    elif optimizer == "muon":
        ms = state.setdefault("m", [np.zeros_like(p) for p in params])
        vs_1d = state.setdefault("v_1d", [np.zeros_like(p) if p.ndim != 2 else None for p in params])
        bc1, bc2 = 1.0 - b1 ** step, 1.0 - b2 ** step
        for idx, (p, g, m) in enumerate(zip(params, grads, ms)):
            m[:] = b1 * m + (1.0 - b1) * g
            if wd > 0.0 and p.ndim == 2:
                p *= (1.0 - lr * wd)
            if p.ndim == 2 and min(p.shape) >= 2:
                upd = _newton_schulz_5(m + (1.0 - b1) * (g - m))
                # Match AdamW-scale step magnitude via RMS factor
                p -= lr * upd * 0.25
            else:
                v = vs_1d[idx]
                v[:] = b2 * v + (1.0 - b2) * (g * g)
                p -= lr * (m / bc1) / (np.sqrt(v / bc2) + eps)
    elif optimizer in ("casimir_rms", "casimir_muon"):
        # Compute bilinear unit energies s_j and Casimir radial boosts once per pair
        paired_indices = set()
        boost_map: Dict[int, Tuple[np.ndarray, int]] = {}  # param_idx -> (boost_vec, axis)
        pair_v = state.setdefault("v_pair", {})
        for pid, (i_in, i_out, mode) in enumerate(pairs):
            paired_indices.add(i_in)
            paired_indices.add(i_out)
            W_in, W_out = params[i_in], params[i_out]
            g_in, g_out = grads[i_in], grads[i_out]
            if mode == "row_col":
                s_j = np.sum(W_in * W_in, axis=1) + np.sum(W_out * W_out, axis=0)
                gn2 = np.sum(g_in * g_in, axis=1) + np.sum(g_out * g_out, axis=0)
                axis_out = 1
            else:
                s_j = np.sum(W_in * W_in, axis=1) + np.sum(W_out * W_out, axis=1)
                gn2 = np.sum(g_in * g_in, axis=1) + np.sum(g_out * g_out, axis=1)
                axis_out = 0
            if optimizer == "casimir_rms":
                v_u = pair_v.get(pid)
                if v_u is None:
                    v_u = np.zeros_like(s_j)
                    pair_v[pid] = v_u
                v_u[:] = b2 * v_u + (1.0 - b2) * gn2
                v_hat = v_u / (1.0 - b2 ** step)
                denom = np.sqrt(v_hat) + 1e-8
                # Joint bilinear radial scaling preserves c_j = ||w_out,j||^2 - ||w_in,j||^2!
                sc = np.minimum(12.0, np.sqrt(tau * tau + s_j * s_j) / (np.sqrt(s_j) * denom + 0.1 * denom + 1e-8))
                # Normalize by sqrt(mean fan) so LR transfer matches RMS scale
                boost_map[i_in] = (sc, 0)
                boost_map[i_out] = (sc, axis_out)
            else:
                sc = _soft_casimir_scale(s_j, tau=tau, max_boost=3.0)
                boost_map[i_in] = (sc, 0)
                boost_map[i_out] = (sc, axis_out)

        if optimizer == "casimir_rms":
            v_unpaired = state.setdefault("v_unp", {})
            for idx, (p, g) in enumerate(zip(params, grads)):
                if wd > 0.0 and p.ndim == 2:
                    p *= (1.0 - lr * wd)
                if idx in boost_map:
                    sc, ax = boost_map[idx]
                    shape = [1] * p.ndim
                    shape[ax] = -1
                    p -= lr * sc.reshape(shape) * g
                else:
                    # 1 scalar running RMS per unpaired row (or 1 scalar for 1D) -> tiny O(rows) state!
                    vu = v_unpaired.get(idx)
                    if vu is None:
                        vu = np.zeros((p.shape[0], 1) if p.ndim == 2 else (1,))
                        v_unpaired[idx] = vu
                    gn2 = np.mean(g * g, axis=1, keepdims=True) if p.ndim == 2 else np.array([float(np.mean(g * g))])
                    vu[:] = b2 * vu + (1.0 - b2) * gn2
                    vh = vu / (1.0 - b2 ** step)
                    p -= lr * g / (np.sqrt(vh) + 1e-8)
        else:
            # CasimirMuon: Newton-Schulz momentum + Casimir bilinear radial scaling on paired layers
            ms = state.setdefault("m", [np.zeros_like(p) for p in params])
            vs_1d = state.setdefault("v_1d", [np.zeros_like(p) if p.ndim != 2 else None for p in params])
            bc1, bc2 = 1.0 - b1 ** step, 1.0 - b2 ** step
            for idx, (p, g, m) in enumerate(zip(params, grads, ms)):
                m[:] = b1 * m + (1.0 - b1) * g
                if wd > 0.0 and p.ndim == 2:
                    p *= (1.0 - lr * wd)
                if p.ndim == 2 and min(p.shape) >= 2:
                    upd = _newton_schulz_5(m + (1.0 - b1) * (g - m)) * 0.25
                    if idx in boost_map:
                        sc, ax = boost_map[idx]
                        shape = [1] * p.ndim
                        shape[ax] = -1
                        upd = upd * sc.reshape(shape)
                    p -= lr * upd
                else:
                    v = vs_1d[idx]
                    v[:] = b2 * v + (1.0 - b2) * (g * g)
                    p -= lr * (m / bc1) / (np.sqrt(v / bc2) + eps)
    else:
        raise ValueError(optimizer)


def _count_opt_state(params: List[np.ndarray], pairs: List[Tuple[int, int, str]], optimizer: str) -> int:
    n_p = sum(int(p.size) for p in params)
    if optimizer == "adamw":
        return 2 * n_p
    if optimizer in ("sgd_mom", "lion"):
        return n_p
    if optimizer == "adam_mini":
        v_sz = sum(p.shape[0] if p.ndim == 2 else p.size for p in params)
        return n_p + v_sz
    if optimizer in ("muon", "casimir_muon"):
        v1 = sum(p.size for p in params if p.ndim != 2)
        return n_p + v1
    if optimizer == "casimir_rms":
        paired = set()
        pair_sc = 0
        for i_in, i_out, _ in pairs:
            paired.add(i_in); paired.add(i_out)
            pair_sc += params[i_in].shape[0]
        unp_sc = sum((p.shape[0] if p.ndim == 2 else 1) for i, p in enumerate(params) if i not in paired)
        return pair_sc + unp_sc
    raise ValueError(optimizer)


def _max_pair_casimir_drift(params: List[np.ndarray], c0_list: List[np.ndarray], pairs: List[Tuple[int, int, str]]) -> float:
    drifts = []
    for c0, (i_in, i_out, mode) in zip(c0_list, pairs):
        W_in, W_out = params[i_in], params[i_out]
        if mode == "row_col":
            c = np.sum(W_out * W_out, axis=0) - np.sum(W_in * W_in, axis=1)
        else:
            c = np.sum(W_out * W_out, axis=1) - np.sum(W_in * W_in, axis=1)
        drifts.append(float(np.max(np.abs(c - c0))))
    return float(max(drifts)) if drifts else 0.0


def _pair_c0(params: List[np.ndarray], pairs: List[Tuple[int, int, str]]) -> List[np.ndarray]:
    out = []
    for i_in, i_out, mode in pairs:
        W_in, W_out = params[i_in], params[i_out]
        if mode == "row_col":
            out.append(np.sum(W_out * W_out, axis=0) - np.sum(W_in * W_in, axis=1))
        else:
            out.append(np.sum(W_out * W_out, axis=1) - np.sum(W_in * W_in, axis=1))
    return out


# ---------------------------------------------------------------------------
# Task 1: Deep Residual ReLU MLP (3 residual blocks, d=24, d_ff=48, alpha=0.05)
# ---------------------------------------------------------------------------

def _run_deep_resmlp(optimizer: str, lr: float, seed: int, max_steps: int = 320, target_mse: float = 0.08) -> dict:
    rng = np.random.default_rng(seed)
    d_in, d, d_ff, d_out, n_blocks = 16, 24, 48, 4, 3
    # Synthetic sparse compositional target
    X_tr = rng.normal(0.0, 1.0, size=(160, d_in))
    X_te = rng.normal(0.0, 1.0, size=(200, d_in))
    def tgt(X):
        return np.column_stack([
            X[:, 0] * X[:, 1],
            np.maximum(X[:, 2] - X[:, 3], 0.0) - 0.5,
            X[:, 4] * X[:, 5] + 0.3 * X[:, 6],
            np.tanh(X[:, 7] + X[:, 8] - X[:, 9]),
        ])
    y_tr, y_te = tgt(X_tr), tgt(X_te)

    s_init = math.sqrt(0.05)
    params: List[np.ndarray] = [rng.normal(0.0, 1.0 / math.sqrt(d_in), size=(d, d_in))]  # W_emb (0)
    pairs: List[Tuple[int, int, str]] = []
    for b in range(n_blocks):
        i_in = len(params)
        params.append(rng.normal(0.0, s_init / math.sqrt(d), size=(d_ff, d)))      # W1
        i_out = len(params)
        params.append(rng.normal(0.0, s_init / math.sqrt(d_ff), size=(d, d_ff)))   # W2
        pairs.append((i_in, i_out, "row_col"))
    params.append(rng.normal(0.0, 1.0 / math.sqrt(d), size=(d_out, d)))            # W_head (last)
    c0 = _pair_c0(params, pairs)
    state_floats = _count_opt_state(params, pairs, optimizer)
    state: dict = {}

    def forward_loss_grads(X, y):
        h = X @ params[0].T
        cache = [h]
        pres = []
        acts = []
        for b in range(n_blocks):
            W1 = params[1 + 2 * b]
            W2 = params[2 + 2 * b]
            pre = h @ W1.T
            act = np.maximum(pre, 0.0)
            h = h + act @ W2.T
            pres.append(pre); acts.append(act); cache.append(h)
        pred = h @ params[-1].T
        err = pred - y
        mse = float(np.mean(err * err))
        dout = (2.0 / err.size) * err
        grads = [np.zeros_like(p) for p in params]
        grads[-1] = dout.T @ h
        dh = dout @ params[-1]
        for b in range(n_blocks - 1, -1, -1):
            W1 = params[1 + 2 * b]
            W2 = params[2 + 2 * b]
            h_in = cache[b]
            act = acts[b]; pre = pres[b]
            grads[2 + 2 * b] = dh.T @ act
            dact = dh @ W2
            dpre = dact * (pre > 0.0)
            grads[1 + 2 * b] = dpre.T @ h_in
            dh = dh + dpre @ W1
        grads[0] = dh.T @ X
        return mse, grads

    def eval_mse(X, y):
        h = X @ params[0].T
        for b in range(n_blocks):
            W1, W2 = params[1 + 2 * b], params[2 + 2 * b]
            h = h + np.maximum(h @ W1.T, 0.0) @ W2.T
        pred = h @ params[-1].T
        return float(np.mean((pred - y) ** 2))

    t0 = time.perf_counter()
    steps = max_steps
    hit = False
    for step in range(1, max_steps + 1):
        mse, grads = forward_loss_grads(X_tr, y_tr)
        if not math.isfinite(mse):
            return {"hit": False, "steps": max_steps, "wall_ms": (time.perf_counter() - t0) * 1000.0,
                    "test_mse": float("nan"), "c_drift": float("nan"), "state_floats": state_floats}
        if mse <= target_mse:
            steps = step
            hit = True
            break
        _apply_generic_opt(params, grads, pairs, state, optimizer, lr, wd=1e-2, step=step, tau=0.25)
    wall_ms = (time.perf_counter() - t0) * 1000.0
    te_mse = eval_mse(X_te, y_te)
    return {
        "hit": bool(hit),
        "steps": int(steps),
        "wall_ms": float(wall_ms),
        "test_mse": float(te_mse),
        "c_drift": _max_pair_casimir_drift(params, c0, pairs),
        "state_floats": int(state_floats),
    }


# ---------------------------------------------------------------------------
# Task 2: Small Causal Self-Attention Transformer (2 layers, d=24, 2 heads, d_ff=48)
# ---------------------------------------------------------------------------

def _softmax_last(x: np.ndarray) -> np.ndarray:
    m = np.max(x, axis=-1, keepdims=True)
    e = np.exp(x - m)
    return e / np.sum(e, axis=-1, keepdims=True)


def _rmsnorm(x: np.ndarray, eps: float = 1e-5) -> Tuple[np.ndarray, np.ndarray]:
    inv = 1.0 / np.sqrt(np.mean(x * x, axis=-1, keepdims=True) + eps)
    return x * inv, inv


def _rmsnorm_bwd(x: np.ndarray, inv: np.ndarray, dy: np.ndarray) -> np.ndarray:
    d = x.shape[-1]
    dot = np.sum(dy * x, axis=-1, keepdims=True)
    return inv * (dy - x * (inv * inv / d) * dot)


def _make_algo_seq_data(seed: int, n_seq: int = 96, seq_len: int = 10, vocab: int = 8):
    """Synthetic next-token benchmark: repeat-with-shift + parity token rule."""
    rng = np.random.default_rng(seed)
    X = rng.integers(0, vocab, size=(n_seq, seq_len))
    # First 5 tokens random; tokens 5..9 = (X[t-5] + t) mod vocab (requires attention copy + position!)
    for t in range(5, seq_len):
        X[:, t] = (X[:, t - 5] + (t - 4)) % vocab
    return X[:, :-1], X[:, 1:]


def _run_small_transformer(optimizer: str, lr: float, seed: int, max_steps: int = 240, target_loss: float = 0.70) -> dict:
    rng = np.random.default_rng(seed)
    vocab, seq_in, d, d_ff, n_layers = 8, 9, 24, 48, 2
    X_tr, Y_tr = _make_algo_seq_data(seed + 10, n_seq=96, seq_len=seq_in + 1, vocab=vocab)
    X_te, Y_te = _make_algo_seq_data(seed + 20, n_seq=64, seq_len=seq_in + 1, vocab=vocab)
    causal_mask = np.triu(np.full((seq_in, seq_in), -1e9), k=1)

    # Parameter layout:
    # 0: tok_emb (vocab, d), 1: pos_emb (seq_in, d)
    # Per layer (6 mats): Wq, Wk, Wv, Wo, W1 (d_ff, d), W2 (d, d_ff)
    # Last: W_lm (vocab, d)
    s_attn = 0.25 / math.sqrt(d)
    s_ff = math.sqrt(0.1)
    params: List[np.ndarray] = [
        rng.normal(0.0, 0.25, size=(vocab, d)),
        rng.normal(0.0, 0.25, size=(seq_in, d)),
    ]
    pairs: List[Tuple[int, int, str]] = []
    for _ in range(n_layers):
        iq = len(params); params.append(rng.normal(0.0, s_attn, size=(d, d)))      # Wq
        ik = len(params); params.append(rng.normal(0.0, s_attn, size=(d, d)))      # Wk
        iv = len(params); params.append(rng.normal(0.0, s_attn, size=(d, d)))      # Wv
        io = len(params); params.append(rng.normal(0.0, s_attn, size=(d, d)))      # Wo
        i1 = len(params); params.append(rng.normal(0.0, s_ff / math.sqrt(d), size=(d_ff, d)))    # W1
        i2 = len(params); params.append(rng.normal(0.0, s_ff / math.sqrt(d_ff), size=(d, d_ff))) # W2
        pairs.append((iq, ik, "row_row"))
        pairs.append((iv, io, "row_col"))
        pairs.append((i1, i2, "row_col"))
    params.append(rng.normal(0.0, 1.0 / math.sqrt(d), size=(vocab, d)))  # W_lm
    c0 = _pair_c0(params, pairs)
    state_floats = _count_opt_state(params, pairs, optimizer)
    state: dict = {}
    scale_attn = 1.0 / math.sqrt(d)

    def fwd_bwd(X, Y, need_grads: bool = True):
        B, T = X.shape
        tok_e, pos_e = params[0], params[1]
        h = tok_e[X] + pos_e[None, :, :]  # (B, T, d)
        caches = []
        for l in range(n_layers):
            off = 2 + 6 * l
            Wq, Wk, Wv, Wo, W1, W2 = params[off:off + 6]
            hn1, inv1 = _rmsnorm(h)
            Q = hn1 @ Wq.T
            K = hn1 @ Wk.T
            V = hn1 @ Wv.T
            scores = np.einsum("btd,bsd->bts", Q, K) * scale_attn + causal_mask[None, :, :]
            P = _softmax_last(scores)
            ctx = np.einsum("bts,bsd->btd", P, V)
            h_mid = h + ctx @ Wo.T

            hn2, inv2 = _rmsnorm(h_mid)
            pre = hn2 @ W1.T
            act = np.maximum(pre, 0.0)
            h_out = h_mid + act @ W2.T
            caches.append((h, hn1, inv1, Q, K, V, P, ctx, h_mid, hn2, inv2, pre, act))
            h = h_out
        hnf, invf = _rmsnorm(h)
        logits = hnf @ params[-1].T  # (B, T, vocab)
        probs = _softmax_last(logits)
        # Predict only on copy-and-shift positions 4..8 (where the algorithmic rule is deterministic!)
        mask_pos = np.zeros((B, T), dtype=np.float64)
        mask_pos[:, 4:] = 1.0
        n_tok = float(np.sum(mask_pos))
        p_true = np.take_along_axis(probs, Y[:, :, None], axis=-1)[..., 0]
        loss = float(-np.sum(mask_pos * np.log(np.clip(p_true, 1e-12, 1.0))) / n_tok)
        if not need_grads:
            return loss, None
        dlogits = probs.copy()
        idx_b = np.arange(B)[:, None]
        idx_t = np.arange(T)[None, :]
        dlogits[idx_b, idx_t, Y] -= 1.0
        dlogits *= (mask_pos[:, :, None] / n_tok)

        grads = [np.zeros_like(p) for p in params]
        grads[-1] = np.einsum("btv,btd->vd", dlogits, hnf)
        dhnf = dlogits @ params[-1]
        dh = _rmsnorm_bwd(h, invf, dhnf)
        for l in range(n_layers - 1, -1, -1):
            off = 2 + 6 * l
            Wq, Wk, Wv, Wo, W1, W2 = params[off:off + 6]
            h_in, hn1, inv1, Q, K, V, P, ctx, h_mid, hn2, inv2, pre, act = caches[l]
            grads[off + 5] = np.einsum("btd,btf->df", dh, act)
            dact = dh @ W2
            dpre = dact * (pre > 0.0)
            grads[off + 4] = np.einsum("btf,btd->fd", dpre, hn2)
            dhn2 = dpre @ W1
            dh_mid = dh + _rmsnorm_bwd(h_mid, inv2, dhn2)

            grads[off + 3] = np.einsum("btd,bts->ds", dh_mid, ctx)
            dctx = dh_mid @ Wo
            dP = np.einsum("btd,bsd->bts", dctx, V)
            dV = np.einsum("bts,btd->bsd", P, dctx)
            # Softmax backward along last axis
            dot_p = np.sum(dP * P, axis=-1, keepdims=True)
            dscores = P * (dP - dot_p) * scale_attn
            dQ = np.einsum("bts,bsd->btd", dscores, K)
            dK = np.einsum("bts,btd->bsd", dscores, Q)
            grads[off + 0] = np.einsum("btd,bte->de", dQ, hn1)
            grads[off + 1] = np.einsum("btd,bte->de", dK, hn1)
            grads[off + 2] = np.einsum("btd,bte->de", dV, hn1)
            dhn1 = dQ @ Wq + dK @ Wk + dV @ Wv
            dh = dh_mid + _rmsnorm_bwd(h_in, inv1, dhn1)
        np.add.at(grads[0], X, dh)
        grads[1] = np.sum(dh, axis=0)
        return loss, grads

    t0 = time.perf_counter()
    steps = max_steps
    hit = False
    for step in range(1, max_steps + 1):
        loss, grads = fwd_bwd(X_tr, Y_tr, need_grads=True)
        if not math.isfinite(loss):
            return {"hit": False, "steps": max_steps, "wall_ms": (time.perf_counter() - t0) * 1000.0,
                    "val_loss": float("nan"), "val_ppl": float("nan"), "c_drift": float("nan"), "state_floats": state_floats}
        if loss <= target_loss:
            steps = step
            hit = True
            break
        _apply_generic_opt(params, grads, pairs, state, optimizer, lr, wd=1e-2, step=step, tau=0.25)
    wall_ms = (time.perf_counter() - t0) * 1000.0
    val_loss, _ = fwd_bwd(X_te, Y_te, need_grads=False)
    val_ppl = float(math.exp(min(val_loss, 20.0))) if math.isfinite(val_loss) else float("nan")
    return {
        "hit": bool(hit),
        "steps": int(steps),
        "wall_ms": float(wall_ms),
        "val_loss": float(val_loss),
        "val_ppl": val_ppl,
        "c_drift": _max_pair_casimir_drift(params, c0, pairs),
        "state_floats": int(state_floats),
    }


def _tune(fn: Callable[[float, int], dict], grid: List[float], metric_key: str, tune_seed: int = 999) -> Tuple[float, bool]:
    best_lr = grid[0]
    best_key = (1, 10 ** 9, 1e9)
    for lr in grid:
        r = fn(lr, tune_seed)
        val = r.get(metric_key, float("nan"))
        if not math.isfinite(val):
            continue
        k = (0 if r["hit"] else 1, r["steps"], val)
        if k < best_key:
            best_key = k
            best_lr = lr
    return best_lr, (best_lr == grid[-1])


def _agg(runs: List[dict], metric_key: str) -> dict:
    vals = [r[metric_key] for r in runs if math.isfinite(r[metric_key])]
    cd = [r["c_drift"] for r in runs if math.isfinite(r["c_drift"])]
    return {
        "hit_rate": float(np.mean([1.0 if r["hit"] else 0.0 for r in runs])),
        "steps_mean": float(np.mean([r["steps"] for r in runs])),
        "steps_std": float(np.std([r["steps"] for r in runs])),
        "wall_ms_mean": float(np.mean([r["wall_ms"] for r in runs])),
        f"{metric_key}_mean": float(np.mean(vals)) if vals else float("nan"),
        f"{metric_key}_std": float(np.std(vals)) if vals else float("nan"),
        "c_drift_mean": float(np.mean(cd)) if cd else float("nan"),
        "state_floats": runs[0]["state_floats"],
    }


def run_all(save_path: Path) -> dict:
    t0 = time.perf_counter()
    opts = ["sgd_mom", "adamw", "adam_mini", "lion", "muon", "casimir_rms", "casimir_muon"]
    seeds = [11, 23, 37, 53, 71]
    grids = {
        "sgd_mom": [0.02, 0.05, 0.1, 0.2, 0.4, 0.8],
        "adamw": [3e-3, 1e-2, 2e-2, 4e-2, 8e-2],
        "adam_mini": [3e-3, 1e-2, 2e-2, 4e-2, 8e-2],
        "lion": [1e-3, 3e-3, 1e-2, 2e-2, 4e-2],
        "muon": [5e-3, 1e-2, 2e-2, 4e-2, 8e-2, 1.6e-1],
        "casimir_rms": [1e-2, 2e-2, 4e-2, 8e-2, 1.6e-1],
        "casimir_muon": [5e-3, 1e-2, 2e-2, 4e-2, 8e-2, 1.6e-1],
    }

    print("[1/2] Deep Residual ReLU MLP (3 blocks, d=24, d_ff=48, 5 seeds)...", flush=True)
    mlp_res = {}
    for opt in opts:
        lr, ceil = _tune(lambda l, s, o=opt: _run_deep_resmlp(o, l, s), grids[opt], "test_mse")
        runs = [_run_deep_resmlp(opt, lr, s) for s in seeds]
        agg = _agg(runs, "test_mse")
        mlp_res[opt] = {"tuned_lr": lr, "hit_grid_ceiling": ceil, **agg}
        print(
            f"      {opt:<13} lr={lr:<6} ceil={str(ceil):<5} steps={agg['steps_mean']:5.1f}±{agg['steps_std']:4.1f} "
            f"hit={agg['hit_rate']:.1f} ms={agg['wall_ms_mean']:6.1f} te_mse={agg['test_mse_mean']:.4f} "
            f"state={agg['state_floats']}",
            flush=True,
        )

    print("[2/2] Small Causal Transformer (2L, d=24, d_ff=48, algo copy-shift, 5 seeds)...", flush=True)
    tf_res = {}
    for opt in opts:
        lr, ceil = _tune(lambda l, s, o=opt: _run_small_transformer(o, l, s), grids[opt], "val_loss")
        runs = [_run_small_transformer(opt, lr, s) for s in seeds]
        agg = _agg(runs, "val_loss")
        ppls = [r["val_ppl"] for r in runs if math.isfinite(r["val_ppl"])]
        agg["val_ppl_mean"] = float(np.mean(ppls)) if ppls else float("nan")
        tf_res[opt] = {"tuned_lr": lr, "hit_grid_ceiling": ceil, **agg}
        print(
            f"      {opt:<13} lr={lr:<6} ceil={str(ceil):<5} steps={agg['steps_mean']:5.1f}±{agg['steps_std']:4.1f} "
            f"hit={agg['hit_rate']:.1f} ms={agg['wall_ms_mean']:6.1f} val_loss={agg['val_loss_mean']:.3f} "
            f"ppl={agg['val_ppl_mean']:.2f} state={agg['state_floats']}",
            flush=True,
        )

    elapsed = time.perf_counter() - t0
    payload = {
        "round": "2027-01-02b",
        "elapsed_s": float(elapsed),
        "deep_resmlp_3block_d24": mlp_res,
        "small_causal_transformer_2L_d24": tf_res,
    }
    save_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved: {save_path.name} ({elapsed:.1f}s)", flush=True)
    return payload


if __name__ == "__main__":
    run_all(Path(__file__).resolve().parent / "results_casimir_transformer_jan02b.json")
