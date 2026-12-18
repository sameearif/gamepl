# Sokoban completed baseline

The [planning follow-up](sokoban_planning_results.md) is now complete and frozen
separately. This page preserves the original greedy baseline and its negative
findings; those results have not been overwritten.

The original game, exact solver, three neural teachers, four extraction families,
held-out evaluation, counterexamples and frozen evidence package are implemented
and executed. Run name: `final_run`. No experiment commands are left for the user.

**This is a completed negative transfer baseline, not a strong Sokoban player.**
The exact solver solves all held-out starts, but the learned greedy policies
frequently cycle. High agreement with a teacher does not ensure useful planning.

## Results

| Policy | Held-out teacher agreement | Solved cases across three seeds |
|---|---:|---:|
| Neural teacher | Reference | 22, 24, 22 / 120 |
| Raw board tree | 61.27–67.91% | 0, 0, 0 / 120 |
| Shared move tree | 80.89–83.05% | 19, 21, 25 / 120 |
| Squared-error ensemble | 84.86–85.99% | 24, 22, 27 / 120 |
| Ranking ensemble | 79.32–83.25% | 23, 19, 22 / 120 |

The exact solver solves 120/120, while the seeded random-legal reference solves
19/120. Neural teachers choose an exact shortest-path action on 77.33–77.91% of
2,920 solvable nonterminal test configurations. This action accuracy compounds
poorly over multi-step plans: neural rollouts contain 84–91 loops and 7–12
deadlocks per seed. All policies apply legal masking; no illegal rollout actions
were observed. No statistically supported improvement over random play is claimed.

The reference audited 76,986 valid configurations with zero Bellman-equation
violations. There are 15,201 solvable configurations, including solved terminals.
The imitation dataset has 9,554 training, 1,968 validation and 2,920 test decisions.
Each of 60 two-box, 6×6 layouts belongs to just one 40/10/10 layout split, with
full rotations/reflections grouped. Each test layout contributes 12 fixed starts.

## Method and scientific limits

The teacher uses exact-solver-supervised multi-optimal-action imitation, not
reinforcement learning. All three shared neural scorers use 24 domain-informed
features and two 64-unit hidden layers; each trains for 120 epochs on CPU.
Checkpoint and extraction candidate selection use validation only. Inference
has no solver, hard-coded deadlock filter, solution override or cycle escape.
The teacher and move programs share features; raw board trees do not.

Tree sizes exclude feature computation and aggregation. The selected move trees
have 313–337 nodes; selected ensembles have 140–300 nodes. Raw board trees have
821–869 nodes. The shared level split and correlated starts limit inference;
this is not general Sokoban competence, complete Sokoban verification or a human
interpretability result. The test split is now exposed; any method changes need
a separately frozen fresh evaluation set before confirmatory claims.

The next scientific task is improving planning on training/validation layouts
and testing on a new level-family holdout. More games should not be used to hide
this baseline's weak solve rate. The current baseline and counterexamples remain
available as a comparison for future improvements.

## Files and use

- [Fixed protocol](sokoban_protocol.md)
- [Feature definitions and cost](sokoban_features.md)
- [Frozen full report](../outputs/sokoban/final_run/05_report/report.md)
- [Frozen comparison table](../outputs/sokoban/final_run/05_report/comparison.csv)
- [Frozen counterexamples](../outputs/sokoban/final_run/04_evaluation/counterexamples.json)
- [Frozen validation evidence](../outputs/sokoban/final_run/validation.json)
- [Frozen game preview](../outputs/sokoban/final_run/ui_smoke.png)

For optional use (the research run is already complete):

```sh
python -m gamepl sokoban play
python -m gamepl sokoban play --level /absolute/path/to/6x6_level.txt
# Requires a locally frozen snapshot in artifacts/
python -m gamepl sokoban verify-lock --run final_run
```

The game includes original drawn art, three curated levels, movement, pushes,
undo, reset, level switching, exact hints and a resizable window. ASCII levels
use `#` walls, spaces floor, `.` goals, `$` boxes, `@` player, `*` box on goal and
`+` player on goal. The game engine/parser support rectangular levels; the
pilot's graphical window accepts 6×6 levels.

To reproduce in a separate run without modifying frozen results:

```sh
python -m gamepl sokoban run --run reproduction_run
```

Individual stages are `prepare`, `train`, `collect`, `extract`, `evaluate`,
`report`, `lock`. Completed stages validate source and file hashes before reuse;
partial stages are preserved for diagnosis and rejected as completed outputs.
The lock runs tests and UI smoke checks, then copies source, tests, docs,
dependencies, data, models and all reports into a verified SHA-256 snapshot.
