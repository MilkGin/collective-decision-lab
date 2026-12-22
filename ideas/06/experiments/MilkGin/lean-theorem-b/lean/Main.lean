import Core
import Upper
import Lower
import Mathlib.Tactic.FinCases

/-!
# Theorem B (K = 2, floor 3/5, m = 1 audit label): exact minimax value 3/25

* `theoremB`: the single-sample rule `Ytie` has regret at most `3/25` in every
  feasible world, and every randomized single-sample rule has regret at least
  `3/25` in at least one of the two worlds `P1`, `P2`.
* `theoremB_value`: consequently the minimax regret equals `3/25`.
-/

noncomputable section

namespace JudgeMinimax

/-- **Theorem B.** Upper bound via `Ytie` and lower bound via `P1`, `P2`:
for `K = 2`, floor `3/5`, one fully observed sample,
`sup_{P ∈ W_K} regret(Ytie) ≤ 3/25` and `inf_rule max(regret_{P1}, regret_{P2}) ≥ 3/25`. -/
theorem theoremB :
    (∀ P : World, IsWorld P → regret P ytie ≤ 3 / 25) ∧
      (∀ r : Bool → State → Action → ℝ, IsRule r →
        3 / 25 ≤ max (regretR P1 r) (regretR P2 r)) :=
  ⟨ytie_regret_le, lower_bound⟩

/-- The lower bound is attained by one of the two worlds for every rule. -/
lemma lower_bound_attained (r : Bool → State → Action → ℝ) (hr : IsRule r) :
    ∃ P : World, IsWorld P ∧ 3 / 25 ≤ regretR P r := by
  have h := lower_bound r hr
  rcases le_max_iff.mp h with h1 | h2
  · exact ⟨P1, P1_isWorld, h1⟩
  · exact ⟨P2, P2_isWorld, h2⟩

/-- The two lower-bound worlds share the vote prior `p = (3/10, 1/5, 1/5, 3/10)`. -/
lemma P1_P2_same_prior (v : State) : P1.u v + P1.w v = P2.u v + P2.w v := by
  fin_cases v <;> norm_num [P1, P2]

/-- **Exact value `3/25`.** The minimax value over randomized single-sample
rules is `3/25`: `Ytie` achieves it in all feasible worlds, and no randomized
rule can go below it on both `P1` and `P2`. -/
theorem theoremB_value :
    (∃ r : Obs → Action, ∀ P : World, IsWorld P → regret P r ≤ 3 / 25) ∧
      (∀ r : Bool → State → Action → ℝ, IsRule r →
        3 / 25 ≤ max (regretR P1 r) (regretR P2 r)) :=
  ⟨⟨ytie, ytie_regret_le⟩, lower_bound⟩

/-- Theorem B lower bound for rules that also read the observable vote prior
`p = u + w` (the audit-label model allows this); `P1` and `P2` share `prior0`. -/
theorem theoremB_prior (R : (State → ℝ) → Bool → State → Action → ℝ)
    (hR : IsPriorRule R) :
    3 / 25 ≤ max (regretR P1 (R fun v => P1.u v + P1.w v))
      (regretR P2 (R fun v => P2.u v + P2.w v)) :=
  lower_bound_prior R hR

end JudgeMinimax

end
