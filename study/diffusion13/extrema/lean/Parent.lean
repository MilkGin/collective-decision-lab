import Corners
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.FieldSimp

/-! Seed reserve and the strict root estimates. -/
namespace TreeCorners
noncomputable section
open Real

def beta (c j : ℕ) : ℝ :=
  if 1 ≤ j ∧ j = c then (1/2 : ℝ)^(j+1) else 0

theorem penalty (c j : ℕ) : phi c j - beta c j ≤ G c := by
  by_cases h : c < 3
  · by_cases hj : j < 3
    · have cc : c = 0 ∨ c = 1 ∨ c = 2 := by omega
      have jj : j = 0 ∨ j = 1 ∨ j = 2 := by omega
      rcases cc with rfl|rfl|rfl <;> rcases jj with rfl|rfl|rfl <;>
        norm_num [phi, beta, G]
    have hp : phi c j = 0 := if_pos (by omega)
    have hb : beta c j = 0 := if_neg (by omega)
    rw [hp, hb]
    unfold G
    split_ifs <;> norm_num
  have hg : G c = 5/8 := by
    unfold G
    rw [if_neg (by omega), if_neg (by omega), if_neg (by omega)]
  have hb : 0 ≤ beta c j := by
    unfold beta
    split <;> positivity
  have hp : phi c j ≤ 5/8 := by unfold phi; split_ifs <;> norm_num
  linarith only [hp, hb, hg]

theorem penalty_attained (c : ℕ) : ∃ j ≤ c+1, phi c j - beta c j = G c := by
  by_cases h : c < 3
  · have cc : c = 0 ∨ c = 1 ∨ c = 2 := by omega
    use c
    rcases cc with rfl|rfl|rfl <;> norm_num [phi, beta, G]
  use 2
  refine ⟨by omega, ?_⟩
  have hp : phi c 2 = 5/8 := by
    unfold phi
    rw [if_neg (by omega), if_neg (by omega)]
  have hb : beta c 2 = 0 := if_neg (by omega)
  unfold G
  rw [hp, hb, if_neg (by omega), if_neg (by omega), if_neg (by omega), sub_zero]

theorem seedReserve (c j : ℕ) :
    (c : ℝ)/4 ≤ (c : ℝ)/2 + beta c j - phi c j := by
  linarith only [reserve c, penalty c j]

def g (u : ℝ) : ℝ := 2 * (-log (1 - u/2)) / log (8/5)

theorem basePos : 0 < log (8/5) := log_pos (by norm_num)

private theorem powBound (x : ℝ) (i j : ℕ) (hx : 0 < x)
    (h : x^i ≤ (8/5 : ℝ)^j) : (i : ℝ)*log x ≤ (j : ℝ)*log (8/5) := by
  simpa only [log_pow] using log_le_log (pow_pos hx i) h

theorem halfBound : g (1/2) ≤ 79/64 := by
  have h := powBound (4/3) 128 79 (by norm_num) (by norm_num)
  unfold g
  rw [show (1-(1/2)/2 : ℝ) = (4/3 : ℝ)⁻¹ by norm_num, log_inv,
      div_le_iff basePos]
  norm_num at h
  linarith only [h]

theorem unitBound : g 1 ≤ 3 := by
  have h := powBound 2 2 3 (by norm_num) (by norm_num)
  unfold g
  rw [show (1-1/2 : ℝ) = (2 : ℝ)⁻¹ by norm_num, log_inv, div_le_iff basePos]
  norm_num at h
  linarith only [h]

