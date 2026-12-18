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
| neural teacher | Teacher-example positions (sampled) | avoid immediate loss | 3/3842 |
| neural teacher | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| neural teacher | Additional positions (sampled, novel exact boards) | take immediate win | 0/336 |
| neural teacher | Additional positions (sampled, novel exact boards) | avoid immediate loss | 4/800 |
| neural teacher | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| neural teacher | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 0/6 |
| neural teacher | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| Board-cell tree (control) | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Board-cell tree (control) | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Board-cell tree (control) | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Board-cell tree (control) | Teacher-example positions (sampled) | legality | 0/12266 |
| Board-cell tree (control) | Teacher-example positions (sampled) | take immediate win | 531/1541 |
| Board-cell tree (control) | Teacher-example positions (sampled) | avoid immediate loss | 1238/3842 |
| Board-cell tree (control) | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| Board-cell tree (control) | Additional positions (sampled, novel exact boards) | take immediate win | 208/336 |
| Board-cell tree (control) | Additional positions (sampled, novel exact boards) | avoid immediate loss | 378/800 |
| Board-cell tree (control) | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| Board-cell tree (control) | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 5/6 |
| Board-cell tree (control) | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 6/6 |
| Shared tactical move tree | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Shared tactical move tree | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Shared tactical move tree | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Shared tactical move tree | Teacher-example positions (sampled) | legality | 0/12266 |
| Shared tactical move tree | Teacher-example positions (sampled) | take immediate win | 14/1541 |
| Shared tactical move tree | Teacher-example positions (sampled) | avoid immediate loss | 8/3842 |
| Shared tactical move tree | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| Shared tactical move tree | Additional positions (sampled, novel exact boards) | take immediate win | 9/336 |
| Shared tactical move tree | Additional positions (sampled, novel exact boards) | avoid immediate loss | 1/800 |
| Shared tactical move tree | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| Shared tactical move tree | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 0/6 |
| Shared tactical move tree | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| Squared-error move ensemble | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Squared-error move ensemble | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Squared-error move ensemble | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Squared-error move ensemble | Teacher-example positions (sampled) | legality | 0/12266 |
| Squared-error move ensemble | Teacher-example positions (sampled) | take immediate win | 98/1541 |
| Squared-error move ensemble | Teacher-example positions (sampled) | avoid immediate loss | 23/3842 |
| Squared-error move ensemble | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| Squared-error move ensemble | Additional positions (sampled, novel exact boards) | take immediate win | 22/336 |
| Squared-error move ensemble | Additional positions (sampled, novel exact boards) | avoid immediate loss | 7/800 |
| Squared-error move ensemble | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| Squared-error move ensemble | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 0/6 |
| Squared-error move ensemble | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| Ranking move ensemble (comparison) | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Ranking move ensemble (comparison) | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Ranking move ensemble (comparison) | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Ranking move ensemble (comparison) | Teacher-example positions (sampled) | legality | 0/12266 |
| Ranking move ensemble (comparison) | Teacher-example positions (sampled) | take immediate win | 0/1541 |
| Ranking move ensemble (comparison) | Teacher-example positions (sampled) | avoid immediate loss | 89/3842 |
| Ranking move ensemble (comparison) | Additional positions (sampled, novel exact boards) | legality | 0/3274 |
| Ranking move ensemble (comparison) | Additional positions (sampled, novel exact boards) | take immediate win | 0/336 |
| Ranking move ensemble (comparison) | Additional positions (sampled, novel exact boards) | avoid immediate loss | 17/800 |
| Ranking move ensemble (comparison) | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| Ranking move ensemble (comparison) | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 0/6 |
| Ranking move ensemble (comparison) | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| neural without masking | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| neural without masking | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| neural without masking | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| neural without masking | Teacher-example positions (sampled) | legality | 2267/12266 |
| neural without masking | Teacher-example positions (sampled) | take immediate win | 0/1541 |
| neural without masking | Teacher-example positions (sampled) | avoid immediate loss | 1358/3842 |
| neural without masking | Additional positions (sampled, novel exact boards) | legality | 496/3274 |
| neural without masking | Additional positions (sampled, novel exact boards) | take immediate win | 0/336 |
| neural without masking | Additional positions (sampled, novel exact boards) | avoid immediate loss | 278/800 |
| neural without masking | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| neural without masking | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 0/6 |
| neural without masking | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 0/6 |
| board tree without masking | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| board tree without masking | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| board tree without masking | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| board tree without masking | Teacher-example positions (sampled) | legality | 67/12266 |
| board tree without masking | Teacher-example positions (sampled) | take immediate win | 532/1541 |
| board tree without masking | Teacher-example positions (sampled) | avoid immediate loss | 1250/3842 |
| board tree without masking | Additional positions (sampled, novel exact boards) | legality | 76/3274 |
| board tree without masking | Additional positions (sampled, novel exact boards) | take immediate win | 216/336 |
| board tree without masking | Additional positions (sampled, novel exact boards) | avoid immediate loss | 392/800 |
| board tree without masking | Constructed tactical cases (coverage, not statistical sample) | legality | 0/10 |
| board tree without masking | Constructed tactical cases (coverage, not statistical sample) | take immediate win | 5/6 |
| board tree without masking | Constructed tactical cases (coverage, not statistical sample) | avoid immediate loss | 6/6 |

## neural_teacher: avoid immediate loss

```text
. . O O O . .
. . X X X . .
. . O O O . .
. . O X X . .
. X X O X X O
. X O X O X O
```

Chosen column: 6; winning columns: []; safe columns: [1, 7].

## board_cells: take immediate win

```text
O . X O X . .
X . O X X . .
X . O X O . .
O . O O X O .
X O X X O O X
X O X O O X O
```

Chosen column: 2; winning columns: [6]; safe columns: [6].

## board_cells: avoid immediate loss

```text
O . O O . . .
O . X X . . .
X X O O O . .
O O O X X . O
X X X O O O X
X X O O X X X
```

Chosen column: 2; winning columns: []; safe columns: [5, 7].

## move_tactics: take immediate win

```text
. . O O O . .
. . X X O . .
. X O O X . .
. X X X O . .
. X O O X . .
. O X X O X O
```

Chosen column: 6; winning columns: [2]; safe columns: [2, 6].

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
O . X X X . .
X X O O X . .
O O X X O . .
X X O X X . .
O O X O O O .
X O O X X O O
```

Chosen column: 7; winning columns: [2]; safe columns: [2, 7].

## squared_error_ensemble: avoid immediate loss

```text
. O . O X X .
O X . X O O .
X O . O X X .
O X . X O O .
X O . O O X X
O X . O O X X
```

Chosen column: 3; winning columns: []; safe columns: [1].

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
O . X O X . .
X . O X X . .
X . O X O . .
O . O O X O .
X O X X O O X
X O X O O X O
```

Chosen column: 1; winning columns: [6]; safe columns: [6].

## board_tree_without_masking: avoid immediate loss

```text
O . O O . . .
O . X X . . .
X X O O O . .
O O O X X . O
X X X O O O X
X X O O X X X
```

Chosen column: 2; winning columns: []; safe columns: [5, 7].
