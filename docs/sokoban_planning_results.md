# Sokoban planning follow-up: complete and ready for the next game

The `planning_run` follow-up is executed, passed its fixed validation and fresh
test gates, and is frozen under `outputs/sokoban/planning_run`. We can move to
Pong with a completed bounded planning condition and an honest negative greedy
baseline. There is nothing left for the user to run to produce these results.

## Measured result

Every neural planner (seeds 42, 7, 123) and all four extracted program families
per seed solved **400/400 validation starts and 400/400 fresh test starts**.
The unchanged predeclared threshold was 95% for every required planner. Returned
plans were replayed and checked for legal actions, no repeated states and solved
completion. Uniform-cost control also solved 400/400 with exact shortest paths.

| Test policy | Solved per seed | Median expanded states | Mean extra steps |
|---|---:|---:|---:|
| Uniform-cost search | 400/400 (shared control) | 157 | 0 |
| Full-board neural + search | 400/400 each | 31–36.5 | 0.615–0.85 |
| Raw-board value tree + search | 400/400 each | 90.5–100 | 0.5875–0.755 |
| Geometric value tree + search | 400/400 each | 27–31 | 0.3175–0.3725 |
| Squared-error ensemble + search | 400/400 each | 35.5–39.5 | 0.075–0.115 |
| Absolute-error ensemble + search | 400/400 each | 33–38 | 0.03–0.065 |

Neural guidance reduces expanded states relative to the zero-heuristic control,
but on this small CPU benchmark it does not improve average elapsed time:
uniform-cost is approximately 1.69 ms per case, neural search 2.05–2.22 ms,
geometric-tree search 1.89–2.21 ms, raw-board-tree search 6.64–6.77 ms, and boosted
program search 9.62–11.11 ms. These are descriptive warm-process timings, not
significant or portable speed claims. Feature and heuristic scoring costs matter.

The geometric trees have 381–407 nodes; ensembles have 451 nodes including the
bias leaf; raw-board trees have 2,373–2,551 nodes. These counts exclude feature
calculations and the search algorithm. The complete text exports disclose both.

## What fixed the reliability

The planner keeps a priority queue, best known action counts, a parent map and
a closed set. It explores legal primitive walking/pushing transitions, expands
a state once, and returns a whole replay-checked solution. Neural or extracted
values guide priority `g + h`. There is no runtime reference table, reverse solver,
oracle fallback or learned deadlock filter. The learned heuristic is not guaranteed
admissible, so found paths can exceed the shortest path; measured overhead is above.

**Explicit graph search and cycle handling supply the reliability.** The maximum
complete state graph in this domain has 1,680 configurations, below the fixed
2,000-expansion budget. Thus every solvable case can be solved without a learned
heuristic. Learning is assessed by heuristic fidelity, expansions, scoring cost,
plan agreement and path overhead, not by attributing all solved puzzles to it.

The new neural value model used greedily solves only 5, 10 and 4 of the same
400 fresh starts. The old greedy teachers solve 49, 37 and 35. A larger board
representation alone did not fix greedy long-horizon behavior; that remains a
negative result. This follow-up is a successful bounded neural-guided planning
condition, not a repaired search-free policy.

## Data and checks

There are 380 fresh 6×6, two-box layouts: 300 training, 40 validation, 40 test.
All old layout symmetry groups are excluded. New full D4 floor/goal layout groups
are disjoint across splits; wall patterns can recur with different goals. Ten
fixed starts per evaluation layout give correlated cases, not 400 independent
layout designs. The reference audited 438,339 valid configurations, including
78,288 solvable ones, with zero Bellman violations and zero old-layout overlap.

All three full-board neural teachers train for 80 CPU epochs with exact-distance
supervision and a finite penalty target for unsolvable configurations. All
checkpoint and program selections use validation only, before test scoring.
Program extraction fits neural state values rather than solver labels, producing
board/geometric regression trees and squared/absolute-error ensembles. The
absolute-error objective is explicitly different from the baseline ranking method.

All 77 tests pass, including exact tiny-domain shortest paths, adversarial
heuristic cycle resistance, budget failures, oracle isolation, checkpoint/export
fidelity, exclusion groups and prevention of test use in distillation. Game smoke
checks pass. All 218 archived files have verified SHA-256 hashes. The original
229-file baseline remains intact. A zip containing that baseline's complete
dependency archive makes old-model controls and exclusions reproducible.

## Evidence and optional use

- [Frozen full report](../outputs/sokoban/planning_run/05_report/report.md)
- [Complete comparison table](../outputs/sokoban/planning_run/05_report/comparison.csv)
- [All test plans and greedy controls](../outputs/sokoban/planning_run/04_test/case_results.json)
- [Per-layout test outcomes](../outputs/sokoban/planning_run/04_test/summary.json)
- [Validation/test and scope record](../outputs/sokoban/planning_run/completion.json)
- [Fixed protocol](sokoban_planning_protocol.md)
- [Standalone reproduction instructions](sokoban_planning_reproduce.md)

```sh
python -m gamepl sokoban play
# Requires a locally frozen snapshot in artifacts/
python -m gamepl sokoban verify-lock --run planning_run
```

Future experiments must retain this result and use another fresh holdout for
confirmatory tuning. This evidence does not establish large-board capability,
human interpretability, reinforcement-learning success or general Sokoban solving.
