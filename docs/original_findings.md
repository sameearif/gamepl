# Findings retained from the original Tic-tac-toe pilot

This is a written record of the completed exploratory pilot, retained to guide
the rewrite. The old executable code, trained weights, generated datasets,
plots, CSV/JSON outputs, and virtual environment were deliberately deleted.
These numbers are historical observations, not results produced or verified
by the rewritten version. Run the new workflow before making claims about it.

## Lessons that shaped the new structure

- A board classifier with 2,853 nodes reached about 62.1% validation agreement.
- Tactical board features reduced that to 1,029 nodes at about 62.2% agreement.
- A shared action-scoring tree used 15 nodes and reached 67.2% agreement, but
  lost half its games against the fixed minimax opponent.
- After-move features distinguished an important feature collision, but the
  selected 29-node single tree retained the same agreement and game losses.
- Matched additive-tree experiments showed that neither objective dominates
  every capacity setting. Ranking improved some selected policies' agreement
  and exhaustive error counts, without guaranteeing robustness against a
  strategically important opponent trajectory.

## Historical matched-objective results

All game counts below came from 1,000 games per opponent, alternating seats,
with random-opponent seed 2026. Outcome errors count decisions that worsen the
best eventual minimax result across all 4,520 reachable nonterminal states.

| Teacher seed | Policy | Nodes | Validation agreement | Outcome errors | Random W/D/L | Perfect-opponent losses |
|---|---|---:|---:|---:|---|---:|
| 42 | Neural teacher | — | Reference | 393 | 903/44/53 | 0 |
| 42 | Ranking ensemble | 140 | 67.9% | 188 | 904/90/6 | 0 |
| 42 | Squared-error ensemble | 70 | 67.1% | 255 | 868/125/7 | 0 |
| 7 | Neural teacher | — | Reference | 369 | 932/39/29 | 0 |
| 7 | Ranking ensemble | 300 | 67.6% | 91 | 941/55/4 | 500 |
| 7 | Squared-error ensemble | 296 | 67.6% | 248 | 952/34/14 | 0 |
| 123 | Neural teacher | — | Reference | 378 | 925/35/40 | 0 |
| 123 | Ranking ensemble | 150 | 65.7% | 191 | 936/53/11 | 500 |
| 123 | Squared-error ensemble | 60 | 64.7% | 203 | 909/83/8 | 0 |

The original seed-42 teacher used MPS; the two additional teachers used CPU.
Thus the earlier three-run comparison also varied backend. The rewritten
workflow records one device for all seeds in a run. It also changes the replay
buffer implementation, so historical values need not match a fresh run.

The same symmetry-group split was used across teachers. Original test results
and exhaustive diagnostics informed later feature development. Consequently
the test split is exposed; neither the old nor rewritten pipeline should call
its test agreement an untouched confirmatory evaluation.

## What the pilot established

The full pipeline is feasible: neural teacher, behavior examples, automatic
program extraction, an executable policy language, game evaluation, and
exhaustive counterexamples. Fidelity, compactness, tactical checks, and rollout
performance can disagree. Small readable rules require shared move-relative
features, and those feature definitions contribute real explanation complexity.

It did not establish universally optimal extracted play, human interpretability,
statistical significance, or transfer to other games. Those are separate claims.
