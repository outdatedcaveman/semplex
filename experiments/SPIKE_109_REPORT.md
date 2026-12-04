# Spike 109 (new research step): Plato's Key for belief states. Is the learned automaton state one gauge-invariant object across learners?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 108 (P232: rotated keys transfer answers on the atlas, biased toward the minimum circuit);
- Spike 105 (P229: GRU codes are rotation-free, so axis tests cannot work);
- Spike 100 (P224: Gram alignment cannot discriminate).

**Gaps:** A12, A11. **Sources:**
- Hazy Research, *Plato's Key*;
- Teoh et al., *Next-Latent Prediction Transformers Learn Compact World Models*, arXiv:2511.05963. Belief states are sufficient statistics of the past; transformers are not guaranteed to form them.

## Why this is the next step

Every attempt to read the irreversible-case principle off a *static* geometry has failed to discriminate (Spikes 99, 100, 105). Plato's Key offers a *functional* test that does not care about the gauge: rotate one learner's hidden state into another learner and see whether the second continues *from the first's automaton state*.
- If the state is carried as one object shared up to a rotation, then the minimal automaton (the belief state) is a substrate-invariant of learning.
- If it is not, the learners represent the same function by inequivalent internal states.

## Design

- **Automata.** Spike 87's 16 irreversible automata (with stay letter).
- **Learners.** Spike 87's recipe (Adam 0.003, cosine, 6,000 steps, batch 64 × length 30), seeds 10,900 + 10·id + offset:
  - recipient GRU (`gru_a`, linear readout);
  - donor GRU with another seed (`gru_b`);
  - donor GRU with a trained MLP readout (`gru_mlp`);
  - donor 2-layer causal transformer (`tf`, `spike60.build`).
- **Map.** Each donor's final hidden state after random 15-letter prefixes is mapped to the recipient's. The map is fitted on 300 prefixes (centred Procrustes + global scale; ridge as ceiling; shuffled pairs and a random rotation as controls).
- **Swap test.** 400 fresh prefixes. The recipient GRU is started from the mapped donor key and run on a fresh 10-letter suffix.
  - Accuracy is scored only at *informative* positions, where the automaton's output depends on the start state, against the output path from the donor's true state.
  - Self-swap reference: the recipient's own key for the same prefix.
- **Guards.** Recipient and donor must both reach fit ≥ 0.99. At least 6 automata per donor type, or no verdict.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H109.1 | A rotated GRU state carries the automaton state across seeds | rot ≥ 0.85, rot ≥ 0.9 × self-swap, and controls ≤ 0.70 | rot − control ≤ 0.05 |
| H109.2 | …across readouts (MLP donor → linear recipient) | rot ≥ 0.80 | ≤ 0.60 |
| H109.3 | …across architectures (transformer → GRU) | rot ≥ 0.70 | ≤ 0.55 |
| H109.4 | A rotation is enough | max over donors of (ridge − rot) ≤ 0.05 | ≥ 0.15 |

Anything else is *neither*.

**Pre-stated reading.**
- **H109.1–H109.3 held:** the belief state is one object up to a gauge across learners. That is a substrate-level invariant to build the irreversible-case principle on, replacing the static-Gram programme.
- **H109.3 broken:** transformers learn a different internal state. The next step would then be NextLat (a belief-state objective) as an intervention.

## Results

`experiments/results/spike109.json`, 16 automata.
- The GRUs fit every automaton (1.00).
- The transformer reaches fit ≥ 0.99 on only 3 of 16 (mean 0.93), as in Spike 60, where 2-layer transformers struggled.

Accuracy is pooled over informative suffix positions (those whose output depends on the start state).

| donor → GRU recipient | rot | ridge | shuffled | random | automata |
|---|---|---|---|---|---|
| self-swap (recipient's own key) | 1.000 | | | | 16 |
| GRU, other seed | **0.999** | 0.999 | 0.569 | 0.661 | 16 |
| GRU with MLP readout | **0.993** | 1.000 | 0.661 | 0.629 | 16 |
| transformer (guarded, fit ≥ 0.99) | 0.819 | 0.830 | 0.626 | 0.610 | 3 |

### Verdicts

- **H109.1 HELD:** 0.999, against 1.000 self-swap and controls ≤ 0.66.
- **H109.2 HELD:** 0.993.
- **H109.3 NO VERDICT:** only 3 automata pass the transformer fit guard.
- **H109.4 HELD:** ridge − rot ≤ 0.007.

**Exploratory (not pre-registered).** Over all 16 automata, regardless of fit, the transformer's rotated key gives 0.773 against 0.642 random.
- Per automaton, transfer accuracy tracks how well the transformer learned the automaton (Spearman 0.80, p = 2e-4).
- On the best-learned automata it reaches 0.90–0.95.

### Reading

- **The learned automaton state is one object up to a rotation across recurrent learners.** Take a GRU's hidden state after a prefix, rotate it once into another GRU (a different seed, or one trained with a different readout), and the recipient continues *exactly* from the donor's automaton state: 99.3–99.9% on every state-dependent future output, against 57–66% for the controls.
  - A rotation is all it takes (ridge gains ≤ 0.007).
  - This is the substrate-level invariant the irreversible-case programme lacked. Static Gram alignment could not discriminate (P224), and GRU unit axes carry nothing (P229). Yet the belief state itself is fully transportable.
- **Transformers converge toward the same state as they learn the automaton.** Transfer from a transformer rises with its fit (ρ 0.80) and approaches the GRU level where it learns the task.
  - This supports one shared belief state that learners approach to the degree they learn, rather than inequivalent solutions.
  - It is exploratory: the guarded test has too few automata.
- **Next:** use the transport map as the measuring instrument for the irreversible case. Ask which *coordinates* of the shared state are fixed across learners, i.e. what Procrustes leaves invariant. Retest transformers trained with NextLat (arXiv:2511.05963) on all 16 automata, which should lift both fit and transfer.
