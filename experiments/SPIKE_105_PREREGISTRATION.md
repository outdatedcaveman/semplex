# Spike 105 preregistration — cost-3+ margin law, regularization, and readout-Gram bridge

**Status:** preregistration only; no experimental outcome is implied.  
**Branch base:** gemini/direction-spike104-gb @ efbf8a3cc535e2bf0a6f27f8085db378494952a2.

## Mathematical estimands

For care examples (x_i,y_i), a compiled witness induces a hidden Boolean feature matrix H_C. Report three different margins:

1. **Potential margin** gamma_pot(C): unrestricted affine L2 hard margin over readouts on fixed H_C. This is a relaxation, not the compiler's exact objective.
2. **Admissible margin** gamma_adm(C): maximum normalized margin over the exact output-gate family permitted by netsolve for that architecture (two-hidden case: AND/OR; three-hidden case: only the enumerated _THREE_HALFSPACE_GATES).
3. **Realized margin** gamma_real(C): margin of the serialized output gate. For integer preactivations, use the lattice-gap midpoint -1/2: accepted z>=0 and rejected z<=-1, so signed distance is y(z+1/2)/||v||. Raw preactivation margin is zero for boundary-positive AND/OR examples.

For fixed H and SPD metric P, K=H P^{-1} H^T. Under H'=HA, transport P'=A^T P A; then K'=K. Do not claim invariance if P is held fixed. Rank-deficient maps require quotienting the parameter nullspace before any pseudoinverse.

For Q*=min (1/2)w^T P w subject to signed margins >=1, gamma*=(2Q*)^{-1/2}. Cost one reduces exactly to ordinary Euclidean affine hard-margin SVM only for P=I, original input features, and identical care labels/intercept convention.

## Architectural lemma: cost two is redundant

For binary hidden h in {0,1}, every one-input threshold 1[vh+c>=0] is one of 0, 1, h, 1-h. Constants and identity are cost-one thresholds; negation is represented by 1[-w.x-b-1>=0] for integer preactivations, with constant cases handled separately. Thus a strictly layered one-hidden-unit/one-output threshold net adds no Boolean expressivity. This assumes binary step activations, no skip connections, and integer thresholds. The first nontrivial tier is two hidden units plus one output (cost three).

## H105.1 — quotient geometry and solver correctness

Use frozen Spike 104 cost-one care sets plus deterministic synthetic cases. Test >=500 random invertible transforms (condition number <=1e3), >=100 coordinate permutations/scalings, >=100 redundant-feature embeddings with transported metrics, and explicit rank-deficient quotient cases.

Pass: max relative Gram discrepancy <=1e-10 for well-conditioned transforms; cost-one predictions and margin agree with independent primal/dual solvers within 1e-6 relative tolerance; primal feasibility >=1-2e-5; dual equality residual <=1e-7. Duplicate a feature while retaining identity penalty as a negative control: the Gram should change.

Kill: unexplained invariance error >1e-10, incorrect factor two, or accepting a solver result without primal/dual checks.

## H105.2 — cost-3+ witness margin predicts network consensus

Frozen controls: original six Spike 101 datasets, 40 splits per dataset, original 10 seeds and frozen spike101_raw artifacts. Never modify frozen files.

New design: n in {6,8,10}; >=40 independent task/split units per dataset and n where the generator supports it; width >=32; >=100 independent reference network seeds per split. Keep the historical ten-seed panel separate. Freeze split generation, seeds, architecture, preprocessing, optimizer and stopping policy before examining held-out outcomes.

**Blocking witness capture:** preserve every SAT artifact returned by netsolve.solve: full hidden/output weights and biases, wiring/activation spec, rand_obj seed, solver status/configuration, care/truth masks, kernel verification, compile cost, lower-bound certificate and certificate-check result. Record the rand_obj-induced sampling prior; it is not uniform over satisfying circuits. Never reconstruct continuous witnesses from aggregate p(x).

