# Chess: king-and-rook versus king

## Scope and guarantees

This is a complete bounded KRK endgame pilot on the standard 8×8 board, not a full-game Chess engine. Only White king/rook and Black king, including rook capture into KK, are supported. No pawns, other pieces, castling, en passant, opening/middlegame play or tournament clocks are implemented. The game rules, original vector-art interface and retrograde solver are implemented locally.

The locally generated position-only tablebase covers 399,112 legal KRK positions: 376,868 theoretical White wins and 22,244 draws, with 216 terminal checkmates and maximum distance 32 plies. Every legal state's minimax Bellman equation was audited: 0 errors. All eight square symmetries were checked: 0 errors. KK is an analytic draw outside the array. A separately hashed cache can reuse only an identical rules/builder and verified reference outputs; the generated reference and its provenance are archived.

The independent test-only python-chess audit sampled 10,000 placements, checked 7,655 legal positions and 85,675 successors, with 0 disagreements. This library supplies no runtime moves, values or tablebase.

## Learned models and data

50,015 D4 position groups are split 70/15/15 using a fixed seed; one representative per group supplies training/validation/test values. Each input contains 192 piece-square indicators plus 22 normalized geometric/turn features after symmetry canonicalization. No exact distance is an input feature. A two-layer 128-unit ReLU network with Softplus scalar output predicts distance/32. Targets are exact minimax plies for winning states and finite penalty 48 for draws; the penalty is not an exact distance. Three seeds [42, 7, 123] train for 100 CPU epochs with Huber loss and Adam 0.001. Checkpoints minimize validation target MAE, earliest epoch breaks ties. This is supervised learning from exact labels, not reinforcement learning.

The split is by position symmetry group, not entire game trajectory. Rollouts can visit positions from other state splits, including test groups during validation play. All model and program selections are complete before these closed-loop checks; no tuning occurs after test scoring. This is not a wholly unseen endgame-family study.

Four value-program families imitate neural predictions: raw piece-square-plus-turn trees, geometric trees, squared-error and absolute-error boosted trees. The ensemble samples/features/capacities/rate match; their losses differ. This is not the ranking objective used in earlier games. Selection minimizes validation neural-value MAE, then nodes/name; no refitting. Exported predictions are checked against sklearn. Programs include all scalar leaves, bias, thresholds and aggregation. Node counts include a boosting bias leaf but exclude features, terminal rules, caching, two-ply search, history handling and the exact tablebase.

## Two distinct execution modes

**Unshielded:** legal moves are scored with two-ply minimax over neural/program values, minimizing distance for White and maximizing it for Black. Exact game-terminal recognition sets checkmate to zero and drawn terminals to 48. Nonterminal predictions are clipped to [.01,47.99]. A 48-ply cost discourages returning to actual historical positions. No tablebase is queried by this learned move selector. It is a heuristic policy and can fail.

**Certified:** candidates are first restricted by the runtime exact tablebase to minimax-optimal moves. The same learned two-ply/history ranker chooses among them. On a winning White position the eligible child has exact distance one smaller; optimal Black defence maximizes distance but also reduces it by one. Therefore certified conversion and mate length are guaranteed by the exact tablebase constraint, not by neural learning or distillation. Value MAE, unshielded play and first-move agreement separately describe learning. Certified moves use runtime oracle access and must never be advertised as oracle-free program success. The CSV and rollout summaries count single-candidate certified decisions (no ranker needed) separately from multi-candidate decisions where the learned ranker breaks ties.

## Held-out closed-loop results

