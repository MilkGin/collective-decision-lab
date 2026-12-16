import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity

/-! Integer corners of the tree balance, for arbitrary degree. -/

namespace TreeCorners

noncomputable def f (n : ℕ) : ℝ := 1 - (1/2 : ℝ)^n

noncomputable def phi (c j : ℕ) : ℝ :=
  if j = 0 ∨ c < j then 0 else if j = 1 then 1/2 else 5/8

noncomputable def G (c : ℕ) : ℝ :=
  if c = 0 then 0 else if c = 1 then 1/4 else if c = 2 then 1/2 else 5/8

noncomputable def balance (c a b z : ℕ) : ℝ :=
  (b : ℝ) / 2 + f (b+a) + phi c (b+a) + 3 * (z : ℝ) / 2 +
  ((c : ℝ) - b - z) * (1/2 : ℝ)^(b+z) / 4 - G c - f (b+z) / 2 -
  (if a = 0 then 3 * f (b+z) / 2 else 1/2)

theorem G_le (c : ℕ) : G c ≤ 5/8 := by
  unfold G
  split_ifs <;> norm_num

theorem G_line (c : ℕ) : G c ≤ ((c : ℝ) + 2) / 8 := by
  by_cases h : c < 3
  · have cases : c = 0 ∨ c = 1 ∨ c = 2 := by omega
    rcases cases with h|h|h <;> subst c <;> norm_num [G]
  have h3 : (3 : ℝ) ≤ c := by exact_mod_cast (show 3 ≤ c by omega)
  linarith only [h3, G_le c]

theorem reserve (c : ℕ) : (c:ℝ)/4 ≤ (c:ℝ)/2 - G c := by
  by_cases h : c < 3
  · have cases : c = 0 ∨ c = 1 ∨ c = 2 := by omega
    rcases cases with h|h|h <;> subst c <;> norm_num [G]
  have h3 : (3 : ℝ) ≤ c := by exact_mod_cast (show 3 ≤ c by omega)
  linarith only [h3, G_le c]

theorem f_le (n : ℕ) : f n ≤ 1 := by
  exact sub_le_self _ (by positivity)

theorem f_mono {i j : ℕ} (h : i ≤ j) : f i ≤ f j := by
  unfold f
  exact sub_le_sub_left (pow_le_pow_of_le_one (by norm_num) (by norm_num) h) 1

theorem f_nonneg (n : ℕ) : 0 ≤ f n := by
  convert f_mono (Nat.zero_le n) using 1
  norm_num [f]

theorem phi_nonneg (c j : ℕ) : 0 ≤ phi c j := by
  unfold phi
  split_ifs <;> norm_num

