import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity

/-! The analytic end of the second-term bound. The inputs are explicit finite
inequalities. The graph reduction is a separate obligation in the paper. -/
namespace Deficit
open Real

theorem logTwo : 1 ≤ 2 * log 2 ∧ log 2 ≤ 1 := by
  have h := log_le_sub_one_of_pos (show (0 : ℝ) < 2⁻¹ by norm_num)
  rw [log_inv] at h
  constructor
  · norm_num at h
    linarith
  · linarith [log_le_sub_one_of_pos (show (0 : ℝ) < 2 by norm_num)]

theorem grows (x : ℝ) (hx : 0 ≤ x) : x ≤ exp (2 * log 2 * x) := by
  have h := mul_le_mul_of_nonneg_right logTwo.1 hx
  linarith only [h, add_one_le_exp (2 * log 2 * x)]

/-- R counts retained terminals, X is the largest local nonseed balance,
S is total slack, and L is the unlimited root failure exponent. -/
theorem compression (L S X R : ℝ)
    (hx : 0 ≤ X) (hr : 0 ≤ R)
    (hroot : L ≤ log 2 * (3 * R / 4 + 335 * S))
    (hslack : X + R / (8192 * exp (2 * log 2 * X)) ≤ S) :
    L ≤ 6479 * exp (2 * log 2 * S) := by
  have hh : 0 ≤ R / (8192 * exp (2 * log 2 * X)) := by positivity
  have hxs : 0 ≤ S-X := by linarith
  have hs : 0 ≤ S := by linarith
  have hh' := (div_le_iff (by positivity : 0 < 8192 * exp (2 * log 2 * X))).mp
    (show R / (8192 * exp (2 * log 2 * X)) ≤ S-X by linarith)
  have hr' : R ≤ 8192 * exp (2 * log 2 * S) := by
    calc
      R ≤ (S-X) * (8192 * exp (2 * log 2 * X)) := hh'
      _ ≤ exp (2*log 2*(S-X)) * (8192 * exp (2 * log 2 * X)) :=
        mul_le_mul_of_nonneg_right (grows (S-X) hxs) (by positivity)
      _ = 8192 * exp (2 * log 2 * S) := by
        rw [mul_left_comm, ← exp_add]
        ring_nf
  have h1 := mul_le_mul_of_nonneg_right logTwo.2
    (show 0 ≤ 3 * R / 4 + 335 * S by positivity)
  linarith only [h1, hr', hroot, grows S hs]

/-- The full result of eliminating the free hub parameters S, X, R and L.
The constants K and a can be any positive reals. q is the allowed additive
debt, including the cycle charge when using the spanning tree reduction. -/
theorem secondTerm (N D K a q L S X R : ℝ)
    (hN : 1 < N) (hk : 0 < K) (ha : 0 < a)
    (hl : log N / 2 ≤ L)
    (hx : 0 ≤ X) (hr : 0 ≤ R)
    (hroot : L ≤ log 2 * (3 * R / 4 + 335 * S))
    (hslack : X + R / (8192 * exp (2 * log 2 * X)) ≤ S)
    (hdef : K * L + S + a*N / exp L ≤ D+q) :
    K * log N + log (log N) / (2 * log 2) ≤
    D + q + K * (log K - log a - 1) + log 12958 / (2 * log 2) := by
  have hn : 0 < N := by linarith
  have hb : 0 < 2 * log 2 := by linarith [logTwo.1]
  have h0 : 0 < a*N/(K * exp L) := by positivity
  have h1 := log_le_sub_one_of_pos h0
  rw [log_div (by positivity) (by positivity), log_mul ha.ne' hn.ne',
      log_mul hk.ne' (exp_pos _).ne', log_exp] at h1
  have h2 := mul_le_mul_of_nonneg_left h1 hk.le
  have h3 : K * (a * N / (K * exp L)) = a*N / exp L := by
    field_simp
    ring
  have h4 : log (log N) ≤ log 12958 + 2 * log 2 * S := by
    have h5 : log N ≤ 12958 * exp (2 * log 2 * S) := by
      linarith only [hl, compression L S X R hx hr hroot hslack]
    have h6 := log_le_log (log_pos hN) h5
    rwa [log_mul (by norm_num) (exp_pos _).ne', log_exp] at h6
  have h7 : log (log N)/(2*log 2) ≤ log 12958/(2*log 2) + S := by
    rw [div_le_iff hb, add_mul, div_mul_cancel₀ _ hb.ne']
    linarith only [h4]
  linarith only [h2, h3, h7, hdef]

#print axioms secondTerm
end Deficit
