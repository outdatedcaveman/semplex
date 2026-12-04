"""Unit tests for WP-5: cerp.readback_audit Lean declaration indexer & anchor verifier."""

from __future__ import annotations

import pathlib

from cerp.readback_audit import (
    audit,
    index_lean_declarations,
    strip_lean_comments_and_strings,
    verify_explicit_file_decl_anchors,
)


def test_strip_comments_and_strings_ignores_commented_sorry():
    src = """-- comment with sorry
/- block with admit and axiom -/
def okNote : String := "safe docstring mentions sorry"
theorem realThm : True := trivial
"""
    stripped = strip_lean_comments_and_strings(src)
    assert len(stripped) == 4
    assert "sorry" not in stripped[0]
    assert "admit" not in stripped[1]
    assert "sorry" not in stripped[2]
    assert "realThm" in stripped[3]


def test_repo_readback_audit_clean():
    rep = audit()
    assert rep["n_lean_files"] >= 50
    assert rep["n_declarations"] >= 300
    assert rep["n_forbidden_hits"] == 0
    assert rep["n_explicit_anchors_broken"] == 0
    assert rep["n_contextual_lean_anchors_resolved"] >= 30


def test_broken_explicit_anchor_is_flagged(tmp_path: pathlib.Path):
    lean_dir = tmp_path / "lean"
    lean_dir.mkdir()
    (lean_dir / "Foo.lean").write_text("theorem real_lemma : True := trivial\n", encoding="utf-8")
    claims = tmp_path / "CLAIM.md"
    claims.write_text("Good: Foo.lean:real_lemma\nBad: Foo.lean:missing_lemma\n", encoding="utf-8")

    decls, hits = index_lean_declarations((lean_dir,), root=tmp_path)
    assert len(decls) == 1 and not hits
    resolved, broken = verify_explicit_file_decl_anchors(decls, (claims,), root=tmp_path)
    assert len(resolved) == 1 and resolved[0]["ref"] == "Foo.lean:real_lemma"
    assert len(broken) == 1 and broken[0]["ref"] == "Foo.lean:missing_lemma"
