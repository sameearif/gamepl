# Exhaustive behavior checks: teacher seed 42

Checked all 4,520 reachable decision boards. Counts below mean violations / eligible boards.
These diagnostics include test states; they are not fresh held-out evaluation.

| Player | Illegal moves | Missed immediate wins | Avoidable immediate losses | Worse eventual outcomes |
|---|---:|---:|---:|---:|
| perfect reference | 0/4520 | 392/2358 | 85/2440 | 0/4520 |
| neural teacher | 0/4520 | 392/2358 | 235/2440 | 372/4520 |
| neural without masking | 2542/4520 | 1399/2358 | 1316/2440 | 2722/4520 |
| Board tree: cell values | 0/4520 | 409/2358 | 286/2440 | 440/4520 |
| Board tree: tactical features | 0/4520 | 377/2358 | 114/2440 | 358/4520 |
| Move-scoring tree: basic tactics | 0/4520 | 32/2358 | 0/2440 | 252/4520 |
| Move-scoring tree: after-move threats | 0/4520 | 192/2358 | 0/2440 | 239/4520 |
| Tree ensemble: squared-error objective | 0/4520 | 308/2358 | 0/2440 | 247/4520 |
| Tree ensemble: ranking objective | 0/4520 | 40/2358 | 0/2440 | 91/4520 |
| board cells without masking | 55/4520 | 420/2358 | 294/2440 | 483/4520 |
| board tactics without masking | 263/4520 | 395/2358 | 120/2440 | 568/4520 |

Legality of filtered programs is enforced by construction. Minimax may skip an immediate win for another forced win, or allow immediate defeat when every move eventually loses. The four properties therefore measure different preferences. This is exhaustive finite-state checking of implemented rules, not a symbolic proof.

## Counterexamples

### neural teacher

```text
O O .
O X X
X . .
```

Chooses bottom-right (cell 9). Best outcome: 1; chosen outcome: -1.

### neural without masking

```text
O O .
O O X
. X X
```

Chooses bottom-right (cell 9). Best outcome: 1; chosen outcome: None.

### Board tree: cell values

```text
O O .
. O .
X X .
```

Chooses top-right (cell 3). Best outcome: 1; chosen outcome: -1.

### Board tree: tactical features

```text
O O .
O . X
X . .
```

Chooses bottom-middle (cell 8). Best outcome: 1; chosen outcome: -1.

### Move-scoring tree: basic tactics

```text
O O X
. . O
. . X
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: 0.

### Move-scoring tree: after-move threats

```text
O O .
. . O
. X X
```

Chooses top-right (cell 3). Best outcome: 1; chosen outcome: 0.

### Tree ensemble: squared-error objective

```text
O O .
. . O
. X X
```

Chooses top-right (cell 3). Best outcome: 1; chosen outcome: 0.

### Tree ensemble: ranking objective

```text
O O X
. . .
. . .
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: 0.

### board cells without masking

```text
O O .
O . X
X X O
```

Chooses middle-left (cell 4). Best outcome: -1; chosen outcome: None.

### board tactics without masking

```text
O O .
O . X
X . .
```

Chooses bottom-middle (cell 8). Best outcome: 1; chosen outcome: -1.
