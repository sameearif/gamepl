# Pong: completed and ready for the next game

The original game and full research pipeline are implemented, executed, checked,
and frozen under `outputs/pong/final_run`. Both unchanged readiness gates pass.
There is no experiment left for the user to run. This completes the bounded,
trajectory-informed Pong control pilot; the next game can begin.

## Held-out result

| Controller | Neural teacher agreement | Normal returns | Faster-shot returns | Random-opponent match wins |
|---|---:|---:|---:|---:|
| Three neural teachers | Reference | 400/400 each | 200/200 each | 20/20 each |
| Three trajectory trees | 99.70–99.84% | 400/400 each | 200/200 each | 20/20 each |
| Three squared ensembles | 99.74–99.84% | 400/400 each | 200/200 each | 20/20 each |
| Three ranking ensembles | 99.73–99.86% | 400/400 each | 200/200 each | 20/20 each |
| Three raw-kinematic control trees | 76.20–76.81% | 320–338/400 | 154–161/200 | 20/20 each |

Neural/reference action agreement is 99.65–99.76% on 8,000 held-out decision
states. Trajectory trees have 79–109 nodes; ensembles have 35–103 nodes. The
raw-kinematic controls have 1,643–1,685 nodes. Feature computation and vector-leaf
preference costs are not represented by the tree-node count.

All required controllers also passed the same gates on validation. Every neural
and trajectory-program match against reactive or predictive opponents ended
unfinished at the 30-second cap, with no points scored. These are **timeouts,
not wins**. The experiment demonstrates defensive returns and readable control,
not offensive strategy or superiority over strong opponents. Even the less
accurate raw controls win against random movement; that opponent alone is not
a sufficient quality measure.

## Method and evidence

The original Pong engine uses event-time ball integration, explicit paddle-plane
collision rules, seeded serves, bounded paddle movement, scoring and first-to-N
matches. The polished graphical game includes original drawn art, motion trails,
human movement, pause, reset, scoring, match end and resizing. It plays to seven;
the research benchmark plays to three, capped at 1,800 control steps.

Three neural teachers imitate an analytic reference using ten normalized vector
features, including a reflected intercept and target error. This is supervised
learning with hand-designed trajectory abstractions, not pixel input or reward-only
RL. There is no action override, reference fallback or search at learned inference.
The four extraction families imitate neural labels, with validation-only candidate
selection before test access. Ensembles use matching samples, representations,
capacities and rate, with squared versus softmax-ranking residuals.

The 40,000/8,000/8,000 synthetic decision banks and validation/test scenario banks
were frozen before training. Duplicate or vertically reflected decision-state
groups cannot cross splits. Decision classes are approximately balanced, not
rollout-frequency weighted. Incoming accuracy is conditional on shots returned
by the analytic reference before model training. Fast-shot initial speeds exceed
the training range, but this one stress condition does not establish broad
out-of-distribution robustness.

All 102 tests pass. Checks include wall reflection, swept paddle collision,
scoring, terminal absorption, bounds, mirror symmetry, seeds, reference-feasible
shots, absence of reference-action overrides, checkpoint reload, portable tree
execution, prevention of test use in extraction, and artifact integrity. All
15 learned controllers' scalar runtime actions match batch calculations on all
8,000 validation states. Graphical smoke checks passed with the trained neural AI.
The frozen package contains 242 verified files. The existing Connect Four and
both Sokoban archives were checked and remain unchanged.

This is a three-seed, single-benchmark, bounded vector-control result. It does not
establish human interpretability, statistical significance, pixel perception,
optimal competitive Pong or arbitrary-physics robustness. Future confirmatory
tuning needs fresh scenarios because the test bank is now exposed.

## Files and optional use

- [Frozen report](../outputs/pong/final_run/05_report/report.md)
- [Comparison table](../outputs/pong/final_run/05_report/comparison.csv)
- [All match outcomes and sampled traces](../outputs/pong/final_run/04_test/matches.json)
- [All incoming-shot results](../outputs/pong/final_run/04_test/incoming_results.json)
- [Counterexamples](../outputs/pong/final_run/04_test/counterexamples.json)
- [Readiness and completion record](../outputs/pong/final_run/completion.json)
- [Tests and trained-AI game checks](../outputs/pong/final_run/validation.json)
- [Game preview](../outputs/pong/final_run/ui_smoke.png)
- [Fixed protocol](pong_protocol.md)

```sh
python -m gamepl pong play
# Requires a locally frozen snapshot in artifacts/
python -m gamepl pong verify-lock --run final_run
```

The default game uses the frozen seed-42 neural teacher when available. To use
an extracted controller:

```sh
python -m gamepl pong play --program outputs/pong/final_run/teacher_seed_42/02_programs/trajectory_tree/selected_program.json
```

To reproduce without overwriting the measured run, use a new run name:

```sh
python -m gamepl pong run --run reproduction_run
```

For standalone reproduction, create a Python 3.11+ environment inside the frozen
archive's `reproduction` folder, install `requirements.txt`, and run the same
command there. Dependency versions are recorded in `package_versions.json` and
the full `environment.txt`; use those versions to match the measured environment.
Platform differences can alter training. The preserved models/data are the
authoritative measured result. Completed stages validate hashes before reuse;
partial stages are preserved and rejected as complete, and archives are never
overwritten. A resume of the completed run was checked without retraining.
