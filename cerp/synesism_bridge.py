"""Synesism <-> Semplex CERP/DAP Bridge.

Implements the exact architectural boundary specified in:
- `research/SYNESISM_C20_RESOURCE_CALCULUS_BRIDGE.md` (Section 8)
- `research/SYNESISM_MODULE_SEMANTICS_DESIGN.md` (Section 8)
and mirrors Synesism's `P0SemplexBridge.agda` (M432) and `P0GradedPolyProbe.agda`
(M428) directly on top of `cerp.distinction`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Mapping, Sequence

from cerp.distinction import (
    ResourceMode,
    ResourceOccurrence,
    binary_partition_profile,
    dyadic_molarity_equivalent,
    resource_context_well_formed,
    resource_supports,
)


# ---------------------------------------------------------------------------
# 1. ResourceProfile & injective token->variable adapter to Synesism grades
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ResourceProfile:
    """Extracted count/support summary per formula label."""

    linear_counts: Mapping[str, int]
    persistent_labels: frozenset[str]

    def linear_count(self, formula: str) -> int:
        return self.linear_counts.get(formula, 0)

    def persistent_present(self, formula: str) -> bool:
        return formula in self.persistent_labels

    def support(self, formula: str, demand: int) -> bool:
        if demand < 0:
            raise ValueError("resource demand must be nonnegative")
        return self.persistent_present(formula) or demand <= self.linear_count(formula)


def extract_resource_profile(context: Sequence[ResourceOccurrence]) -> ResourceProfile:
    """Build a ResourceProfile from a well-formed Semplex occurrence context."""
    if not resource_context_well_formed(context):
        raise ValueError("resource context contains duplicate occurrence tokens")
    counts: dict[str, int] = {}
    persistent: set[str] = set()
    for occ in context:
        label = str(occ.formula)
        if occ.mode is ResourceMode.PERSISTENT:
            persistent.add(label)
        else:
            counts[label] = counts.get(label, 0) + 1
    return ResourceProfile(linear_counts=counts, persistent_labels=frozenset(persistent))


@dataclass(frozen=True)
class SynesismUsageAdapter:
    """Injective map from occurrence tokens to scoped Synesism variables.

    Translates Semplex finite ResourceOccurrence contexts into Synesism
    C-20 / M428 finite-polynomial usage vectors without conflating provenance
    tokens with term-variable names.
    """

    token_to_var: Mapping[int, str]
    formula_to_type: Mapping[str, str]

    def __post_init__(self) -> None:
        vals = list(self.token_to_var.values())
        if len(vals) != len(set(vals)):
            raise ValueError("token_to_var must be injective")

    def to_usage_vector(self, context: Sequence[ResourceOccurrence]) -> dict[str, int]:
        if not resource_context_well_formed(context):
            raise ValueError("resource context contains duplicate occurrence tokens")
        usage: dict[str, int] = {}
        for occ in context:
            label = str(occ.formula)
            if label not in self.formula_to_type:
                raise KeyError(f"missing formula->type mapping for {label!r}")
            if occ.token not in self.token_to_var:
                raise KeyError(f"missing token->var mapping for token {occ.token}")
            if occ.mode is ResourceMode.LINEAR:
                var_name = self.token_to_var[occ.token]
                usage[var_name] = usage.get(var_name, 0) + 1
        return usage

    def verify_count_correspondence(self, context: Sequence[ResourceOccurrence]) -> bool:
        """Adequacy check: linearCount(Gamma, A) == sum of linear var usages mapped to A."""
        profile = extract_resource_profile(context)
        usage = self.to_usage_vector(context)
        var_to_label = {
            self.token_to_var[occ.token]: str(occ.formula)
            for occ in context
            if occ.token in self.token_to_var
        }
        reconstructed: dict[str, int] = {}
        for var_name, cnt in usage.items():
            lbl = var_to_label[var_name]
            reconstructed[lbl] = reconstructed.get(lbl, 0) + cnt
        all_labels = set(profile.linear_counts) | set(reconstructed)
        return all(
            profile.linear_count(lbl) == reconstructed.get(lbl, 0)
            and resource_supports(context, lbl, profile.linear_count(lbl))
            for lbl in all_labels
        )


# ---------------------------------------------------------------------------
# 2. DAP beta-reduction conservation & M428 presupposition certificates
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class DAPBetaCertificate:
    """Contract certificate checking whether a beta step conserves linear usage."""

    frame_count: int
    arg_count: int
    bind_grade: int
    before_usage: int
    after_usage: int
    conserved: bool
    classification: str
    presupposition_ok: bool
    notes: tuple[str, ...] = field(default_factory=tuple)


def certify_beta_dap(
    frame_count: int,
    arg_count: int,
    bind_grade: int,
    *,
    uncoupled_domain_erasure: bool = False,
    domain_free_usage: int = 0,
) -> DAPBetaCertificate:
    """Emit a DAP certificate mirroring M264 (`P0BetaIsLinear`) and M428 (`P0GradedPolyProbe`)."""
    if frame_count < 0 or arg_count < 0 or bind_grade < 0 or domain_free_usage < 0:
        raise ValueError("counts and grades must be nonnegative")
    before = frame_count + arg_count
    after = frame_count + bind_grade * arg_count
    conserved = before == after
    if bind_grade == 1:
        cls = "linear_conserved"
    elif bind_grade == 0:
        cls = "weakening_erasure" if arg_count > 0 else "vacuous_zero_arg"
    else:
        cls = "contraction_duplication" if arg_count > 0 else "vacuous_zero_arg"

    notes: list[str] = []
    presup_ok = True
    if uncoupled_domain_erasure and domain_free_usage > 0:
        presup_ok = False
        notes.append(
            f"M428 presupposition failure: uncoupled lambda resets domain usage {domain_free_usage} -> 0"
        )
    if not conserved:
        notes.append(f"usage delta {after - before:+d} ({cls})")
    return DAPBetaCertificate(
        frame_count=frame_count,
        arg_count=arg_count,
        bind_grade=bind_grade,
        before_usage=before,
        after_usage=after,
        conserved=conserved,
        classification=cls,
        presupposition_ok=presup_ok,
        notes=tuple(notes),
    )


# ---------------------------------------------------------------------------
# 3. Typed SystemState, ModuleSlice, unitarity modes, and cover gluing
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SynesismSystemState:
    """Mirrors `SynesismConservation.SystemState`: persistent synod anchor + profile."""

    synod_anchor: str
    profile: tuple[int, int, int]  # (order, count, signature_code)

    def partition(self) -> SynesismSystemState:
        return SynesismSystemState(
            synod_anchor=self.synod_anchor,
            profile=binary_partition_profile(self.profile),
        )

    def is_coherent_with(self, other: SynesismSystemState) -> bool:
        return (
            self.synod_anchor == other.synod_anchor
            and dyadic_molarity_equivalent(self.profile, other.profile)
        )


@dataclass(frozen=True)
class ModuleSlice:
    """Partial accessible slice over a shared system state."""

    module_id: str
    synod_anchor: str
    observed_keys: frozenset[str]
    values: Mapping[str, object]
    reality_share: int
    validity_predicate: Callable[[Mapping[str, object]], bool] | None = None

    def is_valid(self) -> bool:
        return True if self.validity_predicate is None else bool(self.validity_predicate(self.values))


def check_allocated_unitarity(slices: Sequence[ModuleSlice], total: int) -> bool:
    """Allocated-share semantics: sum_i w_i == total (disjoint responsibility)."""
    return all(s.reality_share >= 0 for s in slices) and sum(s.reality_share for s in slices) == total


def check_overlap_unitarity(
    slice_a: ModuleSlice, slice_b: ModuleSlice, overlap_measure: int, total: int
) -> bool:
    """Overlap-measure semantics: w_a + w_b - overlap == total."""
    if slice_a.reality_share < 0 or slice_b.reality_share < 0 or overlap_measure < 0:
        return False
    return (slice_a.reality_share + slice_b.reality_share - overlap_measure) == total


def glue_module_cover(
    slices: Sequence[ModuleSlice],
    *,
    unitarity_mode: str = "overlap",
    overlap_measure: int = 0,
    expected_total: int | None = None,
) -> dict[str, object] | None:
    """Glue compatible local ModuleSlices if synod anchors, validity, overlaps, and unitarity hold."""
    if not slices:
        return None
    anchor = slices[0].synod_anchor
    merged: dict[str, object] = {}
    for s in slices:
        if s.synod_anchor != anchor or not s.is_valid():
            return None
        for k in s.observed_keys:
            if k not in s.values:
                return None
            if k in merged and merged[k] != s.values[k]:
                return None
            merged[k] = s.values[k]
    if expected_total is not None:
        if unitarity_mode == "allocated":
            if not check_allocated_unitarity(slices, expected_total):
                return None
        elif unitarity_mode == "overlap":
            if len(slices) != 2 or not check_overlap_unitarity(slices[0], slices[1], overlap_measure, expected_total):
                return None
        else:
            raise ValueError(f"unknown unitarity_mode: {unitarity_mode!r}")
    return merged
