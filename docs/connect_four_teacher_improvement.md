# Connect Four: teacher-improvement experiment

Status: implemented, with tests written; not executed by the assistant. Existing
`first_run` outputs are preserved. Use the separate run name `robust_run` below.

## Why this experiment

The first teachers learned the fixed tactical opponent's trajectories but missed
many immediate wins/blocks on independent states and lost to depth-2 search.
This experiment varies opponents and adds reward-based tactical restarts. It
does not promise stronger teachers before measurement.

## Commands in order

Use the existing environment. No new packages are required.

```sh
source .venv/bin/activate
python -m pytest -q
```

Stop on test failures. Next, freeze the new benchmark **before** training:

```sh
python -m gamepl connect-four prepare --run robust_run --baseline first_run
```

This samples 1,000 new legal random/tactical games using a new seed, removes all
mirror groups appearing in any original benchmark split, and assigns fresh
training/validation/test groups. It also saves ten reachable constructed
tactical cases: horizontal/vertical wins and blocks, a diagonal win, and their
mirrors. Constructed cases are excluded from the sampled benchmark. They are
coverage cases, not a statistical generalization test.

Train from scratch with the varied profile and the original 50,000-episode
budget, keeping network and extraction capacities fixed:

```sh
python -m gamepl connect-four train --run robust_run --profile varied --seeds 42 7 123 --episodes 50000 --device auto --games 200 --search-depth 3 --collection-games 1000 --verification-plies 4
```

Opponent mixture: 30% random, 40% randomized safe tactical play, 30% depth-2
search with randomized ties and 5% exploratory moves. Reference search always
takes an available immediate win. Learner exploration is unchanged. Empty-board
episodes alternate seats. Sixty percent of episodes start empty, 20% start in
legal immediate-win positions, and 20% in legal blockable-threat positions.

Training restart boards come from separately seeded sampled legal games and
exclude all new benchmark/constructed-case mirror groups. Ordinary training
gameplay can still encounter such positions; this is not a claim of state-
disjoint reinforcement learning. The curriculum is hand-designed domain
knowledge. It supplies starting states, not supervised action labels or a
tactical override at inference. Rewards and DQN targets remain unchanged.

Run the suitability check **before collecting teacher labels or extracting**:

```sh
python -m gamepl connect-four quality --run robust_run
```

Every teacher must satisfy these predeclared screening criteria:

- At most 15% missed immediate wins on eligible validation states.
- At most 15% avoidable immediate losses on eligible validation states.
- At least 80% wins against a newly seeded random opponent.
- No legality, win, or safety violations on the constructed tactical cases.
- No validation legality violations. Zero eligible tactical states do not pass.

Randomized tactical and randomized depth-3 search games are also reported; they
are diagnostic, not additional pass thresholds. The quality command re-evaluates
the original teacher weights, when available for the same seed, on exactly the
same fresh validation states and opponent seeds. Read each seed's
`01b_teacher_quality/teacher_quality.md` and `baseline_teacher_comparison.csv`.
The checkpoint hashes are verified without requiring archived source to match
the new extension. No original artifact is overwritten.

**If any teacher says NEEDS ATTENTION, stop here and share its report.** The
command exits with failure after saving all teacher assessments. Collection and
extraction also enforce the gate. Passing is a suitability screen, not a proof
of strategic strength. Do not loosen thresholds after seeing final test results.
Do not silently discard failed teacher seeds.

Only when **all three teachers pass**, continue:

```sh
python -m gamepl connect-four collect --run robust_run
python -m gamepl connect-four extract --run robust_run
python -m gamepl connect-four evaluate --run robust_run
python -m gamepl connect-four verify --run robust_run
python -m gamepl connect-four report --run robust_run
```

- **Collect:** label the already frozen pool with each teacher; mirror groups
  and final test boards stay fixed.
- **Extract:** fit the same four methods and select by validation fidelity.
- **Evaluate:** measure final test fidelity and games against random, fixed
  tactical, fixed depth-3 search, randomized tactical, and randomized depth-3
  search opponents. Final gameplay seeds differ from quality-check seeds.
- **Verify:** check sampled positions, fresh diagnostics, the four-ply prefix,
  and the constructed tactical suite. The prefix's tactical checks remain
  vacuous when no opportunities exist; constructed/later-game domains supply
  non-vacuous checks. No full-game proof or minimax-optimality claim is made.
- **Report:** build readable policy comparisons, paired original/new teacher
  diagnostics, and the matched-objective tables under
  `outputs/connect_four/robust_run/06_research_report/`.

## Interpretation

If the completed teacher gate failed, inspect the saved teachers without
retraining or modifying their weights:

```sh
python -m gamepl connect-four diagnose --run robust_run --device cpu
```

This reads archived checkpoints and validation boards, verifies their file
hashes, records all seven network scores, counts near-tie errors and column
preferences, and checks that immediate-winning actions really return +1 and
terminate. It accepts archived source fingerprints deliberately because it is
a new diagnostic over existing frozen artifacts. It reads no final test boards.
Outputs are in `diagnostics/teacher_score_review/` within the run. Read
`diagnosis.md` and `teacher_summary.csv` before choosing another training change.
The diagnostic implementation and tests have not been run by the assistant.

Validation data influences teacher suitability and program selection. It is not
an unbiased final test. Keep the new test hidden until evaluation and avoid
further tuning on it. Re-running a changed protocol requires a new run name.

Opponents, restart distribution, and benchmark distribution change together.
Consequently do not attribute any improvement to one mechanism alone. Use the
paired original/new validation comparison rather than directly comparing rates
from different board distributions. Even that paired comparison covers one
fresh sampled benchmark and three teacher seeds, not universal superiority.
