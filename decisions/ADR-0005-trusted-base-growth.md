# ADR-0005: How large the trusted Python kernel may grow

**Status:** proposed (for Bruno) · **Date:** 2026-12-04 · **Revisits:** ADR-0002 ("revisit when the kernel grows past roughly 300 lines")

## Context

ADR-0002's trigger has fired. The trusted Python base is now three stdlib-only files that mint `Verdict`s with one shared token:

| file | lines | checks |
|---|---|---|
| `cerp/kernel.py` | 473 | exhaustive equivalence and task equivalence over 7 artifact kinds; RUP certificates; counterexample replay |
| `cerp/kernel_lts.py` | 169 | bisimulation, trace and completed-trace certificates, distinguishing formulas, deadlock witnesses |
| `cerp/kernel_bounds.py` | 344 | "not a threshold function" and "not two halfspaces" lower-bound certificates |

That is 986 lines in total, against the 220 that ADR-0002 described.

Some of these checks also have a Lean route:
- `Cerp.lean`: the equivalence deciders, RUP, Tseitin, LRAT, and threshold nets;
- `Bounds.lean`: soundness of the not-threshold certificate; parity3 and parity4 are not two halfspaces.

The audit (`AUDIT.md`, N5) flagged the growth as undecided.

## Options

1. **Accept the size, with rules.** Each file stays a small, independent checker: stdlib only, its own evaluators, no import from untrusted modules. The rule from `tests/test_kernel.py` is extended to all three files. A new checker gets its own file and an adversarial test that a wrong certificate is rejected.
2. **Freeze the Python kernel and move new checks behind Lean.** New certificate kinds are checked only by a Lean decider proved correct, through `lean_bridge`. Python keeps what it has.
3. **Shrink.** Remove any Python check that already has a proved Lean equivalent, so Python becomes a fast pre-filter and Lean the only minting authority.

## Recommendation

**Option 1 now, with option 2 for anything new that touches proofs.**
- **Why not option 3:** Lean checks are slow. For example, the threshold-net LRAT route takes minutes per net. Python verdicts are used in every experiment.
- **What option 2 adds:** it caps further growth where a Lean route is affordable.
- **Concrete rule:** a new checker in the Python kernel needs (a) an entry in this ADR's table, (b) the stdlib-only import test, and (c) a mutation test showing a wrong certificate fails.

## Consequences

- The import-independence test should be extended from `kernel.py` to `kernel_lts.py` and `kernel_bounds.py`. They import only `kernel`'s token and Verdict.
- `AUDIT.md` N5 is closed by this ADR once Bruno accepts or amends it.
