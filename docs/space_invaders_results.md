# Space Invaders: complete and ready for cross-game review

The original game, three neural teachers, four extraction families, episode-separated
normal/stress evaluation, graphical checks and frozen evidence package are
implemented and executed. Both fixed readiness gates passed without relaxation.
There is nothing left for the user to run to obtain these results.

Space Invaders is the last game in the original six-game list. The next project
phase is reviewing and comparing evidence across games and writing the report,
rather than adding another game by default.

## Held-out results

| Controller | Normal waves cleared, per seed | Faster-fire stress waves, per seed | Natural teacher fidelity | Nodes |
|---|---|---|---:|---:|
| Neural teachers | 60, 60, 60 / 60 | 30, 29, 29 / 30 | Reference | Neural |
| Trajectory trees | 59, 60, 60 / 60 | 29, 29, 30 / 30 | 98.86–99.01% | 31–243 |
| Squared ensembles | 60, 60, 60 / 60 | 29, 28, 29 / 30 | 98.82–98.89% | 75–225 |
| Ranking ensembles | 59, 59, 60 / 60 | 29, 30, 30 / 30 | 98.52–98.85% | 105 |
| Kinematic control trees | 59, 55, 60 / 60 | 26, 22, 28 / 30 | 63.80–65.45% | 31–389 |

Seed order is 42, 7, 123. Neural/reference agreement is 98.46–98.91% on natural
test decisions and 95.66–96.61% on threat probes. Program/teacher agreement on
probes is 92.98–96.91%, depending on representation and seed. Natural and probe
agreement must not be collapsed into a claim about normal rollout frequency.

The predictive reference clears 60/60 normal waves and 29/30 stress waves.
Reactive tracking clears 53/60 and 26/30; random movement with held fire clears
58/60 and 24/30. **The normal task is forgiving enough for a high random clear
rate.** These outcomes do not establish statistically significant superiority.
Average episode lengths are about 8.85–8.87 simulated seconds for neural
controllers, 18.45 for random control and 21.61 for reactive tracking. These
means include failures and are not clear-only timing estimates.

![Held-out wave completion](../outputs/space_invaders/final_run/05_report/wave_completion.png)

Bars are means and points are the three trained seeds, not confidence intervals.
Stress is a descriptive harder regime; it was not a required pass condition.

## What was built and learned

The original 480×640 game includes moving/descending/accelerating formations,
front-column enemy fire, player shots, swept projectile collisions, cooldown,
three lives, immunity, scoring, destruction/invasion/timeout and wave clears.
The graphical client has original animated pixel sprites, stars, explosions,
human controls, trained/program/reference pilots, pause/reset, game over,
resizing and progression into harder waves. No external game assets or prebuilt
game implementation is required. Bunkers and UFO bonuses are outside this variant.

Teachers receive 18 vector features with hand-designed fleet-interception and
projectile-clearance abstractions. Three 18→64→64→6 networks train for 100 CPU
epochs to imitate a reference that aims, dodges and holds fire. This is supervised
learning, not reinforcement learning or pixel perception. All six joint actions
remain available at inference; there is no action override or reference fallback.
Because the reference always fires, strategic firing/withholding is not learned.

There are 120 training, 30 validation and 60 test scenarios, plus 30 validation
and 30 test stress scenarios. Every scenario RNG seed is disjoint across banks.
The fixed dataset has 41,413 decisions: training 15,826 natural +7,861 probes;
validation 3,789 +1,961; test 7,989 +3,987. Probes synthetically add a near-player
bullet and inherit their parent episode split. They are not claimed to be
naturally visited states. Evaluation games start without probe injections.

All model/program selections use validation only and finish before closed-loop
checks. The 90% normal-clear floor, neural natural/probe fidelity floors 98/95%,
and program/teacher floors 95/90% were fixed before training. No thresholds were
lowered. All required models and selected trajectory families passed validation
and test with zero illegal actions. Kinematic trees are controls, not required
to meet trajectory-family gates. Their lower fidelity and stress reliability
are retained rather than discarded.

This is bounded single-wave control with noise-free simulator features, not
general Space Invaders competence. UI progression is available, but multi-wave
generalization was not benchmarked. Node counts omit trajectory calculations,
physics, aggregation and vector-leaf dimensionality. No human interpretability,
universal-physics robustness, RL success or significance claim is made. The test
bank is now exposed; confirmatory tuning requires fresh scenarios.

## Validation and preservation

All **155 tests pass**. Physics checks cover swept collisions, hit ordering,
cooldown, score/life precedence, immunity, invasion, timeout, bounds, RNG
independence and horizontal symmetry when no new random firing occurs. Model
checks cover no reference-action override, reload/export fidelity, scalar/batch
execution, prevention of test use during distillation and output integrity.
Trained-AI game smoke checks include clearing a real wave, score, lives/game over,
next wave, pause/reset, mode changes, resizing and quit.

The primary archive contains **266 verified files**, including source, dependencies,
data, models, every candidate, selected programs, episode outcomes, failure traces,
report, figure and protocol. All earlier game archives were verified unchanged.
A separate post-lock audit supplement records zero runtime/batch discrepancies
for all 15 learned controllers on all 5,750 validation states. Frozen source,
checkpoint and trajectory program reproduce the saved normal/stress episode-0
outcomes, ticks, score, lives, enemy counts and hit counts exactly. The supplement
has its own hashes and references the primary manifest; no frozen experiment
file or selection was changed to add these checks.

## Files and optional use

- [Frozen report](../outputs/space_invaders/final_run/05_report/report.md)
- [Comparison table](../outputs/space_invaders/final_run/05_report/comparison.csv)
- [All episode results and sampled traces](../outputs/space_invaders/final_run/04_test/episodes.json)
- [Failure examples and traces](../outputs/space_invaders/final_run/04_test/counterexamples.json)
- [Fixed protocol](space_invaders_protocol.md)
- [Test and trained-game evidence](../outputs/space_invaders/final_run/validation.json)
- [Post-lock runtime checks](../outputs/space_invaders/final_run/validation_runtime_consistency.json)
- [Standalone reproduction checks](../outputs/space_invaders/final_run/standalone_reproduction.json)
- [Game preview](../outputs/space_invaders/final_run/ui_smoke.png)

For optional play or integrity checking, with no retraining needed:

```sh
python -m gamepl space-invaders play
# Requires a locally frozen snapshot in artifacts/
python -m gamepl space-invaders verify-lock --run final_run
```

Left/Right or A/D move; Space fires; Enter launches/resumes; P pauses; R resets;
N advances after a clear; Tab cycles pilots; Esc quits. The default game starts
in human mode with the frozen neural pilot available. `--program` loads a selected
portable program and `--checkpoint` loads a different teacher. `spaceinvaders`
also works as a command alias.

Separate reproduction without overwriting measured results:

```sh
python -m gamepl space-invaders run --run reproduction_run
```

For standalone reproduction, create a Python 3.11+ environment in the frozen
archive's `reproduction` folder, install `requirements.txt`, and run that command.
Exact package versions/full environment are archived. Platform/library differences
can affect training; preserved models, data and results are authoritative.
Completed stages verify source/output hashes before reuse, partial stages are
preserved and rejected as complete, and existing archives are never overwritten.
