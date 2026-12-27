# Spike 289: does a run normalise iff no copier copies a copier? (bridge B3 refined; follows Spike 273)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 273 (P444) · **Programme:** `research/SPECTRAL_PROGRAM.md` (bridge B3); also the basin switch required by AGENTS.md rule 6 after Spikes 274–288 on the counting front.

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

(to be filled after the run)
