import Parent

/-! Path vertices are off the first layer and see no B mark.
Here q is the product of the failure factors from children other than
the next one on the path. At a corner q >= 2^(-b-z), and q=1 for c=1. -/

namespace TreeCorners
noncomputable section

def extra (c j : ℕ) : ℝ := if 1 ≤ c ∧ j = c+1 then 1/4 else 0

theorem newPenalty (c j : ℕ) : phi c j + extra c j - beta c j ≤ G c := by
  unfold extra
  split
  next h =>
    have hp : phi c j = 0 := if_pos (by omega)
    have hb : beta c j = 0 := if_neg (by omega)
    rw [hp, hb]
    unfold G
    rw [if_neg (by omega)]
    split_ifs <;> norm_num
  next => simpa using penalty c j

def pathW (c b z : ℕ) : ℝ := ((c:ℝ)-b-z)*(1/2:ℝ)^(b+z)/4

def pathJ (c a b z : ℕ) : ℝ := balance c a b z + G c + extra c (b+a)

private theorem bigZero (c b z : ℕ) (hc : b+z ≤ c) (hm : 3 ≤ b+z) :
    1 ≤ pathJ c 0 b z := by
  have hw : 0 ≤ pathW c b z := by
    have hc' : (b:ℝ)+z ≤ c := by exact_mod_cast hc
    have h : 0 ≤ (c:ℝ)-b-z := by linarith
    unfold pathW
    positivity
  have he : 0 ≤ extra c (b+0) := by unfold extra; split <;> norm_num
  have hb : (0:ℝ) ≤ b := Nat.cast_nonneg _
  have hz : (0:ℝ) ≤ z := Nat.cast_nonneg _
  unfold pathW at hw
  unfold pathJ balance
  rw [if_pos rfl]
  simp only [Nat.add_zero] at he ⊢
  have hu := f_le (b+z)
  by_cases h2 : 2 ≤ z
  · have hr : (2:ℝ) ≤ z := by exact_mod_cast h2
    linarith only [hr, hb, hw, he, hu, f_nonneg b, phi_nonneg c b]
  have hp : phi c b = 5/8 := by unfold phi; rw [if_neg (by omega), if_neg (by omega)]
  by_cases h1 : z = 1
  · have hr : (z:ℝ) = 1 := by exact_mod_cast h1
    have hk : (2:ℝ) ≤ b := by exact_mod_cast (show 2 ≤ b by omega)
    have hf := f_mono (show 2 ≤ b by omega)
    rw [show f 2 = 3/4 by norm_num [f]] at hf
    linarith only [hr, hk, hf, hp, hw, he, hu]
  have hk : (3:ℝ) ≤ b := by exact_mod_cast (show 3 ≤ b by omega)
  have hf := f_mono (show 3 ≤ b by omega)
  rw [show f 3 = 7/8 by norm_num [f]] at hf
  linarith only [hk, hz, hf, hp, hw, he, hu]

private theorem noParent (c b z : ℕ) (hc : b+z ≤ c) (hp : 1 ≤ c)
    (q : ℝ) (hq : (1/2:ℝ)^(b+z) ≤ q) (hs : c = 1 → q = 1) :
    1 - q/2 ≤ pathJ c 0 b z + pathW c b z := by
  have hcr : (1:ℝ) ≤ c := by exact_mod_cast hp
  by_cases hm : 3 ≤ b+z
  · have hh := bigZero c b z hc hm
    have hc' : (b:ℝ)+z ≤ c := by exact_mod_cast hc
    have h : 0 ≤ (c:ℝ)-b-z := by linarith
    have hw : 0 ≤ pathW c b z := by unfold pathW; positivity
    have h0 : 0 ≤ q := le_trans (by positivity) hq
    linarith only [hh, hw, h0]
  have hv : ¬ c < b := by omega
  have he : extra c (b+0) = 0 := if_neg (by omega)
  unfold pathJ balance pathW
  rw [he, if_pos rfl]
  by_cases h1 : c = 1
  · have h := hs h1
    subst c
    have cases : (b=0 ∧ z=0) ∨ (b=0 ∧ z=1) ∨ (b=1 ∧ z=0) := by omega
    rcases cases with ⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩ <;> norm_num [h, f, phi, G]
  have hcr2 : (2:ℝ) ≤ c := by exact_mod_cast (show 2 ≤ c by omega)
  have hv1 : ¬ c < 1 := by omega
  have hv2 : ¬ c < 2 := by omega
  have cases : (b=0 ∧ z=0) ∨ (b=0 ∧ z=1) ∨ (b=1 ∧ z=0) ∨
    (b=0 ∧ z=2) ∨ (b=1 ∧ z=1) ∨ (b=2 ∧ z=0) := by omega
  rcases cases with ⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩ <;>
    norm_num [f, phi, hv1, hv2] at hq ⊢ <;> linarith only [hcr2, hq]

