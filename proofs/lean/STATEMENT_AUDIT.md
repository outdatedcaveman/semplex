# Lean statement audit and kernel replay (2026-12-30)

This was prompted by the GRH-17M Lean autopsy (reference round 2026-12-30, `research/references/2026-12-30/GRH17M-lean-autopsy.md`). There, a "proof" was accepted through frontend tricks, while the statements were also not what the prose claimed. This audit checks both failure modes for semplex.

## 1. Frontend-bypass grep (2026-12-30)

- **Search:** every `*.lean` file here was searched for `native_decide`, `implemented_by`, `addDecl`, `.assign`, `unsafe`, `axiom`, `sorry`, `admit` and `@[extern]`.
- **Result:** hits occur only in comments ("admits", "no sorry"), in 8 files. No declaration uses any of these constructs.

## 2. Independent kernel replay

- **Tool:** `lean4checker`, built from leanprover/lean4checker at tag v4.12.0, matching `lean-toolchain`.
- **Procedure:** every module is compiled to `.olean` in a scratch copy. Then `lean4checker --fresh <Module>` re-checks every constant in a fresh kernel environment, Init included.
- **Positive control:** lean4checker's own `AddFalse` test inserts a theorem `false : False` by modifying the environment directly. It compiles, and the replay rejects it: "(kernel) declaration type mismatch", exit code 1.

- **Result: all 112 modules are accepted (exit code 0)** by `lean4checker --fresh`.
  - The per-module exit codes are in `REPLAY_2026-12-30.tsv`.
  - The sources were byte-identical to this directory at the time of the run (checked with `cmp`).
  - The run was interrupted once, by a 2-hour job limit after 103 modules. The remaining 9 modules were then replayed separately.
- **What this rules out.** It rules out environment-level tricks: declarations inserted without kernel checking, of the kind the GRH autopsy describes.
- **What it does not establish.** It cannot show that a statement means what the prose says; §3 covers that.

## 3. Statements against prose (theorems cited in `research/PAPER_DRAFT.md`)

| Prose claim | Lean | Match |
|---|---|---|
| Theorem 15, box case: all 2^u subset sums of an integer vector lie in [−b, a] iff pos v ≤ a and neg v ≤ b | `BoxRed.box_reduction` over `List Int`, all `List Bool` selectors (a shorter selector leaves the rest unselected) | **Exact**. Theorem 15 is a grid (ℤ^w) statement. |
| Theorem 12: "the no-compensation step is machine-checked" | `NoComp.and_gate` (AND gate, OR- and NAND-type literals); `NoComp.or_gate` (OR gate, one-point literal tables); `or_unit_slack`; `slack_budget` | **Partial.** Only two representative gate/literal configurations are checked, and the others rest on the paper proof. The prose was corrected on 2026-12-30 to say so. |
| Theorem 18′, cube case: correct for every sign pattern iff ‖v‖₁ ≤ margin | `DualCube.dual_cube` over `List Int` | **Integer instance.** The prose theorem is for real weights. The argument is the same (attainment at sign(v)), but only ℤ, and ℚ by scaling, is machine-checked. |
| Theorem 23, outer-box step: a unit is constant once its shift leaves (−pos a − b, neg a − b] | `OuterBox.const_on`, `const_off`, `window` over `Int` | **Integer instance** of the real-weight step. The real case is the paper proof. |
| Theorems 3–6 (`NetworkWalk`, `NetworkTheorem4`, `Freezing`) | as listed in `research/NETWORK_CODIMENSION.md` | That document already states its scope ("combinatorial core", "edge corollaries", "core only"). Not re-audited in this round. |

## Verdict

- No frontend bypass.
- Kernel replay: all 112 modules accepted.
- One overstatement in the prose, now corrected (Theorem 12). Two statements are machine-checked only as integer instances of real-weight claims; this is now recorded, and none of them were described as covering the reals.
