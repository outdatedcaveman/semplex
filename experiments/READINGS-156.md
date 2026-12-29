# Efficient adaptation depends on the questions asked

Run `python -I experiments/adaptation156.py` in Semplex. A frozen map
has eight binary inputs and two outputs. The unknown edit adds (2,−1)
when one particular input is active. This family and direction are
given. Only the index is learned. All eight target indices are tested.

| Calibration | Compatible edits per target | Unseen errors | Unwanted changes |
|---|---:|---:|---:|
| All zeros and all ones | 8 | 896 / 2032 | 448 |
| Add three identifying patterns | 1 | 0 / 2008 | 0 |

Ties in the first row choose the lowest index. On the same respective
test sets the frozen baseline misses 1016 and 1004. An edit supplied with
the correct index misses none. The calibration designs have different
sizes. At equal label cost a random design still needs testing.

Corrupting one of the three identifying observations by flipping its
binary response gave a unique wrong answer in every one of 24 cases.
Repeating each identifying pattern three times and minimizing total
mismatches fixed all 72 single-call corruptions. Persistent errors can
survive repetition. The repeated version uses nine identifying queries.

This is a small exact comparison inspired by adaptation and the
[WSP compiler](https://github.com/ahmedehabb/wsp-compiler). No checkpoint
was edited. Keep the supplied rules and observed labels in separate
cost columns. The WSP repository and the cognitive-science paper remain
separate open reviews.

[Specializing existing models with five open-source tools](https://x.com/AKhomssi/status/2137368436707590615) · AKhomssi · post 2137368436707590615

reference:13d78bdc0b014d18d5e85b7bf252604cfa5c3768a5c40e431f458b342a6e9594:e549a9763b9c4b9bf870cd9938f5dc03b6026ca514d410474929200c9417afca

Source SHA256 14fb3d48004fdf37e5412f4e6341191cd5dcc1406359cffaca972f80a1f77e4d

Compare a known rule written into a frozen model with a change inferred from examples. The post recommends adaptation but supplies no controlled measurement.

Semplex needs evidence that observations distinguish candidate mechanisms. The low-rank family and control over inputs here are supplied by the experimenter.

Added an exhaustive, dependency-free two-output linear adaptation task. Fit eight alternative rank-one updates, compare with an unchanged map and an oracle-supplied update, and measure incidental changes.

Read the full public post as recovered through FxTwitter and checked its identifier, author and visible opening against official oEmbed. Executed every binary input for every true channel and transient error position.

The post is a list of tools. There is no repository review implied by reading it. No library installation, pretrained model, task-general efficiency result or foundation model training claim.

Compare active selection with the same number of random labelled examples on a held-out task. Include systematic errors that persist across repeated probes.

## Reading record

- 1.1 The recommendation to adapt existing models mentions Axolotl, LLaMA-Factory, torchtune, PEFT and TRL. It offers no evidence that a chosen representation is identifiable. Include an oracle edit, a fitted update and an unchanged control.
