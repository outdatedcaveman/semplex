# Spike 376: does the raw margin set the path-norm law's sharpness across width, time and optimizer?

**Date:** 2027-01-02 · **Status:** answered (BROKEN ×4) · **Follows:** Spikes 238, 239 (P368, P369), 373 (P562), 375 (P565). **Gap:** U1.

Spike 375 found that β rises with width (2.82, 3.57, 3.91 at widths 4, 16, 32). Spikes 371–375 looked for its cause in the *normalised* margin and left out an older law in our own register: P368 fitted **β = 1.198 + 0.988·ln m** to three label-smoothing levels under GD, with m the median over nets of the **raw** mean seen-cell margin. P369 tested it on training time and missed its 5 % bar by under 1 %. Nobody has tested it across width, under Adam, or with weight decay. Here it is applied with both constants frozen.

Competing facts already known: with output scale fixed, β hardly varies with width (P345, P351), which suggests the width effect is a learning-speed effect. And β *falls* late under Adam without decay (P562), where a growing raw margin would predict a rise. H376.3 includes that case on purpose.

**Searches (AGENTS rule 9).** Shared mind "path norm": only our own notes (#15833, #15835, #15840, #18203, #19648). Library full text: two queries, both timed out. arXiv, abstract contains "path norm" and "width": the titles returned are approximation and generalisation bounds, none on a selection temperature. No novelty is claimed.

## Design

- **Tasks.** 200 fresh n = 4 functions (100 of cost 3, 100 of cost 4) in none of Spikes 139, 369, 375; 12 of 16 cells seen. 20 seeds per cell.
- **Arm `fixed`.** Spike 139's recipe (Adam lr 0.03, decoupled wd 0.03, init std 0.5) at widths 4, 8, 16, 32, 64; read at steps 400 and 3000.
- **Arm `matched`.** The same with output init std and lr both times √(8/width) (Spike 36's `run_width` convention), which keeps initial output scale and function-space speed roughly fixed.
- **Arms `gd` (lr 1) and `adam` (wd 0).** Spike 373's settings, width 8, steps 400, 1600, 6400, 25600.
- **Measured.** β by one-parameter fit to the fitted nets' completions with class-averaged path norms; m as defined above. Cells with fit rate < 0.5 are excluded and listed.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H376.1 | The frozen raw-margin law predicts β at every width | max relative error ≤ 0.10 over the five `fixed` cells at step 3000 | any > 0.20 |
| H376.2 | It beats a constant β | mean error ≤ half that of β = 3.2557, over the 20 `fixed` and `matched` cells | ≥ that of the constant |
| H376.3 | It also covers GD and undecayed Adam over time | max relative error ≤ 0.10 over the 8 cells | any > 0.25 |
| H376.4 | Matching output scale and speed removes the width effect | β(64)/β(4) at step 3000 in [1/1.07, 1.07], `matched` | ≥ 1.2 or ≤ 1/1.2 |

Outcomes between the bounds are NEITHER. Also reported: minimum and normalised margins, seen loss, and log-likelihoods under the refitted, predicted and constant β.

## Results

Run from the pre-registration commit (91873eb). `experiments/results/spike376.json`. No cell excluded. `matched` at width 8 is the same run as `fixed` at width 8 and is listed once.

| cell | fit | β measured (95 % CI) | raw-margin law | raw margin m | normalised margin μ |
|---|---|---|---|---|---|
| fixed, width 4, step 400 | 0.87 | 3.15 (2.96–3.33) | 2.93 | 5.8 | 0.0395 |
| fixed, width 4, step 3000 | 0.92 | 3.00 (2.85–3.18) | 3.22 | 7.7 | 0.0417 |
| fixed, width 8, step 400 | 1.00 | 3.50 (3.27–3.77) | 3.05 | 6.5 | 0.0530 |
| fixed, width 8, step 3000 | 1.00 | 3.40 (3.21–3.67) | 3.30 | 8.4 | 0.0551 |
| fixed, width 16, step 400 | 1.00 | 3.84 (3.57–4.16) | 3.14 | 7.1 | 0.0611 |
| fixed, width 16, step 3000 | 1.00 | 3.96 (3.69–4.33) | 3.37 | 9.1 | 0.0616 |
| fixed, width 32, step 400 | 1.00 | 3.95 (3.66–4.29) | 3.19 | 7.5 | 0.0636 |
| fixed, width 32, step 3000 | 1.00 | 4.33 (4.05–4.70) | 3.42 | 9.5 | 0.0636 |
| fixed, width 64, step 400 | 1.00 | 3.75 (3.43–4.11) | 3.22 | 7.7 | 0.0610 |
| fixed, width 64, step 3000 | 1.00 | 4.46 (4.14–4.95) | 3.45 | 9.8 | 0.0635 |
| matched, width 4, step 400 | 0.90 | 3.20 (3.01–3.40) | 2.97 | 6.0 | 0.0413 |
| matched, width 4, step 3000 | 0.95 | 3.00 (2.85–3.18) | 3.23 | 7.8 | 0.0430 |
| matched, width 16, step 400 | 1.00 | 3.76 (3.48–4.13) | 3.11 | 7.0 | 0.0600 |
| matched, width 16, step 3000 | 1.00 | 3.89 (3.61–4.29) | 3.37 | 9.0 | 0.0614 |
| matched, width 32, step 400 | 1.00 | 3.94 (3.62–4.31) | 3.16 | 7.3 | 0.0628 |
| matched, width 32, step 3000 | 1.00 | 4.28 (3.97–4.73) | 3.42 | 9.5 | 0.0649 |
| matched, width 64, step 400 | 1.00 | 3.68 (3.36–4.05) | 3.20 | 7.6 | 0.0622 |
| matched, width 64, step 3000 | 1.00 | 4.74 (4.38–5.29) | 3.47 | 9.9 | 0.0662 |
| gd, width 8, step 400 | 1.00 | 3.77 (3.54–4.07) | 3.03 | 6.4 | 0.0553 |
| gd, width 8, step 1600 | 1.00 | 3.90 (3.67–4.19) | 3.26 | 8.0 | 0.0559 |
| gd, width 8, step 6400 | 1.00 | 3.93 (3.68–4.26) | 3.43 | 9.6 | 0.0557 |
| gd, width 8, step 25600 | 1.00 | 3.92 (3.66–4.26) | 3.57 | 11.1 | 0.0551 |
| adam, width 8, step 400 | 1.00 | 3.35 (3.11–3.63) | 3.19 | 7.5 | 0.0486 |
| adam, width 8, step 1600 | 1.00 | 3.43 (3.20–3.70) | 3.47 | 10.0 | 0.0474 |
| adam, width 8, step 6400 | 1.00 | 3.37 (3.19–3.63) | 3.77 | 13.5 | 0.0449 |
| adam, width 8, step 25600 | 1.00 | 2.90 (2.70–3.09) | 4.21 | 21.1 | 0.0365 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H376.1 | **BROKEN** | max error 0.227 (width 64) | held ≤ 0.10; broken > 0.20 |
| H376.2 | **BROKEN** | mean error 1.02 × the constant's | held ≤ 0.5; broken ≥ 1 |
| H376.3 | **BROKEN** | max error 0.454 (Adam, step 25600) | held ≤ 0.10; broken > 0.25 |
| H376.4 | **BROKEN** | β(64)/β(4) = 1.58 (`fixed`: 1.49) | held within 1.07; broken ≥ 1.2 |

Two of the 20 cells in H376.2 are the duplicated width-8 run; it was registered that way and does not affect the verdict.

## Post hoc (not verdicts; `research/checks/spike376_posthoc.py`)

Over the 26 distinct cells, β has rank correlation 0.90 with the normalised margin, 0.74 with width, −0.36 with seen loss and 0.25 with the raw margin. A single power law in μ, fitted on three arms, predicts the fourth with mean log error 0.048 (constant 0.109, width 0.071, raw margin 0.139). Spike 378 tests this with constants frozen.

## What this means

- **The raw margin does not set β.** Under undecayed Adam the raw margin triples while β falls from 3.35 to 2.90. P368 and P369 describe GD at one width only.
- **The width effect is not a speed or output-scale effect.** Matching both leaves it slightly larger. This disagrees with P345 and P351 (GD, width hardly matters), so it may be specific to Adam; not tested here.
