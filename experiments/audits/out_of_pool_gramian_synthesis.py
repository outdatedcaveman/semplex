"""WP-1: Constructive out-of-pool non-normal automaton synthesis for Spike 99 follow-up.

Constructs parameterized, strictly minimal, strongly connected / ergodic (min(pi) > 1e-4),
irreversible, binary-output automata outside Spike 81's 600-automaton pool targeting:
  - <W_c, W_o>_F near 0 (approximate Frobenius orthogonality)
  - ||W_c||_F >= ||W_o||_F
  - max_{B in {Wo, G, o, k1_top}} cos(W_c + W_o, B) <= 0.80

Includes a matched positively-correlated control family with comparable r = ||W_c||_F / ||W_o||_F
and an approximate-symmetry sweep (arXiv:2611.33169 "Symmetry Budget") alongside inverse design
criteria (arXiv:2603.15631). Does NOT run learner training or assign spike/claim numbers.

Run:
  python -m experiments.audits.out_of_pool_gramian_synthesis
"""

from __future__ import annotations

import json
import pathlib
from collections import deque

import numpy as np

from experiments import master_principle as MP
from experiments import spike81 as S81
from experiments import spike84 as S84
from experiments.audits.spike99_candidate_audit import (
    CANDIDATES_5,
    CANDIDATES_DIAG,
    COMPETITORS_4,
    automaton_stratification_metrics,
    candidate_matrices_from_ops,
    canonical_aut_sig,
    cos_mat,
    pairwise_cosine_matrix,
)

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "experiments" / "results" / "out_of_pool_gramian_synthesis.json"


def is_minimal_automaton(D: np.ndarray, O: np.ndarray, s0: int = 0) -> tuple[bool, int, int]:
    """Verify reachability from s0 and Moore/Myhill-Nerode minimality (distinct Nerode classes == m)."""
    D_arr = np.asarray(D, dtype=int)
    O_arr = np.asarray(O, dtype=int)
    k, m = D_arr.shape
    reach = {int(s0)}
    q = deque([int(s0)])
    while q:
        u = q.popleft()
        for a in range(k):
            v = int(D_arr[a, u])
            if v not in reach:
                reach.add(v)
                q.append(v)
    if len(reach) != m:
        return False, len(reach), len(reach)

    cls = {state: int(O_arr[state]) for state in range(m)}
    while True:
        sigs = {
            state: (cls[state],) + tuple(cls[int(D_arr[a, state])] for a in range(k))
            for state in range(m)
        }
        unique_sigs = sorted(set(sigs.values()))
        id_map = {sig: idx for idx, sig in enumerate(unique_sigs)}
        new_cls = {state: id_map[sigs[state]] for state in range(m)}
        if len(set(new_cls.values())) == len(set(cls.values())):
            return len(set(new_cls.values())) == m, len(reach), len(set(new_cls.values()))
        cls = new_cls


def is_strongly_connected(Dl: np.ndarray) -> bool:
    """Verify full digraph strong connectivity from every state under action transitions."""
    L, m = Dl.shape
    for start in range(m):
        seen = {start}
        q = deque([start])
        while q:
            u = q.popleft()
            for a in range(L):
                v = int(Dl[a, u])
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        if len(seen) != m:
            return False
    return True


def _eval_k1_metrics(ops: dict) -> tuple[float, float]:
    k1_sym = 0.5 * (ops["k1"] + ops["k1"].T)
    k1_norm = float(np.linalg.norm(k1_sym))
    k1_eigs = np.sort(np.linalg.eigvalsh(k1_sym))[::-1]
    k1_eigengap = float(k1_eigs[0] - k1_eigs[1]) if len(k1_eigs) >= 2 else float(k1_eigs[0])
    return k1_norm, k1_eigengap


