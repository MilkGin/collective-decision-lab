import Deficit

/-! Last analytic step in the uniform deadline bound. The charge for a
nearby second seed is needed precisely when d < t. The statement permits
any positive coefficients a and c supplied by the combinatorial argument. -/
namespace Deficit
open Real
noncomputable section

def H : ℝ := 1 / (2 * log 2)
def separation (N c d t : ℝ) := if d < t then c * N / exp (log 2 * d) else 0

theorem distanceCost (N c d t : ℝ) (hn : 0 < N) (hc : 0 < c) :
    min t (log N / log 2) / 2 ≤
    d/2 + separation N c d t + max 0 (H * (log H - log c - 1)) := by
  have hh : 0 < H := by unfold H; positivity
  unfold separation
  split
  next h =>
    have h0 : 0 < c*N/(H * exp (log 2 * d)) := by positivity
    have h1 := log_le_sub_one_of_pos h0
    rw [log_div (by positivity) (by positivity), log_mul hc.ne' hn.ne',
        log_mul hh.ne' (exp_pos _).ne', log_exp] at h1
    have h3 : H*(c*N/(H * exp (log 2*d))) = c*N/exp (log 2*d) := by
      field_simp
      ring
    have h4 : H * log 2 * d = d/2 := by
      unfold H
      field_simp
      ring
    have h5 : H*log N = log N/log 2/2 := by
      unfold H
      rw [div_mul_eq_mul_div, one_mul, div_div, mul_comm (2 : ℝ)]
    linarith only [mul_le_mul_of_nonneg_left h1 hh.le, h3, h4, h5,
      min_le_right t (log N/log 2), le_max_right 0 (H * (log H - log c - 1))]
  next h =>
    linarith only [le_of_not_gt h, min_le_left t (log N/log 2),
      le_max_left 0 (H * (log H - log c - 1))]

theorem uniformBound (N D K a c q L S X R d t : ℝ)
    (hN : 1 < N) (hk : 0 < K) (ha : 0 < a) (hc : 0 < c)
    (hl : log N / 2 ≤ L) (hx : 0 ≤ X) (hr : 0 ≤ R)
    (hroot : L ≤ log 2 * (3 * R / 4 + 335 * S))
    (hslack : X + R / (8192 * exp (2 * log 2 * X)) ≤ S)
    (hdef : K*L + S + a*N/exp L + d/2 + separation N c d t ≤ D+q) :
    K*log N + log (log N)/(2 * log 2) + min t (log N/log 2) / 2 ≤
    D + q + K * (log K - log a - 1) + log 12958 / (2 * log 2) +
    max 0 (H * (log H - log c - 1)) := by
  have h := secondTerm N (D - d/2 - separation N c d t) K a q L S X R
    hN hk ha hl hx hr hroot hslack (by linarith only [hdef])
  linarith only [h, distanceCost N c d t (by linarith) hc]

#print axioms uniformBound
end
end Deficit
