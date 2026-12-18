# Games against perfect play

X denotes the learner, O the rival. Cells use numbers 1-9.

## neural_teacher plays first: reward +0

Decision 1

```text
. . .
. . .
. . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

Decision 2

```text
. . .
. O .
. . X
```

Choose top-middle (cell 2); outcome 0, best 0.

Decision 3

```text
O X .
. O .
. . X
```

Choose top-right (cell 3); outcome 0, best 0.

Decision 4

```text
O X X
. O O
. . X
```

Choose middle-left (cell 4); outcome 0, best 0.

Decision 5

```text
O X X
X O O
O . X
```

Choose bottom-middle (cell 8); outcome 0, best 0.

## neural_teacher plays second: reward +0

Decision 1

```text
O . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

## Board tree: cell values plays first: reward +0

Decision 1

```text
. . .
. . .
. . .
```

Choose top-left (cell 1); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | 0.500000 |
| top-middle (cell 2) | 0.000000 |
| top-right (cell 3) | 0.000000 |
| middle-left (cell 4) | 0.000000 |
| center (cell 5) | 0.000000 |
| middle-right (cell 6) | 0.000000 |
| bottom-left (cell 7) | 0.000000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.500000 |

Decision 2

```text
X . .
. O .
. . .
```

Choose bottom-left (cell 7); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.000000 |
| top-right (cell 3) | 0.000000 |
| middle-left (cell 4) | 0.000000 |
| middle-right (cell 6) | 0.000000 |
| bottom-left (cell 7) | 1.000000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 3

```text
X . .
O O .
X . .
```

Choose middle-right (cell 6); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.000000 |
| top-right (cell 3) | 0.000000 |
| middle-right (cell 6) | 1.000000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 4

```text
X O .
O O X
X . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.000000 |
| bottom-middle (cell 8) | 1.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 5

```text
X O .
O O X
X X O
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 1.000000 |

## Board tree: cell values plays second: reward -1

Decision 1

```text
O . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.000000 |
| top-right (cell 3) | 0.000000 |
| middle-left (cell 4) | 0.000000 |
| center (cell 5) | 1.000000 |
| middle-right (cell 6) | 0.000000 |
| bottom-left (cell 7) | 0.000000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 1.000000 |
| middle-left (cell 4) | 0.000000 |
| middle-right (cell 6) | 0.000000 |
| bottom-left (cell 7) | 0.000000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-right (cell 6); outcome -1, best 0.

**This move changes a nonlosing position into a forced loss.**

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.000000 |
| middle-right (cell 6) | 1.000000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

## Board tree: tactical features plays first: reward +0

Decision 1

```text
. . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | 0.117857 |
| top-middle (cell 2) | 0.092857 |
| top-right (cell 3) | 0.098214 |
| middle-left (cell 4) | 0.083929 |
| center (cell 5) | 0.308929 |
| middle-right (cell 6) | 0.058929 |
| bottom-left (cell 7) | 0.075000 |
| bottom-middle (cell 8) | 0.071429 |
| bottom-right (cell 9) | 0.092857 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.092857 |
| top-right (cell 3) | 0.098214 |
| middle-left (cell 4) | 0.083929 |
| middle-right (cell 6) | 0.058929 |
| bottom-left (cell 7) | 0.075000 |
| bottom-middle (cell 8) | 0.071429 |
| bottom-right (cell 9) | 0.092857 |

Decision 3

```text
O . X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.041667 |
| middle-left (cell 4) | 0.916667 |
| middle-right (cell 6) | 0.000000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 4

```text
O . X
X X O
O . .
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.092857 |
| bottom-middle (cell 8) | 0.071429 |
| bottom-right (cell 9) | 0.092857 |

Decision 5

```text
O X X
X X O
O O .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-right (cell 9) | 0.909091 |

## Board tree: tactical features plays second: reward +0

Decision 1

```text
O . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.092857 |
| top-right (cell 3) | 0.098214 |
| middle-left (cell 4) | 0.083929 |
| center (cell 5) | 0.308929 |
| middle-right (cell 6) | 0.058929 |
| bottom-left (cell 7) | 0.075000 |
| bottom-middle (cell 8) | 0.071429 |
| bottom-right (cell 9) | 0.092857 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.785714 |
| middle-left (cell 4) | 0.000000 |
| middle-right (cell 6) | 0.023810 |
| bottom-left (cell 7) | 0.047619 |
| bottom-middle (cell 8) | 0.071429 |
| bottom-right (cell 9) | 0.023810 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.916667 |
| middle-right (cell 6) | 0.000000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.071429 |
| bottom-right (cell 9) | 0.092857 |

## Move-scoring tree: basic tactics plays first: reward +0

Decision 1

