"""Null hierarchy and candidate-agreement check for Gram-alignment claims.

Every claim of the form "the learned Gram aligns with operator A (cosine c)" must state what c would be by chance,
and whether A can be told apart from its competitors at all. That is the promotion checklist in
claims/PROPOSED_TRIAGE_2026-11-25.md (item 2), and the null hierarchy N0-N6 proposed in
research/LITERATURE_EVALUATION_2026-11-26.md section 5.

Conventions: matrices live in sqrt(pi)-weighted coordinates. They are compared after projection onto the centred
subspace im(P_perp), P_perp = I - u u^T with u = sqrt(pi)/||sqrt(pi)||. Similarity is the Frobenius cosine.

Nulls (each returns draws of a random matrix B; the null distribution is cos(target, B)):
  N0 random features:   G = P X X^T P with X ~ N(0, 1)^(m x h)        (chance level of a random representation)
  N1 eigvec random:     Q diag(spec(A)) Q^T, Q Haar on im(P_perp)     (keeps A's spectrum, scrambles its directions)
  N2 rank matched:      Wishart with the effective rank of A           (keeps only how spread A's spectrum is)
  N3 marginal scaling:  P D A D P, D = diag(exp(s z)), z ~ N(0, 1)      (perturbs per-state scale; a robustness null)
  N4 eigval permuted:   V diag(perm(spec(A))) V^T                      (keeps A's directions, scrambles their weights)
  N5 state identity:    P_perp itself (a fixed matrix, one value)     (the isotropic state code: "just keep states apart")
  N6 state relabel:     P (S A S^T) P, S a random state permutation   (keeps A's structure, scrambles which state is which)

N0, N1, N2, N6 are chance nulls; N3 is a robustness check; N4 and N5 are structural baselines. Report them separately.
"""

from __future__ import annotations

import numpy as np

NULLS = ("N0", "N1", "N2", "N3", "N4", "N5", "N6")


def centred_projector(pi: np.ndarray) -> np.ndarray:
    pi = np.asarray(pi, dtype=float)
    u = np.sqrt(pi) / np.linalg.norm(np.sqrt(pi))
    return np.eye(len(pi)) - np.outer(u, u)


def _basis(pi):
    P = centred_projector(pi)
    ev, V = np.linalg.eigh(P)
    return P, V[:, ev > 0.5]


def cos(A: np.ndarray, B: np.ndarray) -> float:
    a, b = np.linalg.norm(A), np.linalg.norm(B)
    return 0.0 if a < 1e-12 or b < 1e-12 else float(np.sum(A * B) / (a * b))


def _sym_centre(A, P):
    A = 0.5 * (np.asarray(A, float) + np.asarray(A, float).T)
    return P @ A @ P


def effective_rank(A: np.ndarray) -> float:
    """Participation ratio (sum |l|)^2 / sum l^2 of the eigenvalues."""
    lam = np.abs(np.linalg.eigvalsh(0.5 * (A + A.T)))
    return float(lam.sum() ** 2 / max((lam ** 2).sum(), 1e-300))


def _haar(k, rng):
    Z = rng.standard_normal((k, k))
    Q, R = np.linalg.qr(Z)
    d = np.sign(np.diag(R)); d[d == 0] = 1.0
    return Q * d


def null_draws(A: np.ndarray, pi: np.ndarray, kind: str, draws: int = 2000, rng=None, hidden: int = 64,
               scale_sd: float = 0.5) -> np.ndarray:
    """Cosines cos(A, B) for B drawn from null `kind`. A is the target operator (or the learned Gram)."""
    rng = np.random.default_rng(0) if rng is None else rng
    P = centred_projector(pi)
    Ac = _sym_centre(A, P)
    if kind == "N5":
        return np.array([cos(Ac, P)])
    return np.array([cos(Ac, B) for B in _null_mats(Ac, pi, kind, draws, rng, hidden, scale_sd)])


