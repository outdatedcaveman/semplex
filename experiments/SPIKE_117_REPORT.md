# Spike 117: Why do NextLat transformers reach the shared state yet answer wrongly?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 114 (P239: depth-4 NextLat transformers transfer their state into GRUs at 0.92 but learn only 5 of 16 automata to fit ≥ 0.99). **Gap:** A12.

## Design

- **Models.** Spike 114's depth-4 NextLat transformers, retrained with the same seed and recipe on the 16 automata.
- **Data.** 600 training and 400 test sequences of length 30, labelled with the minimal-automaton state and the output.
- **Measures, on the test set.**
  - `state_probe_acc`: a linear (multinomial logistic) probe, fitted on the training sequences, decoding the minimal state from the final hidden state.
  - `acc_refit_readout`: output accuracy of a logistic readout refitted on the frozen hidden states, against the model's own readout (`acc_original`).
  - `state_probe_acc_at_errors`: the probe's accuracy at positions where the model's own output is wrong.
  - Error rate by position (exploratory).
- **Scope.** Automata the transformer did not learn (fit < 0.99).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H117.1 | The minimal state is linearly decodable even where the transformer fails | median probe accuracy ≥ 0.95 | ≤ 0.80 |
| H117.2 | The readout is the bottleneck | a refitted readout reaches ≥ 0.99 on at least half the unlearned automata | on none |
| H117.3 | Errors are state errors | median probe accuracy at error positions ≤ 0.50 | ≥ 0.90 (errors despite a correct state) |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
