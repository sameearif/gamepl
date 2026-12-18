# Connect Four research report

Question: do the compact policy representations studied on Tic-tac-toe transfer to a larger game?

Teacher seeds: [42, 7, 123]; training episodes: 50,000; device: mps. Collection games: 1000; games per opponent: 200; search depth: 2 plies.

Teachers train from rewards against random/tactical opponents. Extraction uses the same independently sampled boards for each teacher. Mirror groups are disjoint across splits. Candidates are selected by validation agreement, then node count. The test split is used only in the evaluation stage after selection; any later tuning exposes it.

| Seed | Player | Nodes | Validation | Test | Random wins/losses | Tactical losses | Search losses |
|---|---|---:|---:|---:|---|---:|---:|
| 42 | Neural teacher | Reference | Reference | Reference | 169/31 | 0 | 200 |
| 42 | Board-cell tree (control) | 2603 | 52.61% | 54.14% | 165/35 | 200 | 200 |
| 42 | Shared tactical move tree | 31 | 39.46% | 38.33% | 186/14 | 100 | 200 |
| 42 | Squared-error move ensemble | 35 | 38.71% | 38.60% | 189/11 | 100 | 200 |
| 42 | Ranking move ensemble (comparison) | 150 | 40.21% | 39.45% | 191/9 | 100 | 200 |
| 7 | Neural teacher | Reference | Reference | Reference | 162/38 | 0 | 200 |
| 7 | Board-cell tree (control) | 2911 | 53.50% | 53.52% | 161/39 | 200 | 200 |
| 7 | Shared tactical move tree | 7 | 34.68% | 36.45% | 176/24 | 200 | 200 |
| 7 | Squared-error move ensemble | 15 | 34.77% | 35.33% | 172/28 | 200 | 200 |
| 7 | Ranking move ensemble (comparison) | 15 | 34.77% | 36.54% | 176/24 | 200 | 200 |
| 123 | Neural teacher | Reference | Reference | Reference | 169/31 | 0 | 200 |
| 123 | Board-cell tree (control) | 3069 | 52.97% | 54.05% | 178/22 | 200 | 200 |
| 123 | Shared tactical move tree | 123 | 30.29% | 27.85% | 185/15 | 100 | 200 |
| 123 | Squared-error move ensemble | 138 | 31.49% | 30.72% | 192/8 | 100 | 100 |
| 123 | Ranking move ensemble (comparison) | 75 | 30.34% | 29.02% | 180/20 | 100 | 200 |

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

### Teacher 42

- [Dataset](../teacher_seed_42/02_teacher_examples/dataset_summary.md)
- [Games](../teacher_seed_42/04_game_evaluation/game_results.csv)
- [Tactical checks](../teacher_seed_42/05_tactical_checks/behavior_summary.md)
- [Search game traces](../teacher_seed_42/05_tactical_checks/games_against_search.md)
- [Board-cell tree (control)](../teacher_seed_42/03_readable_policies/board_cells/selected_program.txt)
- [Shared tactical move tree](../teacher_seed_42/03_readable_policies/move_tactics/selected_program.txt)
- [Squared-error move ensemble](../teacher_seed_42/03_readable_policies/squared_error_ensemble/selected_program.txt)
- [Ranking move ensemble (comparison)](../teacher_seed_42/03_readable_policies/ranking_ensemble/selected_program.txt)

### Teacher 7

- [Dataset](../teacher_seed_7/02_teacher_examples/dataset_summary.md)
- [Games](../teacher_seed_7/04_game_evaluation/game_results.csv)
- [Tactical checks](../teacher_seed_7/05_tactical_checks/behavior_summary.md)
- [Search game traces](../teacher_seed_7/05_tactical_checks/games_against_search.md)
- [Board-cell tree (control)](../teacher_seed_7/03_readable_policies/board_cells/selected_program.txt)
- [Shared tactical move tree](../teacher_seed_7/03_readable_policies/move_tactics/selected_program.txt)
- [Squared-error move ensemble](../teacher_seed_7/03_readable_policies/squared_error_ensemble/selected_program.txt)
- [Ranking move ensemble (comparison)](../teacher_seed_7/03_readable_policies/ranking_ensemble/selected_program.txt)

### Teacher 123

- [Dataset](../teacher_seed_123/02_teacher_examples/dataset_summary.md)
- [Games](../teacher_seed_123/04_game_evaluation/game_results.csv)
- [Tactical checks](../teacher_seed_123/05_tactical_checks/behavior_summary.md)
- [Search game traces](../teacher_seed_123/05_tactical_checks/games_against_search.md)
- [Board-cell tree (control)](../teacher_seed_123/03_readable_policies/board_cells/selected_program.txt)
- [Shared tactical move tree](../teacher_seed_123/03_readable_policies/move_tactics/selected_program.txt)
- [Squared-error move ensemble](../teacher_seed_123/03_readable_policies/squared_error_ensemble/selected_program.txt)
- [Ranking move ensemble (comparison)](../teacher_seed_123/03_readable_policies/ranking_ensemble/selected_program.txt)

Source hashes and settings are retained with every completed stage. These are newly generated results; the implementation has no built-in assumption that transfer succeeds.
