import Std

/- A finite, intrinsically typed policy-tree core. Predicates abstract the
   Python feature/threshold comparison. This does not verify Python or floats. -/
namespace GamePL

inductive Tree (n : Nat) (α : Type) where
  | leaf : α → Tree n α
  | split : Fin n → Tree n α → Tree n α → Tree n α
  deriving DecidableEq

def eval (env : Fin n → Bool) : Tree n α → α
  | .leaf a => a
  | .split p l r => if env p then eval env l else eval env r

-- Target: a structured stack language with an explicit continuation.
inductive Code (n : Nat) (α : Type) where
  | halt : Code n α
  | emit : α → Code n α → Code n α
  | branch : Fin n → Code n α → Code n α → Code n α

def run (env : Fin n → Bool) : Code n α → List α → List α
  | .halt, stack => stack
  | .emit a k, stack => run env k (a :: stack)
  | .branch p l r, stack => if env p then run env l stack else run env r stack

def compileK (t : Tree n α) (k : Code n α) : Code n α :=
  match t with
  | .leaf a => .emit a k
  | .split p l r => .branch p (compileK l k) (compileK r k)

theorem compileK_correct (env : Fin n → Bool) (t : Tree n α)
    (k : Code n α) (stack : List α) :
    run env (compileK t k) stack = run env k (eval env t :: stack) := by
  induction t with
  | leaf a => rfl
  | split p l r ihl ihr =>
    simp only [compileK, run, eval]
    cases env p <;> simp [ihl, ihr]

theorem compile_correct (env : Fin n → Bool) (t : Tree n α) :
    run env (compileK t .halt) [] = [eval env t] := by
  simpa [run] using compileK_correct env t .halt []

def simplify [DecidableEq α] : Tree n α → Tree n α
  | .leaf a => .leaf a
  | .split p l r =>
    let l' := simplify l
    let r' := simplify r
    if l' = r' then l' else .split p l' r'

theorem simplify_correct [DecidableEq α] (env : Fin n → Bool) (t : Tree n α) :
    eval env (simplify t) = eval env t := by
  induction t with
  | leaf a => rfl
  | split p l r ihl ihr =>
    simp only [simplify]
    split
    next heq =>
      cases h : env p
      · simp only [eval, h, Bool.false_eq_true, ↓reduceIte]
        rw [heq, ihr]
      · simpa [eval, h] using ihl
    next hne =>
      simp only [eval]
      cases env p <;> simp [ihl, ihr]

theorem optimized_compile_correct [DecidableEq α]
    (env : Fin n → Bool) (t : Tree n α) :
    run env (compileK (simplify t) .halt) [] = [eval env t] := by
  rw [compile_correct, simplify_correct]

-- Preservation lifts to any deterministic selector/wrapper observing values.
theorem observer_preservation [DecidableEq α] (env : Fin n → Bool)
    (t : Tree n α) (observe : α → γ) :
    observe (eval env (simplify t)) = observe (eval env t) := by
  rw [simplify_correct]

#print axioms compileK_correct
#print axioms compile_correct
#print axioms simplify_correct
#print axioms optimized_compile_correct
#print axioms observer_preservation
end GamePL
