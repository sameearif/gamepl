import Std

/- A row s sees only actions a for which legal s a holds.
   A list is a priority prefix. Its first legal entry must be allowed. -/
namespace Preference
variable {S A : Type} (legal allowed : S → A → Prop)

def accepts (s : S) : List A → Prop
  | [] => False
  | a :: xs => (legal s a ∧ allowed s a) ∨ (¬ legal s a ∧ accepts s xs)

def fits (R : S → Prop) (xs : List A) : Prop :=
  ∀ s, R s → accepts legal allowed s xs

def safe (R : S → Prop) (a : A) : Prop :=
  ∀ s, R s → legal s a → allowed s a

theorem step (R : S → Prop) (a : A) (h : safe legal allowed R a) :
    (∃ xs, fits legal allowed R xs) ↔
    ∃ xs, fits legal allowed (fun s => R s ∧ ¬ legal s a) xs := by
  constructor
  · rintro ⟨xs, hx⟩
    exact ⟨xs, fun s hs => hx s hs.1⟩
  · rintro ⟨xs, hx⟩
    refine ⟨a :: xs, ?_⟩
    intro s hs
    rw [accepts]
    by_cases ha : legal s a
    · exact Or.inl ⟨ha, h s hs ha⟩
    · exact Or.inr ⟨ha, hx s ⟨hs, ha⟩⟩

theorem progress (R : S → Prop) (hne : ∃ s, R s) (xs : List A)
    (hx : fits legal allowed R xs) :
    ∃ a, (∃ s, R s ∧ legal s a) ∧ safe legal allowed R a := by
  induction xs with
  | nil =>
    obtain ⟨s, hs⟩ := hne
    exact False.elim (hx s hs)
  | cons a xs ih =>
    by_cases ha : ∃ s, R s ∧ legal s a
    · refine ⟨a, ha, ?_⟩
      intro s hs hl
      have h := hx s hs
      rw [accepts] at h
      exact h.elim (fun p => p.2) (fun p => False.elim (p.1 hl))
    · apply ih
      intro s hs
      have h := hx s hs
      rw [accepts] at h
      exact h.elim (fun p => False.elim (ha ⟨s, hs, p.1⟩)) (fun p => p.2)

#print axioms step
#print axioms progress
end Preference
