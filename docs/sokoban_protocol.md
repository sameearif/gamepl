# Sokoban fixed pilot protocol

This protocol is written before running teacher training or reading held-out
results. The pilot is deliberately bounded: original Sokoban rules and graphics,
60 procedurally generated connected 6×6 layouts, two indistinguishable boxes,
two goals, and 0–3 internal walls within a 4×4 interior. Layouts must admit at
least 24 solvable configurations with both boxes off-goal and distance at least
four; their maximum shortest-path distance must be at least ten. Generation seed
271828 and split seed 161803 are fixed. Full rotations/reflections of floor and
goal geometry are grouped. The split is 40/10/10 layouts, never individual states.

## Reference and data

Reverse breadth-first search computes exact walking-action distances from all
solved configurations. Pushes cost one action. Every valid player/box configuration
is checked against the shortest-path Bellman equation, including deadlocks.
Independent forward BFS on tiny complete domains tests the reverse implementation.
All solvable nonterminal configurations form the supervised state dataset.
Unsolvable configurations contribute to the reference audit, not imitation labels.

Twelve solvable starts per layout are frozen before training with seed 314159
plus layout index. Both boxes begin off-goal; shortest solutions require at least
four actions. Evaluation uses the 120 cases on ten held-out layouts, paired for
all policies. Case outcomes are correlated within layout.

## Neural teacher and learning setup

This experiment uses solver-supervised imitation rather than reinforcement
learning. This is an explicit method change from the earlier games. Three neural
teachers (seeds 42, 7, 123) share one scorer across four candidate actions. Each
action receives 24 normalized solver-free geometric/tactical features, passed
through 64-unit and 64-unit ReLU layers and a scalar output. Feature calculations
include static wall distances, static dead squares and reachable push positions;
they never consult exact state-solution labels during inference. There is no
deadlock filter, goal override, search fallback or cycle escape at inference.

Training runs for 120 epochs on CPU, Adam learning rate .002, batch size 512,
gradient clipping at norm five. The loss maximizes total probability of any
exact shortest-path action among legal actions. The checkpoint with highest
validation optimal-action rate is retained; the earliest epoch breaks ties.
Training must be finite and reduce loss. Checkpoint reload must preserve scores.
No held-out performance threshold is used to decide whether to keep the result.
Weak or negative results are research results to report, not grounds to tune on
the test set. No pretrained models or external game implementations are used.

## Extraction

One deterministic, legally masked action per teacher/state is labeled on training
and validation only. Action ties use up/right/down/left order. Fixed candidates:

- Raw four-channel board decision trees: depths 4, 8, 12.
- Shared action-feature regression trees: depths 2, 4, 6, 8.
- Squared-error and ranking residual ensembles: depths 2, 3; counts 5, 10, 20;
  learning rate .5. Features, board-equal action weights and capacities match.

Select each family using validation teacher agreement, then total nodes, then
candidate name. All three teachers and all program families must be selected
before test scoring. No refitting after selection. Exported tree predictions
must match sklearn. Portable JSON execution and readable condition listings
include all trees, feature names, legal masking and tie rules. Feature computation
and aggregation are excluded from node counts and must be disclosed.

## Evaluation and lock

Report teacher fidelity, exact optimal-action rate, immediate irreversible
deadlocks, raw illegal argmax and masked legality on every solvable nonterminal
test configuration. Measure solve/deadlock/loop/timeout/illegal outcomes with
a 128-action horizon and excess steps for solved cases. Repeated states terminate
deterministic policies as loops; random policies may revisit states. Reference
baselines are shortest-path search and seeded uniform legal random play. The
solver must solve all frozen test starts within the horizon. Retain counterexamples,
game traces, per-layout counts, all candidates and training histories.

Before locking, run the entire test suite and graphical drawing, solved-level,
hint, undo, reset, level-switch, resize and quit smoke checks. Snapshot the source,
tests, protocol, dependencies, models, data, report and SHA-256 file manifest.
Never overwrite an existing nonempty experiment or frozen archive. Interrupted
stages receive no completion marker and are not silently accepted on resume.

This scope does not establish large-board generalization, reward-learning success,
human interpretability, statistical significance or correctness across Sokoban.
