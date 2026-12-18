# Bounded Double DQN: test learning before a full run

Implementation and tests are written but have not been executed by the assistant.
Existing `first_run` and `robust_run` artifacts are preserved.

## Changes motivated by the saved diagnosis

The old teachers missed wins with clear score gaps, and their legal action
values extended far outside the true discounted return range [-1, 1]. Winning
terminal transitions nevertheless returned the correct reward. This suggests
value-estimation/ranking problems; it does not uniquely identify their cause.

The new `bounded_double` profile uses:

- **Double DQN targets:** choose the next legal action with the online network
  and evaluate that action with the target network. Terminal rows never
  bootstrap; full terminal boards are handled without a -infinity target.
- **Bounded values:** tanh applied to the seven output values, giving [-1, 1].
  With only terminal rewards +/-1 and zero nonterminal rewards, this contains
  the true discounted game returns. Bounds alone do not ensure correct ranking.
- **Explicit checkpoint semantics:** new checkpoints record their bounded-output
  flag and version. Old checkpoints remain unbounded when loaded, preserving
  their original behavior and the validity of archived comparisons.
- **A prerequisite learning check:** fit a tiny training-only tactical set
  before spending 50,000 episodes on each teacher. It uses the exact same
  bounded network and Double DQN update as full training.

The existing varied opponent mix, reward-only tactical restarts, network width,
training budget, extraction methods, and teacher-quality thresholds stay fixed.

## Follow-up to the first small-check failure

The first `bounded_run` sanity result fitted all 12 immediate wins but missed
three blocks, despite low terminal prediction error. That sanity dataset
contained only each candidate move and one opponent reply; safe continuation
states were never trained. This is a coverage limitation of the check, not
proof that it caused every error.

The revised check records complete game continuations from every nonterminal
root result. Learner moves mix random and tactical choices; the rival remains
tactical. Batches sample half their transitions from root decisions and half
from continuations. It also records the best safe-minus-unsafe score gap and
all seven action values for every root case. The 12-win/12-block and terminal
error pass criteria remain unchanged. The terminal-error population now also
includes continuation transitions, so its numerical average is not directly
comparable to the earlier root-only average.

To use the exact same frozen benchmark and root training cases without
overwriting the failed result or resampling the benchmark:

```sh
python -m pytest -q
python -m gamepl connect-four prepare --run bounded_v2 --reuse-pool bounded_run
python -m gamepl connect-four sanity --run bounded_v2 --device auto --steps 2000 --rollouts 4
```

Stop after this check and review its output. A failed check remains a failure;
do not proceed to full training. The frozen benchmark is copied with verified
content hashes and new-source provenance. No original artifact is changed.
The revised check and tests have not been executed by the assistant.

## Run in order

No dependency changes are needed. First run the tests:

```sh
source .venv/bin/activate
python -m pytest -q
```

Stop on failures. Prepare a new benchmark before learning. Exclude both prior
benchmarks' mirror groups, using new sampling and split seeds:

```sh
python -m gamepl connect-four prepare --run bounded_run --baseline robust_run --exclude-runs first_run --benchmark-seed 121212 --split-seed 343434
```

The original varied teachers in `robust_run` are the paired baseline for this
experiment. Its existing model and benchmark checksums are checked without
requiring archived source to equal the new implementation.

Run the small learning sanity check:

```sh
python -m gamepl connect-four sanity --run bounded_run --device auto --steps 2000
```

It samples 12 immediate-win and 12 blockable-threat positions from a separately
seeded training curriculum. All explicit benchmark and constructed-case mirror
groups are excluded. For every legal root action, the real environment supplies
a transition against the tactical opponent; nonterminal outcomes are followed
through complete game continuations. The network learns through 2,000
gradient updates with real rewards and Double DQN targets, not hand-written
winning-action supervision. This is a tiny training-set fit check.

Pass conditions: choose a winning move on all 12 win boards, avoid immediate
defeat on all 12 block boards, and predict terminal transition rewards with
mean absolute error at most 0.10. Read:

```text
outputs/connect_four/bounded_run/00_learning_sanity/learning_sanity.md
```

**If this says NEEDS ATTENTION, stop and share the report. Do not start full
training.** The failed check is retained; it is not hidden or overwritten.
Passing only demonstrates that the tiny set can be fitted. It is not a teacher
quality or generalization result. The sanity network is discarded for purposes
of initializing full training.

Only after a sanity PASS, train the three teachers from scratch on the same
device (auto normally selects MPS on this Mac):

```sh
python -m gamepl connect-four train --run bounded_run --profile bounded_double --seeds 42 7 123 --episodes 50000 --device auto --games 200 --search-depth 3 --collection-games 1000 --verification-plies 4
python -m gamepl connect-four quality --run bounded_run
```

The full training command enforces the passing sanity prerequisite. If using
`--device cpu`, use it for both sanity and training. The quality check compares
the new teachers and saved varied teachers on the same fresh validation states
and reference games. It still requires every teacher to pass the previously
declared criteria before extraction. Do not relax those criteria after results.

**If any teacher fails quality, stop and share its teacher_quality.md.** Only
after all three quality checks PASS, continue:

```sh
python -m gamepl connect-four collect --run bounded_run
python -m gamepl connect-four extract --run bounded_run
python -m gamepl connect-four evaluate --run bounded_run
python -m gamepl connect-four verify --run bounded_run
python -m gamepl connect-four report --run bounded_run
```

These label the frozen benchmark, extract programs, measure final test fidelity
and game strength, check tactical behavior, and write the final report under
`outputs/connect_four/bounded_run/06_research_report/`.

## Interpretation limits

This changes the bootstrap estimator and output parameterization together.
It does not isolate their individual effects. The tiny sanity set is a learning
plumbing check and can be memorized; only later teacher-quality and held-out
evaluations address broader behavior. Related game trajectories can still
cross state-group splits. Search is depth limited and tactical coverage is
sampled/bounded rather than a proof of optimal Connect Four play.
