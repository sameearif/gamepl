# Sokoban: locked two-box transfer pilot

## Experiment

60 generated 6×6 layouts, two boxes and two goals, 3 neural seeds. 40 training layouts, 10 validation layouts, 10 held-out test layouts. Full D4 layout groups are disjoint. Layouts include walls and goals; box/player configurations share their layout's split.

Exact reverse BFS audited 76,986 valid configurations, including 15,201 solvable configurations; Bellman-equation violations: 0. The solver minimizes walking actions, counting a push as one action, rather than minimizing pushes.

Neural teachers are solver-supervised shared action scorers over 24 hand-designed features with two 64-unit ReLU layers. This is imitation learning with exact reference labels, not reward-only reinforcement learning. The loss maximizes probability of any shortest-path action. Each teacher trains for 120 epochs on CPU; checkpoint selection uses validation optimal-action rate. Inference uses the learned score with legal-action masking only, without exact search, deadlock pruning, a goal override, or a history-dependent cycle escape.

Features use geometry, normalized distances, static dead squares and reachable push positions. Static geometry preprocessing ignores other boxes and does not consult exact state-solution distances. Teacher and move programs share these features; board trees use four raw binary cell channels. Feature engineering and its computational cost are part of the method, outside tree-node counts.

## Held-out results

| Seed | Policy | Nodes | Teacher agreement | Optimal actions | Puzzles solved | Immediate deadlocks |
|---|---|---:|---:|---:|---:|---:|
| 42 | neural_teacher | neural | 100.00% | 77.57% | 22/120 | 18 |
| 42 | board_tree | 869 | 65.38% | 63.53% | 0/120 | 123 |
| 42 | move_tree | 337 | 81.34% | 75.92% | 19/120 | 29 |
| 42 | squared_ensemble | 300 | 84.86% | 75.51% | 24/120 | 46 |
| 42 | ranking_ensemble | 300 | 80.58% | 77.16% | 23/120 | 46 |
| 7 | neural_teacher | neural | 100.00% | 77.91% | 24/120 | 18 |
| 7 | board_tree | 821 | 67.91% | 65.21% | 0/120 | 97 |
| 7 | move_tree | 313 | 83.05% | 75.79% | 21/120 | 38 |
| 7 | squared_ensemble | 140 | 85.45% | 75.79% | 22/120 | 46 |
| 7 | ranking_ensemble | 300 | 83.25% | 75.79% | 19/120 | 48 |
| 123 | neural_teacher | neural | 100.00% | 77.33% | 22/120 | 20 |
| 123 | board_tree | 821 | 61.27% | 64.66% | 0/120 | 130 |
| 123 | move_tree | 327 | 80.89% | 76.16% | 25/120 | 32 |
| 123 | squared_ensemble | 300 | 85.99% | 75.86% | 27/120 | 34 |
| 123 | ranking_ensemble | 300 | 79.32% | 76.23% | 22/120 | 50 |

![Agreement versus size](agreement_vs_size.png)

## References and rollout rules

- exact_solver: 120/120 puzzles solved; 0 deadlocks, 0 loops, 0 timeouts.
- random_legal: 19/120 puzzles solved; 101 deadlocks, 0 loops, 0 timeouts.

Each policy starts from the same 12 presampled solvable cases per test layout, with both boxes initially off-goal and shortest solutions of at least four steps. Horizon: 128 actions. Exact unsolvability after a move is recorded as deadlock. A repeated state ends deterministic policies as a loop because their future would repeat. Random play may revisit states and continue to the horizon. Per-layout counts and excess steps on solved cases are retained in the rollout metrics. These cases are correlated within ten layouts, not 120 independent level designs.

## Selection and checks

All level groups and rollout starts are frozen before training. All three neural checkpoints and all program candidates are selected before test scoring. Program selection maximizes validation agreement to its teacher, then minimizes nodes and candidate name; no refitting. The two ensembles use the same features, board-equal action weights, depth/count grids and learning rate; only the residual objective differs. Classifier and regressor exports are checked numerically against sklearn on their training samples. Checkpoint reload inference is checked exactly. The solver receives an independent forward-BFS test on tiny levels plus the exhaustive Bellman audit on generated levels. Test-state diagnostics cover every solvable nonterminal configuration of the ten test layouts, not all possible Sokoban levels.

## Limitations

A greedy policy can loop even with high optimal-action accuracy. Teacher fidelity is not solution quality, and legal moves can create irreversible deadlocks. The small-layout, two-box distribution limits transfer; goals and walls vary, but board size and box count do not. Oracle training labels and feature engineering make this a domain-informed supervised pilot. Three seeds share a single level split. No significance claim, human interpretability result, full Sokoban verification, large-level capability or RL success is established.

## Artifacts

- [Comparison table](comparison.csv)
- [All test-state metrics](../04_evaluation/state_metrics.json)
- [Rollout results and per-layout counts](../04_evaluation/rollout_metrics.json)
- [Counterexamples](../04_evaluation/counterexamples.json)
- [Game traces](../04_evaluation/game_traces.json)
- [Finite-domain reference audit](../00_benchmark/reference_audit.json)

### Teacher 42

- [Training summary](../teacher_seed_42/01_teacher/training_summary.json)
- [board_tree policy](../teacher_seed_42/03_programs/board_tree/selected_program.txt)
- [move_tree policy](../teacher_seed_42/03_programs/move_tree/selected_program.txt)
- [squared_ensemble policy](../teacher_seed_42/03_programs/squared_ensemble/selected_program.txt)
- [ranking_ensemble policy](../teacher_seed_42/03_programs/ranking_ensemble/selected_program.txt)

### Teacher 7

- [Training summary](../teacher_seed_7/01_teacher/training_summary.json)
- [board_tree policy](../teacher_seed_7/03_programs/board_tree/selected_program.txt)
- [move_tree policy](../teacher_seed_7/03_programs/move_tree/selected_program.txt)
- [squared_ensemble policy](../teacher_seed_7/03_programs/squared_ensemble/selected_program.txt)
- [ranking_ensemble policy](../teacher_seed_7/03_programs/ranking_ensemble/selected_program.txt)

### Teacher 123

- [Training summary](../teacher_seed_123/01_teacher/training_summary.json)
- [board_tree policy](../teacher_seed_123/03_programs/board_tree/selected_program.txt)
- [move_tree policy](../teacher_seed_123/03_programs/move_tree/selected_program.txt)
- [squared_ensemble policy](../teacher_seed_123/03_programs/squared_ensemble/selected_program.txt)
- [ranking_ensemble policy](../teacher_seed_123/03_programs/ranking_ensemble/selected_program.txt)
