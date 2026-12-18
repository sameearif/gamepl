# Connect Four tactical diagnostics

This is NOT exhaustive verification of Connect Four. Each tactical predicate is exact on a checked board; coverage is bounded or sampled.

- Opening prefix (bounded exhaustive): 1,415 boards
- Teacher-example positions (sampled): 12,266 boards
- Additional positions (sampled, novel exact boards): 3,274 boards
- Constructed tactical cases (coverage, not statistical sample): 10 boards

Additional boards exclude exact teacher-example boards but may share mirror groups or trajectories. Do not treat them as an independent statistical test. There is no exact eventual-outcome property here: the search opponent is depth limited. Filtered legality is enforced by the legal-column selector.

| Player | Domain | Property | Violations / eligible |
|---|---|---|---:|
| neural teacher | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| neural teacher | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| neural teacher | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| neural teacher | Teacher-example positions (sampled) | legality | 0/12266 |
| neural teacher | Teacher-example positions (sampled) | take immediate win | 0/1541 |
| neural teacher | Teacher-example positions (sampled) | avoid immediate loss | 0/3842 |
| neural teacher | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| neural teacher | Additional positions (sampled, novel exact boards) | take immediate win | 0/336 |
| neural teacher | Additional positions (sampled, novel exact boards) | avoid immediate loss | 0/800 |
| neural teacher | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| neural teacher | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 0/6 |
| neural teacher | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| Board-cell tree (control) | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Board-cell tree (control) | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Board-cell tree (control) | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Board-cell tree (control) | Teacher-example positions (sampled) | legality | 0/12266 |
| Board-cell tree (control) | Teacher-example positions (sampled) | take immediate win | 488/1541 |
| Board-cell tree (control) | Teacher-example positions (sampled) | avoid immediate loss | 1326/3842 |
| Board-cell tree (control) | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| Board-cell tree (control) | Additional positions (sampled, novel exact boards) | take immediate win | 185/336 |
| Board-cell tree (control) | Additional positions (sampled, novel exact boards) | avoid immediate loss | 426/800 |
| Board-cell tree (control) | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| Board-cell tree (control) | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 3/6 |
| Board-cell tree (control) | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 3/6 |
| Shared tactical move tree | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Shared tactical move tree | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Shared tactical move tree | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Shared tactical move tree | Teacher-example positions (sampled) | legality | 0/12266 |
| Shared tactical move tree | Teacher-example positions (sampled) | take immediate win | 57/1541 |
| Shared tactical move tree | Teacher-example positions (sampled) | avoid immediate loss | 8/3842 |
| Shared tactical move tree | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| Shared tactical move tree | Additional positions (sampled, novel exact boards) | take immediate win | 14/336 |
| Shared tactical move tree | Additional positions (sampled, novel exact boards) | avoid immediate loss | 2/800 |
| Shared tactical move tree | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| Shared tactical move tree | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 2/6 |
| Shared tactical move tree | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| Squared-error move ensemble | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Squared-error move ensemble | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Squared-error move ensemble | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Squared-error move ensemble | Teacher-example positions (sampled) | legality | 0/12266 |
| Squared-error move ensemble | Teacher-example positions (sampled) | take immediate win | 6/1541 |
| Squared-error move ensemble | Teacher-example positions (sampled) | avoid immediate loss | 59/3842 |
| Squared-error move ensemble | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| Squared-error move ensemble | Additional positions (sampled, novel exact boards) | take immediate win | 2/336 |
| Squared-error move ensemble | Additional positions (sampled, novel exact boards) | avoid immediate loss | 12/800 |
| Squared-error move ensemble | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| Squared-error move ensemble | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 0/6 |
| Squared-error move ensemble | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| Ranking move ensemble (comparison) | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Ranking move ensemble (comparison) | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Ranking move ensemble (comparison) | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Ranking move ensemble (comparison) | Teacher-example positions (sampled) | legality | 0/12266 |
| Ranking move ensemble (comparison) | Teacher-example positions (sampled) | take immediate win | 3/1541 |
| Ranking move ensemble (comparison) | Teacher-example positions (sampled) | avoid immediate loss | 54/3842 |
| Ranking move ensemble (comparison) | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| Ranking move ensemble (comparison) | Additional positions (sampled, novel exact boards) | take immediate win | 2/336 |
| Ranking move ensemble (comparison) | Additional positions (sampled, novel exact boards) | avoid immediate loss | 11/800 |
| Ranking move ensemble (comparison) | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| Ranking move ensemble (comparison) | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 0/6 |
| Ranking move ensemble (comparison) | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| neural without masking | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| neural without masking | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| neural without masking | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| neural without masking | Teacher-example positions (sampled) | legality | 2333/12266 |
| neural without masking | Teacher-example positions (sampled) | take immediate win | 0/1541 |
| neural without masking | Teacher-example positions (sampled) | avoid immediate loss | 1377/3842 |
| neural without masking | Additional positions (sampled, novel exact boards) | legality | 508/3274 |
| neural without masking | Additional positions (sampled, novel exact boards) | take immediate win | 0/336 |
| neural without masking | Additional positions (sampled, novel exact boards) | avoid immediate loss | 286/800 |
| neural without masking | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| neural without masking | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 0/6 |
| neural without masking | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| board tree without masking | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| board tree without masking | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| board tree without masking | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| board tree without masking | Teacher-example positions (sampled) | legality | 65/12266 |
| board tree without masking | Teacher-example positions (sampled) | take immediate win | 492/1541 |
| board tree without masking | Teacher-example positions (sampled) | avoid immediate loss | 1344/3842 |
| board tree without masking | Additional positions (sampled, novel exact boards) | legality | 46/3274 |
| board tree without masking | Additional positions (sampled, novel exact boards) | take immediate win | 188/336 |
| board tree without masking | Additional positions (sampled, novel exact boards) | avoid immediate loss | 434/800 |
| board tree without masking | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| board tree without masking | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 3/6 |
| board tree without masking | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 3/6 |

