# GamePL

GamePL turns neural game policies into executable decision trees, checks whether compilation preserves their choices, and tests whether those choices preserve the best attainable game outcome.

The central example is Tic-tac-toe. Its 4,520 reachable decision boards make it possible to inspect an entire game, including decisions a particular opponent never encounters. Five other games explore what changes when a policy uses tactical features, search, or a runtime verifier.

## Run locally

Use Python 3.11 from the repository root. These commands install the research and test dependencies with the versions recorded for the experiments.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -c requirements-lock.txt
python -m gamepl --help
python -m pytest -q
```

For a basic installation with flexible dependency versions, use `python -m pip install -r requirements.txt`. Training and model exports can vary across platforms and library versions.

## Play and explore

Each game uses a local Pygame window. Run these commands individually.

| Game | Command | Saved results |
| --- | --- | --- |
| Tic-tac-toe | `python -m gamepl play` | [Extracted policies](outputs/tic_tac_toe/first_run/06_research_report/report.md) |
| Connect Four | `python -m gamepl connect-four play` | [Tactical features and bounded search](outputs/connect_four/connect_four_final/06_research_report/report.md) |
| Sokoban | `python -m gamepl sokoban play` | [Greedy control](outputs/sokoban/final_run/05_report/report.md) and [planning](outputs/sokoban/planning_run/05_report/report.md) |
| Pong | `python -m gamepl pong play --checkpoint outputs/pong/final_run/teacher_seed_42/01_teacher/policy.pt` | [Trajectory control](outputs/pong/final_run/05_report/report.md) |
| Chess | `python -m gamepl chess play --tablebase outputs/chess/final_run/00_reference/tablebase.npz --checkpoint outputs/chess/final_run/teacher_seed_42/01_teacher/policy.pt` | [King and rook versus king](outputs/chess/final_run/05_report/report.md) and [results plot](outputs/chess/final_run/figures/chess_results.png) |
| Space Invaders | `python -m gamepl space-invaders play --checkpoint outputs/space_invaders/final_run/teacher_seed_42/01_teacher/policy.pt` | [Single-wave control](outputs/space_invaders/final_run/05_report/report.md) |

## Reproduce the core experiments

The saved checkpoints, examples, fitted policies and reference results are included. No GPU or neural retraining is needed. Install [Lean using elan](https://lean-lang.org/install/manual/) for the mechanized proofs. The [toolchain](formal/lean-toolchain) pins Lean 4.24.0.

```sh
python tools/check_final.py
```

The checker works in a temporary directory. It checks both Lean files, runs the tests, compares interpreted and compiled policies, reproduces the 36 matched comparisons, refits 45 classifiers, reruns finite-domain repair and checks the regenerated results against the stored files. To run only the Python portion, use `python tools/check_final.py --skip-lean`.

### What the checks establish

- [Policy.lean](formal/Policy.lean) proves preservation for a typed tree language, a simplifier and a structured stack machine. [Preference.lean](formal/Preference.lean) proves two lemmas about choosing a feasible move order.
- The [Python compiler audit](reports/cross_game/language_audit/audit.json) records zero mismatches across 81,360 board-policy pairs. The Lean model abstracts feature comparisons and does not certify the Python backend.
- The [repair experiment](outputs/tic_tac_toe/final_study/summary.json) uses every reachable decision as a synthesis constraint. The priority method reduces node counts by 25–28% relative to a common-action repair. All 15 synthesized policies preserve minimax value throughout this finite domain. This measures correctness on the enumerated game, with no claim of generalization.
- [Cross-game measurements](reports/cross_game/data/) separate action fidelity, value error and gameplay. The games have different teachers, feature sets and execution rules. Their scores should be interpreted separately.

## Guide to the experimental results

The two Lean files use the pinned toolchain and its standard library. To check just the repair solver, run the following command with a new output directory. It reads the exported classifiers directly and requires no neural checkpoints.

```sh
python tools/final_repair.py --output outputs/tic_tac_toe/my_repair
```

| Report item | Supporting files |
| --- | --- |
| Table 1 · Selected players | [Original player comparison](outputs/tic_tac_toe/first_run/06_research_report/selected_player_comparison.csv) |
| Figure 1 · Losing move | [Board, scores, tree paths and game trace](reports/cross_game/data/failure_walkthrough.json) |
| Figure 2 · Matched objectives | [All 36 comparisons and traces](reports/cross_game/data/tictactoe_controlled.json) |
| Table 2 · Weighting | [All 45 candidate fits](outputs/tic_tac_toe/pl_study/) and [independent audit](outputs/tic_tac_toe/pl_study/independent_audit.json) |
| Table 3 and Figure 3 · Repair | [Exported trees and direct synthesis controls](outputs/tic_tac_toe/final_study/) and [results summary](outputs/tic_tac_toe/final_study/summary.json) |

## Train a new Tic-tac-toe teacher

Use a fresh run name. Each step consumes the previous step's saved output. The automatic device choice supports Apple Silicon and CPU.

```sh
python -m gamepl train --run my_run --seeds 42 7 123 --episodes 50000 --device auto
python -m gamepl collect --run my_run
python -m gamepl extract --run my_run
python -m gamepl evaluate --run my_run
python -m gamepl verify --run my_run
python -m gamepl report --run my_run
```

The original Tic-tac-toe training source was not fully recovered. The included checkpoints preserve the inputs used in the analyses. Training again need not produce identical weights. Use fresh run names for all games because saved stages include source and settings hashes.

For a new Sokoban planning run, use `python -m gamepl sokoban improve --run my_planning_run`. The pipeline uses the locally frozen baseline when present. In a fresh clone, it verifies the saved levels and three teacher checkpoints against the [baseline hashes](outputs/sokoban/planning_run/sokoban_baseline.json).

## Repository map

- [Game rules](src/gamepl/games/) and [interactive windows](src/gamepl/ui/)
- [Neural and program players](src/gamepl/players/) and [tree compiler](src/gamepl/language/)
- [Research pipelines](src/gamepl/research/), [experiments and checks](tools/), and [tests](tests/)
- [Formal proof guide](formal/README.md), [tree semantics](formal/Policy.lean), and [repair implementation](tools/final_repair.py)
- [Saved runs](outputs/) with models, exported programs, measurements and counterexamples

New runs, local environment listings and generated snapshot archives stay outside version control. The repository includes the measured run directories. Commands that verify a separate frozen archive require a snapshot created locally.

## Collaboration and AI disclosure

This was an individual project with no collaborators outside the course. I used OpenAI ChatGPT and Codex to brainstorm the project idea, find relevant literature, write and debug code and tests, and run and analyze experiments. They also helped develop proofs, create figures, and draft and polish the report.
