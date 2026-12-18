# Readable policy language

## Domain and syntax

A program maps a reachable nonterminal board to a move. Cells are internally
indexed 0-8; text and CSV use numbers 1-9 and names such as top-left. Board values
are -1 rival, 0 empty, +1 deciding player. Only empty cells are legal candidates.

```text
Tree ::= If(feature_index, threshold, left_tree, right_tree)
       | MovePreferences(nine_nonnegative_values)
       | Score(finite_real_number)

Program ::= BoardDecisionTree(feature_set, tree)
          | MoveScoringProgram(feature_set, learning_rate, list_of_trees)
```

JSON serializes this syntax in `selected_program.json`. The same program,
including aggregation, masking, and tie-breaking conventions, is rendered in
`selected_program.txt`. The interpreter expects trusted extractor output; it is
not a validator for arbitrary externally supplied JSON.

## Feature semantics

Raw board features are the nine marks. Tactical board features append per-cell
immediate-win indicators for each player and per-cell fork indicators for each
player. An immediate-win cell is empty and completes a winning line when filled.
A fork cell is empty, does not immediately win, and creates at least two distinct
immediate winning cells for that player.

Basic move features identify whether a candidate wins, occupies an opponent
winning cell, creates a fork, occupies an opponent fork cell, or is center,
corner, or edge. Occupying one threat cell does not guarantee eliminating every
threat or fork.

After-move features append three counts on the resulting board: opponent
immediate winning cells, opponent fork cells, and our immediate winning cells.
If the candidate immediately wins, all three counts are defined to be zero
because the game ends. These bounded tactical computations are not minimax
values and do not use teacher labels. Their implementation is part of the
program's complexity even when the reported tree has few nodes.

## Operational semantics

At a branch, evaluate the named feature and descend left if its value is less
than or equal to the threshold, otherwise right. A finite tree terminates at
a leaf. No loops or mutation occur within the tree language.

A board tree's leaf supplies a preference for every cell. Choose the legal
cell with the greatest preference. If every legal preference is zero, choose
the lowest-numbered legal cell. Unfiltered diagnostics instead consider all
nine cells, so illegal moves are possible.

A scoring program evaluates each component tree for each legal candidate move.
Multiply the sum of its tree scores by the stored positive learning rate.
Choose the legal move with the greatest resulting score. Single scoring trees
use one component with learning rate 1; ensembles use 0.5. Negative component
scores are permitted. All score ties choose the lowest-numbered cell.

This finite candidate enumeration plus finite trees terminates. Filtered
legality follows from selecting within the nonempty set of legal moves; it is
enforced by construction rather than learned. Terminal boards are outside the
decision domain and cause the player interface to raise an error.

## Properties

Let Q*(b,a) denote eventual win (+1), draw (0), or loss (-1) after action a and
optimal continuation. Let V*(b) be the maximum over legal moves. Outcome
preservation requires that a chosen move a is legal and Q*(b,a) = V*(b).

Exhaustive verification separately checks legality, immediate wins, immediate
safety, and outcome preservation. The human-readable report includes eligible
denominators and counterexamples. These are exhaustive implementation checks
on one finite game, not a symbolic proof or a guarantee about later games.