def evaluate_automaton(
    D: np.ndarray,
    O: np.ndarray,
    s0: int,
    family: str,
    params: dict,
    pool_sigs: set[tuple],
    min_pi: float = 1e-4,
    max_comp_threshold: float = 0.80,
    use_identity_letter: bool = True,
    min_k1_norm: float = 0.0,
    min_k1_eigengap: float = 0.0,
    compute_strat: bool = False,
) -> dict | None:
    """Evaluate minimality, ergodicity, irreversibility, out-of-pool status, and candidate agreement."""
    D = np.asarray(D, dtype=int)
    O = np.asarray(O, dtype=int)
    k, m = D.shape
    if O.min() == O.max():
        return None
    minimal, n_reach, n_nerode = is_minimal_automaton(D, O, s0=s0)
    if not minimal:
        return None
    is_irrev = any(len(set(D[a].tolist())) < m for a in range(k))
    if not is_irrev:
        return None

    Dl = np.vstack([D, np.arange(m, dtype=int)[None]]) if use_identity_letter else D
    if not is_strongly_connected(Dl):
        return None
    L = int(Dl.shape[0])
    pi = S81.visit_dist(Dl, s0, np.ones(L) / L, T=30, burn=5)
    if not bool((pi >= min_pi).all()):
        return None

    sig = canonical_aut_sig(D, O, s0)
    if sig in pool_sigs:
        return None

    ops = MP.master_operators(Dl, O.astype(float), pi)
    k1_norm, k1_eigengap = _eval_k1_metrics(ops)
    if k1_norm < min_k1_norm or k1_eigengap < min_k1_eigengap:
        return None

    mats = candidate_matrices_from_ops(ops)
    n_wc = float(np.linalg.norm(ops["Wc"]))
    n_wo = float(np.linalg.norm(ops["Wo"]))
    if n_wc < 1e-12 or n_wo < 1e-12:
        return None

    pw_5 = pairwise_cosine_matrix(mats, CANDIDATES_5)
    pw_diag = pairwise_cosine_matrix(mats, CANDIDATES_DIAG)
    max_comp = float(max(pw_5["WcWo"][c] for c in COMPETITORS_4))
    bottleneck = max(COMPETITORS_4, key=lambda c: pw_5["WcWo"][c])
    wc_wo_cos = cos_mat(ops["Wc"], ops["Wo"])
    strat = None
    if compute_strat:
        hs = S84.head_structure(Dl, O.astype(float), pi)
        strat = automaton_stratification_metrics(Dl, O.astype(float), pi, ops, hs)

    return {
        "family": family,
        "params": params,
        "use_identity_letter": use_identity_letter,
        "m": m,
        "k_actions": k,
        "L_actions": L,
        "s0": int(s0),
        "D": D.tolist(),
        "O": O.tolist(),
        "out_of_spike81_pool": True,
        "minimal": True,
        "n_reach": n_reach,
        "n_nerode": n_nerode,
        "strongly_connected": True,
        "is_irreversible": True,
        "min_pi": float(np.min(pi)),
        "k1_norm": k1_norm,
        "k1_eigengap": k1_eigengap,
        "eligible_le_080": bool(max_comp <= max_comp_threshold),
        "max_competitor_cos": max_comp,
        "bottleneck_competitor": bottleneck,
        "wc_norm": n_wc,
        "wo_norm": n_wo,
        "wc_over_wo": float(n_wc / n_wo),
        "cos_wc_wo": float(wc_wo_cos),
        "r2_over_1_plus_r2": float((n_wc / n_wo) ** 2 / (1.0 + (n_wc / n_wo) ** 2)),
        "pairwise_5": pw_5,
        "pairwise_diag": pw_diag,
        "strat": strat,
        "_sig": sig,
    }


def attach_stratification(rec: dict) -> None:
    """Populate Spike-84 algebraic stratification metrics on a finalized record."""
    if rec.get("strat") is not None:
        return
    D = np.asarray(rec["D"], dtype=int)
    O = np.asarray(rec["O"], dtype=int)
    m = int(rec["m"])
    s0 = int(rec["s0"])
    Dl = np.vstack([D, np.arange(m, dtype=int)[None]]) if rec.get("use_identity_letter", True) else D
    L = int(Dl.shape[0])
    pi = S81.visit_dist(Dl, s0, np.ones(L) / L, T=30, burn=5)
    ops = MP.master_operators(Dl, O.astype(float), pi)
    hs = S84.head_structure(Dl, O.astype(float), pi)
    rec["strat"] = automaton_stratification_metrics(Dl, O.astype(float), pi, ops, hs)


