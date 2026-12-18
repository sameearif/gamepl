# Connect Four research report

Question: do the compact policy representations studied on Tic-tac-toe transfer to a larger game?

Teacher seeds: [42, 7, 123]; training episodes: 10,000; device: cpu. Collection games: 1000; games per opponent: 200; search depth: 3 plies.

Learner: Double DQN. Bounded action values: True.

Neural architecture: shared_tactical. Tactical ranking loss weight: 1.0.

Training opponents: 30% random, 40% randomized safe tactical, 30% randomized depth-2 search. Extraction uses the same independently sampled boards for each teacher. Mirror groups are disjoint across splits. Candidates are selected by validation agreement, then node count. The test split is used only in the evaluation stage after selection; any later tuning exposes it.

| Seed | Player | Nodes | Validation | Test | Random wins/losses | Tactical losses | Search losses |
|---|---|---:|---:|---:|---|---:|---:|
| 42 | Neural teacher | Reference | Reference | Reference | 200/0 | 100 | 200 |
| 42 | Board-cell tree (control) | 2473 | 46.30% | 43.64% | 143/57 | 200 | 200 |
| 42 | Shared tactical move tree | 109 | 66.29% | 67.12% | 195/5 | 100 | 100 |
| 42 | Squared-error move ensemble | 60 | 68.19% | 69.84% | 199/1 | 200 | 100 |
| 42 | Ranking move ensemble (comparison) | 300 | 71.46% | 71.85% | 194/6 | 200 | 100 |
| 7 | Neural teacher | Reference | Reference | Reference | 199/1 | 100 | 200 |
| 7 | Board-cell tree (control) | 2167 | 46.62% | 45.82% | 161/39 | 200 | 200 |
| 7 | Shared tactical move tree | 107 | 69.12% | 68.80% | 200/0 | 200 | 100 |
| 7 | Squared-error move ensemble | 300 | 71.90% | 72.28% | 200/0 | 100 | 200 |
| 7 | Ranking move ensemble (comparison) | 300 | 74.24% | 74.18% | 198/2 | 100 | 100 |
| 123 | Neural teacher | Reference | Reference | Reference | 200/0 | 100 | 100 |
| 123 | Board-cell tree (control) | 2225 | 47.33% | 49.02% | 188/12 | 100 | 200 |
| 123 | Shared tactical move tree | 115 | 69.99% | 69.40% | 200/0 | 200 | 100 |
| 123 | Squared-error move ensemble | 75 | 75.54% | 75.71% | 199/1 | 100 | 100 |
| 123 | Ranking move ensemble (comparison) | 300 | 76.63% | 77.23% | 200/0 | 200 | 100 |

Full wins/draws/losses, seat-specific losses, and raw illegal forfeits are in each teacher's game_results.csv.

![Agreement versus size](agreement_vs_size.png)

## Matched objectives

Squared-error and ranking use identical move features, unweighted action samples, capacity grids, and rate 0.5. Only residuals differ. Single move trees instead weight each board equally. Actual fitted structures can differ. See matched_objective_comparison.csv for every paired capacity setting.

## Scope and interpretation

- The search opponent is bounded and heuristic, not perfect. Repeated deterministic trajectories are not independent games.
- Tactical checks are exact predicates on checked boards, but full state coverage is NOT exhaustive.
- The opening prefix covers all legal decision states through 4 plies. Other domains are sampled.
- No exact eventual-minimax-outcome verification is claimed for Connect Four.
- Move selection enforces legality. Program nodes exclude hand-designed feature calculations and aggregation.
- State/mirror groups, not whole games, define splits; correlated trajectories may cross splits.
- Sampled imitation fidelity differs from neural rollout frequency; teacher quality must be assessed separately.
- Three seeds and one split are a transfer pilot, not statistical evidence of universal superiority.

## Readable policies and counterexamples

## Teacher improvement experiment

A new benchmark was frozen before training, excluding every mirror group in the original benchmark. Explicit tactical restart boards also exclude the new benchmark and constructed-case groups; ordinary gameplay can still encounter related or identical states. Tactical restarts supply hand-designed starting positions. This final shared-tactical teacher additionally uses rule-derived ranking supervision during training, as detailed below; no runtime tactical override is applied.

Every teacher passed predeclared validation-only suitability criteria before extraction. This screening is not a guarantee of strong play; randomized depth-limited opponents probe residual weaknesses. Original teacher weights are re-evaluated on the same fresh validation benchmark in baseline_teacher_comparison.csv. Training opponents and restart distributions both changed, so this experiment does not isolate the contribution of either change.

Constructed tactical cases exercise horizontal/vertical wins and blocks, diagonal wins, and mirrored patterns. They provide non-vacuous local coverage alongside the shallow prefix, not statistical generalization evidence.

### Randomized-opponent robustness

