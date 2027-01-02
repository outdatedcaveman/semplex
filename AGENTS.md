# Agent guide for semplex

semplex studies why learning works and which mechanisms training builds, on an exact atlas of small Boolean functions and their minimal threshold circuits. Theory is in `THEORY.md`, claims in `claims/REGISTER.md`, **what is still missing in `STATUS.md`** (generated from `claims/GAPS.json`), plan in `ROADMAP.md`, charter and literature in `charter/`.

## Non-negotiable research rules

1. **Pre-register.** Every experiment is a spike, `experiments/SPIKE_NN_REPORT.md`, with hypotheses and numeric held/broken criteria. Commit it before any run.
2. **Freeze answered spikes.** After verdicts, never edit a spike's code or criteria. A follow-up is a new spike that names its parent ("Follows:"). Fixing a measurement bug before any verdict is allowed; record the bug and keep both values. After the verdicts, freeze the spike's script and results: `python -m cerp.register freeze experiments/spikeNN*.py experiments/results/spikeNN*.json`. The check then reports any later change as a problem.
3. **Report every verdict as it came out:** held, broken, or neither. A refuted conjecture is stated as refuted in `THEORY.md`, and gets a claim row in `claims/REGISTER.md`.
4. **Grow the tree downward.** Fan out over the options of one decision, then descend onto what that round established (`experiments/TREE.md`).
5. **Keep the register on the ledger.** After editing `claims/REGISTER.md`, run `python -m cerp.register check`. It must report 0 problems. Re-read every claim it lists under a correction. The check also resolves evidence: cited `experiments/...` paths must exist, a `file.json:a.b` citation must name a real field, and every "Spike NN" cited must have a report.
6. **Switch basins on purpose.** After every 4–5 spikes on one question, run at least one spike on a different front of the charter (`ROADMAP.md`). Spikes 11–34 refined one basin; the switch to the compiler at n = 6 (Spike 35) gave the largest gain of the series. This matches Bespoke Labs' finding that new-idea switches gain about 9× a refinement step.
7. **Read before you cite.** Literature goes into `charter/LITERATURE_REVIEW.md` §5 with what was read and what it changes here.
8. **Report every run on the status board.** After a spike's verdicts: append its entry to `claims/RUNS.json` (verdicts with measured value and criterion, what was learned, which gaps moved), update `claims/GAPS.json` (state, what is missing, next action; add gaps a finding opens), then run `python -m cerp.status`. `STATUS.md` is generated: never edit it by hand. `python -m cerp.status --check` must pass. Then refresh the dashboard's data from `claims/status/*.json` and give the user the run report from `STATUS.md` §4 together with the gaps that moved.

9. **Query the knowledge graph before claiming novelty or the state of the art.** Before writing that a result is new, open, first, unverified, or the current state of the art, query the shared mind and knowledge graph and the library's full texts; if they are unreachable, search the literature externally and say so. Do the same before **designing** a spike: query the knowledge graph on its question and search `claims/REGISTER.md` for every quantity it measures, then list the relevant claims in the pre-registration (Spikes 352–369 omitted P346, and 371–375 omitted P368). Record the queries in the note. A novelty claim needs a named search with no hits (`research/KNOWLEDGE_AUDIT_2026-12-30.md`: two theorems re-proved known Ehrhart zero results, and an ETH refutation already in the graph was called unverified).

## Running

- Fixed run command (OpenResearch-compatible): `python -m experiments.orx_run`. It executes the node named in the committed `experiments/orx_node.json`.
- Individual spikes: `python -m experiments.spikeNN run …` then `python -m experiments.spikeNN analyse`.
- Fit log-linear laws with `cerp/loglin.py` (exact Newton), not Nelder-Mead.

## OpenResearch

This repository follows the OpenResearch conventions and can be imported into it directly. See `charter/OPENRESEARCH.md`; the vendored modules are in `third_party/openresearch/agent-skills/`. Turn OpenResearch telemetry off before use.