def build_skew_product_automaton(
    m_c: int,
    m_o: int,
    skew_pairs: int = 1,
    correlated_output: bool = False,
    symmetry_break: bool = False,
) -> tuple[np.ndarray, np.ndarray, int]:
    """Build Q = Q_c x Q_o product automaton separating W_c-support from W_o-support.

    Action 0: resets Q_c -> 0 while shifting Q_o -> (q_o + 1) mod m_o (plus optional skew
      on Q_o at a non-zero Q_c slice so Myhill-Nerode separates all Q_c states cleanly).
    Action 1: advances Q_c -> min(q_c + 1, m_c - 1) and rotates Q_o (or preserves Q_o).
    Action 2: cycles Q_c -> (q_c + 1) mod m_c with controlled merge on Q_c (keeping min(pi) > 1e-4)
      and flips/rotates Q_o.
    Action 3 (optional or encoded via action 1/2): pure Q_o permutation to tune W_o vs W_c balance.
    """
    m = m_c * m_o

    def idx(qc: int, qo: int) -> int:
        return qc * m_o + qo

    d0 = np.zeros(m, dtype=int)
    d1 = np.zeros(m, dtype=int)
    d2 = np.zeros(m, dtype=int)
    d3 = np.zeros(m, dtype=int)

    for qc in range(m_c):
        for qo in range(m_o):
            s = idx(qc, qo)
            # Action 0: strong irreversible funnel into qc = 0 (or qc = min(qc, 1))
            target_qc0 = 0 if (qc != m_c - 1 or skew_pairs == 0) else 0
            # Inject skew on Q_o for qc == m_c - 1 so Q_c states remain Nerode-distinguishable
            qo0 = (qo + (1 if (symmetry_break and qc == 1 and qo == 0) else 0)) % m_o
            d0[s] = idx(target_qc0, qo0)

            # Action 1: irreversible step toward hub qc = 0 for all except qc = 0 -> (1 mod m_c)
            if qc == 0:
                d1[s] = idx(1 % m_c, (qo + 1) % m_o)
            else:
                d1[s] = idx(0, (qo + (2 if (qc % 2 == 1 and qo < skew_pairs) else 1)) % m_o)

            # Action 2: cyclic exploration across Q_c combined with Q_o step
            d2[s] = idx((qc + 1) % m_c, (qo + (1 if qc == 0 else 0)) % m_o)

            # Action 3: fast reversible scramble inside Q_o while partially contracting Q_c
            qo3 = (qo + 1) % m_o if (not symmetry_break or qc != 0) else (qo + 2) % m_o
            d3[s] = idx(qc if qc > 0 else 0, qo3)

    if correlated_output:
        # Output spikes directly on hub qc == 0 so W_c and W_o align constructively
        O = np.array([1 if qc == 0 else 0 for qc in range(m_c) for qo in range(m_o)], dtype=int)
    else:
        # Output varies purely or predominantly across Q_o (orthogonal to Q_c reset funnel)
        O = np.array(
            [(qo % 2) ^ (1 if (symmetry_break and qc == m_c - 1 and qo == 0) else 0)
             for qc in range(m_c) for qo in range(m_o)],
            dtype=int,
        )
    D = np.vstack([d0, d1, d2, d3])
    return D, O, 0


