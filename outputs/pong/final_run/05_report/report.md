# Pong control and program-extraction pilot

## Method and scope

Original two-paddle Pong, unit-width 0.625-height arena, fixed 1/60-second control steps. Paddles move first and remain fixed during each ball integration interval. The engine integrates ball-wall, paddle-plane and score events at collision times. Paddles use a radius-expanded vertical hit interval; this is the declared arcade collision model, not exact rounded-corner rigid-body simulation. Impact offset determines return angle; speed rises 3.5% per paddle hit to a 1.25 cap. Serve randomness is explicitly seeded. Actions are up, stay, down; both sides use a mirrored left-paddle view.

Three neural teachers imitate an analytic reference controller. This is supervised learning, not reward-only RL. Ten features include six normalized kinematic values plus reflected intercept, target-minus-paddle error, approaching flag and time to contact. Reflected intercept uses a triangular-wave wall reflection; target clamps that intercept to the paddle-center bounds, or recenters when the ball is moving away. These are hand-designed trajectory abstractions supplied to both teacher and trajectory programs. No reference-action override, runtime search or fallback is used by learned players. Raw-kinematic trees omit the four trajectory features.

Teachers have two 64-unit ReLU layers and three action logits, trained on CPU for 80 epochs with Adam 0.002, batch 512, cross-entropy and gradient clipping at norm 5. The checkpoint maximizes validation reference-action agreement; earliest epochs break ties. Training/validation/test decisions come from separate seeded synthetic, approximately class-balanced banks, not observed rollout frequency. Identical or vertically reflected states cannot cross bank boundaries. Their reference labels use a 0.009 target-error dead zone. World-state and scenario files are frozen before training.

Extracted classifiers and vector-leaf ensembles imitate neural actions on training states only. Program selection maximizes validation teacher agreement, then minimizes total nodes and candidate name; no refitting. Squared and softmax-ranking residual ensembles share features, samples, depth/count grids and rate. All candidates and selections are retained. JSON and complete readable programs include normalization, aggregation and up/stay/down tie rules. Node counts exclude trajectory calculations and physics.

## Fresh held-out results

| Seed | Player | Nodes | Teacher agreement | Normal returns | Fast-shot returns | Random W/L/T | Reactive W/L/T | Predictive W/L/T |
|---|---|---:|---:|---:|---:|---|---|---|
| 42 | neural_teacher | — | 100.00% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 42 | kinematic_tree | 1643 | 76.20% | 338/400 | 161/200 | 20/0/0 | 0/6/14 | 0/2/18 |
| 42 | trajectory_tree | 79 | 99.75% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 42 | squared_ensemble | 35 | 99.81% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 42 | ranking_ensemble | 35 | 99.83% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 7 | neural_teacher | — | 100.00% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 7 | kinematic_tree | 1685 | 76.29% | 320/400 | 159/200 | 20/0/0 | 0/6/14 | 0/3/17 |
| 7 | trajectory_tree | 109 | 99.70% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 7 | squared_ensemble | 35 | 99.74% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 7 | ranking_ensemble | 35 | 99.72% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 123 | neural_teacher | — | 100.00% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 123 | kinematic_tree | 1681 | 76.81% | 338/400 | 154/200 | 20/0/0 | 0/5/15 | 0/0/20 |
| 123 | trajectory_tree | 85 | 99.84% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 123 | squared_ensemble | 103 | 99.84% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| 123 | ranking_ensemble | 75 | 99.86% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| reference | predictive_reference | — | 100.00% | 400/400 | 200/200 | 20/0/0 | 0/0/20 | 0/0/20 |
| reference | reactive_reference | — | — | 399/400 | 183/200 | 20/0/0 | 0/0/20 | 0/0/20 |

![Program agreement versus size](agreement_vs_size.png)

## Readiness and interpretation

The validation gate precedes test access. For every neural controller and every selected trajectory tree/ensemble: normal return rate ≥95%, fast-shot return rate ≥90%, and random-opponent match win rate ≥80%, with zero illegal actions. Neural reference fidelity must be ≥98%; program teacher fidelity must be ≥95%. The same gates apply to held-out test. Raw-kinematic trees are controls, not required to meet the trajectory-model gate. Failed gates stop progression and are not silently relaxed.

Incoming shots are drawn randomly and retained only if the analytic reference successfully returns them in the actual physics engine, before learned models are trained. Return accuracy therefore concerns a reference-feasible conditional distribution, not arbitrary or physically impossible shots. Normal initial speeds are 0.6–1.2; fast-shot initial speeds are 1.25–1.5 (above training's 1.25 maximum). Paddle hits subsequently use the usual 1.25 speed cap. Fast-shot performance does not establish general out-of-distribution robustness. Initial-state records and every incoming outcome are retained; misses include examples for diagnosis.

Matches are first to 3, capped at 1800 steps (30 simulated seconds), 20 per opponent. Seats alternate, and match/serve/opponent randomness is paired across learned policies. A timed-out unfinished match is a timeout regardless of score; it is not counted as a win or a draw by score. Reactive and predictive opponents are comparisons, with no required win threshold. These opponents are handcrafted controllers, not optimal-game solutions. Predictive-vs-predictive rallies can last until timeout. The screen game plays to seven; the research match format is the first-to-three bounded format above.

This is a three-seed single-benchmark, vector-state, feature-informed control pilot. It does not establish pixel-based perception, pure RL success, human interpretability, optimal competitive Pong or universal physics robustness. State agreement, return accuracy and match outcomes are different quantities. Program size does not include the cost of the hand-designed trajectory features. The test set is now exposed; confirmatory tuning needs fresh scenarios.

## Evidence

- [Comparison CSV](comparison.csv)
- [Validation gate](../03_validation/gate.json)
- [Test gate](../04_test/gate.json)
- [Every test match and sampled traces](../04_test/matches.json)
- [Every incoming-shot outcome](../04_test/incoming_results.json)
- [Counterexamples](../04_test/counterexamples.json)
- [Frozen benchmark notes](../00_benchmark/benchmark_notes.json)

### Seed 42

- [Training](../teacher_seed_42/01_teacher/summary.json)
- [kinematic_tree](../teacher_seed_42/02_programs/kinematic_tree/selected_program.txt)
- [trajectory_tree](../teacher_seed_42/02_programs/trajectory_tree/selected_program.txt)
- [squared_ensemble](../teacher_seed_42/02_programs/squared_ensemble/selected_program.txt)
- [ranking_ensemble](../teacher_seed_42/02_programs/ranking_ensemble/selected_program.txt)

### Seed 7

- [Training](../teacher_seed_7/01_teacher/summary.json)
- [kinematic_tree](../teacher_seed_7/02_programs/kinematic_tree/selected_program.txt)
- [trajectory_tree](../teacher_seed_7/02_programs/trajectory_tree/selected_program.txt)
- [squared_ensemble](../teacher_seed_7/02_programs/squared_ensemble/selected_program.txt)
- [ranking_ensemble](../teacher_seed_7/02_programs/ranking_ensemble/selected_program.txt)

### Seed 123

- [Training](../teacher_seed_123/01_teacher/summary.json)
- [kinematic_tree](../teacher_seed_123/02_programs/kinematic_tree/selected_program.txt)
- [trajectory_tree](../teacher_seed_123/02_programs/trajectory_tree/selected_program.txt)
- [squared_ensemble](../teacher_seed_123/02_programs/squared_ensemble/selected_program.txt)
- [ranking_ensemble](../teacher_seed_123/02_programs/ranking_ensemble/selected_program.txt)
