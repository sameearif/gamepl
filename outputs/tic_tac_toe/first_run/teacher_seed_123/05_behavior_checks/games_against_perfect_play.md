# Games against perfect play

X denotes the learner, O the rival. Cells use numbers 1-9.

## neural_teacher plays first: reward +0

Decision 1

```text
. . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

Decision 2

```text
O . .
. X .
. . .
```

Choose middle-left (cell 4); outcome 0, best 0.

Decision 3

```text
O . .
X X O
. . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

Decision 4

```text
O O .
X X O
. . X
```

Choose top-right (cell 3); outcome 0, best 0.

Decision 5

```text
O O X
X X O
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

Choose bottom-right (cell 9); outcome 0, best 0.

## Board tree: cell values plays first: reward +0

Decision 1

```text
. . .
. . .
. . .
```

Choose center (cell 5); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | 0.000000 |
| top-middle (cell 2) | 0.000000 |
| top-right (cell 3) | 0.200000 |
| middle-left (cell 4) | 0.000000 |
| center (cell 5) | 0.600000 |
| middle-right (cell 6) | 0.000000 |
| bottom-left (cell 7) | 0.200000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 2

```text
O . .
. X .
. . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.000000 |
| top-right (cell 3) | 0.125000 |
| middle-left (cell 4) | 0.625000 |
| middle-right (cell 6) | 0.000000 |
| bottom-left (cell 7) | 0.250000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 3

```text
O . .
X X O
. . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.000000 |
| top-right (cell 3) | 0.000000 |
| bottom-left (cell 7) | 0.000000 |
| bottom-middle (cell 8) | 1.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 4

```text
O O .
X X O
. X .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.750000 |
| bottom-left (cell 7) | 0.250000 |
| bottom-right (cell 9) | 0.000000 |

Decision 5

```text
O O X
X X O
O X .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-right (cell 9) | 1.000000 |

## Board tree: cell values plays second: reward +0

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
| middle-left (cell 4) | 0.214286 |
| center (cell 5) | 0.500000 |
| middle-right (cell 6) | 0.142857 |
| bottom-left (cell 7) | 0.071429 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.071429 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.500000 |
| middle-left (cell 4) | 0.333333 |
| middle-right (cell 6) | 0.166667 |
| bottom-left (cell 7) | 0.000000 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.000000 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 1.000000 |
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
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 1.000000 |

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
| top-left (cell 1) | 0.117117 |
| top-middle (cell 2) | 0.074324 |
| top-right (cell 3) | 0.087838 |
| middle-left (cell 4) | 0.177928 |
| center (cell 5) | 0.186937 |
| middle-right (cell 6) | 0.051802 |
| bottom-left (cell 7) | 0.096847 |
| bottom-middle (cell 8) | 0.121622 |
| bottom-right (cell 9) | 0.085586 |

Decision 2

```text
O . .
. X .
. . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.074324 |
| top-right (cell 3) | 0.087838 |
| middle-left (cell 4) | 0.177928 |
| middle-right (cell 6) | 0.051802 |
| bottom-left (cell 7) | 0.096847 |
| bottom-middle (cell 8) | 0.121622 |
| bottom-right (cell 9) | 0.085586 |

Decision 3

```text
O . .
X X O
. . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.074324 |
| top-right (cell 3) | 0.087838 |
| bottom-left (cell 7) | 0.096847 |
| bottom-middle (cell 8) | 0.121622 |
| bottom-right (cell 9) | 0.085586 |

Decision 4

```text
O O .
X X O
. X .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.730769 |
| bottom-left (cell 7) | 0.115385 |
| bottom-right (cell 9) | 0.038462 |

Decision 5

