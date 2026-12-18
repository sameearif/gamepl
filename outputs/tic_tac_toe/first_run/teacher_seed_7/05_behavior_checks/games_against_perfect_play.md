# Games against perfect play

X denotes the learner, O the rival. Cells use numbers 1-9.

## neural_teacher plays first: reward +0

Decision 1

```text
. . .
. . .
. . .
```

Choose middle-right (cell 6); outcome 0, best 0.

Decision 2

```text
. . O
. . X
. . .
```

Choose center (cell 5); outcome 0, best 0.

Decision 3

```text
. . O
O X X
. . .
```

Choose top-middle (cell 2); outcome 0, best 0.

Decision 4

```text
. X O
O X X
. O .
```

Choose bottom-left (cell 7); outcome 0, best 0.

Decision 5

```text
O X O
O X X
X O .
```

Choose bottom-right (cell 9); outcome 0, best 0.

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

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | 0.048780 |
| top-middle (cell 2) | 0.024390 |
| top-right (cell 3) | 0.073171 |
| middle-left (cell 4) | 0.024390 |
| center (cell 5) | 0.243902 |
| middle-right (cell 6) | 0.024390 |
| bottom-left (cell 7) | 0.268293 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.292683 |

Decision 2

```text
. . .
. O .
. . X
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | 0.090909 |
| top-middle (cell 2) | 0.272727 |
| top-right (cell 3) | 0.000000 |
| middle-left (cell 4) | 0.227273 |
| middle-right (cell 6) | 0.227273 |
| bottom-left (cell 7) | 0.045455 |
| bottom-middle (cell 8) | 0.136364 |

Decision 3

```text
O X .
. O .
. . X
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.428571 |
| middle-left (cell 4) | 0.142857 |
| middle-right (cell 6) | 0.142857 |
| bottom-left (cell 7) | 0.142857 |
| bottom-middle (cell 8) | 0.000000 |

Decision 4

```text
O X X
. O O
. . X
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 1.000000 |
| bottom-left (cell 7) | 0.000000 |
| bottom-middle (cell 8) | 0.000000 |

Decision 5

```text
O X X
X O O
O . X
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 1.000000 |

## Board tree: cell values plays second: reward -1

Decision 1

```text
O . .
. . .
. . .
```

Choose bottom-right (cell 9); outcome -1, best 0.

**This move changes a nonlosing position into a forced loss.**

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.024390 |
| top-right (cell 3) | 0.073171 |
| middle-left (cell 4) | 0.024390 |
| center (cell 5) | 0.243902 |
| middle-right (cell 6) | 0.024390 |
| bottom-left (cell 7) | 0.268293 |
| bottom-middle (cell 8) | 0.000000 |
| bottom-right (cell 9) | 0.292683 |

Decision 2

```text
O . O
. . .
. . X
```

Choose bottom-left (cell 7); outcome -1, best -1.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.142857 |
| middle-left (cell 4) | 0.071429 |
| center (cell 5) | 0.142857 |
| middle-right (cell 6) | 0.000000 |
| bottom-left (cell 7) | 0.571429 |
| bottom-middle (cell 8) | 0.071429 |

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
| top-left (cell 1) | 0.091146 |
| top-middle (cell 2) | 0.078125 |
| top-right (cell 3) | 0.125000 |
| middle-left (cell 4) | 0.091146 |
| center (cell 5) | 0.182292 |
| middle-right (cell 6) | 0.117188 |
| bottom-left (cell 7) | 0.109375 |
| bottom-middle (cell 8) | 0.075521 |
| bottom-right (cell 9) | 0.130208 |

Decision 2

