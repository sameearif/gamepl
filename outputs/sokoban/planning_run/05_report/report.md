# Sokoban planning follow-up

## Result and readiness scope

The readiness gates concern reliable bounded planning, not a search-free neural policy. All required planners must solve at least 95% of fixed validation cases before test evaluation, and at least 95% of fresh test cases. Original frozen results are preserved. Uniform-cost search and greedy policies are controls that separate search from learning.

| Seed | Policy | Solved | Median expansions | Mean excess steps | Nodes | Teacher value MAE (steps) |
|---|---|---:|---:|---:|---:|---:|
| reference | uniform_cost | 400/400 | 157.00 | 0.00 | — | — |
| 42 | neural_search | 400/400 | 34.00 | 0.61 | — | — |
| 42 | board_value_tree | 400/400 | 90.50 | 0.76 | 2373 | 12.32 |
| 42 | geometry_value_tree | 400/400 | 31.00 | 0.32 | 391 | 4.13 |
| 42 | squared_value_ensemble | 400/400 | 39.50 | 0.07 | 451 | 4.98 |
| 42 | absolute_value_ensemble | 400/400 | 38.00 | 0.03 | 451 | 4.67 |
| 7 | neural_search | 400/400 | 31.00 | 0.80 | — | — |
| 7 | board_value_tree | 400/400 | 100.00 | 0.59 | 2437 | 12.02 |
| 7 | geometry_value_tree | 400/400 | 27.00 | 0.34 | 381 | 4.66 |
| 7 | squared_value_ensemble | 400/400 | 35.50 | 0.12 | 451 | 5.34 |
| 7 | absolute_value_ensemble | 400/400 | 33.00 | 0.07 | 451 | 5.17 |
| 123 | neural_search | 400/400 | 36.50 | 0.85 | — | — |
| 123 | board_value_tree | 400/400 | 98.00 | 0.70 | 2551 | 11.74 |
| 123 | geometry_value_tree | 400/400 | 28.00 | 0.37 | 407 | 4.88 |
| 123 | squared_value_ensemble | 400/400 | 39.00 | 0.09 | 451 | 5.65 |
| 123 | absolute_value_ensemble | 400/400 | 37.00 | 0.03 | 451 | 5.35 |
| 42 | new_neural_greedy | 5/400 | — | 0.00 | — | — |
| 42 | original_neural_greedy | 49/400 | — | 0.06 | — | — |
| 7 | new_neural_greedy | 10/400 | — | 0.00 | — | — |
| 7 | original_neural_greedy | 37/400 | — | 0.14 | — | — |
| 123 | new_neural_greedy | 4/400 | — | 0.00 | — | — |
| 123 | original_neural_greedy | 35/400 | — | 0.09 | — | — |

## Data and learning

380 fresh 6×6 two-box layouts: 300 train, 40 validation, 40 test. All old layout symmetry groups are excluded, and full D4 groups remain disjoint between new splits. A layout includes floor geometry and goals; the same wall pattern may recur with different goals. Each test layout supplies 10 starts with both boxes off-goal and exact distance ≥4. These starts are correlated within layouts. The benchmark and protocol were fixed before training.

The reference audited 438,339 configurations with 0 Bellman violations and no old-layout overlap. At most 128 solvable and 128 unsolvable states per layout supply value training/validation examples. Solvable targets are shortest walking distances; unsolvable targets use the declared finite penalty 64. This penalty is a learning target, not an exact distance.

Neural teachers receive the complete four-channel 6×6 board (144 inputs), with two 128-unit ReLU layers and a Softplus scalar head. They predict distance divided by 32. Training uses exact-solver supervision, Huber loss, Adam 0.001, batch 512, 80 CPU epochs, seeds [42, 7, 123]. Checkpoint selection minimizes validation target MAE, with earliest-epoch ties. This remains supervised learning, not RL.

## What changed at inference

A learned value guides an explicit graph-search queue using g+h. Only legal U,R,D,L transitions are generated. Visited-state handling prevents infinite cycling; full paths are reconstructed and replay-validated. Search does not consult the reverse reference solver, training targets or solution tables. The heuristic is clipped to [0,64]. There is no oracle fallback or learned deadlock pruning. The budget is 2000 unique expansions per start. Nodes are expanded once, so the learned search does not guarantee shortest paths; the zero-heuristic control does.

