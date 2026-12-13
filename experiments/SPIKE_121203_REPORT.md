# Spike 121203. Tied neighbors, distinct symmetry classes

Follows: Spike 121201. All 48 previous tasks had unanimous nearest neighbors and spanned seven symmetry classes. Before running the follow-up, restrict to a two-two split at distance one and retain a single canonical table per orbit of coordinate permutations and output complementation fixing the hole. Discard exact count ties. Take the first 48 qualifying orbits by the prior ordering or all if fewer. Same dictionary, 32 new seeds per task (generator seed 121203), training, scoring and Gaussian process (GP) as 121201. No verdict if fewer than 12 orbits have at least 16 fits. Save all eligible and ineligible tasks.

H1, H2. Mean log score of the count proportion minus uniform and minus GP respectively. Each HELD >=.02 nats, BROKEN <=0, NEITHER in between. H3. On tasks where GP and counts predict strictly opposite signs, mean observed proportion favoring counts HELD >=.60, BROKEN <=.50, NEITHER otherwise, NO VERDICT below eight such eligible tasks. No tuning after seeing outcomes. A tied first shell leaves higher-distance confounding possible.

## Recorded outcomes

- H121203.1 HELD. log gain vs uniform +0.303011 nats. Criterion >=0.02 held, <=0 broken.
- H121203.2 HELD. log gain vs GP +0.549733 nats. Criterion >=0.02 held, <=0 broken.
- H121203.3 HELD. opposed share 0.893901 over 36 tasks. Criterion >=0.60 held, <=0.50 broken, >=8 conflicts.

Across 48 distinct task orbits and 1,533 fitted seeds, count predictions beat the fixed Gaussian model on 45 tasks. On 36 sign conflicts, average support was 89.39%.
