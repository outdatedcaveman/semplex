# Which information survives a change of coordinates?

[Published paper via Glasgow](https://eprints.gla.ac.uk/399529/1/399529.pdf) · DOI 10.1098/rspa.2026.0229

Run `python -I experiments/mechanisms156.py` from Semplex. No dependencies.
The test reproduces all 18 entries in Table 1 to the displayed precision.

## Check Figure 4a against the circuit

The discussion on p. 14 and the diagram on p. 15 assign 64 possible
states to the XOR hierarchy. Read the depicted circuit as an atemporal
feed-forward evaluation. Let a,b,c,d be the four free leaf bits.
The records are (a,b,c,d,u,v,w) with u=a⊕b, v=c⊕d, w=u⊕v.
The code independently filters all 128 records and computes the projection
from all 16 input choices. Only 16 records satisfy all three constraints.
Each internal node is determined by its two children.

A single parity equation on seven bits does give 64 records. Only eight
of those occur in the drawn tree. Distinguish these models before using
the example to calibrate an inference about a mechanism. A temporal
interpretation would need a time index and update rule.

## Keep seven channels, retain every bit of information

For independent fair input bits, the tree has joint entropy four bits.
Total correlation is three and dual total correlation four, so Ω = −1.
Now change only the recorder. Keep the leaves and replace (u,v,w) by

    (u⊕b, v⊕c⊕d⊕a, w⊕b⊕c⊕d).

Applying the transformation twice recovers every one of the 128 records.
On the 16 realized states the new triple is (a,a,a). Joint entropy
remains four. Total correlation is still three, dual total correlation
is one and Ω = +2. The process and information available to a joint
observer are unchanged. Which variables count as separate parts has
changed. This is an invertible mixing across channels. It makes no claim
about separate invertible recodings within each channel.

| Recording | Ω in bits |
|---|---:|
| Seven independent fair bits, either basis | 0 |
| Single seven-bit even parity distribution | −5 |
| Actual tree with intermediate gates hidden | −3 |
| Full tree | −1 |
| Record the root once more | 0 |
| Record the root twice more | +1 |
| Reversible seven-channel mix | +2 |

The result illustrates the paper's own caution about observation
choices. It does not invalidate Ω as a statistic of a specified partition.

## An experiment that separates two implementations

Compare the tree with a direct parity output and unused intermediate
monitors computing the same functions. Passive measurements agree.
Clamping the left intermediate to zero before reading the output changes
the answer relative to the direct circuit on eight of the sixteen inputs.
Use a paired intervention and state whether it is physically available.
If the readout is transformed, transform the intervention too. Clamping
a newly mixed coordinate is generally a different operation.

A useful next quantity for shared witnesses is the smallest collection
of admissible interventions that separates the surviving mechanisms.
For indistinguishable candidates, record the equivalence class and the
failed tests. Track this through training alongside O and S. This proposal
still requires an observer class, an intervention family and a cost model.

[Inferring mechanisms from bits: promises and pitfalls of higher-order information in cognitive science](https://royalsocietypublishing.org/rspa/article/482/2352/20260229/484684/Inferring-mechanisms-from-bits-promises-and) · Daniel L. Rebbin et al. · 10.1098/rspa.2026.0229 published copy from Glasgow

reference:5e3b5932fde194b62b224209c263531290254de8ef8dda6c4aa33d54b206b69d:75a318b08780a6099377e9495b1f29de4f6d3b97dafc254176a4c33f06f47a20

Source SHA256 6745d426a0609e108b73cc6e1313a1ea881176038d04e94836e1380311f4dc1d

Use a known computational graph to check when a representation metric can distinguish mechanisms. Apply to the Semplex probe suite and to the choice of observers in Synesism.

The observer and recorded variables are additional inputs. Neither a mechanism nor a thermodynamic cost is derived from a sign of O-information. Repetition of a recorded variable can reverse that sign.

Added a dependency-free entropy calculator, Table 1 calibration, enumeration of Figure 4a constraints, readout changes and paired interventions. Require a duplicate-channel control before assigning mechanistic meaning to a measured sign.

Read 23 journal pages including all four figures, both tables, declarations and references. All 18 Table 1 values reproduced to printed precision. The feed-forward tree supports 16 joint states, versus 64 under a single parity equation. Duplicating the recorded root twice changes O from minus one to plus one.

The enumeration assumes independent uniform leaves, no gate noise, and one simultaneous feed-forward evaluation. A temporal model can change the support. The tests do not establish a neuroscientific causal relationship or an error in empirical measurements.

In the next learned-representation run freeze layers, capture points and intervention families first. Compare minimum distinguishing intervention cost against O and S under duplicated features and invertible changes of basis.

## Reading record

- 1.1 Review article on higher-order information. The target is mechanistic interpretation, not only dependence estimation. DOI and December journal copy retained.
- 1.2 Directed and interventional claims need different evidence. Record the observational unit before selecting a statistic.
- 2.1 The communication and computation trade-off is a proposal. The conclusion motivates cross-scale and thermodynamic tests.
- 2.2 Stereopsis and overlapping colour fields motivate joint and repeated signals. The examples do not define a redundancy functional.
- 2.3 The measurement map and the generating model play different roles. Document the observation map explicitly.
- 3.1 Figure 1 compares symmetric, targeted, temporal and manipulated data. Logical strength depends on protocol.
- 3.2 The dashed inference in Figure 1 still crosses a many-to-one map. More statistics alone need not identify a generator.
- 4.1 Equations 2.1–4 agree for pairs. Mutual information has no intrinsic direction and uses base two here.
- 4.2 The six queries use different decompositions of dependence. Make COPY and XOR positive controls for opposing signs.
- 4.3 Uniform one-variable marginals leave the joint entropy undetermined. Use the full joint distribution for calibration.
- 5.1 Figure 2 distinguishes dependence strength and balance. Belonging to the entropy region does not identify the arrows drawn beside it.
- 5.2 Reproduce all 18 entries of Table 1. For AND the two input bits are fair and independent. Its output is biased.
- 5.3 Page-footer continuation identifies the Glasgow copy of the published article. No mathematical premise in this fragment.
- 6.1 Equation 2.5 subtracts joint entropy from the singleton sum. COPY exceeds XOR under total correlation.
- 6.2 Equations 2.6–7 reverse the ordering for dual total correlation and allow a signed inclusion-exclusion value.
- 7.1 Equation 2.8 takes a difference. Co-information and O-information coincide on triples. Preserve variable count.
- 7.2 Equations 2.9–10 count strength across different cuts. Synchronized copies can have positive TSE complexity.
- 7.3 Source watermark continues on this page. Keep the original page break for repeatable extraction.
- 8.1 Two coordinates summarize selected entropy contrasts. They do not parametrize arbitrary joint laws.
- 8.2 Use S and O as a first screen. The direction of a deterministic AND gate is extra knowledge from its construction.
- 8.3 The negative balance for AND is about minus 0.189 bits. It leaves open the sizes of the positive and negative contributions.
- 9.1 Figure 3 changes the target without changing the truth table. Record which target coincides with the generating direction.
- 9.2 Equation 2.11 needs a redundancy choice to resolve four terms. Total information alone cannot identify them.
- 9.3 Sentence fragment leads into the source versus target caveat on the following page.
- 10.1 Table 2 holds the gate fixed and changes target and redundancy convention. Several conventional rows coincide here.
- 10.2 The signed rows can have negative unique terms. Their difference agrees at displayed precision subject to rounding.
- 10.3 Different axioms trade off against one another. Do not interpret agreement for one example as invariance across estimators.
- 10.4 Extension beyond triples faces superexponential growth of the decomposition.
- 11.1 Four sources already give 166 atoms. Prefer small preregistered source sets for interpretability.
- 11.2 Time order narrows prediction direction. Symmetric information rates do not by themselves certify a causal link.
- 11.3 Equations 2.12–13 show transfer entropy can include synergy with the target history. Avoid calling it unique flow.
- 12.1 A rate and a per-observation quantity may differ. Many-to-many analysis also admits transitions involving only joint information.
- 12.2 Three-variable time decomposition has 324 candidate entries. Noise and redundancy choices survive increased resolution.
- 12.3 Delayed common input and direct influence can produce identical observations. Contrast interventions with passive forecasts.
- 13.1 Changing stimuli can identify a response to that stimulus. It rarely implements an isolated intervention on a hidden variable.
- 13.2 Coarse-graining changes the measured statistics while the physical generator can remain fixed. Test duplicated readings.
- 13.3 Sampling interval and spatial aggregation alter the observed balance. No direct equality across recording scales is warranted.
- 14.1 Topology is proposed as a way to constrain inverse models. Start with stipulated graphs and test distinguishability.
- 14.2 The seven-node tree of Figure 4a imposes three XOR equations. Enumerating its four free leaves gives 16 states. A single seven-bit parity constraint gives 64.
- 14.3 Broadcasting and computation are functional hypotheses. A copied readout can change the summary even with no further computation.
- 15.1 Figure 4 mixes a drawn circuit with reported associations in recordings and automata. Test the static circuit separately.
- 15.2 Cellular automata introduce an update rule, neighborhood and time. A same-time Boolean count cannot settle their dynamics.
- 16.1 Transient length and oscillatory behavior are empirical associations. Include perturbation sensitivity as a separate outcome.
- 16.2 A balance of transients and attractors is suggested. Externally imposed tasks determine what counts as useful stability.
- 16.3 Both redundancy and synergy can rise during a task. Do not infer antagonism from a difference statistic alone.
- 17.1 Capacity limits and noise may push learning in different directions. Distinguish altered dynamics from a biased estimator.
- 17.2 The proposed trade-off needs tests across task, noise and scale. It supplies no universal optimal ratio.
- 17.3 A bridge between scales needs explicit consistency relations. Probe a single system with several nested readouts.
- 18.1 Undersampling and common noise can confound high-order effects. A thermodynamic interpretation needs independent physical observables.
- 18.2 The authors report no additional data. The declarations separate editorial AI assistance from scientific claims.
- 18.3 The illustration provenance and references 1–4 identify the scope of the application examples.
- 19.1 References 5–15 cover PID, Shannon information and warnings about reifying a model.
- 19.2 References 16–24 include high-order mechanisms, entropic conjugation, and the original complexity measure.
- 19.3 References 24–27 distinguish measures across scales and direct the reader to comparisons of PID axioms.
- 20.1 References 28–37 cover competing single-target decompositions, including signed terms.
- 20.2 References 37–46 concern incompatible desiderata and rate-based extensions. Check assumptions when moving to dynamics.
- 20.3 References 46–50 situate whole-to-whole decompositions and their empirical uses.
- 21.1 References 51–59 separate Gaussian assumptions, causal inference and interventional decompositions.
- 21.2 References 59–68 include experimental contrasts. An input manipulation rarely isolates an internal mediator.
- 21.3 References 68–72 bridge observation scales. Compare the direction of effects only under matched protocols.
- 22.1 References 73–79 suggest a follow-up on topology and the relation between stability and integration.
- 22.2 References 79–89 include development, noise and oscillations. Their distinct observation channels matter.
- 22.3 References 89–92 motivate event-conditioned measurements alongside aggregate connectivity.
- 23.1 References 93–101 connect task demand and representational bottlenecks. Keep architecture separate from evidence.
- 23.2 References 101–110 point to estimator bias, null models and physical entropy production as separate concerns.
- 23.3 References 110–116 close the physical discussion and identify the graphic sources. No executable supplement is declared.