| Seed | Policy | Mode | Defender | Mates | Mean plies | Nodes | First-move agreement |
|---|---|---|---|---:|---:|---:|---:|
| 42 | neural_teacher | unshielded | optimal | 32/32 | 16.94 | — | 100.0% |
| 42 | neural_teacher | unshielded | random | 32/32 | 12.06 | — | 100.0% |
| 42 | neural_teacher | certified | optimal | 32/32 | 15.56 | — | 100.0% |
| 42 | neural_teacher | certified | random | 32/32 | 10.88 | — | 100.0% |
| 42 | board_value_tree | unshielded | optimal | 15/32 | 66.03 | 791 | 21.9% |
| 42 | board_value_tree | unshielded | random | 31/32 | 28.72 | 791 | 21.9% |
| 42 | board_value_tree | certified | optimal | 32/32 | 15.56 | 791 | 71.9% |
| 42 | board_value_tree | certified | random | 32/32 | 10.75 | 791 | 71.9% |
| 42 | geometry_value_tree | unshielded | optimal | 32/32 | 18.94 | 5875 | 75.0% |
| 42 | geometry_value_tree | unshielded | random | 32/32 | 11.88 | 5875 | 75.0% |
| 42 | geometry_value_tree | certified | optimal | 32/32 | 15.56 | 5875 | 87.5% |
| 42 | geometry_value_tree | certified | random | 32/32 | 11.06 | 5875 | 87.5% |
| 42 | squared_value_ensemble | unshielded | optimal | 23/32 | 45.97 | 451 | 53.1% |
| 42 | squared_value_ensemble | unshielded | random | 32/32 | 14.12 | 451 | 53.1% |
| 42 | squared_value_ensemble | certified | optimal | 32/32 | 15.56 | 451 | 78.1% |
| 42 | squared_value_ensemble | certified | random | 32/32 | 11.00 | 451 | 78.1% |
| 42 | absolute_value_ensemble | unshielded | optimal | 10/32 | 77.31 | 451 | 59.4% |
| 42 | absolute_value_ensemble | unshielded | random | 31/32 | 25.91 | 451 | 59.4% |
| 42 | absolute_value_ensemble | certified | optimal | 32/32 | 15.56 | 451 | 78.1% |
| 42 | absolute_value_ensemble | certified | random | 32/32 | 11.06 | 451 | 78.1% |
| 7 | neural_teacher | unshielded | optimal | 32/32 | 17.88 | — | 100.0% |
| 7 | neural_teacher | unshielded | random | 32/32 | 11.56 | — | 100.0% |
| 7 | neural_teacher | certified | optimal | 32/32 | 15.56 | — | 100.0% |
| 7 | neural_teacher | certified | random | 32/32 | 10.69 | — | 100.0% |
| 7 | board_value_tree | unshielded | optimal | 12/32 | 65.38 | 775 | 34.4% |
| 7 | board_value_tree | unshielded | random | 32/32 | 18.44 | 775 | 34.4% |
| 7 | board_value_tree | certified | optimal | 32/32 | 15.56 | 775 | 81.2% |
| 7 | board_value_tree | certified | random | 32/32 | 10.62 | 775 | 81.2% |
| 7 | geometry_value_tree | unshielded | optimal | 32/32 | 18.88 | 5775 | 75.0% |
| 7 | geometry_value_tree | unshielded | random | 32/32 | 11.06 | 5775 | 75.0% |
| 7 | geometry_value_tree | certified | optimal | 32/32 | 15.56 | 5775 | 90.6% |
| 7 | geometry_value_tree | certified | random | 32/32 | 10.88 | 5775 | 90.6% |
| 7 | squared_value_ensemble | unshielded | optimal | 25/32 | 48.84 | 451 | 53.1% |
| 7 | squared_value_ensemble | unshielded | random | 32/32 | 25.06 | 451 | 53.1% |
| 7 | squared_value_ensemble | certified | optimal | 32/32 | 15.56 | 451 | 84.4% |
| 7 | squared_value_ensemble | certified | random | 32/32 | 10.69 | 451 | 84.4% |
| 7 | absolute_value_ensemble | unshielded | optimal | 25/32 | 54.78 | 451 | 43.8% |
| 7 | absolute_value_ensemble | unshielded | random | 32/32 | 20.62 | 451 | 43.8% |
| 7 | absolute_value_ensemble | certified | optimal | 32/32 | 15.56 | 451 | 78.1% |
| 7 | absolute_value_ensemble | certified | random | 32/32 | 11.12 | 451 | 78.1% |
| 123 | neural_teacher | unshielded | optimal | 32/32 | 17.12 | — | 100.0% |
| 123 | neural_teacher | unshielded | random | 32/32 | 11.75 | — | 100.0% |
| 123 | neural_teacher | certified | optimal | 32/32 | 15.56 | — | 100.0% |
| 123 | neural_teacher | certified | random | 32/32 | 11.00 | — | 100.0% |
| 123 | board_value_tree | unshielded | optimal | 12/32 | 67.38 | 789 | 28.1% |
| 123 | board_value_tree | unshielded | random | 32/32 | 17.81 | 789 | 28.1% |
| 123 | board_value_tree | certified | optimal | 32/32 | 15.56 | 789 | 78.1% |
| 123 | board_value_tree | certified | random | 32/32 | 10.69 | 789 | 78.1% |
| 123 | geometry_value_tree | unshielded | optimal | 32/32 | 18.94 | 5669 | 68.8% |
| 123 | geometry_value_tree | unshielded | random | 32/32 | 10.75 | 5669 | 68.8% |
| 123 | geometry_value_tree | certified | optimal | 32/32 | 15.56 | 5669 | 84.4% |
| 123 | geometry_value_tree | certified | random | 32/32 | 10.75 | 5669 | 84.4% |
| 123 | squared_value_ensemble | unshielded | optimal | 24/32 | 48.06 | 451 | 59.4% |
| 123 | squared_value_ensemble | unshielded | random | 32/32 | 16.62 | 451 | 59.4% |
| 123 | squared_value_ensemble | certified | optimal | 32/32 | 15.56 | 451 | 81.2% |
| 123 | squared_value_ensemble | certified | random | 32/32 | 11.31 | 451 | 81.2% |
| 123 | absolute_value_ensemble | unshielded | optimal | 7/32 | 85.84 | 451 | 59.4% |
| 123 | absolute_value_ensemble | unshielded | random | 32/32 | 33.69 | 451 | 59.4% |
| 123 | absolute_value_ensemble | certified | optimal | 32/32 | 15.56 | 451 | 87.5% |
| 123 | absolute_value_ensemble | certified | random | 32/32 | 11.19 | 451 | 87.5% |
| reference | reference | reference | optimal | 32/32 | 15.56 | — | — |
| reference | reference | reference | random | 32/32 | 10.62 | — | — |
| reference | random | random | optimal | 0/32 | 19.12 | — | — |
| reference | random | random | random | 1/32 | 61.72 | — | — |

