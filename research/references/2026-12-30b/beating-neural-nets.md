# Weng, "Beating Neural Nets with Code" (GitHub: Trinkle23897/beating-neural-nets, December 2026)

- **Source.** https://github.com/Trinkle23897/beating-neural-nets. The owner link pointed to `tree/main/unitree`. Read at the shallow clone of 2026-12-30.
- **What was read.**
  - The article (`beating-neural-nets.en.md`), entire.
  - The reproduction appendix (`REPRODUCE.md`), sections Prompts and skills, Pen spinning and CIFAR-100; the remaining sections were skimmed.
  - `unitree/README.md` and `unitree/365b.py`.
- **Checks run here.** `python3 verify.py`: it recounts the recorded Go results, and the counts match the article's table (e.g. 6.3 Astra selected: Pachi 384/512, GNU Go 279/512, KataGo 64/512).
- **Not run.** The MuJoCo pen evaluation, because the scene file needs Git LFS, which the anonymous read lane does not serve. Not run on ImageNet either.
- **Status.** Full read of the article and the unitree material; appendix partially read. Receipt pending, so it stays OPEN.

## What it claims (locations are article sections)

- **"Heuristic Learning" (HL).** A coding agent iterates on the source code of a policy, using feedback. No neural network or gradient descent is used at inference.
- **Results claimed:**
  - Atari: against the author's earlier best, 53 wins, 2 ties, 2 losses on 57 games; against Agent57's means, 19 wins, 1 tie, 37 losses.
  - MuJoCo: 7 wins, 1 tie, 3 losses against Minari neural policies.
  - ImageNet: 66.0 % top-1 (Fisher vectors + ridge, 237 lines of inference code), against AlexNet 56.5 % and ResNet-18 69.8 %.
  - 19×19 Go: a program of about 2000 lines plus a 34.9 MiB learned file wins 75 % against Pachi 500.
  - CIFAR-100: a **size–accuracy curve of programs**, from 758 B (11.9 %) to 1.62 MB (72.07 %, above ResNet-20's 69.06 %) to 79.9 MB (79.66 %).
  - Pen spinning (unitree): a **365-byte** policy with eight poses of 22 joints, a starting phase chosen from one look at the pen, and an open-loop cycle. It passes 913 of 1024 drops (89.2 %), against 6.9 % for Unitree's network. On a 10 % thicker pen it passes 84.9 %, and after a 1.3 s re-fit, 90.1 %.
- **Thesis ("Some Thoughts").**
  - "The code is part of the model too."
  - Scaling may count rules learned.
  - "A minimal representation of intelligence" found by shortest programs.
  - A reflex as a cache of intelligence.

## Assessment

- **Assumptions.** Results are archived observations from unpublished frontier models ("6.2/6.3 Astra"), with the prompts given. Each search can produce different programs, as the appendix notes.
- **Limitations.**
  - Program size and learned weights are mixed. The Go "program" carries 34.9 MiB of learned tables; ImageNet carries 62 MiB of weights.
  - The CIFAR "bytes" count all inference files, while the network sizes are estimated FP32 weights only.
  - Head-to-head comparisons use different preprocessing and opening protocols (stated in the article).
- **Conflicts.** None with semplex canon. It is a strong empirical statement of the description-length view.

## Fit with semplex

1. **Program length as the simplicity measure.**
   - The CIFAR-100 table is an empirical **size–accuracy (rate–distortion) curve for programs**, and the pen policy is a 365-byte description of a robust controller. Short codes generalise: thicker pen, unseen drops.
   - Semplex already measures simplicity in two dictionaries: threshold-circuit cost, and And/Or formula counts (Copy-Frobenius programme).
   - **New, testable question:** on the exact n = 4 atlas, does a *program-length prior* — a code prior, P(f) ∝ 2^{−K(f)} with K the shortest program in a fixed tiny language — predict trained nets' completions as well as the network's own prior (P536)?
2. **"The code is part of the model" vs. P537.** Our decomposition says trained completions are prior volume × an extra razor. HL replaces the prior with an agent's code search. The razor-law reading predicts that code search has its own tail exponent: a prior over programs is heavy-tailed in function space, since short programs are many-to-one.
3. **The unitree policy as a concrete minimal-description artefact.** Eight poses with a phase index is the "few essential variables" structure our razor favours: it reads only a phase (one scalar) from the observation.

## Next actions

- Proposal (code prior vs network prior; see `research/NEXT_DIRECTIONS.md`): enumerate shortest programs for all 65,536 4-input functions in a small language. Candidates are And/Or/Not formulas with leaves, or an MLISP-like stack language. Compare P_code ∝ 2^{−length} against P_prior (Spike 352) and P_trained.
- Optionally rerun `unitree/eval.py` once LFS access exists, and record the pass rate on the 128 fixed drops.
