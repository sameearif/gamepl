# Fixed Chess endgame pilot protocol

This protocol is fixed before teacher training or inspecting learned validation/
test results. The locally built reference's structural audit is already known:
399,112 legal KRK positions, 376,868 White wins, 22,244 draws, 216 terminal mates,
maximum DTM 32 plies, zero minimax-equation or D4 errors. These structural facts
do not select a learned model or expose its performance.

## Scope and rules

This is king-and-rook versus king on a full 8×8 board, not full-game Chess.
White owns the king/rook; Black owns the king. Implement legal king movement,
rook rays and blockers, check, protected/unprotected rook capture, checkmate,
stalemate and KK insufficient material. No pawn/other-piece moves, castling,
en passant, opening/middlegame play or tournament clock is represented. The
original rules and graphical pieces are implemented in the repository.

Square 0=a1. A legal White-to-move position cannot have Black already in check;
kings cannot overlap or be adjacent. A missing rook denotes a KK draw. FEN
support is explicitly limited to this material, no special rights, and initial
counters `0 1`. Rendered/exported FENs encode positions, not full move history.

The tablebase is position-only, with no move-clock/repetition keys. Episode
history handles current-position claimable threefold/50-move draws and automatic
fivefold/75-move draws; intended-move claims and arbiter interaction are excluded.
All starts have fresh histories/counters. Exact certified mates within 32 plies
cannot be stopped by those history limits. The defender takes an available
current-position draw claim. Checkmate takes priority over draw limits.
Rule reference: [FIDE Laws](https://handbook.fide.com/chapter/e012023).

## Exact reference and independent check

Build retrograde minimax distance-to-mate locally over all 64³×2 encodings,
rejecting illegal placements. Terminal Black checkmates seed distance zero.
White takes the shortest winning successor; Black is winning for White only
if all legal successors win, and delays with the longest successor. Rook capture
into KK prevents a false winning classification. Draws remain unresolved by the
mate attractor. Audit every legal minimax Bellman equation and all eight D4
transformations. Exact reference files and builder/rules hashes are archived.
A cache is reusable only for identical builder/rules bytes and output hashes.

Independently compare 10,000 seeded placements (seed 234199), legality, all legal
moves and successor boards against the development-only
[python-chess API](https://python-chess.readthedocs.io/en/latest/core.html).
This dependency supplies no runtime game moves, pretrained model, downloaded
endgame table or Stockfish engine. Runtime gameplay remains our own implementation.

## Data and neural teachers

Canonicalize all legal KRK placements by the eight board symmetries. Use one
representative per group and a 70/15/15 seeded group split (830117). No symmetry
group crosses splits. These are state splits, not trajectory/family splits:
rollouts can visit groups from other splits. All selections finish before
closed-loop validation and test; no tuning is allowed after test inspection.

Inputs: three 64-square piece indicator channels plus 22 canonical geometric/
turn features. The geometry names and normalization are authoritative in
`players/chess_players.py`: six rank/file coordinates /7; side to move; king
Chebyshev /7 and Manhattan /14 distances; rook/Black rank/file gaps /7;
White-king/rook Chebyshev /7; Black/White edge distances /3; rook check/protection,
corner and same-rank/file indicators; Black legal mobility /8. Exact DTM is not
an input. Targets are DTM/32 for wins or 48/32 for theoretical draws; 48 is a
finite penalty, not a distance to draw.

Three independently initialized seeds 42, 7, 123. Network 214→128 ReLU→128 ReLU
→1 Softplus. CPU, 100 epochs, Adam .001, batch 512, Huber loss, gradient norm
limit five. Select lowest validation target MAE, earliest-epoch tie. Require
finite decreasing loss and identical checkpoint-reload predictions. This is
solver-supervised value learning, not reinforcement learning.

## Extraction and execution

Fit only neural predictions on a fixed up-to-20,000-state training subsample
(seed 830137). Four families: raw piece-square-plus-turn trees; geometric trees;
squared-error and absolute-error boosted trees. Tree depths 4/8/12. Ensembles
depths 2/3, counts 10/30, rate .1, identical inputs/samples/capacities across the
two loss choices. Absolute-error boosting is not the earlier ranking objective.
Select by validation neural-value MAE, then nodes/name; no refitting. The raw
control includes turn explicitly. Export all constants, bias leaves, thresholds
and aggregation; check predictions against sklearn. Node count includes the
boosting bias leaf but excludes features, caches and execution wrappers.

Both learned modes generate legal moves and two-ply replies, use exact terminal
recognition (mate=0, drawn terminal=48), and clip nonterminal estimates to
[.01,47.99] plies. White minimizes worst-case predicted distance and Black
maximizes it; repeated actual positions carry a ±48 history cost. Fixed
piece/destination ordering breaks ties. A sole candidate needs no ranker call.

**Unshielded:** the learned selector queries no exact tablebase. Its success,
failure, value error and first-move agreement are measured without an oracle
override. Exact terminal recognition is an explicit common game-rule contribution.

**Certified:** restrict legal candidates to exact minimax-optimal moves before
learned ranking. This uses the runtime tablebase. From a winning White state
the selected child DTM must decrease by one; optimal Black defence also reduces
DTM by one. Certified guarantees arise from this restriction, not learned
competence. Record single-candidate decisions versus learned tie-breaking.

## Evaluation and readiness

Freeze eight winning White-to-move starts from each DTM band 1–8, 9–16, 17–24,
25–40 per validation/test split (32 starts each). Seeds 830119 and 830123.
Every model/program plays both modes against exact longest-delay and random
legal defenders, using rollout seed 830129+case index and a 100-ply budget.
Retain exact-reference and random-White controls. Replay records include every
move, all outcomes, progress violations and unshielded failures. Initial state
groups remain in their own split; later game positions may cross split groups.

Before test scoring, all neural/program selections must be final and validation
must pass. Every certified neural/program must mate all starts against both
defenders with zero illegal moves/progress violations, and exact initial-DTM
length against optimal defence. Every unshielded wrapper must solve every
held-out mate-in-one case; that check primarily validates exact terminal handling,
not learned knowledge. Apply identical gates to test. Failed gates preserve
diagnostics and stop progression; do not lower thresholds.

No unshielded long-game threshold is imposed. Report its actual conversion rates
and counters rather than mistaking certified success for oracle-free capability.
Readiness means the certified KRK pilot and its unshielded comparison are complete,
not that full Chess or strong standalone neural endgame play has been achieved.

Run all tests and graphical checks: selection, legal hints/defence, undo, checkmate,
reset/next, trained certified mode, drawing, resize and quit. Freeze source,
test-only oracle dependency versions, generated reference, data, checkpoints,
candidates, portable programs, full moves, counterexamples, report, protocol and
SHA-256 manifest. Preserve prior game archives unchanged. This single-split,
three-seed pilot establishes neither human interpretability nor full Chess
verification or statistically significant general superiority. Future tuning
needs fresh evaluation evidence.