def summarise(observed: float, draws: np.ndarray) -> dict:
    draws = np.asarray(draws, float)
    return {"observed": float(observed), "median": float(np.median(draws)), "p95": float(np.percentile(draws, 95)),
            "p_upper": float((1 + np.sum(draws >= observed)) / (1 + len(draws))), "n": int(len(draws))}


def candidate_agreement(candidates: dict, pi: np.ndarray) -> dict:
    """Pairwise cosines between candidate operators, after centring. Two candidates whose cosine exceeds the
    discrimination threshold cannot be told apart by an alignment score."""
    P = centred_projector(pi)
    C = {k: _sym_centre(v, P) for k, v in candidates.items()}
    keys = list(C)
    return {a: {b: cos(C[a], C[b]) for b in keys} for a in keys}


def alignment_report(G: np.ndarray, candidates: dict, pi: np.ndarray, target: str, draws: int = 2000,
                     threshold: float = 0.80, rng=None, include_state_identity: bool = True) -> dict:
    """Everything the checklist asks for, for one learned Gram G and one hypothesised target.

    - cos(G, each candidate), and the margin of the target over the best competitor;
    - the chance nulls N0, N1, N2, N6 for cos(G, target) (null matrices are built from the target);
    - the structural baselines: N4 (target's directions with scrambled weights) and N5 (state identity);
    - candidate agreement: competitors whose cosine with the target exceeds `threshold` make the test
      non-discriminating, and this is flagged.
    """
    rng = np.random.default_rng(0) if rng is None else rng
    P = centred_projector(pi)
    cands = dict(candidates)
    if include_state_identity and "state_identity" not in cands:
        cands["state_identity"] = P
    Gc = _sym_centre(G, P)
    cosines = {k: cos(Gc, _sym_centre(v, P)) for k, v in cands.items()}
    comp = {k: v for k, v in cosines.items() if k != target}
    best = max(comp, key=comp.get) if comp else None
    agree = candidate_agreement(cands, pi)
    close = sorted(k for k in cands if k != target and agree[target][k] > threshold)
    A = cands[target]
    Ac = _sym_centre(A, P)
    nulls = {}
    for kind in ("N0", "N1", "N2", "N6"):
        # null for the target: random B against the learned G, built to match the target where the null says so
        d = np.array([cos(Gc, B) for B in _null_mats(Ac, pi, kind, draws, rng)])
        nulls[kind] = summarise(cosines[target], d)
    d4 = np.array([cos(Gc, B) for B in _null_mats(Ac, pi, "N4", draws, rng)])
    nulls["N4"] = summarise(cosines[target], d4)
    nulls["N5"] = {"observed": cosines[target], "value": cos(Gc, P)}
    return {"target": target, "cosines": cosines, "best_competitor": best,
            "margin": cosines[target] - (comp[best] if best else 0.0),
            "nulls": nulls, "candidate_agreement": agree, "non_discriminating_against": close,
            "discriminating": not close}


def _null_mats(Ac, pi, kind, draws, rng, hidden=64, scale_sd=0.5):
    P, Q0 = _basis(pi)
    m, k = len(pi), Q0.shape[1]
    lam = np.linalg.eigvalsh(Q0.T @ Ac @ Q0)
    _, V = np.linalg.eigh(Q0.T @ Ac @ Q0)
    r_eff = max(1, int(round(effective_rank(Ac))))
    for _ in range(draws):
        if kind == "N0":
            X = P @ rng.standard_normal((m, hidden)); yield X @ X.T
        elif kind == "N1":
            Q = Q0 @ _haar(k, rng); yield Q @ np.diag(lam) @ Q.T
        elif kind == "N2":
            X = Q0 @ rng.standard_normal((k, r_eff)); yield X @ X.T
        elif kind == "N3":
            D = np.diag(np.exp(scale_sd * rng.standard_normal(m))); yield P @ D @ Ac @ D @ P
        elif kind == "N4":
            yield Q0 @ V @ np.diag(rng.permutation(lam)) @ V.T @ Q0.T
        elif kind == "N6":
            S = np.eye(m)[rng.permutation(m)]; yield P @ S @ Ac @ S.T @ P
        else:
            raise ValueError(kind)
