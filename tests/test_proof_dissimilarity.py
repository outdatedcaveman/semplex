"""Tests for null-calibrated Lean proof kernel dissimilarity auditor."""

from cerp.proof_dissimilarity import (
    alpha_rename_dissimilarity,
    compute_module_dissimilarity,
    normalize_lean_tokens,
)


def test_alpha_renaming_exact_zero_dissimilarity():
    lines_a = [
        "theorem foo_left (x y : Nat) (h : x = y) : y = x := by",
        "  have h1 := Eq.symm h",
        "  exact h1",
    ]
    lines_b = [
        "theorem bar_right (p q : Nat) (proof_eq : p = q) : q = p := by",
        "  have renamed_step := Eq.symm proof_eq",
        "  exact renamed_step",
    ]
    assert normalize_lean_tokens(lines_a) == normalize_lean_tokens(lines_b)
    assert alpha_rename_dissimilarity(lines_a, lines_b) == 0.0


def test_cross_module_null_baseline_and_flagging():
    s_shared = {(f"t{i}", f"t{i+1}", f"t{i+2}") for i in range(12)}
    s_other_a = {(f"a{i}", f"a{i+1}", f"a{i+2}") for i in range(12)}
    s_other_b = {(f"b{i}", f"b{i+1}", f"b{i+2}") for i in range(12)}
    blocks = [
        {"file": "a.lean", "line": 1, "kind": "theorem", "name": "t1", "n_tokens": 20, "shingles": s_shared},
        {"file": "a.lean", "line": 10, "kind": "theorem", "name": "t2", "n_tokens": 20, "shingles": set(s_shared)},
        {"file": "b.lean", "line": 1, "kind": "theorem", "name": "u1", "n_tokens": 20, "shingles": s_other_a},
        {"file": "c.lean", "line": 1, "kind": "theorem", "name": "v1", "n_tokens": 20, "shingles": s_other_b},
    ]
    rep = compute_module_dissimilarity(blocks, similarity_flag_threshold=0.85, null_samples=50, seed=7)
    assert rep["n_high_similarity_pairs"] == 1
    assert rep["null_random_pair_median"] == 1.0
    assert rep["median_dissimilarity"] == 0.0
    assert rep["within_vs_null_delta"] == -1.0