## board_cells: take immediate win

```text
O . X O X X .
X . O X X X O
O . X X O O X
X . O O O X O
X . X X O O O
X O O X X O O
```

Chosen column: 7; winning columns: [2]; safe columns: [2, 7].

## board_cells: avoid immediate loss

```text
O . X O X . .
O . O O X . O
X . O X X . X
X X X O O . O
X O O X X . O
O O X X O O X
```

Chosen column: 2; winning columns: []; safe columns: [7].

## move_tactics: take immediate win

```text
. O O O . . .
. X X X . . .
. O O O . . .
. X X X . . .
X X X O . . X
O X O O O . O
```

Chosen column: 6; winning columns: [1]; safe columns: [1, 6].

## move_tactics: avoid immediate loss

```text
. O X X O O .
. X O O X X .
. O X X X O .
O X O O X X .
X O X O O X X
X O O O X O O
```

Chosen column: 1; winning columns: []; safe columns: [7].

## squared_error_ensemble: take immediate win

```text
. . . O . . .
. . . X . . .
. . . X . . X
. . O O . . X
O X X X O O X
O X O O X O O
```

Chosen column: 3; winning columns: [7]; safe columns: [3, 7].

## squared_error_ensemble: avoid immediate loss

```text
. O O O X O .
. X O O O X .
. O X X X O O
. O X O O X X
. O X X X O X
X X O O O X X
```

Chosen column: 1; winning columns: []; safe columns: [7].

## ranking_ensemble: take immediate win

```text
. . O O . . .
. . O O . . .
. . X O . . .
. . X X . . X
. . X O O O X
O X O X X O X
```

Chosen column: 5; winning columns: [7]; safe columns: [5, 7].

## ranking_ensemble: avoid immediate loss

```text
. O O O X O .
. X O O O X .
. O X X X O O
. O X O O X X
. O X X X O X
X X O O O X X
```

Chosen column: 1; winning columns: []; safe columns: [7].

## neural_without_masking: avoid immediate loss

```text
O . O O . . .
O . X X . . .
X X O O O . .
O O O X X . O
X X X O O O X
X X O O X X X
```

Chosen column: 1; winning columns: []; safe columns: [5, 7].

## board_tree_without_masking: take immediate win

```text
O . X O X X .
X . O X X X O
O . X X O O X
X . O O O X O
X . X X O O O
X O O X X O O
```

Chosen column: 7; winning columns: [2]; safe columns: [2, 7].

## board_tree_without_masking: avoid immediate loss

```text
O . X O X . .
O . O O X . O
X . O X X . X
X X X O O . O
X O O X X . O
O O X X O O X
```

Chosen column: 2; winning columns: []; safe columns: [7].
