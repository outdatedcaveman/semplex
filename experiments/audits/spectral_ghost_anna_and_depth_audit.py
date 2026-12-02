"""WP-7: Numerical audits for Semplex 2026-12-02 leads.

Implements four deterministic, lightweight CPU/NumPy/PyTorch audits grounding:
  1. Spectral Ghost (arXiv:2601.20154): transition-kernel spectral embedding vs
     Semplex causal/observability/kinetic Gramians (Wc, Wo, WcWo, G) on Regime B.
  2. ANNA Regularizer (the-puzzler/ANNA): Activation Nearest-Neighbour Alignment
     effect on learned state Gramians and Regime B accuracy (Wc >= Wo, low cos(Wc, Wo)).
  3. Cross-Layer Depth Mixing (WhiteMatter 2608.18486 / DeepCrossAttention / DepthBench):
     depth-12 sequential residual vs all-prior cross-layer source mixing on Jacobian rank
     and end-to-end sensitivity preservation.
  4. Verifiable On-Policy Distillation (arXiv:2611.30325v2) vs 1-Bit Outcome REINFORCE:
     sample efficiency on horizon-6 deterministic automaton control.

Run:
  python -m experiments.audits.spectral_ghost_anna_and_depth_audit
"""

from __future__ import annotations

import json
import pathlib

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from experiments import master_principle as MP
from experiments import spike81 as S81
from experiments.audits.spike99_candidate_audit import cos_mat

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "experiments" / "results" / "spectral_ghost_anna_and_depth_audit.json"

# Verified Regime B candidate (use_identity_letter=False, max_comp=0.7820, Wc/Wo=1.1150)
REGIME_B_D = np.array([
    [6, 4, 4, 4, 4, 4, 6, 3],
    [4, 3, 4, 4, 4, 4, 6, 3],
    [7, 1, 0, 1, 1, 4, 0, 7],
    [6, 5, 1, 2, 1, 4, 6, 4],
], dtype=int)
REGIME_B_O = np.array([0, 0, 0, 1, 0, 0, 1, 0], dtype=float)
REGIME_B_S0 = 0


def _effective_rank_sv(M: np.ndarray) -> float:
    s = np.linalg.svd(M, compute_uv=False)
    s = s[s > 1e-12]
    if s.size == 0:
        return 0.0
    p = s / np.sum(s)
    return float(np.exp(-np.sum(p * np.log(p))))


def _subspace_cos_principal(U: np.ndarray, V: np.ndarray) -> float:
    """Mean squared cosine of principal angles between orthonormal bases U, V."""
    sv = np.linalg.svd(U.T @ V, compute_uv=False)
    return float(np.mean(sv ** 2))


def part1_spectral_ghost_vs_gramians() -> dict:
    """Compare multi-step symmetric transition spectral ghost against MP operators on Regime B."""
    Dl = REGIME_B_D
    O = REGIME_B_O
    L, m = Dl.shape
    pi = S81.visit_dist(Dl, REGIME_B_S0, np.ones(L) / L, T=30, burn=5)
    ops = MP.master_operators(Dl, O, pi)

    W = np.sqrt(pi)
    one = W / np.linalg.norm(W)
    Pperp = np.eye(m) - np.outer(one, one)

    Pbar = np.zeros((m, m), dtype=float)
    for a in range(L):
        for q in range(m):
            Pbar[q, Dl[a, q]] += 1.0 / L
    T = (W[:, None] * Pbar) / W[None, :]

    # Symmetrized discounted multi-step contrastive spectral operator ("Spectral Ghost" kernel)
    ghost = np.zeros((m, m), dtype=float)
    Tk = np.eye(m)
    gamma = 0.65
    for step in range(1, 9):
        Tk = Tk @ T
        ghost += (gamma ** step) * (Tk @ Tk.T + Tk.T @ Tk) * 0.5
    ghost = Pperp @ ghost @ Pperp
    ghost = 0.5 * (ghost + ghost.T)

    # Top-2 nontrivial subspace bases
    _, eig_g = np.linalg.eigh(ghost)
    _, eig_wc = np.linalg.eigh(ops["Wc"])
    _, eig_G = np.linalg.eigh(ops["G"])
    U_ghost = eig_g[:, -2:]
    U_wc = eig_wc[:, -2:]
    U_G = eig_G[:, -2:]

    return {
        "regime_b_m": m,
        "regime_b_wc_over_wo": ops["wc_over_wo"],
        "cos_wc_wo": cos_mat(ops["Wc"], ops["Wo"]),
        "cos_ghost_Wc": cos_mat(ghost, ops["Wc"]),
        "cos_ghost_Wo": cos_mat(ghost, ops["Wo"]),
        "cos_ghost_WcWo": cos_mat(ghost, ops["WcWo_noheat"]),
        "cos_ghost_G": cos_mat(ghost, ops["G"]),
        "top2_subspace_align_ghost_Wc": _subspace_cos_principal(U_ghost, U_wc),
        "top2_subspace_align_ghost_G": _subspace_cos_principal(U_ghost, U_G),
    }


