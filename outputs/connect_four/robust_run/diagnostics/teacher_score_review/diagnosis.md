# Saved teacher diagnosis

Saved inference weights and validation states only; no optimizer, retraining, final test inspection, or weight modification.

Archived artifact hashes are checked independently of the new diagnostic source. CPU inference is the default; near-tie choices may differ slightly from the original MPS run.

## Teacher 42

- Missed wins: 198/274
- Unsafe moves: 268/573
- Near-tied missed wins (score gap <= 0.00001): 0
- Immediate-winning transition failures: 0/328
- Legal score range: -3.532386 to 2.133417
- Chosen-column counts, left to right: [167, 408, 412, 122, 266, 426, 124]

```text
O O X O O . .
X X O X X . X
O O X X O . O
X X X O O O X
O O O X X X O
X X O O X X O
```

Chooses column 6; winning columns []; safe columns [7].

| Column | Network score |
|---|---:|
| 1 | -0.917859 |
| 2 | -0.883784 |
| 3 | -0.866780 |
| 4 | -1.121557 |
| 5 | -0.937261 |
| 6 | -0.943171 |
| 7 | -0.975023 |

```text
O . . X X . .
O . . O O . .
X . . X X . .
O . X O X . .
O . X X O X .
O X O X O O O
```

Chooses column 2; winning columns []; safe columns [3].

| Column | Network score |
|---|---:|
| 1 | 0.515967 |
| 2 | 0.307580 |
| 3 | 0.043284 |
| 4 | -0.098131 |
| 5 | 0.043073 |
| 6 | -0.192990 |
| 7 | -0.110855 |

```text
O . X X O . .
O . O O O . .
O . O O O . .
X . X X X . X
X . X O O . X
X X O O X X O
```

Chooses column 2; winning columns []; safe columns [6, 7].

| Column | Network score |
|---|---:|
| 1 | -0.632566 |
| 2 | -0.614025 |
| 3 | -0.595363 |
| 4 | -0.682900 |
| 5 | -0.623702 |
| 6 | -0.625805 |
| 7 | -0.663755 |

```text
O . X X . . .
O . X O . . .
X . O X . . .
O . X X . . X
O . X O O X O
O . O X O X O
```

Chooses column 2; winning columns [5]; safe columns [2, 5, 6, 7].

| Column | Network score |
|---|---:|
| 1 | 1.092391 |
| 2 | 0.996867 |
| 3 | 0.098674 |
| 4 | -0.264831 |
| 5 | 0.348792 |
| 6 | 0.169277 |
| 7 | 0.456063 |

```text
O . X X X . .
O . O O O . .
X . X X X . .
O . X O X O .
O . X X O X .
O X O X O O O
```

Chooses column 2; winning columns [6]; safe columns [2, 6, 7].

| Column | Network score |
|---|---:|
| 1 | 1.603362 |
| 2 | 1.133824 |
| 3 | 0.644645 |
| 4 | 1.359462 |
| 5 | 1.061194 |
| 6 | 1.117614 |
| 7 | 0.940593 |

## Teacher 7

- Missed wins: 197/274
- Unsafe moves: 269/573
- Near-tied missed wins (score gap <= 0.00001): 0
- Immediate-winning transition failures: 0/328
- Legal score range: -5.408556 to 4.988378
- Chosen-column counts, left to right: [281, 206, 279, 154, 483, 311, 211]

```text
O O X O O . .
X X O X X . X
O O X X O . O
X X X O O O X
O O O X X X O
X X O O X X O
```

Chooses column 6; winning columns []; safe columns [7].

| Column | Network score |
|---|---:|
| 1 | -0.433201 |
| 2 | -0.354413 |
| 3 | -0.226387 |
| 4 | -0.400251 |
| 5 | -0.371124 |
| 6 | -0.256358 |
| 7 | -0.414717 |

```text
O . O O . . .
X X O O . . .
O X O X . O X
O X X X . X X
X O O O . X O
O O X X . O X
```

Chooses column 5; winning columns [2]; safe columns [2].

| Column | Network score |
|---|---:|
| 1 | 0.214568 |
| 2 | 0.213810 |
| 3 | 0.259724 |
| 4 | 0.459429 |
| 5 | 0.541890 |
| 6 | 0.091584 |
| 7 | 0.291607 |