```text
O . .
. X .
. . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.078125 |
| top-right (cell 3) | 0.125000 |
| middle-left (cell 4) | 0.091146 |
| middle-right (cell 6) | 0.117188 |
| bottom-left (cell 7) | 0.109375 |
| bottom-middle (cell 8) | 0.075521 |
| bottom-right (cell 9) | 0.130208 |

Decision 3

```text
O . O
. X .
. . X
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.630137 |
| middle-left (cell 4) | 0.068493 |
| middle-right (cell 6) | 0.123288 |
| bottom-left (cell 7) | 0.054795 |
| bottom-middle (cell 8) | 0.027397 |

Decision 4

```text
O X O
. X .
. O X
```

Choose middle-right (cell 6); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.091146 |
| middle-right (cell 6) | 0.117188 |
| bottom-left (cell 7) | 0.109375 |

Decision 5

```text
O X O
O X X
. O X
```

Choose bottom-left (cell 7); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-left (cell 7) | 0.757895 |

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
| top-middle (cell 2) | 0.078125 |
| top-right (cell 3) | 0.125000 |
| middle-left (cell 4) | 0.091146 |
| center (cell 5) | 0.182292 |
| middle-right (cell 6) | 0.117188 |
| bottom-left (cell 7) | 0.109375 |
| bottom-middle (cell 8) | 0.075521 |
| bottom-right (cell 9) | 0.130208 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.950000 |
| middle-left (cell 4) | 0.025000 |
| middle-right (cell 6) | 0.000000 |
| bottom-left (cell 7) | 0.025000 |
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
| middle-left (cell 4) | 0.757576 |
| middle-right (cell 6) | 0.030303 |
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
| bottom-middle (cell 8) | 0.075521 |
| bottom-right (cell 9) | 0.130208 |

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
| top-left (cell 1) | 0.194391 |
| top-middle (cell 2) | 0.110945 |
| top-right (cell 3) | 0.194391 |
| middle-left (cell 4) | 0.110945 |
| center (cell 5) | 0.265753 |
| middle-right (cell 6) | 0.110945 |
| bottom-left (cell 7) | 0.194391 |
| bottom-middle (cell 8) | 0.110945 |
| bottom-right (cell 9) | 0.194391 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.110945 |
| top-right (cell 3) | 0.194391 |
| middle-left (cell 4) | 0.110945 |
| middle-right (cell 6) | 0.110945 |
| bottom-left (cell 7) | 0.194391 |
| bottom-middle (cell 8) | 0.110945 |
| bottom-right (cell 9) | 0.194391 |

Decision 3

```text
O . X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.110945 |
| middle-left (cell 4) | 0.426545 |
| middle-right (cell 6) | 0.149882 |
| bottom-middle (cell 8) | 0.049970 |
| bottom-right (cell 9) | 0.071554 |

Decision 4

```text
O . X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.110945 |
| bottom-middle (cell 8) | 0.110945 |
| bottom-right (cell 9) | 0.194391 |

Decision 5