## Readiness and remaining limits

Each validation/test start set contains 32 winning White-to-move positions, sampled equally from exact-distance bands 1–8, 9–16, 17–24 and 25–40. Groups stay within their split. Optimal and seeded random defenders use the same starts and seeds across policies. Episode budget: 100 plies. Current-position threefold and fifty-move claims are taken by the defender; fivefold and seventy-five-move automatic draws are recognized if reached. Intended-move claims are outside this interface. Initial clocks are zero; certified paths at most 32 plies cannot meet clock/repetition limits. Exact reference play and random legal White play are controls.

Readiness requires all certified neural/program players to mate every frozen case against both defenders, without legality or distance-progress violations. Against optimal defence, length must exactly equal reference DTM. All held-out mate-in-one positions must also be solved by the unshielded wrapper. The latter is primarily a test of exact terminal recognition, not learned mating knowledge. Validation gates stop progression before test scoring. Unshielded long-game success has no required threshold and is reported honestly; the completed condition is tablebase-certified endgame control, not strong standalone Chess.

The exhaustive reference audit establishes position-only consistency within the implemented KRK rule model; the independent rule audit is sampled. Full Chess and human interpretability are not established. Three seeds share one split and the test set is now exposed. Future confirmatory changes need fresh evaluation.

## Evidence

- [State-value metrics and tactical checks](../04_test/state_metrics.json)
- [Complete rollout summary](../04_test/rollout_summary.json)
- [All played moves](../04_test/game_traces.json)
- [Unshielded counterexamples](../04_test/counterexamples.json)
- [Reference audit](../00_reference/audit.json)
- [Independent rule audit](../00_reference/differential_audit.json)
- [Validation gate](../03_validation/gate.json)
- [Test gate](../04_test/gate.json)

Rule reference: [FIDE Laws of Chess](https://handbook.fide.com/chapter/e012023). Independent validation API: [python-chess core documentation](https://python-chess.readthedocs.io/en/latest/core.html).

### Seed 42

- [Training](../teacher_seed_42/01_teacher/summary.json)
- [board_value_tree](../teacher_seed_42/02_programs/board_value_tree/selected_program.txt)
- [geometry_value_tree](../teacher_seed_42/02_programs/geometry_value_tree/selected_program.txt)
- [squared_value_ensemble](../teacher_seed_42/02_programs/squared_value_ensemble/selected_program.txt)
- [absolute_value_ensemble](../teacher_seed_42/02_programs/absolute_value_ensemble/selected_program.txt)

### Seed 7

- [Training](../teacher_seed_7/01_teacher/summary.json)
- [board_value_tree](../teacher_seed_7/02_programs/board_value_tree/selected_program.txt)
- [geometry_value_tree](../teacher_seed_7/02_programs/geometry_value_tree/selected_program.txt)
- [squared_value_ensemble](../teacher_seed_7/02_programs/squared_value_ensemble/selected_program.txt)
- [absolute_value_ensemble](../teacher_seed_7/02_programs/absolute_value_ensemble/selected_program.txt)

### Seed 123

- [Training](../teacher_seed_123/01_teacher/summary.json)
- [board_value_tree](../teacher_seed_123/02_programs/board_value_tree/selected_program.txt)
- [geometry_value_tree](../teacher_seed_123/02_programs/geometry_value_tree/selected_program.txt)
- [squared_value_ensemble](../teacher_seed_123/02_programs/squared_value_ensemble/selected_program.txt)
- [absolute_value_ensemble](../teacher_seed_123/02_programs/absolute_value_ensemble/selected_program.txt)