This benchmark's largest complete configuration graph has 1680 states, fewer than the search budget. Consequently graph search can solve every solvable benchmark case even with a zero heuristic. **The solve-rate improvement is supplied by search and cycle handling, not proof that the neural representation fixed greedy planning.** Heuristic usefulness must be assessed through expansions, scoring cost, path overhead and the greedy controls. Search efficiency and shortest-path quality can disagree. No large-level competence or general search-budget guarantee is claimed.

## Program extraction

The extracted object is now a learned state-value heuristic inside a disclosed fixed planner, rather than the old one-step action classifier. Four representations are fitted only to neural values: raw-board tree, 12-feature geometric tree, squared-error boosting, and absolute-error boosting. This is a distinct follow-up condition; the last ensemble is not the old ranking objective. The two boosting methods share features, training samples, capacities and rate, while their losses differ. Candidates minimize validation neural-value MAE, then nodes and name. There is no refitting or test-based selection. All tree constants, thresholds, scalar bias leaves and aggregation are exported to portable JSON; the text exports include the full search pseudocode. Runtime exports are checked against sklearn. Node counts include the boosting bias leaf but exclude feature code, queue, parent maps and closed set.

Geometry features are the 12 state-summary features in sokoban_planner.py: boxes on goals, box-goal assignment wall/Manhattan distances, player-box distance, reachable push positions and nearest distance, static-dead-square box count, legal action count, player on goal, box adjacency, box-wall adjacency and reachable-floor fraction. Normalization divisors are [2,36,36,36,8,36,2,4,1,8,8,1]. Static geometry ignores other boxes; dynamic reachability respects them. The exact reference distance is never an inference feature.

## Checks and evidence

All teacher checkpoints and program selections are frozen before test scoring. Validation gates stop the run before opening test results if required planners fail. Every reported solution is replayed, checked for legality, repeated states, final solved status and length no shorter than the exact reference. Uniform-cost paths must equal exact shortest distances. Full case paths, failures, per-layout outcomes, inference timing and scoring counts are retained. Timing includes heuristic scoring and is descriptive for this CPU only.

This is a three-seed, single-split, bounded planning pilot. It does not show statistically significant superiority, human interpretability, pure policy learning success or full Sokoban verification. The test split is now exposed; future method tuning needs another holdout for confirmatory claims.

- [Validation gate](../03_validation/gate.json)
- [Test gate](../04_test/gate.json)
- [Full case plans and controls](../04_test/case_results.json)
- [Per-layout outcomes and costs](../04_test/summary.json)
- [Heuristic fidelity](../04_test/value_metrics.json)
- [Reference audit](../00_benchmark/audit.json)

### Seed 42

- [Training](../teacher_seed_42/01_teacher/summary.json)
- [board_value_tree](../teacher_seed_42/02_programs/board_value_tree/selected_program.txt)
- [geometry_value_tree](../teacher_seed_42/02_programs/geometry_value_tree/selected_program.txt)
- [squared_value_ensemble](../teacher_seed_42/02_programs/squared_value_ensemble/selected_program.txt)
- [absolute_value_ensemble](../teacher_seed_42/02_programs/absolute_value_ensemble/selected_program.txt)

### Seed 7

- [Training](../teacher_seed_7/01_teacher/summary.json)
- [board_value_tree](../teacher_seed_7/02_programs/board_value_tree/selected_program.txt)
- [geometry_value_tree](../teacher_seed_7/02_programs/geometry_value_tree/selected_program.txt)
- [squared_value_ensemble](../teacher_seed_7/02_programs/squared_value_ensemble/selected_program.txt)
- [absolute_value_ensemble](../teacher_seed_7/02_programs/absolute_value_ensemble/selected_program.txt)

### Seed 123

- [Training](../teacher_seed_123/01_teacher/summary.json)
- [board_value_tree](../teacher_seed_123/02_programs/board_value_tree/selected_program.txt)
- [geometry_value_tree](../teacher_seed_123/02_programs/geometry_value_tree/selected_program.txt)
- [squared_value_ensemble](../teacher_seed_123/02_programs/squared_value_ensemble/selected_program.txt)
- [absolute_value_ensemble](../teacher_seed_123/02_programs/absolute_value_ensemble/selected_program.txt)
