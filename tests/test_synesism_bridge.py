"""Tests for the Synesism <-> Semplex CERP/DAP bridge."""
from __future__ import annotations

import pytest

from cerp.distinction import ResourceMode, ResourceOccurrence
from cerp.synesism_bridge import (
    ModuleSlice,
    SynesismSystemState,
    SynesismUsageAdapter,
    certify_beta_dap,
    check_allocated_unitarity,
    check_overlap_unitarity,
    extract_resource_profile,
    glue_module_cover,
)


def test_resource_profile_and_adapter_correspondence() -> None:
    ctx = [
        ResourceOccurrence(1, "A", ResourceMode.LINEAR, (10,)),
        ResourceOccurrence(2, "A", ResourceMode.LINEAR, (11,)),
        ResourceOccurrence(3, "B", ResourceMode.PERSISTENT, (12,)),
    ]
    prof = extract_resource_profile(ctx)
    assert prof.linear_count("A") == 2
    assert prof.linear_count("B") == 0
    assert prof.persistent_present("B") is True
    assert prof.support("A", 2) is True
    assert prof.support("A", 3) is False
    assert prof.support("B", 99) is True

    adapter = SynesismUsageAdapter(
        token_to_var={1: "x1", 2: "x2", 3: "u"},
        formula_to_type={"A": "TyA", "B": "TyB"},
    )
    usage = adapter.to_usage_vector(ctx)
    assert usage == {"x1": 1, "x2": 1}
    assert adapter.verify_count_correspondence(ctx) is True


def test_adapter_rejects_non_injective_map() -> None:
    with pytest.raises(ValueError, match="injective"):
        SynesismUsageAdapter(token_to_var={1: "x", 2: "x"}, formula_to_type={"A": "TyA"})


def test_dap_beta_certificates_and_m428_presupposition() -> None:
    lin = certify_beta_dap(frame_count=2, arg_count=3, bind_grade=1)
    assert lin.conserved is True
    assert lin.classification == "linear_conserved"
    assert lin.presupposition_ok is True

    wk = certify_beta_dap(frame_count=0, arg_count=1, bind_grade=0)
    assert wk.conserved is False
    assert wk.classification == "weakening_erasure"

    ct = certify_beta_dap(frame_count=0, arg_count=1, bind_grade=2)
    assert ct.conserved is False
    assert ct.classification == "contraction_duplication"

    m428 = certify_beta_dap(
        frame_count=0, arg_count=0, bind_grade=0,
        uncoupled_domain_erasure=True, domain_free_usage=2,
    )
    assert m428.presupposition_ok is False
    assert any("M428" in n for n in m428.notes)


def test_system_state_coherence_and_module_unitarity_gap() -> None:
    s0 = SynesismSystemState(synod_anchor="S0", profile=(0, 1, 0))
    s1 = s0.partition()
    assert s0.is_coherent_with(s1) is True
    assert s0.profile != s1.profile
    assert s0.is_coherent_with(SynesismSystemState("S1", s1.profile)) is False

    # Mirrors P0SemplexBridge.overlapUnitarityWitness: w1=2, w2=2, c=1, total=3
    m_a = ModuleSlice("A", "S0", frozenset({"x", "z"}), {"x": 1, "z": 9}, reality_share=2)
    m_b = ModuleSlice("B", "S0", frozenset({"y", "z"}), {"y": 2, "z": 9}, reality_share=2)
    assert check_overlap_unitarity(m_a, m_b, overlap_measure=1, total=3) is True
    assert check_allocated_unitarity([m_a, m_b], total=3) is False
    assert glue_module_cover([m_a, m_b], unitarity_mode="overlap", overlap_measure=1, expected_total=3) == {
        "x": 1, "y": 2, "z": 9
    }
    assert glue_module_cover([m_a, m_b], unitarity_mode="allocated", expected_total=3) is None

    # Conflicting overlap fails to glue
    m_bad = ModuleSlice("B", "S0", frozenset({"y", "z"}), {"y": 2, "z": 99}, reality_share=2)
    assert glue_module_cover([m_a, m_bad], unitarity_mode="overlap", overlap_measure=1, expected_total=3) is None

    # Different synod anchor fails to glue
    m_wrong_anchor = ModuleSlice("B", "S1", frozenset({"y", "z"}), {"y": 2, "z": 9}, reality_share=2)
    assert glue_module_cover([m_a, m_wrong_anchor], unitarity_mode="overlap", overlap_measure=1, expected_total=3) is None
