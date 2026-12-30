# "01_GRH_17M_Lean_Paradox_and_Autopsy_EN" — yth, 2026-11-22 (web monograph PDF, 52 pp)

- **Source:** yuyoyth.github.io/lean-grh-flt-ns-counterexamples/en/01_GRH_17M_Lean_Paradox_and_Autopsy_EN.pdf. Owner link: Scholar alert, 2026-12-30 batch (canonical URL; tracking parameters kept local).
- **Read: PARTIAL.**
  - Read in full: Chapter 5, the source-code and dependency-graph verification of a 17,374,215-line Lean 4 "GRH" repository (text-extraction lines 2781–3520, pp. ≈ 19–26).
  - Read: the Chapter 1 opening (pp. 1–2).
  - Not read in full: Chapters 2–4, the rest of Chapter 6, and Appendix A. These are dense, idiosyncratic "self-collision" and "remainder fiber" exposition.
  - It stays OPEN/PARTIAL under rule 22.

## What it reports (Chapter 5, with locations)

- **Byte-level audit** (§5.1, pp. 19–21): original commit 40e56bab… (175,187 files) against a community-pruned commit f1f6d654… (10,724 modules deleted, 23 modified). Ten core modules in the dependency cone had their proofs "rewritten and drastically compressed", e.g. 8,029 → 45 lines.
- **Five target theorems** (§5.2, pp. 21–22): Mathlib's `RiemannHypothesis`, critical-line forms, and Dirichlet-L nonvanishing for Re s > 1/2. All are derived from one upstream theorem `UpperTheory.FinalTheorems.everyCharacter`.
- **Six verification schemes with live receipts** (§5.3, pp. 22–24):
  1. probe statements: a mirror conclusion is rejected; stripping a guard makes the statement false;
  2. `#print` the definitions and check the convergence guards;
  3. a full dependency-cone axiom and metaprogramming audit: the axiom set is only {propext, Quot.sound, Classical.choice};
  4. a minimum vertex cut of 8 declarations between the Euler-product sources and the targets (§5.4, pp. 24–25);
  5. countermodel ("Trojan") injection;
  6. finite arithmetic checks.
- **Frontend-bypassing metaprogramming** (§5.5, pp. 25–26):
  - a custom tactic `kexactB` assigns metavariables via `g.assign` with expected type `none`, skipping elaborator type checks;
  - 62 of the 66 caller modules (1,816 declarations) lie inside the target's dependency cone;
  - `kcopy` and `copyAll` (low-level `addDecl`) are also present;
  - a negative control shows the kernel still rejects an overt True → False assignment, so the whole burden rests on the kernel.
- **Reflexive mutual inductives** made external checkers (con-leche, con-ron) abort with exit code 2; updated versions reportedly accepted them.
- **Unverified claim:** Lean v4.33.1 predates runtime refcount fixes in v4.34.1 (PR #15241, a use-after-free "could be exploited … to produce an axiom-free proof of False"; PR #15289). Taken from this document only; not checked against Lean's release notes.

## Assessment

- The surrounding mathematical narrative (Chapters 1–4) is idiosyncratic. It was not evaluated in full, so no claim about GRH or the repository's correctness is adopted here.
- The audit *methodology* in Chapter 5 is concrete and transferable.

## Fit with semplex (verification hygiene)

- **Lesson:** `#print axioms` is necessary but not sufficient. A kernel-checked proof can still route through frontend-bypassing metaprogramming, and a statement can silently differ from the intended mathematics (missing guards, Scheme 1C).
- **Applied now (2026-12-30).**
  - Our `proofs/lean/*.lean` were grepped for `native_decide`, `implemented_by`, `addDecl`, `.assign`, `unsafe`, `axiom`, `sorry`, `admit` and `@[extern]`. There are no code occurrences; all hits are in comments.
  - Our Lean proofs use only core tactics (`omega`, `simp`, `split`, `cases`). `CHECK_LOG.txt` already records `#print axioms` for each theorem.
- **Next actions:**
  1. Run an independent kernel replay (`lean4checker`) on the semplex Lean modules.
  2. Audit each Lean statement against its prose theorem, as a guard check. Example: `BoxRed.dot` treats a shorter `y` as zeros; that convention must be stated wherever `box_reduction` is cited.
  3. Record the toolchain version (v4.12.0) and check it for known soundness fixes.
- **Route:** Synesism/Egon (formal verification practice) for full integration.
