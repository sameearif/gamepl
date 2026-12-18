# Tic-tac-toe research method

## Scope

Investigate automatic extraction of a neural player's behavior into a small
policy language. Game rules are the environment, not the language being learned.
Final action preferences are learned from neural examples; tactical predicates
are explicit hand-designed domain knowledge.

## Neural teachers

A DQN receives nine normalized board values (-1 rival, 0 empty, +1 learner)
and returns nine action values. The network has two 128-unit ReLU hidden layers.
Actions are legally masked during training and greedy inference. Training uses
50,000 episodes per teacher, replay capacity 50,000, batches of 128, two updates
per episode, Adam at 0.001, Huber loss, gradient norm clipping at 10, discount
0.99, and target synchronization every 250 updates. Exploration decreases from
1.0 to 0.05 during the first 80% of episodes. Learner seats alternate. Random and
perfect opponents are sampled with equal probability. A training step includes
the opponent reply; terminal rewards are +1 win, -1 loss, 0 draw. No minimax
labels or values are used as extraction supervision.

The bounded replay memory uses a ring rather than repeatedly copying a deque.
This rewrite can change random-sample order relative to the old implementation.
Even with the same seed, historical numerical results are not guaranteed.

Default teacher seeds are 42, 7, and 123. All use the recorded auto-selected
device within a run. Keep software and device fixed for fair comparisons.
MPS/CPU and package-version changes may alter results despite equal seeds.

## Examples and splitting

Enumerate legal play from an empty board with X starting, stopping on a win or
draw. Normalize each nonterminal board to the acting player's perspective and
retain unique boards. There are 4,520 such decision states, forming 627 groups
under the eight square symmetries. Shuffle groups with split seed 42 and assign
70%/15%/15% of groups using floored boundaries. The resulting board counts are
3,160 training, 683 validation, and 677 test. No symmetry group crosses splits.
Every orientation gets its own teacher label; teacher symmetry invariance is not
assumed. Uniform unique-state fidelity differs from gameplay visitation frequency.

## Extraction baselines

| Method folder | Representation | Inputs | Capacity grid |
|---|---|---|---|
| board_cells | Classifier tree selecting cell preferences | Nine raw cells | Depth 2, 4, 6, 8, 10, 12, 16 |
| board_tactics | Classifier tree selecting cell preferences | Raw cells plus per-cell win/fork indicators for both players | Same board depths |
| move_tactics | Shared scalar regression tree scoring moves | Win, block, fork, opponent-fork-cell, center/corner/edge | Depth 1, 2, 3, 4, 5, 6, 8 |
| move_after_effects | Shared scalar regression tree | Basic move features plus three after-move threat counts | Same move depths |
| squared_error_ensemble | Additive regression trees | After-move features | Depth 1/2/3; 1/5/10/20 trees |
| ranking_ensemble | Additive regression trees | Same after-move features | Same ensemble grid |

Single scoring trees regress one-hot teacher preferences with total sample
weight one per board (each action receives 1 / legal-action count). Both matched
ensemble variants use identical unweighted legal-action examples, learning rate
0.5, and fixed extraction seed 42. They start with score zero. Squared error
fits target-minus-score residuals. Ranking fits target-minus-softmax-probability
residuals within each board. This is gradient boosting for the summed per-board
cross-entropy objective; a global averaging constant is absorbed by the learning
rate. Actual splits/node counts can differ. Score ties choose the lowest cell
number, an explicit positional preference.

Select a candidate separately for each method by greatest validation agreement,
then fewest total nodes, then lexicographically smallest candidate name. No
refitting on validation occurs. Do not select by the subsequent test or
exhaustive diagnostic results. Report total nodes alongside feature-code and
aggregation costs; node count is not the entire program complexity.

## Evaluation and verification

Evaluate selected programs and teachers against seeded random and fixed
minimax opponents, using 1,000 games per opponent and alternating seats. These
are deterministic policies against a deterministic perfect opponent, so many
games repeat identical trajectories. They are not independent evidence of
perfect play. For board classifiers, report unfiltered illegal predictions and
game forfeits separately from legal filtering.

Exhaustively check selected players, their relevant unfiltered counterparts,
and every candidate on all 4,520 decision boards for:

1. Legal move selection.
2. Taking an immediate win when one exists.
3. Avoiding an opponent win on the next turn when at least one safe and one
   unsafe legal move exist. Immediately winning ends play and is safe.
4. Preserving the best achievable eventual outcome under exact minimax.

The first three are distinct from eventual-outcome optimization. Minimax can
skip an immediate win for another forced win and can permit immediate defeat
when every move eventually loses. Counterexamples show the board, chosen move,
and best/chosen outcome; game traces locate a nonlosing-to-losing decision.

All-state diagnostics include test states. The original feature exploration
also exposed the same board partition, so test agreement is descriptive and
must not be called an untouched confirmatory estimate. New teacher runs use a
fixed protocol but do not repair that earlier exposure. New games should use
predeclared splits and evaluation procedures.

## Limits

This is finite-state checking of implemented semantics, not a symbolic proof of
a neural network. Three seeds and one exposed split are a pilot, not a
significance test. No human interpretability experiment has been performed.
Fidelity, gameplay strength, and outcome preservation answer different questions.