theorem depthOne (c b : ℕ) (hc : b ≤ c) :
    g (f b) + (if b = 2 then 0 else (b : ℝ)/64) ≤
    (b : ℝ)/2 + f b/2 + phi c b := by
  by_cases h : b < 4
  · have small : b = 0 ∨ b = 1 ∨ b = 2 ∨ b = 3 := by omega
    rcases small with rfl|rfl|rfl|rfl
    · norm_num [g, f, phi]
    · have ph : phi c 1 = 1/2 := by unfold phi; rw [if_neg (by omega), if_pos rfl]
      rw [ph, show f 1 = 1/2 by norm_num [f]]
      norm_num
      linarith only [halfBound]
    · have ph : phi c 2 = 5/8 := by unfold phi; rw [if_neg (by omega), if_neg (by omega)]
      have h2 : g (f 2) = 2 := by
        unfold g
        rw [show (1-f 2/2) = (8/5 : ℝ)⁻¹ by norm_num [f], log_inv, neg_neg,
            mul_div_cancel_right₀ _ basePos.ne']
      rw [ph, h2]
      norm_num [f]
    · have ph : phi c 3 = 5/8 := by unfold phi; rw [if_neg (by omega), if_neg (by omega)]
      have h3 : g (f 3) ≤ 161/64 := by
        have h' := powBound (16/9) 128 161 (by norm_num) (by norm_num)
        unfold g
        rw [show (1-f 3/2) = (16/9 : ℝ)⁻¹ by norm_num [f], log_inv, div_le_iff basePos]
        norm_num at h'
        linarith only [h']
      rw [ph]
      rw [show f 3 = 7/8 by norm_num [f]] at h3 ⊢
      norm_num
      linarith only [h3]
  have ph : phi c b = 5/8 := by unfold phi; rw [if_neg (by omega), if_neg (by omega)]
  have hm : g (f b) ≤ g 1 := by
    have hh := log_le_log (show (0:ℝ) < 1-1/2 by norm_num)
      (show 1-1/2 ≤ 1-f b/2 by linarith only [f_le b])
    exact div_le_div_of_nonneg_right
      (mul_le_mul_of_nonneg_left (neg_le_neg hh) (by norm_num : (0:ℝ) ≤ 2)) basePos.le
  have hr : (4:ℝ) ≤ b := by exact_mod_cast (show 4 ≤ b by omega)
  have hf := f_mono (show 4 ≤ b by omega)
  rw [show f 4 = 15/16 by norm_num [f]] at hf
  rw [ph, if_neg (by omega)]
  linarith only [hm, hr, hf, unitBound]

/-- Chord estimate for -log(1-x/2), directly from log t <= t-1. -/
theorem chord (u w : ℝ) (hu : u ≤ 1) (hw : 0 ≤ w) (hw' : w ≤ 1) :
    g (w*u) ≤ w*g u := by
  let x := 1-u/2
  let y := 1-w*u/2
  have hx : 0 < x := by dsimp only [x]; linarith
  have hy : 0 < y := by
    have hh := mul_le_mul_of_nonneg_left hu hw
    dsimp only [y]
    linarith
  have h := log_le_sub_one_of_pos (div_pos hx hy)
  have k := log_le_sub_one_of_pos (div_pos (show (0:ℝ) < 1 by norm_num) hy)
  rw [log_div hx.ne' hy.ne'] at h
  rw [log_div one_ne_zero hy.ne', log_one] at k
  have hmix := add_le_add (mul_le_mul_of_nonneg_left h hw)
    (mul_le_mul_of_nonneg_left k (sub_nonneg.mpr hw'))
  have hz : w * (x/y-1) + (1-w) * (1/y-1) = 0 := by
    field_simp
    dsimp only [x, y]
    ring
  rw [hz] at hmix
  dsimp only [x, y] at hmix
  unfold g
  rw [← mul_div_assoc]
  apply div_le_div_of_nonneg_right _ basePos.le
  linarith only [hmix]

theorem splitCost (u v : ℝ) (hu : 0 ≤ u) (hu' : u ≤ 1) (hv : 0 ≤ v)
    (hv' : v ≤ 1) : g (u+(1-u)*v) ≤ g u + g v := by
  have h : (1-u/2)*(1-v/2) ≤ 1-(u+(1-u)*v)/2 := by
    nlinarith [mul_nonneg hu hv]
  have hx : 0 < 1-u/2 := by linarith
  have hy : 0 < 1-v/2 := by linarith
  have hlog := log_le_log (mul_pos hx hy) h
  rw [log_mul hx.ne' hy.ne'] at hlog
  unfold g
  rw [← add_div]
  apply div_le_div_of_nonneg_right _ basePos.le
  linarith only [hlog]

theorem addChild (u w : ℝ) (hu : 0 ≤ u) (hu' : u ≤ 1) (hw : 0 ≤ w)
    (hw' : w ≤ 1) :
    g (u+(1-u)*(w/2)) + (u+(1-u)*(w/2))/2 + w/64 ≤
    g u + u/2 + 3*w/2 := by
  have h := chord (1/2) w (by norm_num) hw hw'
  rw [show w*(1/2) = w/2 by ring] at h
  have k := splitCost u (w/2) hu hu' (by linarith) (by linarith)
  linarith only [h, k, mul_le_mul_of_nonneg_left halfBound hw, mul_nonneg hu hw]

def reach (b : ℕ) : List ℝ → ℝ
  | [] => f b
  | w :: ws => reach b ws + (1-reach b ws)*(w/2)

theorem rootMargin (c b : ℕ) (ws : List ℝ) (hc : b ≤ c)
    (hw : ∀ w ∈ ws, 0 ≤ w ∧ w ≤ 1) :
    let u := reach b ws
    0 ≤ u ∧ u ≤ 1 ∧
    g u + u/2 + ws.sum/64 + (if b = 2 then 0 else (b:ℝ)/64) ≤
    (b:ℝ)/2 + f b + phi c b + 3*ws.sum/2 := by
  induction ws with
  | nil =>
    simp only [reach, List.sum_nil]
    refine ⟨f_nonneg b, f_le b, ?_⟩
    linarith only [depthOne c b hc]
  | cons w ws ih =>
    obtain ⟨h0, h1⟩ := hw w (by simp)
    obtain ⟨hu, hu', h⟩ := ih (fun x hx => hw x (List.mem_cons_of_mem _ hx))
    simp only [reach, List.sum_cons]
    have hw2 : 0 ≤ w/2 := by positivity
    have hw3 : w/2 ≤ 1 := by linarith
    have hr := sub_nonneg.mpr hu'
    refine ⟨add_nonneg hu (mul_nonneg hr hw2), ?_, ?_⟩
    · linarith only [mul_le_mul_of_nonneg_left hw3 hr]
    · linarith only [h, addChild (reach b ws) w hu hu' h0 h1]

#print axioms seedReserve
#print axioms rootMargin
end
end TreeCorners
