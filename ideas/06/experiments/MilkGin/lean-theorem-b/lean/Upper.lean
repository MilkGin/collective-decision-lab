import Core

/-!
# Upper bound: the single-sample rule `Ytie` has regret at most 3/25

For every feasible world `P` of the class `W_K` with `K = 2` and floor `3/5`,
the rule `Ytie` — on a unanimous vote output `MAJ`, on a split vote output
the judge whose vote agrees with the observed label `Y` — has regret at most
`3/25`.  This is the upper-bound half of Theorem B.
-/

noncomputable section

namespace JudgeMinimax

/-- A sample outcome: observed label `Y : Bool` (`true` = 1) and vote state. -/
abbrev Obs := Bool × State

/-- The sample rule `Ytie` of Theorem B.
Order `(Y = 1, v = 00, 01, 10, 11; Y = 0, v = 00, 01, 10, 11)` gives
`MAJ, J2, J1, MAJ, MAJ, J1, J2, MAJ`: unanimous ⇒ `MAJ`, split ⇒ the judge
whose vote equals the observed label. -/
def ytie (o : Obs) : Action :=
  if o.1 then
    (if o.2 = 0 then .MAJ else if o.2 = 1 then .J2 else if o.2 = 2 then .J1 else .MAJ)
  else
    (if o.2 = 0 then .MAJ else if o.2 = 1 then .J1 else if o.2 = 2 then .J2 else .MAJ)

/-- Expected accuracy of a deterministic rule `r` under the single sample
`(Y, V)` with `P(Y = 1, V = v) = u v` and `P(Y = 0, V = v) = w v`. -/
def expAcc (P : World) (r : Obs → Action) : ℝ :=
  ∑ v : State, (P.u v * acc P (r (true, v)) + P.w v * acc P (r (false, v)))

/-- Accuracy of the best fixed action in world `P`. -/
def bestAcc (P : World) : ℝ := max (acc P .MAJ) (max (acc P .J1) (acc P .J2))

/-- Regret of a deterministic single-sample rule in world `P`. -/
def regret (P : World) (r : Obs → Action) : ℝ := bestAcc P - expAcc P r

/-! ### Expansions of the three action accuracies and of `expAcc P ytie` -/

lemma acc_MAJ_eq (P : World) :
    acc P .MAJ = P.w 0 + (P.u 1 + P.w 1) / 2 + (P.u 2 + P.w 2) / 2 + P.u 3 := by
  simp [acc, s, Fin.sum_univ_four]
  ring

lemma acc_J1_eq (P : World) :
    acc P .J1 = (P.u 2 + P.u 3) + (P.w 0 + P.w 1) := by
  simp [acc, s, Fin.sum_univ_four]
  ring

lemma acc_J2_eq (P : World) :
    acc P .J2 = (P.u 1 + P.u 3) + (P.w 0 + P.w 2) := by
  simp [acc, s, Fin.sum_univ_four]
  ring

lemma expAcc_ytie_eq (P : World) :
    expAcc P ytie = (P.u 0 + P.u 3 + P.w 0 + P.w 3) * acc P .MAJ
      + (P.u 2 + P.w 1) * acc P .J1
      + (P.u 1 + P.w 2) * acc P .J2 := by
  simp [expAcc, ytie, Fin.sum_univ_four]
  ring

/-! ### Algebraic core of the upper bound -/

/-- If `|t| ≤ 2/5` then both `t/2` and `-t/2` are at most `t^2/2 + 3/25`. -/
lemma key_bound (t : ℝ) (h1 : -(2 / 5) ≤ t) (h2 : t ≤ 2 / 5) :
    t / 2 ≤ t ^ 2 / 2 + 3 / 25 ∧ -(t / 2) ≤ t ^ 2 / 2 + 3 / 25 := by
  constructor
  · have h : (1 / 10 : ℝ) ≤ 1 / 2 - t := by linarith
    have hsq : (1 / 10 : ℝ) * (1 / 10) ≤ (1 / 2 - t) * (1 / 2 - t) :=
      mul_le_mul h h (by norm_num) (by linarith)
    nlinarith [hsq]
  · have h : (1 / 10 : ℝ) ≤ 1 / 2 + t := by linarith
    have hsq : (1 / 10 : ℝ) * (1 / 10) ≤ (1 / 2 + t) * (1 / 2 + t) :=
      mul_le_mul h h (by norm_num) (by linarith)
    nlinarith [hsq]

