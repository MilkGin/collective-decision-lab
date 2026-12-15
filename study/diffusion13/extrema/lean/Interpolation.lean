import Corners
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith

/-! Arbitrary finite lists of child messages at nonroot vertices below depth one.
The interpolation identity is algebraic. No independence assumption on the
entries of the list is needed. -/
namespace TreeCorners
noncomputable section

def miss : List ℝ → ℝ
  | [] => 1
  | w :: ws => (1 - w / 2) * miss ws

/-- Sum of (1-w_i) times the product of all factors except the i-th one. -/
def spare : List ℝ → ℝ
  | [] => 0
  | w :: ws => (1 - w) * miss ws + (1 - w / 2) * spare ws

def noneOn : List ℝ → ℝ
  | [] => 1
  | w :: ws => (1 - w) * noneOn ws

def up (b z : ℕ) (ws : List ℝ) : ℝ :=
  1 - (1/2 : ℝ)^(b+z) * miss ws

/-- z children already fixed to one. Remaining children omitted from ws
are fixed to zero and each contributes a full term to the spare sum. -/
def localBalance (c a b z : ℕ) (ws : List ℝ) : ℝ :=
  (b : ℝ)/2 + f (b+a) + phi c (b+a) + 3*((z : ℝ)+ws.sum)/2
  + (1/2 : ℝ)^(b+z) * (((c : ℝ)-b-z-ws.length) * miss ws + spare ws)/4
  - G c - up b z ws / 2 - (if a = 0 then 3 * up b z ws / 2 else 1/2)

theorem splitChild (c a b z : ℕ) (w : ℝ) (ws : List ℝ) :
    localBalance c a b z (w :: ws) =
    (1-w) * localBalance c a b z ws + w * localBalance c a b (z+1) ws := by
  simp only [localBalance, up, miss, spare, List.sum_cons, List.length_cons,
    Nat.cast_succ, ← Nat.add_assoc, pow_succ]
  split <;> ring

theorem emptyBalance (c a b z : ℕ) :
    localBalance c a b z [] = balance c a b z := by
  simp only [localBalance, up, miss, spare, List.sum_nil, List.length_nil,
    Nat.cast_zero, balance, f]
  split <;> ring

def residual (b a z : ℕ) (ws : List ℝ) : ℝ :=
  if b+a+z = 0 then noneOn ws else 0

theorem splitResidual (b a z : ℕ) (w : ℝ) (ws : List ℝ) :
    residual b a z (w :: ws) =
    (1-w) * residual b a z ws + w * residual b a (z+1) ws := by
  have hp : b+a+(z+1) ≠ 0 := by omega
  simp only [residual, if_neg hp, noneOn]
  split <;> ring

theorem interpolated (c a b z : ℕ) (ws : List ℝ)
    (hw : ∀ x ∈ ws, 0 ≤ x ∧ x ≤ 1) (ha : a ≤ 1)
    (hc : b + z + ws.length ≤ c) :
    0 ≤ localBalance c a b z ws ∧
    (1 ≤ c → (1 - residual b a z ws)/8 ≤ localBalance c a b z ws) := by
  induction ws generalizing z with
  | nil =>
    rw [emptyBalance]
    have hz : b+z ≤ c := by simpa using hc
    refine ⟨corner c a b z ha hz, ?_⟩
    intro hpos
    by_cases he : b + a + z = 0
    · simpa [residual, he, noneOn] using corner c a b z ha hz
    · simpa [residual, he] using margin c a b z ha hz hpos (by omega)
  | cons w ws ih =>
    rw [List.length_cons] at hc
    have hr : ∀ x ∈ ws, 0 ≤ x ∧ x ≤ 1 :=
      fun x hx => hw x (List.mem_cons_of_mem _ hx)
    obtain ⟨hw0, hw1⟩ := hw w (by simp)
    obtain ⟨h0, s0⟩ := ih z hr (by omega)
    obtain ⟨h1, s1⟩ := ih (z+1) hr (by omega)
    rw [splitChild, splitResidual]
    have hw' := sub_nonneg.mpr hw1
    refine ⟨add_nonneg (mul_nonneg hw' h0) (mul_nonneg hw0 h1), ?_⟩
    intro hp
    linarith only [mul_le_mul_of_nonneg_left (s0 hp) hw',
      mul_le_mul_of_nonneg_left (s1 hp) hw0]

/-- The exact balance used in the transfer proof, with all nonseed
children displayed and no degree bound. -/
theorem transfer (c a b : ℕ) (ws : List ℝ)
    (hw : ∀ x ∈ ws, 0 ≤ x ∧ x ≤ 1) (ha : a ≤ 1) (hc : c = b + ws.length) :
    let u := 1 - (1/2 : ℝ)^b * miss ws
    let J := (b : ℝ)/2 + f (b+a) + phi c (b+a) + 3*ws.sum/2
      + (1/2 : ℝ)^b * spare ws / 4 - G c - u/2
      - (if a = 0 then 3*u/2 else 1/2)
    0 ≤ J ∧ (1 ≤ c → (1 - (if b+a = 0 then noneOn ws else 0))/8 ≤ J) := by
  have hd : (c : ℝ) - b - (ws.length : ℝ) = 0 := by
    rw [hc, Nat.cast_add]
    ring
  simpa [localBalance, up, residual, hd] using interpolated c a b 0 ws hw ha (by omega)

#print axioms transfer
end
end TreeCorners
