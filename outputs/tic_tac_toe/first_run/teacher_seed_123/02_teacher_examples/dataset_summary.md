# Teacher examples: seed 123

Each board is a decision state. X is the deciding player, O the rival, and . an empty cell.
Cells are numbered 1-9, left to right and top to bottom.

| Split | Boards | Symmetry groups |
|---|---:|---:|
| Training | 3160 | 438 |
| Validation | 683 | 94 |
| Test | 677 | 95 |

Rotations and reflections stay in the same split. The teacher labels every orientation separately; symmetry-invariant decisions are not assumed. These are all unique reachable nonterminal boards, not a sample weighted by gameplay frequency.
