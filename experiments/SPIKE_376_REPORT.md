# Spike 376: does the raw margin set the path-norm law's sharpness across width, time and optimizer?

**Date:** 2027-01-02 · **Status:** pre-registered · **Follows:** Spikes 238, 239 (P368, P369), 373 (P562), 375 (P565). **Gap:** U1.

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

(to be filled after the run)
