# Space Invaders: bounded arcade control pilot

## Implementation and task

Original single-wave Space Invaders-style engine and pixel/vector art, not a prebuilt game or pretrained player. The 480×640 arena has 2–3 rows and 4–6 columns of moving enemies, edge turns and descents, accelerating fleet movement as enemies die, player/enemy projectiles, shooting cooldown, three lives, hit immunity, scoring, wave completion, invasion, loss and timeout. Bunkers, UFO bonuses and the full original commercial game's rules are outside this bounded variant. The graphical client advances through increasingly hard waves; the research benchmark measures individual waves.

Thirty fixed ticks/second. Player movement is clamped before projectile integration. Bullets and moving targets use relative swept axis-aligned rectangles with earliest contact along each bullet segment. Player bullets are processed oldest first; then enemy bullets. Enemy firing is seeded by scenario seed and tick. A firing alien can be killed in the same tick, and its already-spawned bullet remains valid. Immunity prevents multiple simultaneous bullets from taking multiple lives. Losing the final life has priority over a same-tick final kill, then clear/invasion/timeout checks follow. These are declared arcade semantics, not a physically exact rigid-body simulation.

## Learning and state representation

The reference predicts future front-row target x with reflected fleet motion, follows that aim with a ±4-pixel dead zone, and uses 14-tick projectile-clearance estimates to avoid imminent shots. It holds fire. Eighteen vector features include eight kinematic summaries plus target error, left/stay/right clearances, nearest threat time/error, cooldown, immunity, lives and enemy-shot speed. They are hand-designed trajectory abstractions, not learned visual perception. Fleet forecasts hold current speed/alive boundaries constant; future kills and vertical drop changes can make them approximate. Config parameters are provided noiselessly.

Three seeds [42, 7, 123], 18→64 ReLU→64 ReLU→6 logits, trained for 100 CPU epochs with Adam 0.002, batch 512, cross-entropy and gradient clipping at five. Checkpoint selection maximizes aggregate validation reference agreement, earliest epoch breaks ties. This is reference-supervised imitation, not reinforcement learning. All six joint movement/fire actions are available at inference, with no reference-action override, action masking, tactical fallback or search. The reference labels use only the three fire-held actions, so the experiment does not demonstrate strategic fire timing, resource management or learning when to withhold fire.

The decision dataset has 41,413 states from reference trajectories sampled every 2 ticks, plus synthetic near-player projectile additions. These threat probes use valid coordinates but are not claimed to be naturally observed game trajectories. Probe and natural fidelity are reported separately. All probes inherit the parent episode's split. Scenario seeds are disjoint across train/validation/test and stress banks. Actual closed-loop games start from the original initial states, not from injected probes. Future enemy shots depend on scenario seed, which is not a learned input.

## Extraction

Kinematic control trees use only the first eight summaries. Trajectory trees and squared/softmax-ranking residual ensembles use all 18 features. Training labels come from selected neural teachers; no test states are used for fitting/selection. Ensembles share samples, features, capacities and rate, with different residuals. Selection maximizes aggregate validation teacher agreement, then minimizes nodes/name; no refitting. Portable JSON/text include every threshold, six-vector leaf, aggregation and fixed action-index tie break. Exported fitted actions match sklearn. Node counts exclude trajectory code, simulation, summation and leaf-vector dimensionality; no human interpretability study is claimed.

## Held-out results

| Seed | Player | Nodes | Natural teacher fidelity | Threat-probe fidelity | Normal clears | Stress clears |
|---|---|---:|---:|---:|---:|---:|
| 42 | neural_teacher | — | 100.00% | 100.00% | 60/60 | 30/30 |
| 42 | kinematic_tree | 31 | 63.80% | 59.24% | 59/60 | 26/30 |
| 42 | trajectory_tree | 31 | 98.90% | 95.79% | 59/60 | 29/30 |
| 42 | squared_ensemble | 219 | 98.87% | 96.91% | 60/60 | 29/30 |
| 42 | ranking_ensemble | 105 | 98.54% | 93.63% | 59/60 | 29/30 |
| 7 | neural_teacher | — | 100.00% | 100.00% | 60/60 | 29/30 |
| 7 | kinematic_tree | 31 | 64.11% | 58.99% | 55/60 | 22/30 |
| 7 | trajectory_tree | 101 | 99.01% | 96.49% | 60/60 | 29/30 |
| 7 | squared_ensemble | 225 | 98.89% | 96.36% | 60/60 | 28/30 |
| 7 | ranking_ensemble | 105 | 98.52% | 92.98% | 59/60 | 30/30 |
| 123 | neural_teacher | — | 100.00% | 100.00% | 60/60 | 29/30 |
| 123 | kinematic_tree | 389 | 65.45% | 60.05% | 60/60 | 28/30 |
| 123 | trajectory_tree | 243 | 98.86% | 96.44% | 60/60 | 30/30 |
| 123 | squared_ensemble | 75 | 98.82% | 96.09% | 60/60 | 29/30 |
| 123 | ranking_ensemble | 105 | 98.85% | 94.96% | 60/60 | 30/30 |
| reference | predictive_reference | — | 100.00% | 100.00% | 60/60 | 29/30 |
| reference | reactive_reference | — | — | — | 53/60 | 26/30 |
| reference | random_hold_fire | — | — | — | 58/60 | 24/30 |

![Wave completion](wave_completion.png)

## Fixed gates and interpretation

Reference and required neural/trajectory-program controllers must clear ≥90% of normal waves. Neural natural/probe reference fidelity thresholds are 98%/95%; program natural/probe teacher fidelity thresholds are 95%/90%. No illegal actions are allowed. Raw-kinematic trees are controls, not required to meet trajectory-family gates. Validation must pass before test access. The same criteria apply to test, with no threshold relaxation. Normal clear rate is separate from state agreement. Failed games include destroyed, invaded and timed-out waves.

Normal configs vary fleet speed .8–1.6, firing interval 45–90 ticks and enemy-shot speed 4–6; stress uses 3×6 enemies, fleet speed 1.8–2.3, interval 24–36 and shot speed 7–8.5. Stress is a descriptive evaluation outside those normal ranges, with no pass threshold or general robustness claim. Scenario seeds are paired across controllers; enemy fire uses the same counter-based random stream but its eligible shooter set depends on prior kills, so actual projectile trajectories need not be identical across policies. Mean ticks/hits/scores include failures and should not be read as clear-only speed or survival estimates.

The reference, reactive tracker and random movement with held fire are controls. The reference itself is a handcrafted heuristic, not an optimal policy or exact game solution. Full continuous-state correctness is not verified; physics and safety are tested on finite cases. Three training seeds share one scenario split. Pixels, multi-wave generalization, learned firing strategy, human interpretability, statistical significance and universal strategic competence are not established. The test bank is now exposed; confirmatory tuning requires fresh scenarios.

## Evidence

- [Comparison CSV](comparison.csv)
- [Validation gate](../03_validation/gate.json)
- [Test gate](../04_test/gate.json)
- [Every episode result and sampled traces](../04_test/episodes.json)
- [Failure examples and full traces](../04_test/counterexamples.json)
- [Dataset distribution](../00_benchmark/data_summary.json)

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