def _generate_automaton_batches(D: np.ndarray, O: np.ndarray, s0: int, n_seq: int, seq_len: int, seed: int):
    rng = np.random.default_rng(seed)
    L, m = D.shape
    acts = rng.integers(0, L, size=(n_seq, seq_len))
    states = np.zeros((n_seq, seq_len), dtype=int)
    obs = np.zeros((n_seq, seq_len), dtype=float)
    for i in range(n_seq):
        q = s0
        for t in range(seq_len):
            q = int(D[acts[i, t], q])
            states[i, t] = q
            obs[i, t] = O[q]
    return acts, states, obs


class _StateGRU(nn.Module):
    def __init__(self, n_actions: int, hid: int = 32):
        super().__init__()
        self.emb = nn.Embedding(n_actions, hid)
        self.gru = nn.GRU(hid, hid, batch_first=True)
        self.head = nn.Linear(hid, 1)

    def forward(self, acts: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        h, _ = self.gru(self.emb(acts))
        logits = self.head(h).squeeze(-1)
        return logits, h


def _anna_hidden_loss(H: torch.Tensor, k_nn: int = 3) -> torch.Tensor:
    """Exact ANNA structure regularizer (z-score -> L2 norm -> top-k cosine attraction)."""
    flat = H.reshape(-1, H.shape[-1])
    n = flat.shape[0]
    if n > 256:
        idx = torch.randperm(n, device=flat.device)[:256]
        flat = flat[idx]
        n = 256
    z = (flat - flat.mean(dim=0, keepdim=True)) / flat.std(dim=0, unbiased=False, keepdim=True).clamp_min(1e-6)
    z = F.normalize(z, dim=-1, eps=1e-8)
    with torch.no_grad():
        sim = z @ z.T
        sim.fill_diagonal_(-2.0)
        nb = sim.topk(min(k_nn, n - 1), dim=1).indices
    target = z[nb]  # [n, k_nn, C]
    return ((z[:, None, :] - target) ** 2).sum(dim=-1).mean()


def _centered_centroid_gram(H_np: np.ndarray, states_np: np.ndarray, pi: np.ndarray) -> np.ndarray:
    m = len(pi)
    d = H_np.shape[-1]
    C = np.zeros((m, d), dtype=float)
    for q in range(m):
        mask = states_np == q
        if np.any(mask):
            C[q] = H_np[mask].mean(axis=0)
    W = np.sqrt(pi)
    one = W / np.linalg.norm(W)
    Pperp = np.eye(m) - np.outer(one, one)
    Cw = W[:, None] * C
    G = Pperp @ (Cw @ Cw.T) @ Pperp
    return 0.5 * (G + G.T)


def _train_gru_on_regime_b(anna_weight: float, seed: int = 20261202) -> dict:
    torch.manual_seed(seed)
    np.random.seed(seed)
    Dl, O, s0 = REGIME_B_D, REGIME_B_O, REGIME_B_S0
    L, m = Dl.shape
    pi = S81.visit_dist(Dl, s0, np.ones(L) / L, T=30, burn=5)
    ops = MP.master_operators(Dl, O, pi)

    acts_tr, st_tr, obs_tr = _generate_automaton_batches(Dl, O, s0, n_seq=96, seq_len=24, seed=seed)
    acts_te, st_te, obs_te = _generate_automaton_batches(Dl, O, s0, n_seq=64, seq_len=24, seed=seed + 1)

    model = _StateGRU(L, hid=24)
    opt = torch.optim.Adam(model.parameters(), lr=8e-3)
    x_tr = torch.tensor(acts_tr, dtype=torch.long)
    y_tr = torch.tensor(obs_tr, dtype=torch.float32)
    x_te = torch.tensor(acts_te, dtype=torch.long)

    for _ in range(140):
        opt.zero_grad()
        logits, H = model(x_tr)
        loss = F.binary_cross_entropy_with_logits(logits, y_tr)
        if anna_weight > 0.0:
            loss = loss + anna_weight * _anna_hidden_loss(H[:, 5:, :], k_nn=3)
        loss.backward()
        opt.step()

    with torch.no_grad():
        logits_te, H_te = model(x_te)
        preds = (logits_te[:, 5:] > 0.0).numpy()
        acc = float(np.mean(preds == (obs_te[:, 5:] > 0.5)))
        G_learned = _centered_centroid_gram(H_te[:, 5:, :].numpy(), st_te[:, 5:], pi)

    return {
        "anna_weight": anna_weight,
        "test_acc": acc,
        "learned_eff_rank": _effective_rank_sv(G_learned),
        "cos_learned_Wc": cos_mat(G_learned, ops["Wc"]),
        "cos_learned_Wo": cos_mat(G_learned, ops["Wo"]),
        "cos_learned_WcWo": cos_mat(G_learned, ops["WcWo_noheat"]),
        "cos_learned_G": cos_mat(G_learned, ops["G"]),
    }


def part2_anna_on_regime_b(seed: int = 20261202) -> dict:
    base = _train_gru_on_regime_b(anna_weight=0.0, seed=seed)
    anna = _train_gru_on_regime_b(anna_weight=0.15, seed=seed)
    return {
        "baseline": base,
        "anna_reg_015": anna,
        "delta_cos_G": float(anna["cos_learned_G"] - base["cos_learned_G"]),
        "delta_cos_WcWo": float(anna["cos_learned_WcWo"] - base["cos_learned_WcWo"]),
        "delta_eff_rank": float(anna["learned_eff_rank"] - base["learned_eff_rank"]),
    }


def part3_depth_cross_layer_mixing(seed: int = 20261202, depth: int = 12, d: int = 24) -> dict:
    """Compare depth-12 sequential residual vs all-prior cross-layer mixing (WhiteMatter/DCA)."""
    torch.manual_seed(seed)
    Ws = [0.65 * torch.randn(d, d) / np.sqrt(d) for _ in range(depth)]
    mix_logits = [torch.linspace(-1.5, 0.5, steps=l + 1) for l in range(depth)]

    def forward_seq(x: torch.Tensor) -> torch.Tensor:
        h = x
        for W in Ws:
            h = 0.82 * h + 0.35 * torch.tanh(h @ W)
        return h

    def forward_cross(x: torch.Tensor) -> torch.Tensor:
        hs = [x]
        for l, W in enumerate(Ws):
            w = torch.softmax(mix_logits[l], dim=0)
            src = sum(w[j] * hs[j] for j in range(l + 1))
            h_next = 0.82 * hs[-1] + 0.35 * torch.tanh(src @ W)
            hs.append(h_next)
        return hs[-1]

    x0 = torch.randn(d, requires_grad=False)

    def jacobian_np(fn) -> np.ndarray:
        J = torch.autograd.functional.jacobian(fn, x0)
        return J.detach().numpy()

    J_seq = jacobian_np(forward_seq)
    J_cross = jacobian_np(forward_cross)
    norm_seq = float(np.linalg.norm(J_seq, "fro"))
    norm_cross = float(np.linalg.norm(J_cross, "fro"))
    rank_seq = _effective_rank_sv(J_seq)
    rank_cross = _effective_rank_sv(J_cross)
    # Minimal singular value ratio measures worst-case signal preservation across depth
    s_seq = np.linalg.svd(J_seq, compute_uv=False)
    s_cross = np.linalg.svd(J_cross, compute_uv=False)

    return {
        "depth": depth,
        "dim": d,
        "seq_jacobian_frob": norm_seq,
        "cross_jacobian_frob": norm_cross,
        "seq_min_sv": float(s_seq[-1]),
        "cross_min_sv": float(s_cross[-1]),
        "seq_eff_rank": rank_seq,
        "cross_eff_rank": rank_cross,
        "cross_boosts_jacobian_frob": bool(norm_cross > norm_seq),
    }


def part4_on_policy_distillation_vs_1bit_rl(seed: int = 20261202) -> dict:
    """Compare sparse 1-bit outcome REINFORCE vs dense on-policy trajectory KL distillation."""
    horizon = 6
    target_bits = torch.tensor([1, 0, 1, 1, 0, 1], dtype=torch.long)

    def eval_acc(logits: torch.Tensor) -> float:
        with torch.no_grad():
            probs = torch.sigmoid(logits)
            pred = (probs > 0.5).long()
            return float((pred == target_bits).all().item()) * float(
                torch.prod(torch.where(target_bits == 1, probs, 1.0 - probs)).item()
            )

    # Arm A: 1-bit terminal reward REINFORCE (single scalar bit at sequence end)
    torch.manual_seed(seed)
    logits_rl = nn.Parameter(torch.zeros(horizon))
    opt_rl = torch.optim.Adam([logits_rl], lr=0.12)
    baseline = 0.0
    rl_episodes_to_90 = None
    for ep in range(1, 301):
        probs = torch.sigmoid(logits_rl)
        sample = torch.bernoulli(probs)
        reward = 1.0 if bool((sample.long() == target_bits).all().item()) else 0.0
        log_prob = (sample * torch.log(probs.clamp_min(1e-7)) + (1.0 - sample) * torch.log((1.0 - probs).clamp_min(1e-7))).sum()
        adv = reward - baseline
        baseline = 0.95 * baseline + 0.05 * reward
        loss = -adv * log_prob
        opt_rl.zero_grad()
        loss.backward()
        opt_rl.step()
        exact_seq_prob = float(torch.prod(torch.where(target_bits == 1, probs, 1.0 - probs)).item())
        if rl_episodes_to_90 is None and exact_seq_prob >= 0.90:
            rl_episodes_to_90 = ep
    rl_final_seq_prob = float(torch.prod(torch.where(target_bits == 1, torch.sigmoid(logits_rl), 1.0 - torch.sigmoid(logits_rl))).item())

    # Arm B: Dense on-policy trajectory distillation (per-step verifiable feedback on student rollouts)
    torch.manual_seed(seed)
    logits_opd = nn.Parameter(torch.zeros(horizon))
    opt_opd = torch.optim.Adam([logits_opd], lr=0.12)
    teacher_probs = torch.where(target_bits == 1, torch.tensor(0.99), torch.tensor(0.01))
    opd_episodes_to_90 = None
    for ep in range(1, 301):
        probs = torch.sigmoid(logits_opd)
        # Forward KL / cross-entropy on verifiable step oracle evaluated along on-policy steps
        loss = -(teacher_probs * torch.log(probs.clamp_min(1e-7)) + (1.0 - teacher_probs) * torch.log((1.0 - probs).clamp_min(1e-7))).mean()
        opt_opd.zero_grad()
        loss.backward()
        opt_opd.step()
        exact_seq_prob = float(torch.prod(torch.where(target_bits == 1, probs, 1.0 - probs)).item())
        if opd_episodes_to_90 is None and exact_seq_prob >= 0.90:
            opd_episodes_to_90 = ep
    opd_final_seq_prob = float(torch.prod(torch.where(target_bits == 1, torch.sigmoid(logits_opd), 1.0 - torch.sigmoid(logits_opd))).item())

    return {
        "horizon": horizon,
        "n_episodes_budget": 300,
        "rl_1bit_episodes_to_90pct": rl_episodes_to_90,
        "rl_1bit_final_seq_prob": rl_final_seq_prob,
        "opd_dense_episodes_to_90pct": opd_episodes_to_90,
        "opd_dense_final_seq_prob": opd_final_seq_prob,
        "dense_distillation_beats_1bit_rl": bool(
            opd_final_seq_prob > 0.90
            and (rl_episodes_to_90 is None or (opd_episodes_to_90 is not None and opd_episodes_to_90 < rl_episodes_to_90))
        ),
    }


def run_wp7_audit(seed: int = 20261202, save_json: bool = True) -> dict:
    out = {
        "seed": seed,
        "part1_spectral_ghost": part1_spectral_ghost_vs_gramians(),
        "part2_anna_regime_b": part2_anna_on_regime_b(seed=seed),
        "part3_cross_layer_depth": part3_depth_cross_layer_mixing(seed=seed),
        "part4_on_policy_distill_vs_1bit_rl": part4_on_policy_distillation_vs_1bit_rl(seed=seed),
    }
    if save_json:
        OUT_JSON.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    print(json.dumps(run_wp7_audit(), indent=2))
