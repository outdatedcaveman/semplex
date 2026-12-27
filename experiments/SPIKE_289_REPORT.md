# Spike 289: does a run normalise iff no copier copies a copier? (bridge B3 refined; follows Spike 273)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in 2cc98b3; verdicts below) · **Follows:** Spike 273 (P444) · **Programme:** `research/SPECTRAL_PROGRAM.md` (bridge B3); also the basin switch required by AGENTS.md rule 6 after Spikes 274–288 on the counting front.

## Question

Spike 273 refuted "uniform normalisation ⇒ uniform non-meeting" for Synesism F-12's duplicator testers: 144 exceptions. F-12's meeting condition flags any redex (λy.b) N with y used ≥ 2 times and N non-linear. Post hoc, every open exception copied a *neutral* term, so its copies never fire. The two closed ones copied a term that reduces to the identity.

The refined condition counts only copies that can do harm:
- A redex (λy.b) N with y used ≥ 2 times is an **active meeting** if N's normal form is a duplicator, i.e. an abstraction λz.b′ with z used ≥ 2 times in b′. In words, a copier copies a copier.
- Copies of neutral terms or of linear abstractions (such as I) are inert.
- If N has no normal form within the bound, the meeting is *undecided*.

The codimension theorem (`research/CODIMENSION_THEOREM.md`) shows the same distinction on the counting side: inert material attaches without effect, and only active duplication changes the count.

## Setup

- **Pool.** Configurations and duplicator pool exactly as Spike 273: k = 2 (size ≤ 10), k = 3 (size ≤ 9), duplicators up to size 6.
  - Spike 273 stopped early once a configuration had failed both tests; here every (configuration, choice) pair is explored.
- **Exploration.** The whole reduction graph, as `two_duplicators.explore`: cap 6,000 states, size 250, cycle ⇒ not SN. Each reachable state is checked for active and undecided meetings.
- **Normal form of N.** Leftmost-outermost reduction, at most 300 steps and size 400.
- **Execution.** On Bruno's PC, where the F-12 checkers live; the script is `experiments/spike289.py`.

## Hypotheses and kill criteria (per exploration, over all non-capped explorations)

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H289.1 | Necessity: a normalising run has no active meeting | 0 SN explorations with an active meeting, and capped ≤ 5% of explorations | ≥ 1 SN exploration with an active meeting |
| H289.2 | Sufficiency: a run with no active or undecided meeting normalises | 0 non-SN explorations without active or undecided meetings, and capped ≤ 5% | ≥ 1 such exploration |

Between the bounds is NEITHER. Also reported:
- explorations with only undecided meetings;
- the number of SN explorations with meetings in F-12's sense, which Spike 273's condition flags but this one does not;
- examples.

**What a verdict means.**
- **Both hold:** on this fragment, normalisation is *exactly* the absence of active duplication. B3's equivalence, refuted as stated in Spike 273, would hold once duplication is measured on active copies.
- **H289.1 breaks:** harmless runs can copy duplicators.
- **H289.2 breaks:** runs can diverge without ever copying a duplicator.

## Results

**Execution change, recorded before the verdicts.** The PC had 1.2 GB of free RAM, so the run was moved to the cloud container. The four F-12 checker modules were copied byte-for-byte from the PC; their sha256 hashes are in `experiments/results/spike289_checks.sha256`. They reproduce Spike 273's configuration counts exactly: 358 for k = 2 and 264 for k = 3. The script is unchanged.

Command: `python experiments/spike289.py <checks> experiments/results/spike289.json`. Run time: 24 s for k = 2 and 289 s for k = 3.

| | k = 2 | k = 3 | total |
|---|---|---|---|
| explorations | 22,912 | 135,168 | 158,080 |
| capped | 714 | 13,668 | 14,382 (9.1%) |
| SN | 21,898 | 115,422 | 137,320 |
| SN with an F-12 meeting (Spike 273's condition) | 1,074 | 10,872 | 11,946 |
| **SN with an active meeting** | 56 | 78 | **134** |
| non-SN | 300 | 6,078 | 6,378 |
| **non-SN with no active or undecided meeting** | 4 | 0 | **4** |
| undecided-only | 0 | 0 | 0 |

| ID | Verdict | Measured |
|---|---|---|
| H289.1 | **BROKEN** | 134 normalising explorations contain an active meeting |
| H289.2 | **BROKEN** | 4 non-normalising explorations contain no active meeting |

The capped fraction (9.1%) is above the 5% bar. Both verdicts rest on explicit counterexamples, so they do not depend on the capped explorations.

**The counterexamples, checked by hand.**
- **Normalising, yet a copier copies a copier.** λx. δ (λz. δ (z x)) with δ = λw. w w.
  - δ copies D = λz. δ (z x), whose normal form λz.(z x)(z x) is a duplicator.
  - But D applies its argument to the *outside* variable x, so D D → (D x)(D x) → (x x)(x x) stops.
  - The copies duplicate, but never re-create the redex that copied them.
- **Divergent, yet no copier ever copies a copier.** W₃ A with W₃ = λw. (w w) w and A = λa. λb. (δ b) a.
  - A's normal form λa. λb. (b b) a is not a duplicator in its outer variable. It becomes one after one application, so W₃ A A A … self-applies forever.
  - The harmful copy is a *curried* duplicator.

**What it means for B3.**
- Duplication measured on "copies of duplicators" is a far better proxy for non-normalisation than F-12's condition: 134 false alarms instead of 11,946, and it misses only 4 divergent runs out of 6,378.
- It is still not exact in either direction. Whether a copy is harmful is a higher-order property: what the copied term does after being applied, possibly several times.
- That is to be expected, since strong normalisation is undecidable in general, and it makes an exact syntactic characterisation of the form "normalises iff no active duplication" unlikely in the untyped setting.
- B3's equivalence stays refuted. Measured on active copies it holds approximately (99% of F-12's false alarms removed), not exactly.