/-- The only possible exceptions to a uniform margin are an empty
vertex and a corner with no positive input. -/
private theorem lower (c a b z : ℕ) (ha : a ≤ 1) (hc : b+z ≤ c)
    (δ : ℝ) (hs : δ ≤ 1/8)
    (hz : c = 0 ∨ (b+a = 0 ∧ z = 0) → δ ≤ 0) : δ ≤ balance c a b z := by
  have hw : 0 ≤ ((c : ℝ) - b - z) * (1/2 : ℝ)^(b+z) / 4 := by
    have hc' : (b : ℝ) + z ≤ c := by exact_mod_cast hc
    have ht : 0 ≤ (c : ℝ) - b - z := by linarith only [hc']
    positivity
  have hp := G_le c
  have hu := f_le (b+z)
  have hb : (0 : ℝ) ≤ b := Nat.cast_nonneg _
  have hi : (0 : ℝ) ≤ z := Nat.cast_nonneg _
  unfold balance
  by_cases h : a = 0
  · subst a
    rw [if_pos rfl, Nat.add_zero]
    by_cases h3 : 3 ≤ b
    · have hbr : (3 : ℝ) ≤ b := by exact_mod_cast h3
      have hf := f_mono h3
      norm_num [show f 3 = 7/8 by norm_num [f]] at hf
      have hphi : phi c b = 5/8 :=
        by unfold phi; rw [if_neg (by omega), if_neg (by omega)]
      linarith only [hbr, hf, hphi, hi, hw, hp, hu, hs]
    by_cases h2 : 2 ≤ z
    · have hzr : (2 : ℝ) ≤ z := by exact_mod_cast h2
      linarith only [hzr, hb, f_nonneg b, phi_nonneg c b, hw, hp, hu, hs]
    by_cases h1 : 1 ≤ b ∧ z = 1
    · have hbr : (1 : ℝ) ≤ b := by exact_mod_cast h1.1
      have hzr : (z : ℝ) = 1 := by exact_mod_cast h1.2
      have hf := f_mono h1.1
      rw [show f 1 = 1/2 by norm_num [f]] at hf
      have hphi : 1/2 ≤ phi c b := by
        unfold phi
        rw [if_neg (by omega)]
        split <;> norm_num
      linarith only [hbr, hzr, hf, hphi, hw, hp, hu, hs]
    have cases : (b = 0 ∧ z = 0) ∨ (b = 0 ∧ z = 1) ∨
        (b = 1 ∧ z = 0) ∨ (b = 2 ∧ z = 0) := by omega
    rcases cases with ⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩
    · have hzero := hz (by omega)
      norm_num [f, phi]
      linarith only [hzero, reserve c]
    · norm_num [f, phi]
      linarith only [hs, G_line c]
    · have hv : ¬c < 1 := by omega
      norm_num [f, phi, hv]
      linarith only [hs, G_line c]
    · have hv : ¬c < 2 := by omega
      norm_num [f, phi, hv] at hw ⊢
      linarith only [hs, hw, hp]
  · have a1 : a = 1 := by omega
    subst a
    rw [if_neg (by decide : ¬ (1 : ℕ) = 0)]
    by_cases h1 : 1 ≤ z
    · have hzr : (1 : ℝ) ≤ z := by exact_mod_cast h1
      have hf := f_mono (show 1 ≤ b+1 by omega)
      rw [show f 1 = 1/2 by norm_num [f]] at hf
      linarith only [hs, hb, hzr, hf, phi_nonneg c (b+1), hw, hp, hu]
    by_cases h2 : 2 ≤ b
    · have hbr : (2 : ℝ) ≤ b := by exact_mod_cast h2
      have hf := f_mono (show 3 ≤ b+1 by omega)
      rw [show f 3 = 7/8 by norm_num [f]] at hf
      linarith only [hs, hbr, hi, hf, phi_nonneg c (b+1), hw, hp, hu]
    have z0 : z = 0 := by omega
    subst z
    rcases (show b = 0 ∨ b = 1 by omega) with rfl|rfl
    · by_cases h0 : c = 0
      · have hzero := hz (Or.inl h0)
        subst c
        norm_num [f, phi, G]
        exact hzero
      have hv : ¬ c < 1 := by omega
      norm_num [f, phi, hv]
      linarith only [hs, reserve c]
    · by_cases c1 : c = 1
      · subst c
        norm_num [f, phi, G]
        linarith only [hs]
      have hv : ¬c < 2 := by omega
      norm_num [f, phi, hv] at hw ⊢
      linarith only [hs, hp, hw]

theorem corner (c a b z : ℕ) (ha : a ≤ 1) (hc : b+z ≤ c) :
    0 ≤ balance c a b z :=
  lower c a b z ha hc 0 (by norm_num) (fun _ => le_rfl)

theorem margin (c a b z : ℕ) (ha : a ≤ 1) (hc : b+z ≤ c)
    (hpos : 1 ≤ c) (hon : 1 ≤ b+a ∨ 1 ≤ z) : 1/8 ≤ balance c a b z :=
  lower c a b z ha hc (1/8) le_rfl (by intro h; omega)

end TreeCorners
