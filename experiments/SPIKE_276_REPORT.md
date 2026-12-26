# Spike 276: is the learning coefficient the same invariant at the finite-field, p-adic and real places? Reduced-rank regression (Copy-Frobenius CF6)

**Date:** 2026-12-26 · **Status:** pre-registered (this commit, before any run) · **Programme:** `research/COPY_FROBENIUS_PROGRAMME.md`, conjecture CF6, first move 3.

## Question

CF6 says a task's learning exponent exists at every place and these are components of one invariant. Reduced-rank regression (RRR), K(A, B) = ‖BA − C‖², is closed form at the real place.

**Prior art found while preparing, recorded before the run.** Treisman (arXiv 2612.21638, 14 Dec 2026, read pp. 1–4) proves by counting arcs that 2λ = r(N + M − r) + g*(M − r, N − r, H − r). Here g*(m, n, h) = min over k = 0…min(n, h) of k² − k(m − |n − h|) + m·min(n, h). He also proves that 2λ equals the codimension of the true parameter set {BA = C}, and that this agrees with Aoyagi–Watanabe (2005) in all cases.

This spike is therefore an **independent computational check** of that identity at two further places:
- the finite-field place (point counts over F_q);
- the p-adic place (counts modulo p^k).

The real place is Treisman's formula.

## Setup

- **Model.** A ∈ Mat_{H×M}, B ∈ Mat_{N×H}, C = diag(1, …, 1, 0, …) of rank r (N × M). d = H(M + N).
- **Cases.** All (M, N, H, r) with M, N ≤ 3, 1 ≤ H ≤ 2, H·M ≤ 4, r ≤ min(H, M, N), and d ≤ 12.
- **Real place.** 2λ_∞ from Treisman's Theorem A. It is cross-checked against the Aoyagi–Watanabe four-case formula as recalled, and any disagreement is reported.
- **Finite-field place.** The exact count N(q) = #{(A, B) ∈ F_q : BA = C}, from the closed form Σ_{k=r}^{min(H,M)} [M−r choose k−r]_q · Π_{i<k}(q^H − q^i) · q^{N(H−k)}. The closed form is verified against brute force at q = 2 for every case with d ≤ 8. codim_q = d − deg_q N(q).
- **p-adic place.** N_k = #{(A, B) mod p^k : BA ≡ C}, by enumerating A mod p^k and counting B through the Smith normal form, for p = 2 (k ≤ 5) and p = 3 (k ≤ 3). The exponent estimate is e_k = d − log_p(N_{k+1}/N_k) at the largest available k.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H276.1 | Finite-field place = real place: the count exponent is the learning coefficient | codim_q = 2λ_∞ in every case | Any case differs |
| H276.2 | p-adic place = real place | \|e_K − 2λ_∞\| ≤ 0.5 in every case at both p = 2 and p = 3 | Some case has \|e_K − 2λ_∞\| > 1.0 at both primes |

Anything between the bounds is NEITHER. Also reported: the full e_k sequences, Treisman's multiplicity θ (θ = 2 slows convergence by about log_p((k+1)/k)), and every disagreement between Treisman's formula and the recalled Aoyagi–Watanabe formula.

**What a verdict means.** Both holding is an independent check of Treisman's identity at two more places. For RRR, all three places would then see one invariant (CF6's identification), and the learning coefficient would be a codimension (CF2 at the real place). A break points to an error in the theorem, in the formula transcription, or in the counting code; it would be investigated before any reading.

## Results

(to be filled after the run)
