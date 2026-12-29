# What three labels buy

Follow-up to [the adaptation test](READINGS-156.md). Run
`python -I experiments/controls156.py`. Keep all-zero and all-one
calibration. Add exactly three distinct nonconstant rows, sampled
uniformly without replacement, or use the three binary digits of
the channel index. Both designs cost five labels in total.

Across 2,699,004 unordered triples, 6,720 distinguish every channel
(0.249%). For random triples, averaging uniformly over target index
and every unseen input gives 929,338,368 wrong out of 5,419,600,032
predictions (17.15%). The designed rows give zero. The frequency of
fully resolving **all eight** choices differs from average prediction
accuracy for **one** choice. We should report both.

The enumeration partitions the eight channels by response signature.
Each cell yields one correct target under deterministic tie breaking.
Wrong targets disagree on 128 inputs, all outside calibration.
Independently count the occupied cells by inclusion-exclusion over
channel subsets, and count the fully separating triples by permutations
of eight distinct codes modulo permutations of the three rows.

The intervention cost and admissibility of these probes are assumptions.
The known eight-element family makes this an identification problem.
No evidence here of learning the family, scaling an optimizer or
reducing training cost on real models. For a real adapter, freeze a
candidate set before requesting labels, withhold the true family for
one negative control and require an abstention option for ties.
