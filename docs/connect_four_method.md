# Connect Four: transfer experiment and run guide

For the follow-up after the completed first run, use
[the teacher-improvement protocol](connect_four_teacher_improvement.md).

Implementation status: written and statically reviewed; not executed by the
assistant. Run the tests before training. There are no precomputed results.

## Transfer question

Do shared action-scoring programs retain the compactness/performance advantages
observed in Tic-tac-toe when the board expands to 42 cells and gravity constrains
seven column actions? Teacher quality and extraction quality are separate.

The transferred baselines are a raw-board classifier control, a shared tactical
move tree, a squared-error ensemble, and a matched ranking ensemble. Ranking
remains a comparison because it did not consistently improve Tic-tac-toe play.

## Commands in order

Use the existing environment from the completed Tic-tac-toe run. No additional
dependencies or replacement environment are needed.

```sh
source .venv/bin/activate
python -m pytest -q
python -m gamepl connect-four play
```

The second command checks both games and the new export/split/tactical logic.
Stop on failures. The third opens the resizable, two-player game with animated
disc drops. Click a column or press 1-7, R for a new round, Esc to quit. Close the
window before continuing. Mint/coral discs are drawn directly; no external
sprite files are needed.

```sh
python -m gamepl connect-four train --run first_run --seeds 42 7 123 --episodes 50000 --device auto --games 200 --search-depth 2 --collection-games 1000 --verification-plies 4
python -m gamepl connect-four collect --run first_run
python -m gamepl connect-four extract --run first_run
python -m gamepl connect-four evaluate --run first_run
python -m gamepl connect-four verify --run first_run
python -m gamepl connect-four report --run first_run
```

1. **Train:** three 50,000-episode DQN teachers, with automatic MPS/CPU selection.
   A network has 42 inputs, two 128-unit ReLU hidden layers, and seven outputs.
   Learner seats alternate; training opponents are half random, half tactical.
   Tactical play wins immediately, otherwise avoids immediate losses when
   possible and prefers central safe columns. Training rewards are +1/-1/0.
   Replay holds 50,000 transitions; batches are 128, Adam is 0.001, gamma is
   0.99, there are two updates per episode, and targets synchronize every 250
   updates. Exploration decays to 0.05 over the first 80% of episodes.
2. **Collect:** sample positions from 1,000 independently seeded games mixing
   random and tactical decisions within games. Remove duplicate normalized
   boards globally; split board/mirror groups 70/15/15 with seed 2718. Label
   each orientation separately with each teacher. All teachers see the same
   benchmark boards. No neural-teacher rollouts define the collection pool.
3. **Extract:** fit training examples and select by validation agreement, then
   total nodes, then candidate name. No test-based selection/refitting.
4. **Evaluate:** selected policies play 200 games against each of random,
   tactical, and depth-2 heuristic search opponents, alternating seats. Record
   seat-specific losses, final test agreement, and unfiltered classifier
   forfeits. Depth-2 search is NOT a perfect Connect Four solver.
5. **Verify:** exact local predicates are checked on the sampled benchmark,
   novel exact boards from additional seeded games, and every nonterminal
   opening position through four plies. This is not full-game exhaustive
   verification. Only selected policies and relevant raw counterparts are
   checked; candidate fitting results remain available for all capacities.
6. **Report:** write cross-seed tables, a matched-objective comparison,
   fidelity-versus-size figures, policy links, source records, and limitations.

Training settings freeze the collection/evaluation protocol before results are
examined. All research code is fingerprinted independently from Tic-tac-toe's
outputs. Completed unchanged Connect Four stages can be reused; interrupted
stages cannot be mistaken for completed ones. An interrupted training checkpoint
contains inference weights, not optimizer state. Use a fresh run name or remove
only an intentionally discarded incomplete stage to retry. No automatic
deletion or overwrite of completed experiment artifacts occurs.

## Output layout

```text
outputs/connect_four/first_run/
  run_settings.json
  position_pool/                         Shared sampled benchmark boards
  teacher_seed_42/                       Also teacher_seed_7 and teacher_seed_123
    01_neural_training/                  Weights, progress CSV, readable summary
    02_teacher_examples/                 Three readable CSV splits and summary
    03_readable_policies/
      board_cells/
      move_tactics/
      squared_error_ensemble/
      ranking_ensemble/                  Each includes readable selected_program.txt
    04_game_evaluation/                  Games, test agreement, seat-specific losses
    05_tactical_checks/                  Counterexamples and search game traces
  06_research_report/
    report.md
    selected_player_comparison.csv
    matched_objective_comparison.csv
    agreement_vs_size.png
    agreement_vs_size.svg
```

Human-facing files use columns 1-7 from left to right. Boards show six rows,
top to bottom: X is the deciding player, O the rival, . empty. Internally board
cells are flattened row-major and columns are indexed 0-6. JSON and neural
checkpoints are machine companions to the Markdown, text, and CSV files.

## Policy language and capacity

The finite tree language branches on feature <= threshold. Board-tree leaves
hold seven column preferences; scoring-tree leaves hold real-valued scores.
Choose the largest legal-column preference/score; smallest column breaks ties.
An all-zero legal preference vector therefore falls back to the smallest legal
column. Full-column masking enforces legality rather than learning it.

Move features: immediate win, occupying an opponent winning column, counts of
opponent/our immediate winning columns after the move, at least two immediate
threats, distance from center, landing row, and counts of each player's open
three-disc four-cell lines. An open line can contain an unsupported empty cell;
it is not necessarily a playable immediate threat. Counts of immediate threats
are zero when the move wins because play ends. Occupying a threat column need
not eliminate every threat. Feature computation is hand-designed domain
knowledge and contributes complexity beyond reported tree nodes.

Raw-board depths: 4/8/12. Single scoring-tree depths: 2/3/4/6, with action weight
1/legal-count so each board has equal total weight. Both ensemble objectives
use unweighted action samples, depths 1/2/3, 5/10/20 stages, rate 0.5, and seed
42. Squared error fits target-minus-score residuals; ranking fits target-minus-
softmax-probability residuals within each board. The target is one-hot neural
teacher preference, not minimax labels. Actual fitted tree structures can differ.

## Coverage and limitations

Mirror grouping prevents direct board/reflection leakage, but related positions
from one rollout can cross splits: this is not a trajectory-disjoint benchmark.
The distribution is sampled and deduplicated, not uniform over all game states.
Fresh diagnostic boards exclude exact benchmark boards but can share mirrors.
There is no claim of exact eventual-minimax-outcome verification. Tactical
checks concern legality, immediate wins, and avoiding an opponent win next when
a safe alternative exists. The opening prefix is bounded exhaustive coverage;
all other coverage is sampled. Deterministic search opponents repeat trajectories.

The Connect Four test split has not informed this implementation. Inspect it
only after validation-based selection; any subsequent tuning makes its results
exploratory. Do not compare raw fidelity percentages directly with Tic-tac-toe
as if their state distributions, opponents, and action spaces were identical.

The earlier Tic-tac-toe outputs are retained. Its original whole-package source
fingerprint predates this extension, so its strict stage-reuse checks will
reject rerunning old completed stages after source changes. Read the archived
report for that run; use a new Tic-tac-toe run name for new experiments.
