# Spike 176: Does selection become semantic when syntax and semantics coincide? Completing a hidden automaton state

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 166 and 170 (P293, P295: in Boolean completion nets select by a syntactic norm, the ℓ₁ path norm, while semantic measures predict weakly) and Spikes 167–173 (representations of sequential processes are semantic). **Gaps:** A12, A3; the unification line, specifically the open asymmetry between representation (semantic) and selection (syntactic).

## Why this test

For automata, Myhill–Nerode makes syntax and semantics *the same quantity*: the size of the smallest machine equals the number of distinct meanings (Nerode classes). If the asymmetry found for Boolean completion arises only because syntactic norms and semantic counts *differ* there, it should vanish here. A learner completing an unseen part of an automaton should then pick the completion with the fewest meanings.

**Completion task.** Hide one state's output during training (the loss is masked whenever the automaton is in state q*). The learner must assign *some* output to q*. The two options give automata with N₀ and N₁ Nerode classes. The case is informative when N₀ ≠ N₁.
- Enumerated before this registration over Spike 87's 16 automata: 19 informative cases.
- In all 19, the fewer-classes completion is the *false* output, because the true automaton is already minimal.
- So the learner cannot get there by knowing the truth. It has to *prefer* fewer meanings.

## Design

- **Cases.** The 19 informative (automaton, q*) pairs.
- **Learners.** GRU-64 with Spike 109's recipe, except 3,000 steps, with the loss masked at every position where the state is q*. 2 seeds (seed 17,600 + 10·id + q* and +1).
- **Readout.** The learner's completion is the majority of its output predictions at q* positions on 200 fresh sequences.
- **Baseline.** The *marginal-majority* completion: the output most frequent among the other states, weighted by the stationary distribution π. A simplicity-free learner might default to it.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H176.1 | Learners complete toward fewer meanings (semantic = syntactic Occam) | over the 38 case-seeds, the share choosing the fewer-classes completion ≥ 0.75 | ≤ 0.55 |
| H176.2 | …beyond a marginal-majority default | on case-seeds where the two disagree, the share choosing fewer classes ≥ 0.65 | ≤ 0.35 |

Anything else is *neither*. **Guard:** fewer than 6 disagreeing case-seeds → H176.2 NO VERDICT.

**Pre-stated reading.**
- **Both held:** when syntax and semantics coincide, selection follows them. The Boolean asymmetry then reflects the gap between continuous norms and combinatorial meaning counts, not a preference of learners for syntax over semantics.
- **H176.1 broken:** learners do not complete toward fewer meanings even when that is also the smallest machine, so selection is governed by something else entirely, e.g. local continuity of the hidden code.

## Commands

```
python -m experiments.spike176 run K/N
python -m experiments.spike176 analyse
```

## Results

`experiments/results/spike176.json`; raw outputs in `spike176_raw/` (19 cases × 2 seeds; every learner fits all observed outputs, mean seen accuracy 1.000).

| measure | value |
|---|---|
| completions equal to the fewer-meanings (Occam) option | **0.763** (29/38) |
| completions equal to the true (never observed) output | 0.237 |
| case-seeds where Occam and the marginal majority disagree | 10 |
| Occam share among those | 0.500 |

### Verdicts

- **H176.1 HELD.** GRUs complete the hidden state's output toward fewer Nerode classes in 76.3% of case-seeds (bar 0.75).
- **H176.2 NEITHER.** Where the fewer-meanings completion and the marginal-majority output disagree, GRUs split evenly (5/10; held ≥ 0.65, broken ≤ 0.35).

### What this means

- **Learners complete an unseen part of a process toward fewer meanings.** In three of four cases they choose the output that makes the hidden state *equivalent to another state*, i.e. the smaller automaton, rather than the true output (24%), which they never observe.
- **But the effect is not separated from a simpler default.** In most cases the fewer-meanings completion coincides with the stationary majority output. Where the two disagree, learners are at chance. So "fewer meanings" and "majority output" cannot yet be told apart as the learner's rule.
- **For the representation–selection asymmetry:** when syntax and semantics coincide (minimal automata), selection does follow them in aggregate (76%). The data cannot yet show that it follows *meaning* rather than frequency. The asymmetry question stays open, with a sharper test needed: automata where minimality and majority are pitted against each other in many cases.
- **Limits.** 19 cases; 10 discriminating case-seeds; 3,000 training steps.
