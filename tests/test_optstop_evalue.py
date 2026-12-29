"""Bridge tests for Q-OptStop-Connect: prequential LR e-process + Ville bound."""

from __future__ import annotations

import math
import random
from collections import Counter

from cerp.epistemics.inquiry import inquire
from cerp.epistemics.ontologies import (
    CANDIDATES,
    O1_LATENT_CAUSAL,
    O2_INDEPENDENT,
    O3_LATENT_CONFOUNDED,
)
from cerp.epistemics.stats import prequential_log_evalue
from cerp.epistemics.world import ALL_ACTIONS, Interface


def test_prequential_evalue_exact_supermartingale_expectation():
    """For any fixed null p0, E_{P0}[q_t(X_t)/p0(X_t) | F_{t-1}] <= 1, so E[E_n] <= 1."""
    p0 = {(0, 0): 0.4, (0, 1): 0.1, (1, 0): 0.25, (1, 1): 0.25}
    cells = sorted(p0)
    weights = [p0[c] for c in cells]
    rng = random.Random(42)
    n_trials = 400
    n_samples = 40
    total_e = 0.0
    max_hit = 0
    K = 10.0  # Ville bound: P(exists t <= n: E_t >= K) <= 1/K = 0.10
    for _ in range(n_trials):
        seen = {}
        log_e = 0.0
        hit = False
        for _t in range(n_samples):
            x = rng.choices(cells, weights=weights, k=1)[0]
            d_le, seen = prequential_log_evalue({x: 1}, p0, alpha0=1.0, prior_counts=seen)
            log_e += d_le
            if math.exp(log_e) >= K:
                hit = True
        total_e += math.exp(log_e)
        if hit:
            max_hit += 1
    mean_e = total_e / n_trials
    assert mean_e < 1.35, f"expected E[E_n] <= 1, got {mean_e:.3f}"
    # Empirical anytime-valid peeking false-alarm rate must respect Ville bound 1/K = 0.10
    assert max_hit / n_trials <= 0.10, f"Ville bound violated: {max_hit}/{n_trials}"


def test_prequential_evalue_rejects_zero_null_support():
    p0 = {"a": 1.0, "b": 0.0}
    le, _ = prequential_log_evalue(Counter({"b": 1}), p0)
    assert math.isinf(le) and le > 0


def test_inquire_evalue_mode_eliminates_wrong_and_keeps_true():
    rep = inquire(
        Interface("latent_causal", ALL_ACTIONS[:3], seed=4),
        CANDIDATES,
        seed=4,
        adequacy_mode="evalue",
        evalue_alpha0=1.0,
    )
    assert rep["adequacy_mode"] == "evalue"
    assert O1_LATENT_CAUSAL.name in rep["survivors"]
    assert O3_LATENT_CONFOUNDED.name not in rep["survivors"]
    assert O2_INDEPENDENT.name not in rep["survivors"]
    # Verify ledger explicitly cites the Lean theorems
    adeq = [c for c in rep["ledger"].claims.values() if c.category == "adequacy"]
    assert adeq and any(
        "Theory.multi_round_lr_ville_bound" in str(c.evidence)
        or "Theory.sequential_lr_ville_bound" in str(c.evidence)
        for c in adeq
    )


def test_inquire_evalue_multiseed_calibration_and_power():
    """Verify small/moderate-sample calibration (Type I <= 0.10) and power (O3 rejected)."""
    n_seeds = 15
    fp_o1 = 0
    fn_o3 = 0
    for s in range(n_seeds):
        rep = inquire(
            Interface("latent_causal", ALL_ACTIONS[:3], seed=2000 + s),
            CANDIDATES,
            seed=2000 + s,
            n_initial=120,
            n_batch=120,
            max_rounds=5,
            alpha=0.05,
            adequacy_mode="evalue",
            evalue_alpha0=1.0,
        )
        if O1_LATENT_CAUSAL.name not in rep["survivors"]:
            fp_o1 += 1
        if O3_LATENT_CONFOUNDED.name in rep["survivors"]:
            fn_o3 += 1
    assert fp_o1 / n_seeds <= 0.10, f"Type I too high: {fp_o1}/{n_seeds}"
    assert fn_o3 == 0, f"Failed to reject misspecified O3: {fn_o3}/{n_seeds}"
