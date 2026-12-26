# Theoretical basis for transformers in the selection law (2026-12-12)

**Status:** synthesis plus conjecture, tested in Spikes 255–258 (pre-registered before any run).

## What we measured (P357, P360, P374, P380, P382)

- On n = 4 held-out completions, transformers select by total variation on the cube, and best by multiscale TV (distances 1–4). Their law is flat (β ≈ 1.06 per TV unit), with no hidden per-task structure.
- Weight-norm costs carry no information (P365, P373), and nor does the readout scale (P382).

## What the literature already says (read on 2026-12-12; abstracts)

- **Abbe, Bengio, Lotfi & Rizk, "Generalization on the Unseen, Logic Reasoning and Degree Curriculum" (ICML 2023, arXiv 2301.13105).** Under GD, Transformers (and random features and linear nets) learn a **min-degree interpolator** on the unseen: the interpolator of the training data with minimal Fourier mass on high-degree characters. This is exactly our held-out completion setting.
- **Hahn & Rofin, "Why are Sensitive Functions Hard for Transformers?" (ACL 2024, arXiv 2402.09963).** The transformer loss landscape is constrained by input-space sensitivity: sensitive functions inhabit isolated points (sharp minima), giving a low-sensitivity and low-degree generalisation bias.
- **Bhattamishra, Patel, Kanade & Blunsom (ACL 2023, arXiv 2211.12316).** Transformers converge to lower-sensitivity functions than LSTMs, and random transformers are biased towards low sensitivity.

## The dictionary we were already measuring

- On {±1}ⁿ, total variation (the number of cube edges a function cuts) = 2ⁿ⁻¹ × average sensitivity = 2ⁿ⁻¹ × Σ_S |S|·f̂(S)², the total influence.
- The multiscale TV law (TV at Hamming distances 1..4) spans exactly the four Fourier level energies W_k = Σ_{|S|=k} f̂(S)² at n = 4.
- So the transformer's energy is a **Fourier-degree (sensitivity) profile**. Our measurements had rediscovered the low-degree bias.

## The unifying conjecture

The energy of the law is the functional that the architecture's training flow actually minimises after interpolation:

| Parameterisation | Implicit bias of the flow | Energy on functions | Evidence |
|---|---|---|---|
| Homogeneous (ReLU/tanh MLP, no normalisation) | Min norm / max margin (Lyu & Li) | ℓ₁ path norm (representation cost) | P346–P353, P365 (ρ 0.97) |
| Scale-invariant (layer-normed: transformers, normalised MLPs) | Norm is meaningless; the flow drifts to flat minima (min sharpness) | Sensitivity, Fourier degree | P357, P360; Hahn & Rofin |
| Recurrent (GRU) | Min states / description length | Factor complexity, Nerode states | P341, P361–P363 |
| Pretrained net | Cost of the change from θ_A | Edit cost | P377 |

In each case P(f) ∝ exp(−β·E_A(f)): one law, with the energy fixed by the geometry the flow can actually reduce. This also accounts for two earlier puzzles:
- why normalised MLPs broke the margin law (P378): their flow is sharpness-driven, not norm-driven;
- why the transformer's readout scale is irrelevant (P382).

## Predictions (Spikes 255–258)

1. Normalising an MLP moves its energy from the path norm towards sensitivity (reanalysis of Spikes 249 and 252).
2. Removing layer norm from the transformer moves its energy towards the path norm.
3. A transformer's sharpness (the flip rate under relative weight noise), measured per candidate, explains its completions and tracks sensitivity.
4. Transformer β anneals with longer training, as in MLPs (P354): the flat law is partly short training.

## Results (Spikes 255–260)

- **Supported (P384).** The transformer energy is the sensitivity / low-degree bias. Transformers pick minimum-degree interpolators 27% of the time (MLPs 21%, chance 7%), and normalised MLPs shift towards sensitivity (though partly via laziness).
- **Not supported: the scale-invariance mechanism.**
  - Removing layer norm shifts the transformer only 0.11 towards the path norm (P385).
  - Per-candidate sharpness explains nothing (P386).
- **Transformer β does not anneal (P387):** the law is fixed early, with no late margin flow.
- **Revised conjecture.** The low-sensitivity bias comes from the token/attention architecture itself, and is committed early in training. The candidate state is the basin volume from random init (how often training reaches g), not the cost of a single fitted solution. That is consistent with Bhattamishra et al.'s finding that *random* transformers are already biased towards low sensitivity. Next: isolate attention; measure when held-out decisions commit; measure the random-init basin volume.
- **Not the init prior (Spike 261, P389).** The random-init prior conditioned on the data predicts trained transformer completions worse than the TV law (−2.06 vs −1.72; coverage 32%). The sensitivity law is written by early training (before 1,500 steps) and then fixed. Open: the early dynamics that produce it. The analogue of the MLP's margin flow for transformers is an early-time process still to be identified.
- **Set at fitting (Spike 262, P390).** Transformers fit in ~50 steps with β ≈ 1.02 already, and stay flat. 78% of completions are final at fit. This is the squared-loss regime of P364: no post-interpolation margin flow reaches the held-out decisions. **Unified reading:** every architecture's law is exp(−β·E). β is the integrated sharpening the post-fit flow delivers: large for logistic MLPs, zero for squared-loss MLPs and transformers. E is what the fitting dynamics favour: path norm, sensitivity, or states.
