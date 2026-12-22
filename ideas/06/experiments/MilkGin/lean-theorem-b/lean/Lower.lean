import Core
import Upper
import Mathlib.Tactic.FinCases

/-!
# Lower bound: no randomized single-sample rule has regret below 3/25 everywhere

Two worlds `P1`, `P2` are exhibited (both in `W_K` for `K = 2`, floor `3/5`),
sharing the same vote prior `(3/10, 1/5, 1/5, 3/10)` and differing only in the
joint coupling with the label `Y`.  For every randomized single-sample rule
the average of the regrets in `P1` and `P2` is at least `3/25`, hence at
least one of the two regrets is at least `3/25`.
-/

noncomputable section

namespace JudgeMinimax

/-- First world of the lower-bound pair:
`u = (0, 0, 1/5, 3/10)`, `w = (3/10, 1/5, 0, 0)`. -/
def P1 : World := ⟨![0, 0, 1/5, 3/10], ![3/10, 1/5, 0, 0]⟩

/-- Second world of the lower-bound pair:
`u = (0, 1/5, 0, 3/10)`, `w = (3/10, 0, 1/5, 0)`. -/
def P2 : World := ⟨![0, 1/5, 0, 3/10], ![3/10, 0, 1/5, 0]⟩

/-- A randomized single-sample rule: probability distribution over actions
for each observation `(Y, V)`. -/
def IsRule (r : Bool → State → Action → ℝ) : Prop :=
  (∀ y v a, 0 ≤ r y v a) ∧ (∀ y v, r y v .MAJ + r y v .J1 + r y v .J2 = 1)

/-- Expected accuracy of a randomized rule at observation `(y, v)` in world `P`. -/
def mix (r : Bool → State → Action → ℝ) (y : Bool) (v : State) (P : World) : ℝ :=
  r y v .MAJ * acc P .MAJ + r y v .J1 * acc P .J1 + r y v .J2 * acc P .J2

/-- Expected accuracy of a randomized rule in world `P`. -/
def expAccR (P : World) (r : Bool → State → Action → ℝ) : ℝ :=
  ∑ v : State, (P.u v * mix r true v P + P.w v * mix r false v P)

/-- Regret of a randomized rule in world `P`. -/
def regretR (P : World) (r : Bool → State → Action → ℝ) : ℝ :=
  bestAcc P - expAccR P r

/-! ### Concrete accuracies of the two worlds -/

lemma acc_P1_MAJ : acc P1 .MAJ = 4 / 5 := by
  simp [acc, s, P1, Fin.sum_univ_four]; norm_num
lemma acc_P1_J1 : acc P1 .J1 = 1 := by
  simp [acc, s, P1, Fin.sum_univ_four]; norm_num
lemma acc_P1_J2 : acc P1 .J2 = 3 / 5 := by
  simp [acc, s, P1, Fin.sum_univ_four]; norm_num
lemma acc_P2_MAJ : acc P2 .MAJ = 4 / 5 := by
  simp [acc, s, P2, Fin.sum_univ_four]; norm_num
lemma acc_P2_J1 : acc P2 .J1 = 3 / 5 := by
  simp [acc, s, P2, Fin.sum_univ_four]; norm_num
lemma acc_P2_J2 : acc P2 .J2 = 1 := by
  simp [acc, s, P2, Fin.sum_univ_four]; norm_num

lemma P1_isWorld : IsWorld P1 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro v; fin_cases v <;> norm_num [P1]
  · intro v; fin_cases v <;> norm_num [P1]
  · simp [P1, Fin.sum_univ_four]; norm_num
  · simp [P1, Fin.sum_univ_four]; norm_num
  · rw [acc_J1_eq]; simp [P1]; norm_num
  · rw [acc_J2_eq]; simp [P1]; norm_num

lemma P2_isWorld : IsWorld P2 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro v; fin_cases v <;> norm_num [P2]
  · intro v; fin_cases v <;> norm_num [P2]
  · simp [P2, Fin.sum_univ_four]; norm_num
  · simp [P2, Fin.sum_univ_four]; norm_num
  · rw [acc_J1_eq]; simp [P2]; norm_num
  · rw [acc_J2_eq]; simp [P2]; norm_num

lemma bestAcc_P1 : bestAcc P1 = 1 := by
  simp only [bestAcc, acc_P1_MAJ, acc_P1_J1, acc_P1_J2, max_def]
  split_ifs <;> norm_num at *