```text
O O X
X X O
O . X
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.110945 |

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
| top-middle (cell 2) | 0.110945 |
| top-right (cell 3) | 0.194391 |
| middle-left (cell 4) | 0.110945 |
| center (cell 5) | 0.265753 |
| middle-right (cell 6) | 0.110945 |
| bottom-left (cell 7) | 0.194391 |
| bottom-middle (cell 8) | 0.110945 |
| bottom-right (cell 9) | 0.194391 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.527695 |
| middle-left (cell 4) | 0.049970 |
| middle-right (cell 6) | 0.110945 |
| bottom-left (cell 7) | 0.071554 |
| bottom-middle (cell 8) | 0.110945 |
| bottom-right (cell 9) | 0.194391 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.426545 |
| middle-right (cell 6) | 0.149882 |
| bottom-middle (cell 8) | 0.049970 |
| bottom-right (cell 9) | 0.071554 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.110945 |
| bottom-right (cell 9) | 0.194391 |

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
| top-left (cell 1) | 0.206800 |
| top-middle (cell 2) | 0.206800 |
| top-right (cell 3) | 0.206800 |
| middle-left (cell 4) | 0.206800 |
| center (cell 5) | 0.368750 |
| middle-right (cell 6) | 0.206800 |
| bottom-left (cell 7) | 0.206800 |
| bottom-middle (cell 8) | 0.206800 |
| bottom-right (cell 9) | 0.206800 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.206800 |
| top-right (cell 3) | 0.206800 |
| middle-left (cell 4) | 0.206800 |
| middle-right (cell 6) | 0.206800 |
| bottom-left (cell 7) | 0.206800 |
| bottom-middle (cell 8) | 0.206800 |
| bottom-right (cell 9) | 0.206800 |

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
| top-right (cell 3) | 0.206800 |
| middle-left (cell 4) | 0.206800 |
| middle-right (cell 6) | 0.206800 |
| bottom-left (cell 7) | 0.206800 |
| bottom-right (cell 9) | 0.206800 |

Decision 4

```text
O X X
. X .
O O .
```

Choose bottom-right (cell 9); outcome -1, best -1.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.250000 |
| middle-right (cell 6) | 0.056257 |
| bottom-right (cell 9) | 0.339317 |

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
| top-middle (cell 2) | 0.206800 |
| top-right (cell 3) | 0.206800 |
| middle-left (cell 4) | 0.206800 |
| center (cell 5) | 0.368750 |
| middle-right (cell 6) | 0.206800 |
| bottom-left (cell 7) | 0.206800 |
| bottom-middle (cell 8) | 0.206800 |
| bottom-right (cell 9) | 0.206800 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.490032 |
| middle-left (cell 4) | 0.056257 |
| middle-right (cell 6) | 0.056257 |
| bottom-left (cell 7) | 0.056257 |
| bottom-middle (cell 8) | 0.032985 |
| bottom-right (cell 9) | 0.032985 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.490032 |
| middle-right (cell 6) | 0.056257 |
| bottom-middle (cell 8) | 0.032985 |
| bottom-right (cell 9) | 0.056257 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.206800 |
| bottom-right (cell 9) | 0.206800 |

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
| top-left (cell 1) | 0.195265 |
| top-middle (cell 2) | 0.168838 |
| top-right (cell 3) | 0.195265 |
| middle-left (cell 4) | 0.168838 |
| center (cell 5) | 0.260813 |
| middle-right (cell 6) | 0.168838 |
| bottom-left (cell 7) | 0.195265 |
| bottom-middle (cell 8) | 0.168838 |
| bottom-right (cell 9) | 0.195265 |

Decision 2

```text
O . .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.168838 |
| top-right (cell 3) | 0.195265 |
| middle-left (cell 4) | 0.168838 |
| middle-right (cell 6) | 0.168838 |
| bottom-left (cell 7) | 0.195265 |
| bottom-middle (cell 8) | 0.168838 |
| bottom-right (cell 9) | 0.195265 |

Decision 3

```text
O . X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.037305 |
| middle-left (cell 4) | 0.486840 |
| middle-right (cell 6) | 0.037305 |
| bottom-middle (cell 8) | 0.037305 |
| bottom-right (cell 9) | 0.080255 |

Decision 4

```text
O . X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | 0.168838 |
| bottom-middle (cell 8) | 0.168838 |
| bottom-right (cell 9) | 0.195265 |

Decision 5

```text
O O X
X X O
O . X
```

Choose bottom-middle (cell 8); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.168838 |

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
| top-middle (cell 2) | 0.168838 |
| top-right (cell 3) | 0.195265 |
| middle-left (cell 4) | 0.168838 |
| center (cell 5) | 0.260813 |
| middle-right (cell 6) | 0.168838 |
| bottom-left (cell 7) | 0.195265 |
| bottom-middle (cell 8) | 0.168838 |
| bottom-right (cell 9) | 0.195265 |

Decision 2

```text
O O .
. X .
. . .
```