| Teacher seed | Player | Randomized tactical losses | Randomized search losses |
|---|---|---:|---:|
| 42 | Neural teacher | 75 | 200 |
| 42 | Board-cell tree (control) | 197 | 200 |
| 42 | Shared tactical move tree | 141 | 149 |
| 42 | Squared-error move ensemble | 68 | 156 |
| 42 | Ranking move ensemble (comparison) | 145 | 149 |
| 7 | Neural teacher | 63 | 200 |
| 7 | Board-cell tree (control) | 194 | 200 |
| 7 | Shared tactical move tree | 82 | 149 |
| 7 | Squared-error move ensemble | 72 | 200 |
| 7 | Ranking move ensemble (comparison) | 73 | 146 |
| 123 | Neural teacher | 36 | 126 |
| 123 | Board-cell tree (control) | 151 | 200 |
| 123 | Shared tactical move tree | 75 | 156 |
| 123 | Squared-error move ensemble | 51 | 166 |
| 123 | Ranking move ensemble (comparison) | 49 | 166 |

## Bounded Double DQN experiment

Online action values choose the legal bootstrap action; target-network values evaluate it. A tanh output restricts values to [-1, 1], matching the terminal-reward return bounds. Bounds do not by themselves establish calibration or correct move ranking. The archived unbounded models retain their original inference semantics.

A [tiny training-only fit check](../00_learning_sanity/learning_sanity.md) passed before full training. It exercises the same network/update helper but measures memorization on 24 training positions, not generalization. The sanity weights are never used to initialize teachers. Double targets and value bounds change together; no single-component causal claim is justified.

## Shared tactical neural teacher

The teacher is a learned neural scorer shared across moves, with nine normalized tactical features and two 64-unit hidden layers. It combines Double DQN reward loss with a weight-1, margin-0.1 training loss that favors immediate wins and safe moves. This is additional rule-derived supervision. At inference, only full-column masking is applied: there is no hard-coded win/block action override. Teacher and extracted programs benefit from the same hand-designed features. This is a domain-informed neural-teacher experiment, not evidence that raw-board reward-only RL learned these tactical abstractions. Earlier raw-board failures remain the negative controls.

### Teacher 42

- [Dataset](../teacher_seed_42/02_teacher_examples/dataset_summary.md)
- [Games](../teacher_seed_42/04_game_evaluation/game_results.csv)
- [Tactical checks](../teacher_seed_42/05_tactical_checks/behavior_summary.md)
- [Search game traces](../teacher_seed_42/05_tactical_checks/games_against_search.md)
- [Teacher suitability and paired baseline comparison](../teacher_seed_42/01b_teacher_quality/teacher_quality.md)
- [Board-cell tree (control)](../teacher_seed_42/03_readable_policies/board_cells/selected_program.txt)
- [Shared tactical move tree](../teacher_seed_42/03_readable_policies/move_tactics/selected_program.txt)
- [Squared-error move ensemble](../teacher_seed_42/03_readable_policies/squared_error_ensemble/selected_program.txt)
- [Ranking move ensemble (comparison)](../teacher_seed_42/03_readable_policies/ranking_ensemble/selected_program.txt)

### Teacher 7

- [Dataset](../teacher_seed_7/02_teacher_examples/dataset_summary.md)
- [Games](../teacher_seed_7/04_game_evaluation/game_results.csv)
- [Tactical checks](../teacher_seed_7/05_tactical_checks/behavior_summary.md)
- [Search game traces](../teacher_seed_7/05_tactical_checks/games_against_search.md)
- [Teacher suitability and paired baseline comparison](../teacher_seed_7/01b_teacher_quality/teacher_quality.md)
- [Board-cell tree (control)](../teacher_seed_7/03_readable_policies/board_cells/selected_program.txt)
- [Shared tactical move tree](../teacher_seed_7/03_readable_policies/move_tactics/selected_program.txt)
- [Squared-error move ensemble](../teacher_seed_7/03_readable_policies/squared_error_ensemble/selected_program.txt)
- [Ranking move ensemble (comparison)](../teacher_seed_7/03_readable_policies/ranking_ensemble/selected_program.txt)

### Teacher 123

- [Dataset](../teacher_seed_123/02_teacher_examples/dataset_summary.md)
- [Games](../teacher_seed_123/04_game_evaluation/game_results.csv)
- [Tactical checks](../teacher_seed_123/05_tactical_checks/behavior_summary.md)
- [Search game traces](../teacher_seed_123/05_tactical_checks/games_against_search.md)
- [Teacher suitability and paired baseline comparison](../teacher_seed_123/01b_teacher_quality/teacher_quality.md)
- [Board-cell tree (control)](../teacher_seed_123/03_readable_policies/board_cells/selected_program.txt)
- [Shared tactical move tree](../teacher_seed_123/03_readable_policies/move_tactics/selected_program.txt)
- [Squared-error move ensemble](../teacher_seed_123/03_readable_policies/squared_error_ensemble/selected_program.txt)
- [Ranking move ensemble (comparison)](../teacher_seed_123/03_readable_policies/ranking_ensemble/selected_program.txt)

Source hashes and settings are retained with every completed stage. These are newly generated results; the implementation has no built-in assumption that transfer succeeds.