Report q_SAT(x) (witness-sampling frequency), q_net(x) (seed frequency of network-positive predictions), and task-label probability/performance separately. q_net MAE does not estimate q_task and does not prove the network selects a particular SAT witness.

Pass: q_net MAE <=0.10 at both n=8 and n=10 on cost-3+ cases; report Brier, calibration slope/intercept and hierarchical intervals. Report held-out agreement and balanced accuracy per dataset; resample at task/split and seed levels, never treat all cells as independent.

Kill: MAE >0.10 at either primary n, no gain over graded consensus, or any held-out-label use during predictor fitting.

## H105.3 — A8 regularization phase boundary

The frozen Spike 101 baseline is not unregularized: spike36.train uses Adam plus decoupled decay lambda=0.03 for 3000 updates on W1,b1,W2,b2. Its isolated decay factor is (1-0.03*0.03)^3000 ~= 0.0671. The hypothesis is a *different* decay/early-stop regime, not recovery from zero decay.

Grid: lambda in {1e-5,1e-4,1e-3,1e-2,0.01,0.02,0.03,0.04,0.06,0.1}; checkpoints at 10%,25%,50%,75%,100%. Select lambda/checkpoint only in nested training-only validation. Keep 0.03/3000 as historical reference.

For fixed-design ridge with common eigenbasis of empirical covariance S and population covariance Sigma, regularization improves prediction iff
sum_j mu_j lambda^2 beta_j^2/(s_j+lambda)^2
< (sigma^2/n) sum_j mu_j(1/s_j - s_j/(s_j+lambda)^2).
This is exact only under that linear model. For nonlinear tanh networks, trajectory Jacobians J_t, K_t=J_t P^{-1}J_t^T, df_lambda=tr[K_t(K_t+lambda I)^-1], spectra, parameter norms and losses are diagnostics, not a theorem.

Pass on diabetes: nested-selected regularization improves held-out network/circuit agreement AND balanced accuracy against task labels relative to frozen 0.03/3000 and kernel comparators; hierarchical 95% intervals for both gains exclude zero. Wine, digits and pima are prespecified transfer checks.

Kill: no diabetes crossover, agreement gain without task-label balanced-accuracy gain, or any hyperparameter selected on held-out data.

## H105.4 — Pillar 2 readout-aware Gram increment

Predict held-out outcomes from G_P alone, then (G_P,G_J), then (G_P,G_J,K_PMI), using identical folds, normalization, model selection and sample budgets. Primary endpoint Delta_Brier=Brier(G_P)-Brier(G_P,G_J).

Pass: >=1% relative Brier reduction, hierarchical-bootstrap 95% CI strictly positive, Holm-adjusted p<=0.05, persistence after controls for cost/rank/care separation/dataset/sample size, and no contradictory task-label endpoint.

Use existing cerp.gram_nulls N0-N6 definitions with matched pi, centering projector, draw count, seeds, rank/hidden-dimension controls and transformations across representations:
- N0 random features;
- N1 Haar eigenvector rotation preserving target spectrum;
- N2 Wishart matched to effective rank;
- N3 diagonal marginal rescaling (robustness only);
- N4 eigenvalue permutation in target eigenbasis (structural baseline);
- N5 centered state identity P_perp (structural baseline);
- N6 state relabeling (chance null).
Report chance nulls N0/N1/N2/N6 separately from robustness N3 and structural N4/N5. Historical G_J cosine 0.3686, K_PMI cosine 0.6279, N1 p=0.0160 and N6 p=0.0307 are calibration anchors, not transferable p-values. Recompute all nulls with >=2000 draws and empirical p=(1+#null>=observed)/(1+N); Holm-adjust the complete prespecified family.

Kill: no incremental Brier gain, failed matched null calibration, non-discriminating candidate agreement, or loss of effect after controls.

## Integrity

Write immutable manifests (git SHA, dataset hashes, split IDs, seeds, solver/version, architecture, optimizer, decay, stopping epoch, hardware/runtime). SAT status FEASIBLE is not an optimality certificate; minimality requires a verified lower-bound certificate within its stated bounded architecture.