def build_hub_reset_cycle_automaton(
    m: int,
    reset_fan_in: int,
    hub_alt_shift: int,
    out_pattern: str = "tail_alt",
) -> tuple[np.ndarray, np.ndarray, int]:
    """Construct minimal m-state automaton with low-pi heavy-merge hub and fast outer cycle.

    State 0 acts as a partial reset attractor under letters 0 and 1, injecting strong
    backward reachability weight (W_c) relative to stationary distribution, while states
    {1..m-1} execute permutations whose binary output induces nearly orthogonal W_o.
    """
    assert m >= 6
    d0 = np.zeros(m, dtype=int)
    d1 = np.zeros(m, dtype=int)
    d2 = np.zeros(m, dtype=int)

    for q in range(m):
        # Action 0: first `reset_fan_in` states jump to hub 0; remainder rotate upward
        if q < reset_fan_in:
            d0[q] = 0 if q != 0 else 1
        else:
            d0[q] = 1 + ((q - 1 + hub_alt_shift) % (m - 1))

        # Action 1: second merge funnel from upper half into state 1 (dual-hub irreversibility)
        if q >= m - max(2, reset_fan_in // 2):
            d1[q] = 1 if q != 1 else 2
        else:
            d1[q] = (q + 1) % m

        # Action 2: permutation mixing all m states reversibly
        d2[q] = (q + 1) % m

    if out_pattern == "tail_alt":
        O = np.array([0] + [i % 2 for i in range(1, m)], dtype=int)
    elif out_pattern == "split_half":
        O = np.array([0] + [0 if i < (m + 1) // 2 else 1 for i in range(1, m)], dtype=int)
    elif out_pattern == "hub_correlated":
        O = np.array([1 if q in (0, 1) else 0 for q in range(m)], dtype=int)
    else:
        O = np.array([0 if q < 2 else (q % 2) for q in range(m)], dtype=int)
    return np.vstack([d0, d1, d2]), O, 0


def _score_no_id_candidate(
    D: np.ndarray,
    O: np.ndarray,
    s0: int = 0,
    min_pi: float = 0.01,
    min_k1_norm: float = 1e-3,
    min_k1_eigengap: float = 1e-3,
) -> tuple[tuple[int, float, float], bool, float]:
    """Fast lexicographic objective for Regime B (NO_id) mutation search."""
    k, m = D.shape
    nonconst_o = bool(O.min() != O.max())
    minimal, _, _ = is_minimal_automaton(D, O, s0=s0)
    is_irrev = any(len(set(D[a].tolist())) < m for a in range(k))
    sc_ok = is_strongly_connected(D)

    pi_min = 0.0
    pi_ok = False
    if sc_ok:
        pi = S81.visit_dist(D, s0, np.ones(k) / k, T=30, burn=5)
        pi_min = float(np.min(pi))
        pi_ok = bool(pi_min >= min_pi)

    ops = None
    k1_norm = 0.0
    k1_eigengap = 0.0
    max_comp = 1.0
    if minimal and nonconst_o and sc_ok and pi_min > 1e-12:
        ops = MP.master_operators(D, O.astype(float), pi)
        k1_norm, k1_eigengap = _eval_k1_metrics(ops)
        mats = candidate_matrices_from_ops(ops)
        pw_5 = pairwise_cosine_matrix(mats, CANDIDATES_5)
        max_comp = float(max(pw_5["WcWo"][c] for c in COMPETITORS_4))

    n_fails = (
        int(not minimal)
        + int(not nonconst_o)
        + int(not is_irrev)
        + int(not sc_ok)
        + int(not pi_ok)
        + int(ops is None or k1_norm < min_k1_norm)
        + int(ops is None or k1_eigengap < min_k1_eigengap)
    )
    obj = (n_fails, -min(pi_min, min_pi), max_comp)
    ok = n_fails == 0
    return obj, ok, max_comp


def _make_correlated_output(D: np.ndarray, s0: int, min_pi: float = 0.01) -> np.ndarray | None:
    """Construct binary output aligned to W_c's top eigenvector on the same transitions (D, s0)."""
    k, m = D.shape
    if not is_strongly_connected(D):
        return None
    pi = S81.visit_dist(D, s0, np.ones(k) / k, T=30, burn=5)
    if float(np.min(pi)) < min_pi:
        return None
    O_dummy = np.array([i % 2 for i in range(m)], dtype=int)
    ops = MP.master_operators(D, O_dummy.astype(float), pi)
    wc_sym = 0.5 * (ops["Wc"] + ops["Wc"].T)
    _, vecs = np.linalg.eigh(wc_sym)
    for col in (vecs[:, -1], -vecs[:, -1], vecs[:, -2], -vecs[:, -2]):
        order = np.argsort(col)
        for split in (m // 2, (m + 1) // 2, max(1, m // 3), min(m - 1, (2 * m) // 3)):
            O_cand = np.zeros(m, dtype=int)
            O_cand[order[split:]] = 1
            if O_cand.min() != O_cand.max():
                minimal, _, _ = is_minimal_automaton(D, O_cand, s0=s0)
                if minimal:
                    return O_cand
    return None


def _search_no_id_regime(
    seed: int,
    pool_sigs: set[tuple],
    max_comp_threshold: float,
    n_restarts: int = 40,
    n_steps: int = 250,
    target_eligible: int = 15,
    restart_offset: int = 0,
) -> tuple[list[dict], list[dict]]:
    """Deterministic multi-start mutation search for Regime B (NO_id, Dl=D)."""
    min_pi = 0.01
    min_k1_norm = 1e-3
    min_k1_eigengap = 1e-3
    candidates: list[dict] = []
    controls: list[dict] = []
    seen_sigs: set[tuple] = set()

    for local_idx in range(n_restarts):
        restart = restart_offset + local_idx
        rng = np.random.default_rng(seed + 1000 + restart)
        m = int(rng.choice([6, 7, 8]))
        k = int(rng.choice([3, 4, 5]))
        D = np.vstack([
            rng.permutation(m) if a == 0 else rng.integers(0, m, size=m)
            for a in range(k)
        ])
        O = np.array([i % 2 for i in range(m)], dtype=int)
        rng.shuffle(O)
        s0 = 0

        best_D = D.copy()
        best_O = O.copy()
        best_obj, best_ok, _ = _score_no_id_candidate(
            best_D, best_O, s0, min_pi=min_pi, min_k1_norm=min_k1_norm, min_k1_eigengap=min_k1_eigengap
        )
        best_eligible_pair: tuple[np.ndarray, np.ndarray, float] | None = None

        for _ in range(n_steps):
            cand_D = best_D.copy()
            cand_O = best_O.copy()
            if rng.random() < 0.72:
                a = int(rng.integers(0, k))
                s = int(rng.integers(0, m))
                cand_D[a, s] = int(rng.integers(0, m))
            else:
                s = int(rng.integers(0, m))
                cand_O[s] = 1 - cand_O[s]
            obj, ok, max_comp = _score_no_id_candidate(
                cand_D, cand_O, s0, min_pi=min_pi, min_k1_norm=min_k1_norm, min_k1_eigengap=min_k1_eigengap
            )
            if obj <= best_obj:
                best_D = cand_D
                best_O = cand_O
                best_obj = obj
                best_ok = ok
                if ok and (best_eligible_pair is None or max_comp < best_eligible_pair[2]):
                    best_eligible_pair = (cand_D.copy(), cand_O.copy(), max_comp)

        chosen_D, chosen_O = (
            (best_eligible_pair[0], best_eligible_pair[1]) if best_eligible_pair is not None else (best_D, best_O)
        )
        rec = evaluate_automaton(
            chosen_D,
            chosen_O,
            s0,
            family="no_id_mutation_search",
            params={"restart": restart, "m": m, "k": k},
            pool_sigs=pool_sigs,
            min_pi=min_pi,
            max_comp_threshold=max_comp_threshold,
            use_identity_letter=False,
            min_k1_norm=min_k1_norm,
            min_k1_eigengap=min_k1_eigengap,
            compute_strat=False,
        )
        if rec is not None:
            sig = rec.pop("_sig")
            if sig not in seen_sigs and (rec["eligible_le_080"] or rec["max_competitor_cos"] < 0.90):
                seen_sigs.add(sig)
                rec["id"] = f"no_id_mutation_search_{len(candidates):03d}"
                candidates.append(rec)

                O_ctrl = _make_correlated_output(chosen_D, s0, min_pi=min_pi)
                if O_ctrl is not None:
                    rec_c = evaluate_automaton(
                        chosen_D,
                        O_ctrl,
                        s0,
                        family="no_id_correlated_control",
                        params={"matched_to": rec["id"], "m": m, "k": k},
                        pool_sigs=pool_sigs,
                        min_pi=min_pi,
                        max_comp_threshold=max_comp_threshold,
                        use_identity_letter=False,
                        min_k1_norm=min_k1_norm,
                        min_k1_eigengap=min_k1_eigengap,
                        compute_strat=False,
                    )
                    if rec_c is not None:
                        sig_c = rec_c.pop("_sig")
                        if sig_c not in seen_sigs:
                            seen_sigs.add(sig_c)
                            rec_c["id"] = f"no_id_correlated_control_{len(controls):03d}"
                            controls.append(rec_c)

        n_elig = sum(1 for c in candidates if c["eligible_le_080"])
        if local_idx + 1 >= 20 and n_elig >= target_eligible:
            break

    return candidates, controls


def _summarize_bucket(records: list[dict]) -> dict:
    eligible = sorted([c for c in records if c["eligible_le_080"]], key=lambda r: r["max_competitor_cos"])
    all_sorted = sorted(records, key=lambda r: r["max_competitor_cos"])
    return {
        "n_evaluated": len(records),
        "n_eligible_le_080": len(eligible),
        "min_max_comp_cos": float(all_sorted[0]["max_competitor_cos"]) if all_sorted else None,
        "median_max_comp_cos": float(np.median([c["max_competitor_cos"] for c in all_sorted])) if all_sorted else None,
        "eligible_median_max_comp_cos": float(np.median([c["max_competitor_cos"] for c in eligible])) if eligible else None,
        "eligible_median_wc_over_wo": float(np.median([c["wc_over_wo"] for c in eligible])) if eligible else None,
        "eligible_median_cos_wc_wo": float(np.median([c["cos_wc_wo"] for c in eligible])) if eligible else None,
        "bottleneck_counts_eligible": {
            b: sum(1 for c in eligible if c["bottleneck_competitor"] == b)
            for b in COMPETITORS_4
        },
    }


def synthesize_out_of_pool(
    seed: int = 20261126,
    max_comp_threshold: float = 0.80,
    restart_offset_b: int = 0,
    n_restarts_b: int = 40,
    n_steps_b: int = 250,
    save_json: bool = True,
) -> dict:
    """Run Regime A (+id structural sweeps) and Regime B (NO_id mutation search) outside Spike 81 pool."""
    pool = S81.build_pool()
    pool_sigs = {canonical_aut_sig(np.asarray(A["D"]), A["O"], int(A["s0"])) for A in pool}

    candidates_a: list[dict] = []
    controls_a: list[dict] = []
    seen_sigs_a: set[tuple] = set()

    def maybe_record_a(rec: dict | None, bucket: list[dict]) -> None:
        if rec is None:
            return
        sig = rec.pop("_sig")
        if sig in seen_sigs_a:
            return
        seen_sigs_a.add(sig)
        rec["id"] = f"{rec['family']}_{len(bucket):03d}"
        bucket.append(rec)

    # Regime A.1: Skew-coupled product family & symmetry-budget sweep (+id)
    for m_c in (2, 3, 4):
        for m_o in (3, 4, 5):
            for skew in (0, 1, 2):
                for sym_break in (False, True):
                    D, O, s0 = build_skew_product_automaton(
                        m_c, m_o, skew_pairs=skew, correlated_output=False, symmetry_break=sym_break
                    )
                    rec = evaluate_automaton(
                        D,
                        O,
                        s0,
                        family="skew_product",
                        params={"m_c": m_c, "m_o": m_o, "skew": skew, "symmetry_break": sym_break},
                        pool_sigs=pool_sigs,
                        max_comp_threshold=max_comp_threshold,
                        use_identity_letter=True,
                        compute_strat=False,
                    )
                    maybe_record_a(rec, candidates_a)

                    D_c, O_c, s0_c = build_skew_product_automaton(
                        m_c, m_o, skew_pairs=skew, correlated_output=True, symmetry_break=sym_break
                    )
                    rec_c = evaluate_automaton(
                        D_c,
                        O_c,
                        s0_c,
                        family="correlated_control",
                        params={"m_c": m_c, "m_o": m_o, "skew": skew, "symmetry_break": sym_break},
                        pool_sigs=pool_sigs,
                        max_comp_threshold=max_comp_threshold,
                        use_identity_letter=True,
                        compute_strat=False,
                    )
                    maybe_record_a(rec_c, controls_a)

    # Regime A.2: Hub-reset + fast-cycle parameterized family (+id)
    for m in range(6, 12):
        for fan in range(2, m - 1):
            for shift in (1, 2, 3):
                for pat in ("tail_alt", "split_half", "two_hub_alt"):
                    D, O, s0 = build_hub_reset_cycle_automaton(m, fan, shift, out_pattern=pat)
                    rec = evaluate_automaton(
                        D,
                        O,
                        s0,
                        family="hub_reset_cycle",
                        params={"m": m, "reset_fan_in": fan, "shift": shift, "pattern": pat},
                        pool_sigs=pool_sigs,
                        max_comp_threshold=max_comp_threshold,
                        use_identity_letter=True,
                        compute_strat=False,
                    )
                    maybe_record_a(rec, candidates_a)

                D_c, O_c, s0_c = build_hub_reset_cycle_automaton(
                    m, fan, shift, out_pattern="hub_correlated"
                )
                rec_c = evaluate_automaton(
                    D_c,
                    O_c,
                    s0_c,
                    family="correlated_control",
                    params={"m": m, "reset_fan_in": fan, "shift": shift, "pattern": "hub_correlated"},
                    pool_sigs=pool_sigs,
                    max_comp_threshold=max_comp_threshold,
                    use_identity_letter=True,
                    compute_strat=False,
                )
                maybe_record_a(rec_c, controls_a)

    # Regime A.3: Bounded inverse-funnel search (+id)
    rng = np.random.default_rng(seed)
    for trial in range(1, 201):
        m = int(rng.integers(6, 11))
        k = int(rng.integers(3, 5))
        hub_size = int(rng.integers(1, max(2, m // 3)))
        D_rows = []
        for a in range(k):
            if a == 0:
                fan = int(rng.integers(max(3, m // 2), m))
                row = np.arange(m, dtype=int)
                row[:fan] = rng.integers(0, hub_size, size=fan)
                row[fan:] = (rng.permutation(m - fan) + hub_size) % m
            elif a == 1 and rng.random() < 0.7:
                row = (np.arange(m, dtype=int) + 1) % m
                merge_idx = rng.choice(m, size=max(2, m // 3), replace=False)
                row[merge_idx] = int(rng.integers(0, hub_size))
            else:
                row = rng.permutation(m)
            D_rows.append(row)
        D = np.vstack(D_rows)
        O = np.zeros(m, dtype=int)
        outer_vals = np.array([i % 2 for i in range(m - hub_size)], dtype=int)
        if rng.random() < 0.5:
            rng.shuffle(outer_vals)
        O[hub_size:] = outer_vals
        rec = evaluate_automaton(
            D,
            O,
            0,
            family="inverse_funnel_search",
            params={"trial": trial, "m": m, "k": k, "hub_size": hub_size},
            pool_sigs=pool_sigs,
            max_comp_threshold=max_comp_threshold,
            use_identity_letter=True,
            compute_strat=False,
        )
        if rec is not None and (rec["eligible_le_080"] or rec["max_competitor_cos"] < 0.90):
            maybe_record_a(rec, candidates_a)

    # Regime B: NO_id (Dl = D) mutation search with Spike-100 floors
    candidates_b, controls_b = _search_no_id_regime(
        seed=seed,
        pool_sigs=pool_sigs,
        max_comp_threshold=max_comp_threshold,
        n_restarts=n_restarts_b,
        n_steps=n_steps_b,
        restart_offset=restart_offset_b,
    )

    all_candidates = candidates_a + candidates_b
    all_controls = controls_a + controls_b

    eligible_a = sorted([c for c in candidates_a if c["eligible_le_080"]], key=lambda r: r["max_competitor_cos"])
    eligible_b = sorted([c for c in candidates_b if c["eligible_le_080"]], key=lambda r: r["max_competitor_cos"])
    eligible = sorted([c for c in all_candidates if c["eligible_le_080"]], key=lambda r: r["max_competitor_cos"])

    all_a_sorted = sorted(candidates_a, key=lambda r: r["max_competitor_cos"])
    all_b_sorted = sorted(candidates_b, key=lambda r: r["max_competitor_cos"])
    all_sorted = sorted(all_candidates, key=lambda r: r["max_competitor_cos"])
    ctrl_sorted = sorted(all_controls, key=lambda r: r["max_competitor_cos"])

    for rec in eligible[:25] + all_a_sorted[:10] + all_b_sorted[:10] + ctrl_sorted[:15]:
        attach_stratification(rec)

    summary_a = _summarize_bucket(candidates_a)
    summary_a_ctrl = _summarize_bucket(controls_a)
    summary_b = _summarize_bucket(candidates_b)
    summary_b_ctrl = _summarize_bucket(controls_b)

    out = {
        "seed": seed,
        "max_comp_threshold": max_comp_threshold,
        "n_candidates_evaluated": len(all_candidates),
        "n_eligible_le_080": len(eligible),
        "n_controls_evaluated": len(all_controls),
        "n_controls_eligible_le_080": sum(1 for c in all_controls if c["eligible_le_080"]),
        "summary_candidates": _summarize_bucket(all_candidates),
        "summary_correlated_controls": {
            "min_max_comp_cos": float(ctrl_sorted[0]["max_competitor_cos"]) if ctrl_sorted else None,
            "median_max_comp_cos": float(np.median([c["max_competitor_cos"] for c in all_controls])) if all_controls else None,
            "median_wc_over_wo": float(np.median([c["wc_over_wo"] for c in all_controls])) if all_controls else None,
            "median_cos_wc_wo": float(np.median([c["cos_wc_wo"] for c in all_controls])) if all_controls else None,
        },
        "regime_a_plus_id": {
            "summary": summary_a,
            "controls_summary": {
                "n_evaluated": summary_a_ctrl["n_evaluated"],
                "n_eligible_le_080": summary_a_ctrl["n_eligible_le_080"],
                "min_max_comp_cos": summary_a_ctrl["min_max_comp_cos"],
                "median_max_comp_cos": summary_a_ctrl["median_max_comp_cos"],
                "median_wc_over_wo": float(np.median([c["wc_over_wo"] for c in controls_a])) if controls_a else None,
                "median_cos_wc_wo": float(np.median([c["cos_wc_wo"] for c in controls_a])) if controls_a else None,
            },
            "top_candidates": all_a_sorted[:10],
        },
        "regime_b_no_id": {
            "min_pi": 0.01,
            "min_k1_norm": 1e-3,
            "min_k1_eigengap": 1e-3,
            "summary": summary_b,
            "controls_summary": {
                "n_evaluated": summary_b_ctrl["n_evaluated"],
                "n_eligible_le_080": summary_b_ctrl["n_eligible_le_080"],
                "min_max_comp_cos": summary_b_ctrl["min_max_comp_cos"],
                "median_max_comp_cos": summary_b_ctrl["median_max_comp_cos"],
                "median_wc_over_wo": float(np.median([c["wc_over_wo"] for c in controls_b])) if controls_b else None,
                "median_cos_wc_wo": float(np.median([c["cos_wc_wo"] for c in controls_b])) if controls_b else None,
            },
            "eligible_automata": eligible_b,
        },
        "eligible_automata": eligible,
        "top_non_eligible_near_misses": [c for c in all_sorted if not c["eligible_le_080"]][:15],
        "representative_controls": ctrl_sorted[:15],
    }
    if save_json:
        OUT_JSON.write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    res = synthesize_out_of_pool()
    print(json.dumps({
        "n_candidates_evaluated": res["n_candidates_evaluated"],
        "n_eligible_le_080": res["n_eligible_le_080"],
        "n_controls_evaluated": res["n_controls_evaluated"],
        "n_controls_eligible_le_080": res["n_controls_eligible_le_080"],
        "regime_a_plus_id_summary": res["regime_a_plus_id"]["summary"],
        "regime_a_controls_summary": res["regime_a_plus_id"]["controls_summary"],
        "regime_b_no_id_summary": res["regime_b_no_id"]["summary"],
        "regime_b_controls_summary": res["regime_b_no_id"]["controls_summary"],
    }, indent=2))