```text
O O X
X X O
O X .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-right (cell 9) | 0.085586 |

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
| top-middle (cell 2) | 0.074324 |
| top-right (cell 3) | 0.087838 |
| middle-left (cell 4) | 0.177928 |
| center (cell 5) | 0.186937 |
| middle-right (cell 6) | 0.051802 |
| bottom-left (cell 7) | 0.096847 |
| bottom-middle (cell 8) | 0.121622 |
| bottom-right (cell 9) | 0.085586 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.730769 |
| middle-left (cell 4) | 0.000000 |
| middle-right (cell 6) | 0.000000 |
| bottom-left (cell 7) | 0.115385 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.038462 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.177928 |
| middle-right (cell 6) | 0.051802 |
| bottom-middle (cell 8) | 0.121622 |
| bottom-right (cell 9) | 0.085586 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.121622 |
| bottom-right (cell 9) | 0.085586 |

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
| top-left (cell 1) | 0.182395 |
| top-middle (cell 2) | 0.123818 |
| top-right (cell 3) | 0.182395 |
| middle-left (cell 4) | 0.123818 |
| center (cell 5) | 0.346709 |
| middle-right (cell 6) | 0.123818 |
| bottom-left (cell 7) | 0.182395 |
| bottom-middle (cell 8) | 0.123818 |
| bottom-right (cell 9) | 0.182395 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.123818 |
| top-right (cell 3) | 0.182395 |
| middle-left (cell 4) | 0.123818 |
| middle-right (cell 6) | 0.123818 |
| bottom-left (cell 7) | 0.182395 |
| bottom-middle (cell 8) | 0.123818 |
| bottom-right (cell 9) | 0.182395 |

Decision 3

```text
O . X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.123818 |
| middle-left (cell 4) | 0.362106 |
| middle-right (cell 6) | 0.123818 |
| bottom-middle (cell 8) | 0.036937 |
| bottom-right (cell 9) | 0.076142 |

Decision 4

```text
O . X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.123818 |
| bottom-middle (cell 8) | 0.123818 |
| bottom-right (cell 9) | 0.182395 |

Decision 5

```text
O O X
X X O
O . X
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.123818 |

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
| top-middle (cell 2) | 0.123818 |
| top-right (cell 3) | 0.182395 |
| middle-left (cell 4) | 0.123818 |
| center (cell 5) | 0.346709 |
| middle-right (cell 6) | 0.123818 |
| bottom-left (cell 7) | 0.182395 |
| bottom-middle (cell 8) | 0.123818 |
| bottom-right (cell 9) | 0.182395 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.495135 |
| middle-left (cell 4) | 0.036937 |
| middle-right (cell 6) | 0.123818 |
| bottom-left (cell 7) | 0.076142 |
| bottom-middle (cell 8) | 0.123818 |
| bottom-right (cell 9) | 0.182395 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.362106 |
| middle-right (cell 6) | 0.123818 |
| bottom-middle (cell 8) | 0.036937 |
| bottom-right (cell 9) | 0.076142 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.123818 |
| bottom-right (cell 9) | 0.182395 |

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
| top-left (cell 1) | 0.217024 |
| top-middle (cell 2) | 0.217024 |
| top-right (cell 3) | 0.217024 |
| middle-left (cell 4) | 0.217024 |
| center (cell 5) | 0.684122 |
| middle-right (cell 6) | 0.217024 |
| bottom-left (cell 7) | 0.217024 |
| bottom-middle (cell 8) | 0.217024 |
| bottom-right (cell 9) | 0.217024 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.217024 |
| top-right (cell 3) | 0.217024 |
| middle-left (cell 4) | 0.217024 |
| middle-right (cell 6) | 0.217024 |
| bottom-left (cell 7) | 0.217024 |
| bottom-middle (cell 8) | 0.217024 |
| bottom-right (cell 9) | 0.217024 |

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
| top-right (cell 3) | 0.217024 |
| middle-left (cell 4) | 0.217024 |
| middle-right (cell 6) | 0.217024 |
| bottom-left (cell 7) | 0.065816 |
| bottom-right (cell 9) | 0.217024 |

Decision 4

```text
O X X
. X .
O O .
```

Choose bottom-right (cell 9); outcome -1, best -1.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.213217 |
| middle-right (cell 6) | 0.046317 |
| bottom-right (cell 9) | 0.297566 |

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
| top-middle (cell 2) | 0.217024 |
| top-right (cell 3) | 0.217024 |
| middle-left (cell 4) | 0.217024 |
| center (cell 5) | 0.684122 |
| middle-right (cell 6) | 0.217024 |
| bottom-left (cell 7) | 0.217024 |
| bottom-middle (cell 8) | 0.217024 |
| bottom-right (cell 9) | 0.217024 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.594551 |
| middle-left (cell 4) | 0.046317 |
| middle-right (cell 6) | 0.046317 |
| bottom-left (cell 7) | 0.086256 |
| bottom-middle (cell 8) | 0.025832 |
| bottom-right (cell 9) | 0.086256 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.230347 |
| middle-right (cell 6) | 0.046317 |
| bottom-middle (cell 8) | 0.025832 |
| bottom-right (cell 9) | 0.086256 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.217024 |
| bottom-right (cell 9) | 0.217024 |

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
| top-left (cell 1) | 0.202441 |
| top-middle (cell 2) | 0.150786 |
| top-right (cell 3) | 0.202441 |
| middle-left (cell 4) | 0.150786 |
| center (cell 5) | 0.345396 |
| middle-right (cell 6) | 0.150786 |
| bottom-left (cell 7) | 0.202441 |
| bottom-middle (cell 8) | 0.150786 |
| bottom-right (cell 9) | 0.202441 |

