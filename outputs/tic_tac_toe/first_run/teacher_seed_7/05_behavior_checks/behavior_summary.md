# Exhaustive behavior checks: teacher seed 7

Checked all 4,520 reachable decision boards. Counts below mean violations / eligible boards.
These diagnostics include test states; they are not fresh held-out evaluation.

| Player | Illegal moves | Missed immediate wins | Avoidable immediate losses | Worse eventual outcomes |
|---|---:|---:|---:|---:|
| perfect reference | 0/4520 | 392/2358 | 85/2440 | 0/4520 |
| neural teacher | 0/4520 | 369/2358 | 262/2440 | 398/4520 |
| neural without masking | 2602/4520 | 1393/2358 | 1375/2440 | 2799/4520 |
| Board tree: cell values | 0/4520 | 453/2358 | 420/2440 | 600/4520 |
| Board tree: tactical features | 0/4520 | 406/2358 | 108/2440 | 388/4520 |
| Move-scoring tree: basic tactics | 0/4520 | 32/2358 | 0/2440 | 269/4520 |
| Move-scoring tree: after-move threats | 0/4520 | 0/2358 | 0/2440 | 220/4520 |
| Tree ensemble: squared-error objective | 0/4520 | 32/2358 | 0/2440 | 215/4520 |
| Tree ensemble: ranking objective | 0/4520 | 0/2358 | 0/2440 | 247/4520 |
| board cells without masking | 164/4520 | 498/2358 | 457/2440 | 727/4520 |
| board tactics without masking | 294/4520 | 429/2358 | 116/2440 | 617/4520 |

Legality of filtered programs is enforced by construction. Minimax may skip an immediate win for another forced win, or allow immediate defeat when every move eventually loses. The four properties therefore measure different preferences. This is exhaustive finite-state checking of implemented rules, not a symbolic proof.

## Counterexamples

### neural teacher

```text
O O .
O . .
X . X
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: -1.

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
O . .
X . X
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: -1.

### Board tree: tactical features

```text
O O .
O . .
X . X
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: -1.

### Move-scoring tree: basic tactics

```text
O O X
. . .
. . .
```

Chooses bottom-left (cell 7). Best outcome: 1; chosen outcome: -1.

### Move-scoring tree: after-move threats

```text
O O X
. . O
. . X
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: 0.

### Tree ensemble: squared-error objective

```text
O O X
. . O
. . X
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: 0.

### Tree ensemble: ranking objective

```text
O O X
. . O
. . X
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: 0.

### board cells without masking

```text
O O .
O . .
X . X
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: -1.

### board tactics without masking

```text
O O .
O . .
X . X
```

Chooses center (cell 5). Best outcome: 1; chosen outcome: -1.
