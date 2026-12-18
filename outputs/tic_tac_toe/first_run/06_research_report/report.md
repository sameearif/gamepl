# Tic-tac-toe research report

## Research question

Can an automatically extracted program imitate a neural game player while remaining small and retaining playing strength?

## Experiment settings

Teacher seeds: 42, 7, 123. Training episodes per teacher: 50,000. Device: mps. Split seed: 42. Games per opponent: 1,000.

Teachers learn from rewards against an equal mixture of random and fixed-minimax opponents. Datasets cover 4,520 reachable nonterminal boards and keep rotations/reflections together. Extraction fits training data and selects by validation agreement, breaking ties by total node count. Only selected policies receive descriptive test agreement and gameplay evaluation. Exhaustive diagnostics cover every extraction candidate.

## Selected policies

| Seed | Player | Nodes | Validation agreement | Test agreement* | Random W/D/L | Perfect-play losses | Outcome errors |
|---|---|---:|---:|---:|---|---:|---:|
| 42 | Neural teacher | Not applicable | Teacher reference | Teacher reference | 936/29/35 | 0 | 372 |
| 42 | Board tree: cell values | 2829 | 64.42% | 67.80% | 914/39/47 | 500 | 440 |
| 42 | Board tree: tactical features | 1025 | 63.10% | 70.16% | 878/110/12 | 0 | 358 |
| 42 | Move-scoring tree: basic tactics | 43 | 64.86% | 72.67% | 907/86/7 | 0 | 252 |
| 42 | Move-scoring tree: after-move threats | 47 | 64.13% | 71.20% | 911/75/14 | 500 | 239 |
| 42 | Tree ensemble: squared-error objective | 70 | 67.06% | 72.82% | 911/83/6 | 0 | 247 |
| 42 | Tree ensemble: ranking objective | 300 | 68.67% | 74.74% | 936/53/11 | 500 | 91 |
| 7 | Neural teacher | Not applicable | Teacher reference | Teacher reference | 913/40/47 | 0 | 398 |
| 7 | Board tree: cell values | 1169 | 61.49% | 65.29% | 849/49/102 | 500 | 600 |
| 7 | Board tree: tactical features | 1113 | 60.91% | 63.81% | 880/104/16 | 0 | 388 |
| 7 | Move-scoring tree: basic tactics | 43 | 65.59% | 70.75% | 907/86/7 | 0 | 269 |
| 7 | Move-scoring tree: after-move threats | 29 | 65.59% | 70.31% | 907/83/10 | 500 | 220 |
| 7 | Tree ensemble: squared-error objective | 35 | 65.45% | 70.46% | 897/97/6 | 0 | 215 |
| 7 | Tree ensemble: ranking objective | 150 | 66.47% | 70.75% | 909/66/25 | 500 | 247 |
| 123 | Neural teacher | Not applicable | Teacher reference | Teacher reference | 922/33/45 | 0 | 412 |
| 123 | Board tree: cell values | 2099 | 62.66% | 61.60% | 897/39/64 | 0 | 515 |
| 123 | Board tree: tactical features | 1063 | 64.71% | 62.78% | 860/107/33 | 0 | 408 |
| 123 | Move-scoring tree: basic tactics | 43 | 68.23% | 67.50% | 907/86/7 | 0 | 252 |
| 123 | Move-scoring tree: after-move threats | 47 | 68.23% | 66.91% | 917/70/13 | 500 | 223 |
| 123 | Tree ensemble: squared-error objective | 140 | 69.25% | 68.83% | 893/102/5 | 0 | 194 |
| 123 | Tree ensemble: ranking objective | 300 | 69.11% | 67.65% | 936/53/11 | 500 | 186 |

*Test agreement is descriptive. The earlier exploratory pilot exposed this same board partition; it is not an untouched confirmatory test. The rebuilt implementation is a fresh experiment, not a promise to reproduce the old numbers bit for bit.

![Agreement versus program size](agreement_vs_program_size.png)

![Training progress](neural_training_progress.png)

## Matched objective comparison

The squared-error and ranking ensembles share after-move features, unweighted legal-action samples, depth limits 1/2/3, stage counts 1/5/10/20, learning rate 0.5, and selection rules. Only their training residuals differ. Actual tree structures and node counts may differ. The table compares each paired capacity setting, rather than attributing every selected-model difference to the objective.

| Teacher seed | Setting | Ranking minus squared agreement (percentage points) |
|---|---|---:|
| 42 | depth_1_trees_1 | +0.00 |
| 42 | depth_1_trees_5 | +0.00 |
| 42 | depth_1_trees_10 | -1.61 |
| 42 | depth_1_trees_20 | -2.64 |
| 42 | depth_2_trees_1 | +0.00 |
| 42 | depth_2_trees_5 | -4.69 |
| 42 | depth_2_trees_10 | -3.95 |
| 42 | depth_2_trees_20 | +0.59 |
| 42 | depth_3_trees_1 | -6.00 |
| 42 | depth_3_trees_5 | -4.83 |
| 42 | depth_3_trees_10 | +0.15 |
| 42 | depth_3_trees_20 | +5.42 |
| 7 | depth_1_trees_1 | +0.00 |
| 7 | depth_1_trees_5 | -1.90 |
| 7 | depth_1_trees_10 | +0.15 |
| 7 | depth_1_trees_20 | +0.73 |
| 7 | depth_2_trees_1 | +0.00 |
| 7 | depth_2_trees_5 | -1.17 |
| 7 | depth_2_trees_10 | +0.44 |
| 7 | depth_2_trees_20 | +1.17 |
| 7 | depth_3_trees_1 | +2.49 |
| 7 | depth_3_trees_5 | -0.73 |
| 7 | depth_3_trees_10 | +1.32 |
| 7 | depth_3_trees_20 | +1.76 |
| 123 | depth_1_trees_1 | +0.00 |
| 123 | depth_1_trees_5 | -1.61 |
| 123 | depth_1_trees_10 | -2.93 |
| 123 | depth_1_trees_20 | -3.51 |
| 123 | depth_2_trees_1 | +0.00 |
| 123 | depth_2_trees_5 | -2.93 |
| 123 | depth_2_trees_10 | -1.61 |
| 123 | depth_2_trees_20 | -0.44 |
| 123 | depth_3_trees_1 | +1.90 |
| 123 | depth_3_trees_5 | -0.73 |
| 123 | depth_3_trees_10 | +0.44 |
| 123 | depth_3_trees_20 | +0.88 |

