# Reproduce the planning follow-up

The [saved results](../outputs/sokoban/planning_run/05_report/report.md) include
planning and greedy controls. The planning command normally uses a separate
local snapshot. On a fresh clone, create the minimal baseline directory with
the original level bank and all three teacher checkpoints. Their four recorded
SHA-256 hashes are in [the baseline manifest](sokoban_baseline.json).

From the repository root with the project dependencies installed, run

```sh
mkdir -p artifacts/sokoban
mkdir artifacts/sokoban/final_run && cp -R outputs/sokoban/final_run artifacts/sokoban/final_run/experiment && cp docs/sokoban_baseline.json artifacts/sokoban/final_run/manifest.json
python -m gamepl sokoban verify-lock --run final_run
python -m gamepl sokoban improve --run reproduction_run
```

If the baseline directory exists, keep the existing snapshot and check it with
the verification command. The minimal manifest covers the four inputs used
by this experiment. Its hash differs from the original full archive manifest.
Use a new run name. Model training may differ by platform and library version.
The follow-up excludes every baseline layout symmetry group. See the
[protocol](sokoban_planning_protocol.md) for the evaluation procedure.

The `case_results.json` files retain all returned action sequences. `steps` and
`excess_steps` are defined for successful cases only. Failed search returns an
explicit outcome and no partial solution. The search budget counts unique state
expansions, while `scored` includes every state passed to its heuristic (including
generated frontier states). Comparison of tree-node counts must also disclose
the fixed search wrapper and feature-computation cost.
