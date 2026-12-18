# Sokoban policy features and execution cost

`src/gamepl/research/sokoban/features.py` is the authoritative executable definition.
Cell indices are row-major. Legal candidate order is up, right, down, left. All
24 features are evaluated after a candidate action unless marked before/change.
Illegal actions receive no candidate score and cannot be chosen. Scalar trees
use `<=` exactly; score ties select the first legal action.

| Index | Feature | Normalization |
|---:|---|---|
| 0 | Pushes a box | Boolean |
| 1 | Solves the level | Boolean |
| 2 | Boxes on goals after | / 2 |
| 3 | Change in boxes on goals | / 2 |
| 4 | Minimum box-goal assignment wall distance after | / 36 |
| 5 | Change in assignment wall distance | / 36 |
| 6 | Minimum box-goal assignment Manhattan distance after | / 36 |
| 7 | Minimum player-to-box wall distance after | / 36 |
| 8 | Number of reachable legal push positions after | / 8 |
| 9 | Nearest reachable legal push position distance after | / 36 |
| 10 | Boxes on static dead squares after | / 2 |
| 11 | Change in static-dead-square box count | / 2 |
| 12 | Number of legal actions after | / 4 |
| 13 | Player on a goal after | Boolean |
| 14 | Directed box-box adjacencies after | / 8 |
| 15 | Box-wall adjacencies after | / 8 |
| 16 | Player-reachable floor cells after | / floor count |
| 17 | Assignment wall distance before | / 36 |
| 18 | Boxes on goals before | / 2 |
| 19 | Nearest legal push position distance before | / 36 |
| 20–23 | Candidate direction up/right/down/left | Four Boolean indicators |

Static wall paths ignore boxes. Unreachable distances use sentinel 36. The
minimum assignment enumerates both pairings of two boxes to two goals. Player
flood fill respects boxes. A legal push position has a player-reachable standing
cell behind a box and an empty floor cell beyond it. Static dead squares are
computed by reverse geometric pushes from goals, ignoring other boxes, while
requiring floor for the supporting player. This is a partial geometric test,
not the exact multi-box state solver used for training and evaluation.

Geometry and pure action features are cached as an optimization. Cache contents
are derived only from geometry and states, never labels or data splits. Caching
does not change policy semantics. Tree node counts exclude feature calculations,
these caches, candidate enumeration, summation and legal masking. Two-layer neural
and extracted action policies share the same hand-designed feature advantage.

The board control instead uses 144 binary features: for each of 36 cells,
wall/goal/box/player in that order. Its leaf contains four action preferences;
the largest legal preference wins, with the same fixed tie order.