Choose top-right (cell 3); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | 0.513267 |
| middle-left (cell 4) | 0.037305 |
| middle-right (cell 6) | 0.037305 |
| bottom-left (cell 7) | 0.080255 |
| bottom-middle (cell 8) | 0.037305 |
| bottom-right (cell 9) | 0.080255 |

Decision 3

```text
O O X
. X .
O . .
```

Choose middle-left (cell 4); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | 0.486840 |
| middle-right (cell 6) | 0.037305 |
| bottom-middle (cell 8) | 0.037305 |
| bottom-right (cell 9) | 0.080255 |

Decision 4

```text
O O X
X X O
O . .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-middle (cell 8) | 0.168838 |
| bottom-right (cell 9) | 0.195265 |

## Tree ensemble: ranking objective plays first: reward +0

Decision 1

```text
. . .
. . .
. . .
```

Choose top-left (cell 1); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-left (cell 1) | -0.250908 |
| top-middle (cell 2) | -0.250908 |
| top-right (cell 3) | -0.250908 |
| middle-left (cell 4) | -0.250908 |
| center (cell 5) | -0.250908 |
| middle-right (cell 6) | -0.250908 |
| bottom-left (cell 7) | -0.250908 |
| bottom-middle (cell 8) | -0.250908 |
| bottom-right (cell 9) | -0.250908 |

Decision 2

```text
X . .
. O .
. . .
```

Choose top-middle (cell 2); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | -0.179825 |
| top-right (cell 3) | -0.179825 |
| middle-left (cell 4) | -0.179825 |
| middle-right (cell 6) | -0.250908 |
| bottom-left (cell 7) | -0.179825 |
| bottom-middle (cell 8) | -0.250908 |
| bottom-right (cell 9) | -0.250908 |

Decision 3

```text
X X O
. O .
. . .
```

Choose bottom-left (cell 7); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-left (cell 4) | -0.598170 |
| middle-right (cell 6) | -0.669253 |
| bottom-left (cell 7) | 0.786104 |
| bottom-middle (cell 8) | -0.669253 |
| bottom-right (cell 9) | -0.669253 |

Decision 4

```text
X X O
O O .
X . .
```

Choose middle-right (cell 6); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| middle-right (cell 6) | 0.594842 |
| bottom-middle (cell 8) | -0.598170 |
| bottom-right (cell 9) | -0.598170 |

Decision 5

```text
X X O
O O X
X O .
```

Choose bottom-right (cell 9); outcome 0, best 0.

| Legal move | Score |
|---|---:|
| bottom-right (cell 9) | -0.250908 |

## Tree ensemble: ranking objective plays second: reward -1

Decision 1

```text
O . .
. . .
. . .
```

Choose top-middle (cell 2); outcome -1, best 0.

**This move changes a nonlosing position into a forced loss.**

| Legal move | Score |
|---|---:|
| top-middle (cell 2) | -0.250908 |
| top-right (cell 3) | -0.250908 |
| middle-left (cell 4) | -0.250908 |
| center (cell 5) | -0.250908 |
| middle-right (cell 6) | -0.250908 |
| bottom-left (cell 7) | -0.250908 |
| bottom-middle (cell 8) | -0.250908 |
| bottom-right (cell 9) | -0.250908 |

Decision 2

```text
O X .
O . .
. . .
```

Choose bottom-left (cell 7); outcome -1, best -1.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | -0.669253 |
| center (cell 5) | -0.598170 |
| middle-right (cell 6) | -0.669253 |
| bottom-left (cell 7) | 0.786104 |
| bottom-middle (cell 8) | -0.598170 |
| bottom-right (cell 9) | -0.669253 |

Decision 3

```text
O X .
O O .
X . .
```

Choose bottom-right (cell 9); outcome -1, best -1.

| Legal move | Score |
|---|---:|
| top-right (cell 3) | -0.669253 |
| middle-right (cell 6) | -0.037856 |
| bottom-middle (cell 8) | -0.598170 |
| bottom-right (cell 9) | 0.153406 |
