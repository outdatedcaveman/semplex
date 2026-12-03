# Spike 105 mathematical note: what is and is not an exact margin law

## 1. Fixed-hidden-map theorem

Let the care-set hidden feature matrix be H in R^(m x k), labels y_i in {-1,+1}, and let P be symmetric positive definite. For affine readout w,b define the norm ||w||_P^2=w^T P w and the geometric margin

gamma_pot(H,P) = max_{w^T P w <= 1, b in R} min_i y_i((Hw)_i+b).

The dual hard-margin problem is

maximize 1^T alpha - (1/2) alpha^T Y H P^{-1} H^T Y alpha,
subject to alpha >= 0 and y^T alpha=0.

At an attained separable optimum, q=alpha^T Y H P^{-1} H^T Y alpha=||w*||_P^2 and gamma_pot=q^(-1/2). If Q* denotes the primal objective (1/2)||w*||_P^2, then gamma_pot=(2Q*)^(-1/2). Nonseparability means no positive hard margin exists; do not return a finite positive margin by silently adding slack.

This is an exact theorem for a fixed feature map and an SPD metric. It is not yet a theorem about the trajectory of a jointly trained nonlinear network.

## 2. Coordinate invariance and its boundary

For invertible A, set H'=HA and P'=A^T P A. Then

H' P'^(-1) H'^T = H A (A^T P A)^(-1) A^T H^T = H P^(-1) H^T.

Thus the entire care-set quotient Gram, and consequently the potential margin and every predictor depending only on that Gram, are invariant. If P is not transported, invariance generally fails. For redundant coordinates A is rectangular; P'=A^T P A is singular, so one must define the quotient by ker(HA) and its induced norm, not blindly substitute a Moore-Penrose pseudoinverse.

The invariance is with respect to a reparameterization of the same score function. It does not say that arbitrary changes to a binary hidden unit's threshold or activation are irrelevant. In particular, scaling hidden preactivations preserves a step function only under the corresponding sign-preserving conditions and may violate integer parameter bounds.

## 3. Compiler-constrained margins

For each serialized circuit C, distinguish:

- gamma_pot(C): unrestricted affine L2 readout on the hidden features; upper bound/relaxation.
- gamma_adm(C): maximum over the actual compiler output-gate family G_C, including exact integer output weights, biases and threshold convention.
- gamma_real(C): margin of the particular output gate in the SAT witness.

For a continuous affine readout, gamma_adm <= gamma_pot. For a realized admissible witness, gamma_real <= gamma_adm. For integer threshold gates with accepted preactivations z>=0 and rejected z<=-1, use the lattice separating boundary z=-1/2 if a positive discrete margin is desired. Report the raw signed-preactivation margin as a separate diagnostic; it is zero on boundary-positive examples.

For the two-hidden-unit specialized solver, G_C is not all affine readouts: the solver uses AND or OR outputs. A free SVM on the two hidden bits measures gamma_pot, not gamma_adm. The three-hidden solver likewise has a finite restricted family; use its actual _THREE_HALFSPACE_GATES table.

A global parameter-space margin over hidden and output weights is not automatically well-defined for a step network: the network score is discontinuous in hidden parameters, positive rescaling leaves the Boolean function unchanged, integer boxes break homogeneity, and output thresholds have discrete boundary gaps. Such a global objective may be defined for a specified parameterization and penalty, but it is not a representation-invariant theorem until its score, norm, equivalence relation and compiler constraints are fixed.

## 4. Cost-two collapse

A one-hidden-unit, one-output strictly layered binary threshold circuit computes g(h(x)) for h in {0,1}. Every Boolean map on one bit is exactly one of 0, 1, h, 1-h. If h(x)=1[w.x+b>=0] with integer preactivation, then 1-h(x)=1[-w.x-b-1>=0]. For the exceptional constant hidden functions, use the constant-zero or constant-one cost-one threshold. Under symmetric weight bounds and B>=W*n+1, the nonconstant complement remains within bounds. Hence the cost-two architecture adds no representational capacity to cost one. This conclusion fails if skip connections, nonbinary hidden activations, non-threshold outputs, or a different cost convention are introduced.

## 5. What a selection law can claim

A defensible conditional statistical model is

Pr_A(C | S, cost(C)=c*) =
  pi_A(C | S,c*) exp(alpha gamma_adm(C) - beta slack(C))
  / Z_A(S,c*).

Here pi_A is the *algorithm-induced prior* over witnesses under the specified initialization, optimizer, solver, random-objective, symmetry-breaking and stopping procedure. It is not generally uniform over SAT witnesses, and it need not equal the rand_obj sampling prior. The law predicts a trained-network selection distribution only if pi_A and the temperature/regularization parameters are empirically identified from independent network runs. The exponential form is a testable model, not a consequence of zero-temperature optimization alone.

The network consensus probability q_net(x)=P_seed[f_theta(x)=1] is not the witness-selection probability and neither is automatically the task posterior q_task(x)=P(Y=1|X=x). Report q_SAT, q_net and task-label calibration separately.

## 6. A8 and the actual baseline

The inspected spike36.train update applies Adam followed by decoupled decay 0.03 to W1,b1,W2,b2 for 3000 steps. The isolated shrinkage factor is (1-0.03*0.03)^3000 ~= 0.0671. Therefore Spike 101's diabetes result is not an unregularized-interpolation observation. The ridge common-eigenbasis formula gives a finite-sample crossover condition only for the stated fixed-design linear model. For nonlinear Adam training, use it as a directional diagnostic and establish any crossover with nested training-only model selection and held-out task-label endpoints.

## 7. Evidence status

Implemented on this branch: fixed-feature quotient Gram and dual/primal hard-margin routines; separate potential/admissible/realized margin APIs; cost-two collapse helper; ridge-risk difference helper; witness-export script; initial Lean interface and interval-order lemma.

Not established here: execution of pytest, Lean compilation, witness exports, 100-seed training, regularization sweep, q(x) MAE, new N0-N6 results, or a trained-network selection law. Those remain blocking experimental/proof obligations.
