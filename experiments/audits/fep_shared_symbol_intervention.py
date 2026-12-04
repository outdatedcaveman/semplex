"""WP-4: 4-Arm FEP Shared-Symbol Causal Intervention (after arXiv:2611.30788 & ChatGPT §2.5).

Separates:
  - Stage 1: Common environmental cause Z = (Z_1, Z_2)
  - Stage 2: Private statistical mutual information I(X; Y) > 0 under marginalization
  - Stage 3: Functional shared-symbol interoperability under interventions do(Z = z)

Four intervened arms:
  Arm 1 (shared_aligned): shared Z, aligned attention -> I(X; Y) > 0 and high interoperability.
  Arm 2 (shared_orthogonal_attention): shared Z, agent A attends Z_1, agent B attends Z_2 -> I(X; Y) = 0.
  Arm 3 (independent_matched): independent Z_A, Z_B with identical marginals -> I(X; Y) = 0, chance decode.
  Arm 4 (correlated_unaligned_codebook): shared Z, aligned attention (identical high I(X; Y) as Arm 1),
    but incompatible private symbol-to-action maps -> functional interoperability collapses!

Run:
  python -m experiments.audits.fep_shared_symbol_intervention
"""

from __future__ import annotations

import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "experiments" / "results" / "fep_shared_symbol_intervention.json"


def mutual_info_discrete(joint: np.ndarray) -> float:
    """Exact discrete Shannon mutual information I(X; Y) in bits from joint probability table."""
    P = np.asarray(joint, dtype=float)
    P = P / np.sum(P)
    px = np.sum(P, axis=1, keepdims=True)
    py = np.sum(P, axis=0, keepdims=True)
    prod = px @ py
    mask = P > 0.0
    return float(np.sum(P[mask] * np.log2(P[mask] / prod[mask])))


def eval_arm(
    joint_xy: np.ndarray,
    action_match_matrix: np.ndarray,
    prior_z_accuracy_baseline: float,
) -> dict:
    """Evaluate exact analytic I(X; Y) and cross-agent functional coordination probability."""
    mi = mutual_info_discrete(joint_xy)
    interop = float(np.sum(joint_xy * action_match_matrix))
    return {
        "mutual_info_bits": mi,
        "interoperability_rate": interop,
        "chance_baseline": prior_z_accuracy_baseline,
    }


def run_fep_intervention(
    k_states: int = 4,
    noise_eps: float = 0.08,
    save_json: bool = True,
) -> dict:
    """Compute exact analytic 4-arm intervention results over Z = (Z_1, Z_2) in {0..k-1}^2."""
    # Agent A emits internal discrete state X in {0..k-1}; Agent B emits Y in {0..k-1}.
    # P(X = x | z_att) = 1 - noise_eps if x == z_att else noise_eps / (k - 1).
    def channel(z_idx: int) -> np.ndarray:
        row = np.full(k_states, noise_eps / (k_states - 1), dtype=float)
        row[z_idx] = 1.0 - noise_eps
        return row

    p_z1_z2 = 1.0 / (k_states * k_states)

    # Action map matrices M[x, y] = 1 iff Agent B taking optimal response for symbol y solves Z
    id_match = np.eye(k_states, dtype=float)
    # Cyclic-shifted / incompatible action map for Arm 4: sigma(y) = (y + 1) mod k
    misaligned_match = np.roll(np.eye(k_states, dtype=float), shift=1, axis=1)

    # Arm 1: both attend Z_1 under shared Z = (Z_1, Z_2)
    j1 = np.zeros((k_states, k_states), dtype=float)
    # Arm 2: Agent A attends Z_1, Agent B attends orthogonal Z_2
    j2 = np.zeros((k_states, k_states), dtype=float)
    for z1 in range(k_states):
        c1 = channel(z1)
        for z2 in range(k_states):
            c2 = channel(z2)
            j1 += p_z1_z2 * np.outer(c1, c1)
            j2 += p_z1_z2 * np.outer(c1, c2)

    # Arm 3: independent objects Z_A, Z_B with uniform matched marginals
    px = np.full(k_states, 1.0 / k_states, dtype=float)
    j3 = np.outer(px, px)

    # Arm 4: identical joint P(X, Y) and I(X; Y) to Arm 1, but misaligned semantic codebook
    j4 = j1.copy()

    # Exact interventional do(Z_1 = z*) test comparing decoder invariance under causal intervention
    do_interventions = []
    for z_star in range(k_states):
        c_star = channel(z_star)
        j_do_arm1 = np.outer(c_star, c_star)
        interop_do_arm1 = float(np.sum(j_do_arm1 * id_match))
        interop_do_arm4 = float(np.sum(j_do_arm1 * misaligned_match))
        do_interventions.append({
            "z1_star": z_star,
            "arm1_do_interop": interop_do_arm1,
            "arm4_do_interop": interop_do_arm4,
        })

    expected_arm4_interop = (
        2.0 * (1.0 - noise_eps) * (noise_eps / (k_states - 1))
        + (k_states - 2) * (noise_eps / (k_states - 1)) ** 2
    )
    a1 = eval_arm(j1, id_match, 1.0 / k_states)
    a2 = eval_arm(j2, id_match, 1.0 / k_states)
    a3 = eval_arm(j3, id_match, 1.0 / k_states)
    a4 = eval_arm(j4, misaligned_match, 1.0 / k_states)

    out = {
        "k_states": k_states,
        "noise_eps": noise_eps,
        "expected_arm4_interop_analytic": float(expected_arm4_interop),
        "arms": {
            "arm1_shared_aligned": a1,
            "arm2_shared_orthogonal_attention": a2,
            "arm3_independent_matched": a3,
            "arm4_correlated_unaligned_codebook": a4,
        },
        "do_z1_interventions": do_interventions,
        "verdict": {
            "arm4_interop_threshold": float(0.25 / k_states),
            "statistical_dependence_without_shared_semantics_demonstrated": bool(
                abs(a4["mutual_info_bits"] - a1["mutual_info_bits"]) < 1e-12
                and a1["interoperability_rate"] > 0.80
                and a4["interoperability_rate"] < (0.25 / k_states)
            ),
        },
    }
    if save_json:
        OUT_JSON.write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(run_fep_intervention(), indent=2))
