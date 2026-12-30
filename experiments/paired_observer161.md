# A paired test of representation containment

Source reference:03065ba63c12c47010362b50ce2737aa7e854f8a5cfac31b0bbdff22a6e8ecb7:e016c4e6c7aeb8743d70e68d898f46ba2e8da9db5f2f23f52225eb12782518b5

The comparison in State.Defs, unit 4 lines 112–114, uses a copair into a single target, with state conditions on both sides. We adapted just that comparison to ordinary finite vector spaces. The test uses the source subspace inclusion into the ambient space and the target image there. It is a control for future learned representations.

Separate ranks can approve two distinct lines. The joint image reveals the discrepancy. Across all 256 ordered subspace pairs in the three-dimensional binary space, inclusion held in 66 and failed in 190. The marginal inequality made 112 mistakes and the joint rank criterion made zero. The lines encoded as {0,1} and {0,2} already separate the tests.

Run python experiments/observer_competition161.py from Semplex. Compare stdout as JSON against observer_competition161.json. The subset oracle, binary elimination and direct enumeration of sums give separate checks. Replacing one pair by a duplicate preserves cardinality and fails the domain check. Trials were enumerated, with no training, search over thresholds or sampling.

Limits and next application. Exact finite rank is discontinuous under perturbations. In a learned embedding, freeze a single alignment and threshold on a calibration split, then compare paired residuals against shuffled pairs and equal-rank rotations on held-out inputs. Report both directions separately. A refitted alignment on each held-out batch is a leakage control. This result does not establish an ML efficiency advantage, an arithmetic model or a novel rank theorem.
