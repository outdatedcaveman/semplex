# Spike 273: is bounded duplication necessary for uniform normalisation? (spectral bridge B3, on Synesism F-12)

**Date:** 2026-12-26 · **Status:** answered (pre-registered in 738a2a1; verdicts below) · **Programme:** `research/SPECTRAL_PROGRAM.md`, bridge B3 · **Uses:** Synesism F-12 checkers (`hott-ultimate/literature/checks/` on branch `claude-code/syntax-semantics`: `omega_linear_closure.py`, `static_criterion.py`, `two_duplicators.py`, `finite_pool.py`).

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

Run on 2026-12-26 on Bruno's PC (the F-12 checkers live there), with the script byte-identical to this repository's `experiments/spike273.py`.
- Command: `python -X utf8 -u spike273.py <checks dir> spike273.json`.
- Run time: 34 s for k = 2, 65 s for k = 3.
- Output: `experiments/results/spike273.json`. It was copied over with LF line endings. The PC original has CRLF endings, sha256 `9c3fa315…`.
- One field was changed by hand: the run wrote `"H273.2": "SCORED BY HAND"`, as the pre-registration specified, and that field now records the hand verdict.

| k | configurations | explorations | capped | uniformly SN | uniformly non-meeting | exceptions |
|---|---|---|---|---|---|---|
| 2 | 358 | 16,739 | 20 | 234 | 126 | **108** |
| 3 | 264 | 35,004 | 20 | 48 | 12 | **36** |

- Capped fraction: 40 / 51,743 = 0.08% (bar ≤ 5%).
- Every uniformly non-meeting configuration is uniformly SN, as F-12's proved direction requires.
- The converse fails often: 46% of uniformly SN configurations at k = 2 are not uniformly non-meeting, and 75% at k = 3.

### H273.1: BROKEN

- There are 144 exceptions (108 at k = 2, 36 at k = 3). The broken bar is "at least one".
- The smallest exception, checked by hand, is c = λx. K₀ (K₁ x) with K₀ = K₁ = δ = λz. z z.
  - The plugged term is λx. δ (δ x).
  - Its redex δ (δ x) is a meeting in F-12's own sense (`two_duplicators.bad_redexes`): δ uses z twice, and the argument δ x contains a binder used twice.
  - Yet every reduction ends in λx. (x x)(x x). If the inner redex fires first, the steps are δ (x x) → (x x)(x x). If the outer one fires first, they are (δ x)(δ x) → … → (x x)(x x).
  - The term is SN for this choice and, per the run, for every choice in the pool.
- So uniform normalisation does not imply bounded duplication on this fragment.

### H273.2: BROKEN

The criterion: every exception's meeting lies inside a closed subterm (the `Cls` shape).

- The run stored the first 20 exceptions per k, 40 in all. Each was checked by hand: plug the meeting choice, locate the first meeting redex, then ask whether it is closed and what its copied argument normalises to.
  - The classification was double-checked by a scratch script (not part of the spike): plug, find `bad_redexes`, test closedness, normalise the argument.
  - 2 of 40 are `Cls`: K₀ (K₁ (λx.x)) with δ, δ. The whole term is closed, and the copied argument δ I normalises to I.
  - 38 of 40 are not `Cls`. The meeting redex has a variable bound outside it free in it, as in λx. δ (δ x) above.
- One non-`Cls` exception breaks H273.2, and 38 of the 40 inspected are non-`Cls`.
- The other 104 exceptions were not stored. The verdict does not depend on them.

### Post hoc observation (not a verdict)

All 38 open exceptions share one shape:
- the copied argument normalises to a **neutral** term, an application headed by a variable bound outside the redex (x x, x y, x δ …);
- so its copies are never abstractions and never fire against each other.

The 2 closed ones copy a term that normalises to the identity.

The pattern is "a copier copies a copier, but the copy is stuck or harmless". It suggests a refined condition: *non-meeting modulo neutral copies*, i.e. a meeting counts only when the copied argument can reduce to an abstraction. That condition would have to be tested as a necessary condition for uniform SN in a new, pre-registered spike. It is not established here.

## What the verdicts mean

**For F-12.**
- The sufficient direction (non-meeting ⇒ SN, proved) stands.
- Its converse is false uniformly, on the smallest configurations.
- Non-meeting is therefore strictly stronger than uniform normalisation. Any characterisation of uniform safety by meetings alone needs the refinement above, or something like it.

**For bridge B3.** The spectral reading "normalisation ⇔ bounded duplication" is **refuted on this fragment** as stated: only the sufficient direction survives. Whether the equivalence holds with duplication measured on interacting (non-neutral) copies is open and is the next B3 test.
