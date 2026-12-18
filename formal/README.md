# Mechanized core

Use Lean 4.24.0 (the version is pinned in lean-toolchain). Install with the
official elan instructions at https://lean-lang.org/install/manual/.
From the project root run `python tools/check_formal_proofs.py` with `lean` on
PATH, or pass `--lean /absolute/path/to/lean`. No mathlib download is required.
The checker invokes Lean from this directory so elan reads the pinned version.

Policy.lean contains five checked theorems: continuation-compiler correctness,
closed-program compilation, simplification preservation, their composition, and
preservation through an arbitrary value observer. The context uses Fin n for
predicate indices; the leaf type is generic, admitting scalar or vector values.
All definitions terminate structurally. The printed dependency is propext,
Lean's standard propositional extensionality axiom. There are no unproved holes,
custom axioms, unsafe definitions, or admissions. Check.log and verification.json
record the actual kernel run and exact source hash.

Important trust boundary: tests abstract Python feature/threshold comparisons as
a total Boolean environment. The target is a structured stack language with an
explicit continuation, not Python. The Python compiler is related by design and
exhaustive game-domain checks, not by a proved Lean extraction/FFI chain. These
theorems do not certify IEEE arithmetic, JSON parsing, neural training, minimax,
the game implementation, or the specification-guided repair algorithm.

## Priority repair

From the formal directory, run `lean Preference.lean` using the same toolchain.
Preference.step proves the equivalence of feasibility before and after removing
rows covered by a safe action. Preference.progress proves that a feasible,
nonempty collection has a safe action covering some row. The statements use
lists, arbitrary predicates, and Lean's standard axioms propext, Classical.choice
and Quot.sound. The finite greedy loop, tree refinement, dynamic program and
game guarantee have paper proofs. The Python implementation is tested separately.
