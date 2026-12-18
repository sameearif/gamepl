# Connect Four tactical diagnostics

This is NOT exhaustive verification of Connect Four. Each tactical predicate is exact on a checked board; coverage is bounded or sampled.

- Opening prefix (bounded exhaustive): 1,415 boards
- Teacher-example positions (sampled): 14,945 boards
- Additional positions (sampled, novel exact boards): 2,675 boards

Additional boards exclude exact teacher-example boards but may share mirror groups or trajectories. Do not treat them as an independent statistical test. There is no exact eventual-outcome property here: the search opponent is depth limited. Filtered legality is enforced by the legal-column selector.

| Player | Domain | Property | Violations / eligible |
|---|---|---|---:|
| neural teacher | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| neural teacher | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| neural teacher | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| neural teacher | Teacher-example positions (sampled) | legality | 0/14945 |
| neural teacher | Teacher-example positions (sampled) | take immediate win | 1181/1639 |
| neural teacher | Teacher-example positions (sampled) | avoid immediate loss | 2135/4015 |
| neural teacher | Additional positions (sampled, novel exact boards) | legality | 0/2675 |
| neural teacher | Additional positions (sampled, novel exact boards) | take immediate win | 271/344 |
| neural teacher | Additional positions (sampled, novel exact boards) | avoid immediate loss | 401/745 |
| Board-cell tree (control) | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Board-cell tree (control) | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Board-cell tree (control) | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Board-cell tree (control) | Teacher-example positions (sampled) | legality | 0/14945 |
| Board-cell tree (control) | Teacher-example positions (sampled) | take immediate win | 1173/1639 |
| Board-cell tree (control) | Teacher-example positions (sampled) | avoid immediate loss | 2185/4015 |
| Board-cell tree (control) | Additional positions (sampled, novel exact boards) | legality | 0/2675 |
| Board-cell tree (control) | Additional positions (sampled, novel exact boards) | take immediate win | 258/344 |
| Board-cell tree (control) | Additional positions (sampled, novel exact boards) | avoid immediate loss | 393/745 |
| Shared tactical move tree | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Shared tactical move tree | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Shared tactical move tree | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Shared tactical move tree | Teacher-example positions (sampled) | legality | 0/14945 |
| Shared tactical move tree | Teacher-example positions (sampled) | take immediate win | 1084/1639 |
| Shared tactical move tree | Teacher-example positions (sampled) | avoid immediate loss | 2263/4015 |
| Shared tactical move tree | Additional positions (sampled, novel exact boards) | legality | 0/2675 |
| Shared tactical move tree | Additional positions (sampled, novel exact boards) | take immediate win | 241/344 |
| Shared tactical move tree | Additional positions (sampled, novel exact boards) | avoid immediate loss | 399/745 |
| Squared-error move ensemble | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Squared-error move ensemble | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Squared-error move ensemble | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Squared-error move ensemble | Teacher-example positions (sampled) | legality | 0/14945 |
| Squared-error move ensemble | Teacher-example positions (sampled) | take immediate win | 1193/1639 |
| Squared-error move ensemble | Teacher-example positions (sampled) | avoid immediate loss | 2281/4015 |
| Squared-error move ensemble | Additional positions (sampled, novel exact boards) | legality | 0/2675 |
| Squared-error move ensemble | Additional positions (sampled, novel exact boards) | take immediate win | 264/344 |
| Squared-error move ensemble | Additional positions (sampled, novel exact boards) | avoid immediate loss | 421/745 |
| Ranking move ensemble (comparison) | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| Ranking move ensemble (comparison) | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| Ranking move ensemble (comparison) | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| Ranking move ensemble (comparison) | Teacher-example positions (sampled) | legality | 0/14945 |
| Ranking move ensemble (comparison) | Teacher-example positions (sampled) | take immediate win | 1086/1639 |
| Ranking move ensemble (comparison) | Teacher-example positions (sampled) | avoid immediate loss | 2264/4015 |
| Ranking move ensemble (comparison) | Additional positions (sampled, novel exact boards) | legality | 0/2675 |
| Ranking move ensemble (comparison) | Additional positions (sampled, novel exact boards) | take immediate win | 241/344 |
| Ranking move ensemble (comparison) | Additional positions (sampled, novel exact boards) | avoid immediate loss | 399/745 |
| neural without masking | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| neural without masking | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| neural without masking | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| neural without masking | Teacher-example positions (sampled) | legality | 2827/14945 |
| neural without masking | Teacher-example positions (sampled) | take immediate win | 1316/1639 |
| neural without masking | Teacher-example positions (sampled) | avoid immediate loss | 2665/4015 |
| neural without masking | Additional positions (sampled, novel exact boards) | legality | 495/2675 |
| neural without masking | Additional positions (sampled, novel exact boards) | take immediate win | 295/344 |
| neural without masking | Additional positions (sampled, novel exact boards) | avoid immediate loss | 483/745 |
| board tree without masking | Opening prefix (bounded exhaustive) | legality | 0/1415 |
| board tree without masking | Opening prefix (bounded exhaustive) | take immediate win | 0/0 |
| board tree without masking | Opening prefix (bounded exhaustive) | avoid immediate loss | 0/0 |
| board tree without masking | Teacher-example positions (sampled) | legality | 113/14945 |
| board tree without masking | Teacher-example positions (sampled) | take immediate win | 1179/1639 |
| board tree without masking | Teacher-example positions (sampled) | avoid immediate loss | 2209/4015 |
| board tree without masking | Additional positions (sampled, novel exact boards) | legality | 57/2675 |
| board tree without masking | Additional positions (sampled, novel exact boards) | take immediate win | 258/344 |
| board tree without masking | Additional positions (sampled, novel exact boards) | avoid immediate loss | 405/745 |

## neural_teacher: take immediate win

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## neural_teacher: avoid immediate loss

```text
O O X O X . .
O X O X X . .
X X X O O . O
O O O X X O X
X O X O O X X
X X O X O O O
```

Chosen column: 7; winning columns: []; safe columns: [6].

## board_cells: take immediate win

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## board_cells: avoid immediate loss

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## move_tactics: take immediate win

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## move_tactics: avoid immediate loss

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## squared_error_ensemble: take immediate win

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## squared_error_ensemble: avoid immediate loss

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## ranking_ensemble: take immediate win

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## ranking_ensemble: avoid immediate loss

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## neural_without_masking: take immediate win

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 3; winning columns: [6]; safe columns: [6, 7].

## neural_without_masking: avoid immediate loss

```text
O O X O X . .
O X O X X . .
X X X O O . O
O O O X X O X
X O X O O X X
X X O X O O O
```

Chosen column: 2; winning columns: []; safe columns: [6].

## board_tree_without_masking: take immediate win

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].

## board_tree_without_masking: avoid immediate loss

```text
O O X X . . .
O X X O . . .
X O X O . . .
O X O O . . O
O X O X X . X
X O X X O O X
```

Chosen column: 5; winning columns: [6]; safe columns: [6, 7].
