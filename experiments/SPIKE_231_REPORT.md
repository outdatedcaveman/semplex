# Spike 231: Do GRUs continue Sturmian prefixes by minimal factor complexity? (R1, a basin switch to sequences)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 211 (P341): the law in the GRU state dictionary, with cost = Nerode states and a frequency term.
- `research/PATH_FORWARD_2026-12-11.md` §5, test R1 (after Andrieu, arXiv 2603.07816, on low factor complexity and Sturmian words).

**Why now:** rule 6. Spikes 221–230 were mostly on U1 in feed-forward nets. This spike moves the law to free-running sequence generation, where the learner's output feeds back as input and nothing is ever "held out" by construction.

**Theory:** a learner that samples continuations by exp(−β·description length) should extend a sequence so that the whole word stays cheap to describe. For binary words the canonical measure is factor complexity p_w(k), the number of distinct length-k factors. Sturmian words are exactly the aperiodic words with minimal complexity, p(k) = k + 1. **Gaps:** U1, F1.

## Design

- **Tasks.** 60 Sturmian prefixes s_i = ⌊(i+1)α+ρ⌋ − ⌊iα+ρ⌋ for i = 0..47, with α ~ U(0.2, 0.8) and ρ ~ U(0, 1) (numpy seed 23_100).
- **Learners.** 10 GRUs per task: hidden size 16, input ±1, logistic readout, trained to predict s_{i+1} from s_≤i on the prefix. Adam lr 0.01, 2,000 full-batch steps, torch seed 23_101. A model is fitted if every prefix prediction is correct.
- **Decision.** Each fitted GRU reads the prefix, then generates the next 8 symbols greedily, feeding back its own output. The outcome is one of 256 continuations c.
- **Costs per continuation c**, with w = prefix + c:
  - **FC(c)** = Σ_{k=1..8} p_w(k), the factor complexity of the extended word;
  - **MK(c)** = −log-likelihood of c under an order-3 Markov model estimated on the prefix (add-½), updated sequentially. This is the frequency/n-gram baseline.
- **Laws.** Log-linear over the 256 continuations, held-out log-likelihood per decision with an even/odd task split: uniform (−ln 256 = −5.55); L_MK = [−MK]; L_FC = [−FC]; L_BOTH = [−FC, −MK].

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H231.1 | The complexity law explains GRU continuations | ll(L_FC) − ll(uniform) ≥ 1.0 nats/decision | < 0.3 |
| H231.2 | Complexity adds to the frequency baseline | ll(L_BOTH) − ll(L_MK) ≥ 0.10 | < 0.03 |
| H231.3 | GRUs extend the Sturmian word itself | ≥ 50% of fitted runs generate the true continuation | < 20% |

Anything between the bounds is NEITHER.

**Guard:** if fewer than 70% of GRUs fit, every verdict is NO VERDICT.