private theorem markedParent (c b z : ℕ) (hc : b+z ≤ c) (hp : 1 ≤ c)
    (q : ℝ) (hq : (1/2:ℝ)^(b+z) ≤ q) (hs : c = 1 → q = 1) :
    1 - q/4 ≤ pathJ c 1 b z := by
  have hc' : (b:ℝ)+z ≤ c := by exact_mod_cast hc
  have h : 0 ≤ (c:ℝ)-b-z := by linarith
  have hw : 0 ≤ ((c:ℝ)-b-z)*(1/2:ℝ)^(b+z)/4 := by positivity
  have he : 0 ≤ extra c (b+1) := by unfold extra; split <;> norm_num
  have hb : (0:ℝ) ≤ b := Nat.cast_nonneg _
  have h0 : 0 ≤ q := le_trans (by positivity) hq
  unfold pathJ balance
  rw [if_neg (by decide : ¬ (1:ℕ) = 0)]
  by_cases hi : 1 ≤ z
  · have hr : (1:ℝ) ≤ z := by exact_mod_cast hi
    have hf := f_mono (show 1 ≤ b+1 by omega)
    rw [show f 1 = 1/2 by norm_num [f]] at hf
    linarith only [hr, hb, hf, hw, he, h0, f_le (b+z), phi_nonneg c (b+1)]
  have hz : z=0 := by omega
  subst z
  by_cases h2 : 2 ≤ b
  · have hbr : (2:ℝ) ≤ b := by exact_mod_cast h2
    have hf : f (b+1) = 1/2+f b/2 := by unfold f; rw [pow_succ]; ring
    norm_num at hw ⊢
    linarith only [hbr, hf, hw, he, h0, phi_nonneg c (b+1)]
  rcases (show b=0 ∨ b=1 by omega) with rfl|rfl
  · have hr : (1:ℝ) ≤ c := by exact_mod_cast hp
    have hv : ¬c < 1 := by omega
    norm_num [phi, hv, f] at he hq ⊢
    linarith only [hq, hr, he]
  by_cases hc1 : c = 1
  · have hq' := hs hc1
    subst c
    norm_num [G, phi, f, extra, hq']
  have hv : ¬ c < 2 := by omega
  norm_num [phi, f, hv] at hw he ⊢
  linarith only [hw, he, h0]

/-- Path inequality for a nonseed at every Boolean corner. The parent
indicator a forces y=1 when marked. No bound on the degree is imposed. -/
theorem pathCorner (c a b z : ℕ) (y q : ℝ)
    (ha : a ≤ 1) (hc : b+z ≤ c) (hp : 1 ≤ c)
    (hy : y = 0 ∨ y = 1) (hya : a = 1 → y = 1)
    (hq : (1/2:ℝ)^(b+z) ≤ q) (hs : c = 1 → q = 1) :
    1/2 + ((1-(1-y/2)*q) - (1-(a:ℝ))*y)/2 ≤
    pathJ c a b z + (1-y)*pathW c b z := by
  rcases (show a=0 ∨ a=1 by omega) with rfl|rfl
  · rcases hy with rfl|rfl
    · norm_num
      linarith only [noParent c b z hc hp q hq hs]
    have h0 : 0 ≤ q := le_trans (by positivity) hq
    have he : 0 ≤ extra c (b+0) := by unfold extra; split <;> norm_num
    have hh : G c ≤ pathJ c 0 b z := by
      unfold pathJ
      linarith only [corner c 0 b z (by omega) hc, he]
    norm_num
    by_cases h1 : c=1
    · have hq' := hs h1
      subst c
      norm_num [G] at hh
      linarith only [hh, hq']
    have hg : 1/2 ≤ G c := by
      unfold G
      rw [if_neg (by omega), if_neg (by omega)]
      split <;> norm_num
    linarith only [h0, hh, hg]
  · rw [hya rfl]
    norm_num
    linarith only [markedParent c b z hc hp q hq hs]

#print axioms newPenalty
#print axioms pathCorner
end
end TreeCorners