/-- Given the masses of two judges' accuracies, the `t`-parametrisation of
Theorem B yields regret `max m (max j1 j2) - e ≤ 3/25`. -/
lemma upper_alg (u0 u1 u2 u3 w0 w1 w2 w3 : ℝ)
    (hu0 : 0 ≤ u0) (hu1 : 0 ≤ u1) (hu2 : 0 ≤ u2) (_hu3 : 0 ≤ u3)
    (_hw0 : 0 ≤ w0) (hw1 : 0 ≤ w1) (hw2 : 0 ≤ w2) (hw3 : 0 ≤ w3)
    (hsu : u0 + u1 + u2 + u3 = 1 / 2) (hsw : w0 + w1 + w2 + w3 = 1 / 2)
    (hj1 : 3 / 5 ≤ u2 + u3 + (w0 + w1))
    (hj2 : 3 / 5 ≤ u1 + u3 + (w0 + w2)) :
    max (w0 + (u1 + w1) / 2 + (u2 + w2) / 2 + u3)
        (max (u2 + u3 + (w0 + w1)) (u1 + u3 + (w0 + w2)))
      - ((u0 + u3 + w0 + w3) * (w0 + (u1 + w1) / 2 + (u2 + w2) / 2 + u3)
        + (u2 + w1) * (u2 + u3 + (w0 + w1))
        + (u1 + w2) * (u1 + u3 + (w0 + w2))) ≤ 3 / 25 := by
  set m : ℝ := w0 + (u1 + w1) / 2 + (u2 + w2) / 2 + u3 with hm
  set j1 : ℝ := u2 + u3 + (w0 + w1) with hj1d
  set j2 : ℝ := u1 + u3 + (w0 + w2) with hj2d
  set A0 : ℝ := u0 + u3 + w0 + w3 with hA0d
  set A1 : ℝ := u2 + w1 with hA1d
  set A2 : ℝ := u1 + w2 with hA2d
  set t : ℝ := A1 - A2 with htd
  have hA : A0 + A1 + A2 = 1 := by rw [hA0d, hA1d, hA2d]; linarith
  have ht1 : j1 = m + t / 2 := by rw [hj1d, hm, htd, hA1d, hA2d]; ring
  have ht2 : j2 = m - t / 2 := by rw [hj2d, hm, htd, hA1d, hA2d]; ring
  have hAt : A1 - A2 = t := htd.symm
  have he : A0 * m + A1 * j1 + A2 * j2 = m + t ^ 2 / 2 := by
    rw [ht1, ht2]
    calc A0 * m + A1 * (m + t / 2) + A2 * (m - t / 2)
        = (A0 + A1 + A2) * m + (A1 - A2) * t / 2 := by ring
      _ = m + t * t / 2 := by rw [hA, hAt]; ring
      _ = m + t ^ 2 / 2 := by ring
  have hrel1 : 2 / 5 - t = (j2 - 3 / 5) + A2 + (u0 + w3) := by
    rw [hj2d, htd, hA1d, hA2d]; linarith
  have hrel2 : 2 / 5 + t = (j1 - 3 / 5) + A1 + (u0 + w3) := by
    rw [hj1d, htd, hA1d, hA2d]; linarith
  have hA1nn : 0 ≤ A1 := by rw [hA1d]; linarith
  have hA2nn : 0 ≤ A2 := by rw [hA2d]; linarith
  have huw : 0 ≤ u0 + w3 := by linarith
  have htle : t ≤ 2 / 5 := by linarith [hrel1, hj2, hA2nn, huw]
  have htge : -(2 / 5) ≤ t := by linarith [hrel2, hj1, hA1nn, huw]
  rw [he]
  have hkb := key_bound t htge htle
  have hm_le : m ≤ m + t ^ 2 / 2 + 3 / 25 := by linarith [sq_nonneg t]
  have hmax : max m (max j1 j2) ≤ m + t ^ 2 / 2 + 3 / 25 := by
    rw [ht1, ht2]
    exact max_le hm_le (max_le (by linarith [hkb.1]) (by linarith [hkb.2]))
  linarith

/-- **Upper bound of Theorem B.** For every feasible world `P ∈ W_K`
(`K = 2`, floor `3/5`), the single-sample rule `Ytie` has regret at most
`3/25`. -/
theorem ytie_regret_le (P : World) (hP : IsWorld P) : regret P ytie ≤ 3 / 25 := by
  obtain ⟨hu, hw, hsu, hsw, hj1, hj2⟩ := hP
  have hu4 : P.u 0 + P.u 1 + P.u 2 + P.u 3 = 1 / 2 := by
    have h := hsu; simp only [Fin.sum_univ_four] at h; linarith
  have hw4 : P.w 0 + P.w 1 + P.w 2 + P.w 3 = 1 / 2 := by
    have h := hsw; simp only [Fin.sum_univ_four] at h; linarith
  rw [acc_J1_eq] at hj1
  rw [acc_J2_eq] at hj2
  rw [regret, bestAcc, expAcc_ytie_eq, acc_MAJ_eq, acc_J1_eq, acc_J2_eq]
  exact upper_alg (P.u 0) (P.u 1) (P.u 2) (P.u 3) (P.w 0) (P.w 1) (P.w 2) (P.w 3)
    (hu 0) (hu 1) (hu 2) (hu 3) (hw 0) (hw 1) (hw 2) (hw 3) hu4 hw4 hj1 hj2

end JudgeMinimax

end
