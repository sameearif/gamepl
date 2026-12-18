# Typed tree compilation and optimization

This extension concerns the Tic-tac-toe tree sublanguage, not every JSON format
in the six pilots. Code: `src/gamepl/language/compiler.py`. Evidence is a
post-hoc audit; it does not create a fresh generalization test.

## Static and dynamic semantics

Types are R (a finite scalar) and Pref9 (nine finite scalar preferences).
A feature context Gamma declares n positive input coordinates. Literals have
their declared type; a split has type tau exactly when 0 <= i < n, its threshold
is finite, and both children have type tau. Trees must be finite and acyclic.
Unknown keys, mixed leaf types, nonfinite literals and invalid indices fail
validation. Booleans are not accepted as numeric literals or indices.

Judgments are `Gamma |- t : tau` and `t, x evaluates-to v`, with x a total finite
Python numeric vector of length n. A literal evaluates to its stored value.
A split evaluates its left child when `x[i] <= threshold`, otherwise its right
child. Python comparison semantics are the reference; there is no float32
conversion, algebraic reassociation, approximate equality, or tolerance.

## Type safety and termination

For a well-typed finite tree and an input satisfying Gamma, evaluation
terminates and returns a value of the declared type. Proof by structural
induction: literals immediately return a correctly typed value. A split's
index is defined, its comparison terminates, and exactly one smaller child is
evaluated. Both children have the split's type, so the induction hypothesis
applies. This is a domain-specific progress/preservation argument; it does not
prove termination of arbitrary Python feature functions or game search.

## Compiler correctness

Compilation maps literals to Python `return` statements and splits to `if`
statements with the identical index, comparison, threshold and recursively
compiled children. Generated literals use Python repr; source contains no
user-controlled identifiers or expressions. For every well-typed tree t and
valid input x, executing C(t)(x) returns the same value as the interpreter.
Proof by structural induction. In the leaf case repr round-trips the finite
numeric constants. In the split case the same comparison selects the same
branch; apply the induction hypothesis. Preference lists are fresh values;
mutation or object identity is outside the language's observable semantics.

## Optimization correctness

Define O recursively on children; replace `If(i,c,u,u)` by u only if the
simplified children have identical structural repr. Otherwise keep the test.
For valid finite feature vectors, evaluating O(t) equals evaluating t, by
induction and the fact that either branch of a redundant test yields the same
value. Signed zero is retained: numeric equality alone would equate +0.0 and
-0.0, whereas repr distinguishes them. No branch feasibility assumption is
used. This conservative transformation can legitimately produce no reduction.

## Lifting to policies

For board programs, preserving all nine preferences preserves the legal argmax.
For move programs, preserving every candidate/tree value, the original ensemble
summation order, rate and lowest-index tie rule preserves every score and choice.
Thus compiler and optimization preserve complete deterministic game traces
when the environment, opponent, initial state and random stream are unchanged.
Legality remains supplied by the unchanged legal-action wrapper. This theorem
preserves bad choices as well as good ones; it proves neither optimality nor
human interpretability. It assumes no overflow in ensemble scoring.

## Executed evidence and limits

Run `python tools/audit_language_compiler.py` and `python -m pytest -q`.
The audit compares original interpretation, compiled trees and optimized
compiled trees on every reachable nonterminal Tic-tac-toe board for all 18
saved policies (six methods and three seeds). It checks leaf values exactly
through repr, and complete policy actions, and records source hashes.
Boundary tests cover an exact threshold, its next representable neighbor,
signed zero, mixed types, invalid indices, cycles and unsafe constants.
These are executable consistency checks plus a pen-and-paper proof, not a
machine-checked compiler certificate. The checker and compiler share Python
and the feature implementation. Export from the original scikit-learn model
is outside this theorem; the audit starts from the saved JSON program.

## Mechanized abstract companion (4 November 2026)

`formal/Policy.lean` now checks an intrinsically typed predicate-tree core,
a continuation compiler to a structured stack language, simplification and
composition (five theorems). It uses a total Boolean predicate environment and
generic leaf type. The Python compiler described above is still not certified by
that theorem: there is no verified JSON/Python/IEEE bridge. The exact Lean version,
source hash and axiom dependencies are in formal/verification.json.