Decision 2

```text
O . .
. X .
. . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.138080 |
| top-right (cell 3) | 0.189735 |
| middle-left (cell 4) | 0.138080 |
| middle-right (cell 6) | 0.138080 |
| bottom-left (cell 7) | 0.189735 |
| bottom-middle (cell 8) | 0.138080 |
| bottom-right (cell 9) | 0.202441 |

Decision 3

```text
O . O
. X .
. . X
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.397013 |
| middle-left (cell 4) | 0.047080 |
| middle-right (cell 6) | 0.041249 |
| bottom-left (cell 7) | 0.066345 |
| bottom-middle (cell 8) | 0.029100 |

Decision 4

```text
O X O
. X .
. O X
```

Choose bottom-left (cell 7); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.138080 |
| middle-right (cell 6) | 0.138080 |
| bottom-left (cell 7) | 0.202441 |

Decision 5

```text
O X O
O X .
X O X
```

Choose middle-right (cell 6); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-right (cell 6) | 0.150786 |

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
| top-middle (cell 2) | 0.150786 |
| top-right (cell 3) | 0.202441 |
| middle-left (cell 4) | 0.150786 |
| center (cell 5) | 0.345396 |
| middle-right (cell 6) | 0.150786 |
| bottom-left (cell 7) | 0.202441 |
| bottom-middle (cell 8) | 0.150786 |
| bottom-right (cell 9) | 0.202441 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.557073 |
| middle-left (cell 4) | 0.047080 |
| middle-right (cell 6) | 0.041249 |
| bottom-left (cell 7) | 0.066345 |
| bottom-middle (cell 8) | 0.024760 |
| bottom-right (cell 9) | 0.044025 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.397013 |
| middle-right (cell 6) | 0.029100 |
| bottom-middle (cell 8) | 0.016946 |
| bottom-right (cell 9) | 0.066345 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.150786 |
| bottom-right (cell 9) | 0.202441 |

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
| top-left (cell 1) | -0.647615 |
| top-middle (cell 2) | -0.647615 |
| top-right (cell 3) | -0.647615 |
| middle-left (cell 4) | -0.647615 |
| center (cell 5) | -0.129123 |
| middle-right (cell 6) | -0.647615 |
| bottom-left (cell 7) | -0.647615 |
| bottom-middle (cell 8) | -0.647615 |
| bottom-right (cell 9) | -0.647615 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | -0.364143 |
| top-right (cell 3) | -0.364143 |
| middle-left (cell 4) | -0.364143 |
| middle-right (cell 6) | -0.364143 |
| bottom-left (cell 7) | -0.364143 |
| bottom-middle (cell 8) | -0.364143 |
| bottom-right (cell 9) | -0.647615 |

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
| top-right (cell 3) | -0.364143 |
| middle-left (cell 4) | -0.364143 |
| middle-right (cell 6) | -0.364143 |
| bottom-left (cell 7) | -0.364143 |
| bottom-right (cell 9) | -0.647615 |

Decision 4

```text
O X X
. X .
O O .
```

Choose bottom-right (cell 9); outcome -1, best -1.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | -0.080596 |
| middle-right (cell 6) | -0.695006 |
| bottom-right (cell 9) | 0.221042 |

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
| top-middle (cell 2) | -0.647615 |
| top-right (cell 3) | -0.647615 |
| middle-left (cell 4) | -0.647615 |
| center (cell 5) | -0.129123 |
| middle-right (cell 6) | -0.647615 |
| bottom-left (cell 7) | -0.647615 |
| bottom-middle (cell 8) | -0.647615 |
| bottom-right (cell 9) | -0.647615 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.578978 |
| middle-left (cell 4) | -0.754646 |
| middle-right (cell 6) | -0.754646 |
| bottom-left (cell 7) | -0.754646 |
| bottom-middle (cell 8) | -1.015004 |
| bottom-right (cell 9) | -1.015004 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.230366 |
| middle-right (cell 6) | -0.695006 |
| bottom-middle (cell 8) | -1.015004 |
| bottom-right (cell 9) | -0.754646 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | -0.647615 |
| bottom-right (cell 9) | -0.647615 |
