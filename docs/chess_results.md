# Chess KRK pilot: complete and ready for Space Invaders

The original king-and-rook versus king game, exact reference, three neural
teachers, four extracted representations, unshielded/certified evaluations and
frozen evidence package are implemented and executed. The bounded endgame pilot
is ready to leave behind. This is not a full-game Chess engine.

## Held-out result

Against the fixed exact-DTM-maximizing defender, the unshielded neural models
and geometric value trees mate all 32 held-out starting positions for every
training seed. They use two-ply minimax, exact terminal recognition and history
costs, but no runtime tablebase in the White selector. The starts are stratified
over four mate-distance bands and have distinct held-out symmetry groups.

| White player, unshielded | Seed 42 mates | Seed 7 mates | Seed 123 mates | Program nodes |
|---|---:|---:|---:|---:|
| Neural value + two-ply play | 32/32 | 32/32 | 32/32 | Neural reference |
| Raw-board value tree | 15/32 | 12/32 | 12/32 | 775–791 |
| Geometric value tree | 32/32 | 32/32 | 32/32 | 5,669–5,875 |
| Squared-error ensemble | 23/32 | 25/32 | 24/32 | 451 |
| Absolute-error ensemble | 10/32 | 25/32 | 7/32 | 451 |

Exact reference White play mates 32/32; random legal White play mates 0/32
against the same defender. The defender maximizes exact mate distance with a
fixed tie order; this is one exact-reference policy, not an adversarial test of
every possible defender tie strategy. The neural and geometric-tree players
also mate 32/32 against seeded random defence and on validation's 32 starts.

Unshielded neural average lengths are 16.94–17.88 plies versus the reference's
15.56. This is successful conversion, not perfect shortest-mate play. Neural
held-out value MAE is .954–.957 plies over 7,503 canonical position groups.
Geometric-tree reference MAE is 1.133–1.158 plies; its neural-value imitation MAE
is 1.151–1.189. Smaller ensembles lose substantial conversion reliability.
The successful trees are large: human interpretability has not been established.
Node counts omit features, two-ply search, histories and caching.

![KRK conversion and value error](figures/chess_results.png)

Bars are means and points are the three training seeds. There are no confidence
intervals or significance claims. The figure is a derived presentation of the
frozen tables; its source manifest digest is recorded beside it.

## Exact certification is a separate result

All three neural and all twelve extracted players in certified mode mate every
validation and test start against both exact-reference and random defence.
There are zero illegal moves and zero certified distance-progress violations.
Against exact defence, every game takes exactly the initial reference DTM.
All 24 held-out mate-in-one cases are solved by every unshielded wrapper; this
primarily checks explicit terminal recognition rather than learned mate knowledge.

Certified mode first restricts moves with the exact tablebase, then ranks eligible
moves using the learned model/program. That safeguard supplies the guarantee;
certified success is not standalone neural competence. On the 32 test starts,
neural certified play has 173–177 singleton decisions and 88–92 tie decisions,
depending on seed. Singleton moves need no neural ranking at all. Both counts
are retained for all program/defender combinations.

## Reference, data and checks

The locally generated retrograde reference covers **399,112 legal KRK positions**:
376,868 theoretical wins, 22,244 draws and 216 terminal checkmates. The maximum
mate distance is 32 plies. Every position's minimax equation and all eight D4
symmetries were audited, with zero violations. KK after rook capture is handled
as an analytic draw. The reference has no clock/history keys; fresh certified
paths finish before claimable or automatic draw limits can matter.

An independent development-only python-chess audit sampled 10,000 placements,
checked 7,655 legal positions and 85,675 successors, with zero disagreements.
The game engine, interface and reference solver are our own code; no pretrained
Chess player, downloaded tablebase or Stockfish is used. The external library
is not used by runtime gameplay or learned inference.

There are 50,015 canonical symmetry groups: 35,010 training, 7,502 validation,
7,503 test. No D4 group crosses splits. Later rollout states can cross split
groups, so this is a position holdout rather than a trajectory/family holdout.
All neural and program selections finished before closed-loop validation and
test. Training is exact-value-supervised learning, not reinforcement learning.

All **130 tests pass**, including independent move validation, captures/protection,
mate/stalemate/material draws, FEN scope, predecessor edges, symmetry, oracle
isolation, explicit certification, checkpoint/export fidelity, test-use prevention
and output integrity. Graphical checks pass for selection, legal highlights,
exact hint/defence, undo, checkmate, reset/next, trained certified mode, resizing
and quit. The archive contains 247 verified files, with source, data, models,
all candidates, played moves, counterexamples, protocols and dependency versions.

Scope exclusions: other material, pawns, castling, en passant, opening/middlegame,
tournament clocks and intended-move draw claims. Current-position draw claims
and automatic draw limits are handled in episode/UI history. The FEN loader
accepts this material and initial counters `0 1` only. No claim of full Chess
verification, human interpretability, broad generalization or statistical
superiority follows. The test set is now exposed; confirmatory tuning needs new
evaluation evidence. Rollout mean plies in the full tables include failed
episodes that consume their budget and should not be read as mate-only speed.

## Files and optional use

- [Frozen report](../outputs/chess/final_run/05_report/report.md)
- [Comparison CSV](../outputs/chess/final_run/05_report/comparison.csv)
- [Every played move](../outputs/chess/final_run/04_test/game_traces.json)
- [Unshielded counterexamples](../outputs/chess/final_run/04_test/counterexamples.json)
- [Reference audit](../outputs/chess/final_run/00_reference/audit.json)
- [Independent rule audit](../outputs/chess/final_run/00_reference/differential_audit.json)
- [Tests and game checks](../outputs/chess/final_run/validation.json)
- [Fixed protocol](chess_protocol.md)

There is nothing left for the user to run to obtain the measured result. For play:

```sh
python -m gamepl chess play
# Requires a locally frozen snapshot in artifacts/
python -m gamepl chess verify-lock --run final_run
```

White is human by default; Black uses exact defence. Click a White piece then
a highlighted destination. H gives an explicitly exact hint; U undoes a turn;
R resets; N changes position; A cycles human, learned and certified modes;
D claims an available draw; Esc quits. Optional `--program` loads a portable
value program, and `--fen` accepts a scoped initial endgame position.

For separate reproduction:

```sh
python -m gamepl chess run --run reproduction_run
```

Standalone reproduction uses a Python 3.11+ environment in the archive's
`reproduction` folder with `requirements.txt` installed. The generated reference
and measured models are in `experiment`; a new run can regenerate them locally.
Exact versions and the full environment listing are archived. Platform/library
differences may affect training. Completed stages validate source and output
hashes, partial stages are preserved/rejected as complete, and frozen archives
are never overwritten. Previous game archives remain unchanged.
