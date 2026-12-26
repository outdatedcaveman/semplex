# Spike 273: is bounded duplication necessary for uniform normalisation? (spectral bridge B3, on Synesism F-12)

**Date:** 2026-12-26 · **Status:** pre-registered (this commit, before any run) · **Programme:** `research/SPECTRAL_PROGRAM.md`, bridge B3 · **Uses:** Synesism F-12 checkers (`hott-ultimate/literature/checks/` on branch `claude-code/syntax-semantics`: `omega_linear_closure.py`, `static_criterion.py`, `two_duplicators.py`, `finite_pool.py`).

## Question

Bridge B3 reads normalisation of a calculus with copying as a spectral statement: a run normalises when duplication stays bounded.

On F-12's untyped testers, bounded duplication is F-12's **non-meeting** condition H: no reduct contains a redex (λy.b) N with y used ≥ 2 times and N non-linear, i.e. no copier ever copies a copier. F-12 has already proved the sufficient direction: non-meeting ⇒ SN (`P0NonMeetingDuplicators`).

The spectral reading predicts that the converse holds uniformly. If a tester normalises for **every** choice of duplicators, then it is non-meeting for every choice. F-12's "uniform safety" builds H into its definition, so it never tested this.

## Setup

- **Configurations:** k-slot configurations, i.e. β-normal forms using constants K₀..K_{k−1} once each, exactly as `finite_pool.normal`.
  - k = 2: configurations up to size 10;
  - k = 3: configurations up to size 9.
- **Duplicator pool:** every λz.b with b linear in its own binders and z used ≥ 1 times, up to size 6 (`finite_pool.duplicators(6)`).
- **Per configuration and choice:** the whole reduction graph by `two_duplicators.explore` (cap 6,000 states, size 250), giving (H, SN).
- **Uniformly SN:** SN for every choice in the pool, with no capped exploration.
- **Uniformly non-meeting:** H for every choice.
- **Exception:** a configuration that is uniformly SN but not uniformly non-meeting, i.e. it normalises for every choice although some choice makes a copier copy a copier.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H273.1 | Uniform normalisation implies bounded duplication | Zero exceptions for k = 2 and k = 3, and capped explorations ≤ 5% of all explorations | At least one exception, for either k |
| H273.2 | The converse fails only through inert copies | Every exception (if any) has its meeting inside a closed subterm that never interacts with the rest (F-12's `Cls` shape: a linear context around closed redexes) | Some exception has a meeting that is not inert |

Anything between the bounds is NEITHER. H273.2 is scored only if H273.1 breaks. Each exception is checked by hand against the `Cls` description and the check is reported in full.

**What a verdict means for B3.** If H273.1 holds, normalisation and bounded duplication coincide uniformly on this fragment, which is the spectral reading. If it breaks only through inert copies (H273.2 held), the reading survives once "bounded" is measured on interacting copies only. If it breaks otherwise, B3's equivalence is false here and only the sufficient direction (already proved) survives.

## Results

(to be filled after the run)