lemma bestAcc_P2 : bestAcc P2 = 1 := by
  simp only [bestAcc, acc_P2_MAJ, acc_P2_J1, acc_P2_J2, max_def]
  split_ifs <;> norm_num at *

/-! ### Combined per-outcome contributions -/

/-- Combined contribution of outcome `(y, v)` and action `a` to
`½ expAccR P1 r + ½ expAccR P2 r`. -/
def C (y : Bool) (v : State) (a : Action) : ℝ :=
  match y with
  | true => (1 / 2) * (P1.u v * acc P1 a + P2.u v * acc P2 a)
  | false => (1 / 2) * (P1.w v * acc P1 a + P2.w v * acc P2 a)

/-- Weighted average of numbers each at most `M` is at most `M`. -/
lemma outcome_le (y : Bool) (v : State) (r : Bool → State → Action → ℝ) (M : ℝ)
    (h0 : 0 ≤ r y v .MAJ) (h1 : 0 ≤ r y v .J1) (h2 : 0 ≤ r y v .J2)
    (hs : r y v .MAJ + r y v .J1 + r y v .J2 = 1)
    (hM0 : C y v .MAJ ≤ M) (hM1 : C y v .J1 ≤ M) (hM2 : C y v .J2 ≤ M) :
    r y v .MAJ * C y v .MAJ + r y v .J1 * C y v .J1 + r y v .J2 * C y v .J2 ≤ M := by
  have a0 := mul_le_mul_of_nonneg_left hM0 h0
  have a1 := mul_le_mul_of_nonneg_left hM1 h1
  have a2 := mul_le_mul_of_nonneg_left hM2 h2
  have hsM : r y v .MAJ * M + r y v .J1 * M + r y v .J2 * M = M := by
    rw [← add_mul, ← add_mul, hs, one_mul]
  linarith

/-- Splitting `½ expAccR P1 r + ½ expAccR P2 r` into its eight outcome terms. -/
lemma half_expAccR_eq (r : Bool → State → Action → ℝ) :
    (1 / 2) * expAccR P1 r + (1 / 2) * expAccR P2 r
      = (r true 0 .MAJ * C true 0 .MAJ + r true 0 .J1 * C true 0 .J1
          + r true 0 .J2 * C true 0 .J2)
        + (r true 1 .MAJ * C true 1 .MAJ + r true 1 .J1 * C true 1 .J1
          + r true 1 .J2 * C true 1 .J2)
        + (r true 2 .MAJ * C true 2 .MAJ + r true 2 .J1 * C true 2 .J1
          + r true 2 .J2 * C true 2 .J2)
        + (r true 3 .MAJ * C true 3 .MAJ + r true 3 .J1 * C true 3 .J1
          + r true 3 .J2 * C true 3 .J2)
        + (r false 0 .MAJ * C false 0 .MAJ + r false 0 .J1 * C false 0 .J1
          + r false 0 .J2 * C false 0 .J2)
        + (r false 1 .MAJ * C false 1 .MAJ + r false 1 .J1 * C false 1 .J1
          + r false 1 .J2 * C false 1 .J2)
        + (r false 2 .MAJ * C false 2 .MAJ + r false 2 .J1 * C false 2 .J1
          + r false 2 .J2 * C false 2 .J2)
        + (r false 3 .MAJ * C false 3 .MAJ + r false 3 .J1 * C false 3 .J1
          + r false 3 .J2 * C false 3 .J2) := by
  simp [expAccR, mix, C, Fin.sum_univ_four]
  ring

/-! ### Lower bound -/

