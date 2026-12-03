"""Tests for Work Order G-B Lean declaration dependency & immediate-dominator graph."""

from cerp.claim_dominator_graph import blast_radius, build_program_graph, compute_dominators


def test_dominators_and_blast_radius_on_diamond_dag():
    # A -> B, A -> C, B -> D, C -> D, D -> E
    edges = {
        "A": ["B", "C"],
        "B": ["D"],
        "C": ["D"],
        "D": ["E"],
        "E": [],
    }
    idom = compute_dominators(edges, roots=["A"])
    assert idom["A"] == "__ROOT__"
    assert idom["B"] == "A"
    assert idom["C"] == "A"
    assert idom["D"] == "A"  # Diamond merge: immediate dominator is A, not B or C
    assert idom["E"] == "D"
    assert blast_radius(edges, "E") == ["A", "B", "C", "D"]
    assert blast_radius(edges, "B") == ["A"]


def test_program_graph_smoke():
    g = build_program_graph()
    assert g["n_lean_decls"] >= 3000
    assert g["n_lean_edges"] >= 1000
    assert g["n_claim_gap_spike_nodes"] >= 50
    assert g["n_dominated_nodes"] >= 3000
    assert len(g["top_bottleneck_decls"]) >= 5