## How to interpret these results

- Agreement measures imitation, not optimality. Several moves can have the same game value.
- Program nodes exclude feature code, legal-move filtering, and aggregation. Small node counts alone do not establish human interpretability.
- Fixed perfect play follows few trajectories. Zero losses against it do not establish perfect play against every legal opponent.
- Outcome errors count boards where a move lowers the best achievable eventual win/draw/loss. They are not rollout loss rates.
- Filtered legality is enforced, not learned. Unfiltered board-tree and neural behavior is recorded separately in behavior checks.
- Immediate-win and immediate-safety preferences are stricter than eventual-outcome optimization in some states; minimax can violate them while remaining outcome-optimal.
- This is exhaustive checking of a finite implemented game, not a symbolic proof or a human interpretability study.
- A small number of teacher seeds and one previously exposed split support pilot observations, not broad statistical claims.

## Read the policies and counterexamples

### Teacher seed 42

- [Dataset summary](../teacher_seed_42/02_teacher_examples/dataset_summary.md)
- [Behavior checks and counterexamples](../teacher_seed_42/05_behavior_checks/behavior_summary.md)
- [Games against perfect play](../teacher_seed_42/05_behavior_checks/games_against_perfect_play.md)

- [Board tree: cell values](../teacher_seed_42/03_readable_policies/board_cells/selected_program.txt)
- [Board tree: tactical features](../teacher_seed_42/03_readable_policies/board_tactics/selected_program.txt)
- [Move-scoring tree: basic tactics](../teacher_seed_42/03_readable_policies/move_tactics/selected_program.txt)
- [Move-scoring tree: after-move threats](../teacher_seed_42/03_readable_policies/move_after_effects/selected_program.txt)
- [Tree ensemble: squared-error objective](../teacher_seed_42/03_readable_policies/squared_error_ensemble/selected_program.txt)
- [Tree ensemble: ranking objective](../teacher_seed_42/03_readable_policies/ranking_ensemble/selected_program.txt)

### Teacher seed 7

- [Dataset summary](../teacher_seed_7/02_teacher_examples/dataset_summary.md)
- [Behavior checks and counterexamples](../teacher_seed_7/05_behavior_checks/behavior_summary.md)
- [Games against perfect play](../teacher_seed_7/05_behavior_checks/games_against_perfect_play.md)

- [Board tree: cell values](../teacher_seed_7/03_readable_policies/board_cells/selected_program.txt)
- [Board tree: tactical features](../teacher_seed_7/03_readable_policies/board_tactics/selected_program.txt)
- [Move-scoring tree: basic tactics](../teacher_seed_7/03_readable_policies/move_tactics/selected_program.txt)
- [Move-scoring tree: after-move threats](../teacher_seed_7/03_readable_policies/move_after_effects/selected_program.txt)
- [Tree ensemble: squared-error objective](../teacher_seed_7/03_readable_policies/squared_error_ensemble/selected_program.txt)
- [Tree ensemble: ranking objective](../teacher_seed_7/03_readable_policies/ranking_ensemble/selected_program.txt)

### Teacher seed 123

- [Dataset summary](../teacher_seed_123/02_teacher_examples/dataset_summary.md)
- [Behavior checks and counterexamples](../teacher_seed_123/05_behavior_checks/behavior_summary.md)
- [Games against perfect play](../teacher_seed_123/05_behavior_checks/games_against_perfect_play.md)

- [Board tree: cell values](../teacher_seed_123/03_readable_policies/board_cells/selected_program.txt)
- [Board tree: tactical features](../teacher_seed_123/03_readable_policies/board_tactics/selected_program.txt)
- [Move-scoring tree: basic tactics](../teacher_seed_123/03_readable_policies/move_tactics/selected_program.txt)
- [Move-scoring tree: after-move threats](../teacher_seed_123/03_readable_policies/move_after_effects/selected_program.txt)
- [Tree ensemble: squared-error objective](../teacher_seed_123/03_readable_policies/squared_error_ensemble/selected_program.txt)
- [Tree ensemble: ranking objective](../teacher_seed_123/03_readable_policies/ranking_ensemble/selected_program.txt)

## Provenance

Source artifact hashes and stage settings are in source_records.json. Exact package versions are in software_versions.json and run_settings.json. The repository documentation defines feature semantics and the ordered reproduction commands. Do not mix these regenerated outputs with historical pilot measurements.
