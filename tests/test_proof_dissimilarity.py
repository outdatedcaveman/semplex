"""Unit tests for cerp.proof_dissimilarity structural Lean proof distance audit."""

from __future__ import annotations

import pathlib

from cerp.proof_dissimilarity import (
    compute_module_dissimilarity,
    extract_theorem_blocks,
)


def test_alpha_renamed_duplicate_proof_flagged_while_distinct_proof_passes(tmp_path: pathlib.Path):
    d = tmp_path / "lean"
    d.mkdir()
    src = """
theorem alpha_one (a b c : Nat) (h1 : a = b) (h2 : b = c) : a = c := by
  have step1 : a = b := h1
  have step2 : b = c := h2
  exact Eq.trans step1 step2

theorem alpha_two (x y z : Nat) (p : x = y) (q : y = z) : x = z := by
  have u : x = y := p
  have v : y = z := q
  exact Eq.trans u v

theorem distinct_proof (n : Nat) : n + 0 = n := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp [Nat.add_succ]
"""
    (d / "Sample.lean").write_text(src, encoding="utf-8")
    blocks = extract_theorem_blocks((d,), root=tmp_path, min_tokens=10)
    assert len(blocks) == 3

    rep = compute_module_dissimilarity(blocks, similarity_flag_threshold=0.85)
    assert rep["n_high_similarity_pairs"] == 1
    pair = rep["top_similar_pairs"][0]
    assert {pair["decl_a"], pair["decl_b"]} == {"alpha_one", "alpha_two"}
    assert pair["jaccard_similarity"] > 0.99


def test_repo_proof_dissimilarity_runs_cleanly():
    blocks = extract_theorem_blocks()
    rep = compute_module_dissimilarity(blocks, similarity_flag_threshold=0.85)
    assert rep["n_nontrivial_theorems"] >= 200
    assert rep["n_within_module_pairs"] >= 100
    assert 0.5 < rep["median_dissimilarity"] <= 1.0