```text
. . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | 0.182464 |
| top-middle (cell 2) | 0.123773 |
| top-right (cell 3) | 0.182464 |
| middle-left (cell 4) | 0.123773 |
| center (cell 5) | 0.307690 |
| middle-right (cell 6) | 0.123773 |
| bottom-left (cell 7) | 0.182464 |
| bottom-middle (cell 8) | 0.123773 |
| bottom-right (cell 9) | 0.182464 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.123773 |
| top-right (cell 3) | 0.182464 |
| middle-left (cell 4) | 0.123773 |
| middle-right (cell 6) | 0.123773 |
| bottom-left (cell 7) | 0.182464 |
| bottom-middle (cell 8) | 0.123773 |
| bottom-right (cell 9) | 0.182464 |

Decision 3

```text
O . X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.123773 |
| middle-left (cell 4) | 0.440533 |
| middle-right (cell 6) | 0.123773 |
| bottom-middle (cell 8) | 0.044265 |
| bottom-right (cell 9) | 0.058864 |

Decision 4

```text
O . X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.123773 |
| bottom-middle (cell 8) | 0.123773 |
| bottom-right (cell 9) | 0.182464 |

Decision 5

```text
O O X
X X O
O . X
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.123773 |

## Move-scoring tree: basic tactics plays second: reward +0

Decision 1

```text
O . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.123773 |
| top-right (cell 3) | 0.182464 |
| middle-left (cell 4) | 0.123773 |
| center (cell 5) | 0.307690 |
| middle-right (cell 6) | 0.123773 |
| bottom-left (cell 7) | 0.182464 |
| bottom-middle (cell 8) | 0.123773 |
| bottom-right (cell 9) | 0.182464 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.512126 |
| middle-left (cell 4) | 0.044265 |
| middle-right (cell 6) | 0.123773 |
| bottom-left (cell 7) | 0.058864 |
| bottom-middle (cell 8) | 0.123773 |
| bottom-right (cell 9) | 0.182464 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.440533 |
| middle-right (cell 6) | 0.123773 |
| bottom-middle (cell 8) | 0.044265 |
| bottom-right (cell 9) | 0.058864 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.123773 |
| bottom-right (cell 9) | 0.182464 |

## Move-scoring tree: after-move threats plays first: reward -1

Decision 1

```text
. . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | 0.223048 |
| top-middle (cell 2) | 0.223048 |
| top-right (cell 3) | 0.223048 |
| middle-left (cell 4) | 0.223048 |
| center (cell 5) | 0.614020 |
| middle-right (cell 6) | 0.223048 |
| bottom-left (cell 7) | 0.223048 |
| bottom-middle (cell 8) | 0.223048 |
| bottom-right (cell 9) | 0.223048 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.223048 |
| top-right (cell 3) | 0.223048 |
| middle-left (cell 4) | 0.223048 |
| middle-right (cell 6) | 0.223048 |
| bottom-left (cell 7) | 0.223048 |
| bottom-middle (cell 8) | 0.223048 |
| bottom-right (cell 9) | 0.223048 |

Decision 3

```text
O X .
. X .
. O .
```

Choose top-right (cell 3); outcome -1, best 0.

**This move changes a nonlosing position into a forced loss.**

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.223048 |
| middle-left (cell 4) | 0.223048 |
| middle-right (cell 6) | 0.223048 |
| bottom-left (cell 7) | 0.105782 |
| bottom-right (cell 9) | 0.223048 |

Decision 4

```text
O X X
. X .
O O .
```

Choose middle-left (cell 4); outcome -1, best -1.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.256579 |
| middle-right (cell 6) | 0.046408 |
| bottom-right (cell 9) | 0.256579 |

## Move-scoring tree: after-move threats plays second: reward +0

Decision 1

```text
O . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.223048 |
| top-right (cell 3) | 0.223048 |
| middle-left (cell 4) | 0.223048 |
| center (cell 5) | 0.614020 |
| middle-right (cell 6) | 0.223048 |
| bottom-left (cell 7) | 0.223048 |
| bottom-middle (cell 8) | 0.223048 |
| bottom-right (cell 9) | 0.223048 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.622340 |
| middle-left (cell 4) | 0.046408 |
| middle-right (cell 6) | 0.046408 |
| bottom-left (cell 7) | 0.046408 |
| bottom-middle (cell 8) | 0.029721 |
| bottom-right (cell 9) | 0.029721 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.339391 |
| middle-right (cell 6) | 0.046408 |
| bottom-middle (cell 8) | 0.029721 |
| bottom-right (cell 9) | 0.046408 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.223048 |
| bottom-right (cell 9) | 0.223048 |

## Tree ensemble: squared-error objective plays first: reward +0

Decision 1

```text
. . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | 0.196249 |
| top-middle (cell 2) | 0.158936 |
| top-right (cell 3) | 0.196249 |
| middle-left (cell 4) | 0.158936 |
| center (cell 5) | 0.325331 |
| middle-right (cell 6) | 0.158936 |
| bottom-left (cell 7) | 0.196249 |
| bottom-middle (cell 8) | 0.158936 |
| bottom-right (cell 9) | 0.196249 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.158936 |
| top-right (cell 3) | 0.196249 |
| middle-left (cell 4) | 0.158936 |
| middle-right (cell 6) | 0.158936 |
| bottom-left (cell 7) | 0.196249 |
| bottom-middle (cell 8) | 0.158936 |
| bottom-right (cell 9) | 0.196249 |