/-- **Lower bound of Theorem B.** For every randomized single-sample rule, at
least one of the two worlds `P1`, `P2` has regret at least `3/25`. -/
theorem lower_bound (r : Bool → State → Action → ℝ) (hr : IsRule r) :
    3 / 25 ≤ max (regretR P1 r) (regretR P2 r) := by
  obtain ⟨hnn, hsum⟩ := hr
  have h0 : r true 0 .MAJ * C true 0 .MAJ + r true 0 .J1 * C true 0 .J1
      + r true 0 .J2 * C true 0 .J2 ≤ 0 :=
    outcome_le true 0 r 0 (hnn _ _ _) (hnn _ _ _) (hnn _ _ _) (hsum _ _)

      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
  have h1 : r true 1 .MAJ * C true 1 .MAJ + r true 1 .J1 * C true 1 .J1
      + r true 1 .J2 * C true 1 .J2 ≤ 1 / 10 :=
    outcome_le true 1 r (1 / 10) (hnn _ _ _) (hnn _ _ _) (hnn _ _ _) (hsum _ _)
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
  have h2 : r true 2 .MAJ * C true 2 .MAJ + r true 2 .J1 * C true 2 .J1
      + r true 2 .J2 * C true 2 .J2 ≤ 1 / 10 :=
    outcome_le true 2 r (1 / 10) (hnn _ _ _) (hnn _ _ _) (hnn _ _ _) (hsum _ _)
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
  have h3 : r true 3 .MAJ * C true 3 .MAJ + r true 3 .J1 * C true 3 .J1
      + r true 3 .J2 * C true 3 .J2 ≤ 6 / 25 :=
    outcome_le true 3 r (6 / 25) (hnn _ _ _) (hnn _ _ _) (hnn _ _ _) (hsum _ _)
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
  have h4 : r false 0 .MAJ * C false 0 .MAJ + r false 0 .J1 * C false 0 .J1
      + r false 0 .J2 * C false 0 .J2 ≤ 6 / 25 :=
    outcome_le false 0 r (6 / 25) (hnn _ _ _) (hnn _ _ _) (hnn _ _ _) (hsum _ _)
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
  have h5 : r false 1 .MAJ * C false 1 .MAJ + r false 1 .J1 * C false 1 .J1
      + r false 1 .J2 * C false 1 .J2 ≤ 1 / 10 :=
    outcome_le false 1 r (1 / 10) (hnn _ _ _) (hnn _ _ _) (hnn _ _ _) (hsum _ _)
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
  have h6 : r false 2 .MAJ * C false 2 .MAJ + r false 2 .J1 * C false 2 .J1
      + r false 2 .J2 * C false 2 .J2 ≤ 1 / 10 :=
    outcome_le false 2 r (1 / 10) (hnn _ _ _) (hnn _ _ _) (hnn _ _ _) (hsum _ _)
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
  have h7 : r false 3 .MAJ * C false 3 .MAJ + r false 3 .J1 * C false 3 .J1
      + r false 3 .J2 * C false 3 .J2 ≤ 0 :=
    outcome_le false 3 r 0 (hnn _ _ _) (hnn _ _ _) (hnn _ _ _) (hsum _ _)

      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
      (by norm_num [C, P1, P2, acc, s, Fin.sum_univ_four])
  have hsum8 : (1 / 2) * expAccR P1 r + (1 / 2) * expAccR P2 r ≤ 22 / 25 := by
    rw [half_expAccR_eq r]
    linarith
  have hreg : (1 / 2) * regretR P1 r + (1 / 2) * regretR P2 r
      = 1 - ((1 / 2) * expAccR P1 r + (1 / 2) * expAccR P2 r) := by
    simp [regretR, bestAcc_P1, bestAcc_P2]
    ring
  linarith [le_max_left (regretR P1 r) (regretR P2 r),
    le_max_right (regretR P1 r) (regretR P2 r)]


/-! ### Prior-dependent rules -/

/-- The vote prior shared by `P1` and `P2`. -/
def prior0 : State → ℝ := ![3 / 10, 1 / 5, 1 / 5, 3 / 10]

lemma P1_prior (v : State) : P1.u v + P1.w v = prior0 v := by
  fin_cases v <;> norm_num [P1, prior0]

lemma P2_prior (v : State) : P2.u v + P2.w v = prior0 v := by
  fin_cases v <;> norm_num [P2, prior0]

/-- A rule that may also read the observable vote prior `p = u + w`, as in the
audit-label model, and sees one sample `(y, v)`. -/
def IsPriorRule (R : (State → ℝ) → Bool → State → Action → ℝ) : Prop :=
  ∀ p, IsRule (R p)

/-- **Lower bound for prior-dependent rules.** Since `P1` and `P2` share the
prior `prior0`, evaluating a prior-dependent rule at `prior0` gives an ordinary
rule, to which `lower_bound` applies. -/
theorem lower_bound_prior (R : (State → ℝ) → Bool → State → Action → ℝ)
    (hR : IsPriorRule R) :
    3 / 25 ≤ max (regretR P1 (R fun v => P1.u v + P1.w v))
      (regretR P2 (R fun v => P2.u v + P2.w v)) := by
  have h1 : (fun v => P1.u v + P1.w v) = prior0 := funext P1_prior
  have h2 : (fun v => P2.u v + P2.w v) = prior0 := funext P2_prior
  rw [h1, h2]
  exact lower_bound (R prior0) (hR prior0)

end JudgeMinimax

end