```text
O . . X X . .
O . . O O . .
X . . X X . .
O . X O X . .
O . X X O X .
O X O X O O O
```

Chooses column 6; winning columns []; safe columns [3].

| Column | Network score |
|---|---:|
| 1 | 1.056379 |
| 2 | 1.036130 |
| 3 | 0.862802 |
| 4 | 1.250900 |
| 5 | 0.990670 |
| 6 | 1.082646 |
| 7 | 1.033794 |

```text
. O O X X O .
. X O X O O X
. O O O X X O
. X X O X O O
X X X O O X X
O O O X X X O
```

Chooses column 1; winning columns []; safe columns [7].

| Column | Network score |
|---|---:|
| 1 | -0.509248 |
| 2 | -0.469718 |
| 3 | 0.244778 |
| 4 | -0.339178 |
| 5 | -1.801060 |
| 6 | -0.179737 |
| 7 | -0.964414 |

```text
. O X O O . .
. X O X X . X
O O X X O . O
X X X O O O X
O O O X X X O
X X O O X X O
```

Chooses column 6; winning columns []; safe columns [1, 7].

| Column | Network score |
|---|---:|
| 1 | 0.518318 |
| 2 | 0.697168 |
| 3 | 0.893496 |
| 4 | 0.390622 |
| 5 | 0.396271 |
| 6 | 1.172505 |
| 7 | 0.424107 |

## Teacher 123

- Missed wins: 191/274
- Unsafe moves: 271/573
- Near-tied missed wins (score gap <= 0.00001): 0
- Immediate-winning transition failures: 0/328
- Legal score range: -3.406654 to 2.590839
- Chosen-column counts, left to right: [151, 264, 370, 169, 394, 262, 315]

```text
O . . X X . .
O . . O O . .
X . . X X . .
O . X O X . .
O . X X O X .
O X O X O O O
```

Chooses column 7; winning columns []; safe columns [3].

| Column | Network score |
|---|---:|
| 1 | 1.072722 |
| 2 | 0.717578 |
| 3 | 0.917081 |
| 4 | 0.829178 |
| 5 | 1.077961 |
| 6 | 1.068952 |
| 7 | 1.405638 |

```text
O . X X . . .
O . X O . . .
X . O X . . .
O . X X . . X
O . X O O X O
O . O X O X O
```

Chooses column 6; winning columns [5]; safe columns [2, 5, 6, 7].

| Column | Network score |
|---|---:|
| 1 | 0.207416 |
| 2 | 0.212953 |
| 3 | 0.417010 |
| 4 | 0.274071 |
| 5 | 0.205395 |
| 6 | 0.304043 |
| 7 | 0.158201 |

```text
. O O X X O .
. X O X O O X
. O O O X X O
. X X O X O O
X X X O O X X
O O O X X X O
```

Chooses column 1; winning columns []; safe columns [7].

| Column | Network score |
|---|---:|
| 1 | -0.119201 |
| 2 | -0.129175 |
| 3 | -0.060725 |
| 4 | -0.018708 |
| 5 | -0.037560 |
| 6 | -0.078326 |
| 7 | -0.168979 |

```text
. O . O . . .
. X . X . . .
. X . O . . .
. X . X . . .
O O . O . . .
X O . X . . .
```

Chooses column 3; winning columns []; safe columns [1, 5, 6, 7].

| Column | Network score |
|---|---:|
| 1 | -0.669896 |
| 2 | -0.585838 |
| 3 | -0.509808 |
| 4 | -0.489319 |
| 5 | -0.642534 |
| 6 | -0.824097 |
| 7 | -0.622148 |

```text
. O X O . . .
. O O X . . .
. X O O . X .
. O O X . O .
. X X O O X X
O X X X O O X
```

Chooses column 7; winning columns []; safe columns [5].

| Column | Network score |
|---|---:|
| 1 | -0.381998 |
| 2 | -0.482631 |
| 3 | -0.289628 |
| 4 | -0.372194 |
| 5 | -0.346695 |
| 6 | -0.297181 |
| 7 | -0.272147 |

## Interpretation limits

Immediate terminal winning moves have a direct reward target of +1. Larger competing scores or low winning scores can indicate value calibration/ranking problems, but these observations alone do not establish their training cause. A near tie is different from a large score gap. A winning-transition failure indicates a rule/reward issue that must be fixed before another training run. Zero failures checks these transitions only, not the entire training algorithm.