Decision 3

```text
O . X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.025886 |
| middle-left (cell 4) | 0.517724 |
| middle-right (cell 6) | 0.023884 |
| bottom-middle (cell 8) | 0.029152 |
| bottom-right (cell 9) | 0.053422 |

Decision 4

```text
O . X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.158936 |
| bottom-middle (cell 8) | 0.158936 |
| bottom-right (cell 9) | 0.196249 |

Decision 5

```text
O O X
X X O
O . X
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.158936 |

## Tree ensemble: squared-error objective plays second: reward +0

Decision 1

```text
O . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.158936 |
| top-right (cell 3) | 0.196249 |
| middle-left (cell 4) | 0.158936 |
| center (cell 5) | 0.325331 |
| middle-right (cell 6) | 0.158936 |
| bottom-left (cell 7) | 0.196249 |
| bottom-middle (cell 8) | 0.158936 |
| bottom-right (cell 9) | 0.196249 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.555037 |
| middle-left (cell 4) | 0.029152 |
| middle-right (cell 6) | 0.025886 |
| bottom-left (cell 7) | 0.053422 |
| bottom-middle (cell 8) | 0.025886 |
| bottom-right (cell 9) | 0.063198 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.517724 |
| middle-right (cell 6) | 0.023884 |
| bottom-middle (cell 8) | 0.015641 |
| bottom-right (cell 9) | 0.053422 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.158936 |
| bottom-right (cell 9) | 0.196249 |

## Tree ensemble: ranking objective plays first: reward -1

Decision 1

```text
. . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | -0.689101 |
| top-middle (cell 2) | -0.689101 |
| top-right (cell 3) | -0.689101 |
| middle-left (cell 4) | -0.689101 |
| center (cell 5) | -0.484144 |
| middle-right (cell 6) | -0.689101 |
| bottom-left (cell 7) | -0.689101 |
| bottom-middle (cell 8) | -0.689101 |
| bottom-right (cell 9) | -0.689101 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | -0.379897 |
| top-right (cell 3) | -0.379897 |
| middle-left (cell 4) | -0.379897 |
| middle-right (cell 6) | -0.379897 |
| bottom-left (cell 7) | -0.379897 |
| bottom-middle (cell 8) | -0.379897 |
| bottom-right (cell 9) | -0.689101 |

Decision 3

```text
O X .
. X .
. O .
```

Choose top-right (cell 3); outcome -1, best 0.

**This move changes a nonlosing position into a forced loss.**

| Legal move | Score |
|---|---:|
| top-right (cell 3) | -0.379897 |
| middle-left (cell 4) | -0.379897 |
| middle-right (cell 6) | -0.379897 |
| bottom-left (cell 7) | -0.379897 |
| bottom-right (cell 9) | -0.689101 |

Decision 4

```text
O X X
. X .
O O .
```

Choose bottom-right (cell 9); outcome -1, best -1.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.021098 |
| middle-right (cell 6) | -0.708875 |
| bottom-right (cell 9) | 0.062337 |

## Tree ensemble: ranking objective plays second: reward +0

Decision 1

```text
O . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | -0.689101 |
| top-right (cell 3) | -0.689101 |
| middle-left (cell 4) | -0.689101 |
| center (cell 5) | -0.484144 |
| middle-right (cell 6) | -0.689101 |
| bottom-left (cell 7) | -0.689101 |
| bottom-middle (cell 8) | -0.689101 |
| bottom-right (cell 9) | -0.689101 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.824293 |
| middle-left (cell 4) | -0.759649 |
| middle-right (cell 6) | -0.759649 |
| bottom-left (cell 7) | -0.759649 |
| bottom-middle (cell 8) | -1.039458 |
| bottom-right (cell 9) | -1.039458 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.783054 |
| middle-right (cell 6) | -0.708875 |
| bottom-middle (cell 8) | -1.039458 |
| bottom-right (cell 9) | -0.759649 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | -0.689101 |
| bottom-right (cell 9) | -0.689101 |
