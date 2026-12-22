import Mathlib.Data.Real.Basic
import Mathlib.Data.Fin.VecNotation
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity

/-!
# Core definitions for Theorem B (K = 2, floor 3/5, m = 1 audit label)

A world is a joint distribution of a binary label `Y` and two binary votes
`V₁, V₂`.  The four vote states `00, 01, 10, 11` are indexed `0, 1, 2, 3`
(first bit = `V₁`, second bit = `V₂`).  We write

* `u v = P(Y = 1, V = v)`, `w v = P(Y = 0, V = v)`;
* the public prior over vote pairs is `p v = u v + w v`.

Actions are `MAJ` (majority with a fair coin on a 1–1 tie), `J1`, `J2`
(follow judge 1 or judge 2).  `s a v` is the probability that action `a`
outputs `1` in vote state `v`.
-/

noncomputable section

namespace JudgeMinimax

/-- The three available actions. -/
inductive Action : Type
  | MAJ | J1 | J2
  deriving DecidableEq

/-- Vote states: 0 = 00, 1 = 01, 2 = 10, 3 = 11. -/
abbrev State := Fin 4

/-- Probability that action `a` outputs `1` in vote state `v`. -/
def s : Action → State → ℝ
  | .MAJ => (![0, 1 / 2, 1 / 2, 1] : State → ℝ)
  | .J1  => (![0, 0, 1, 1] : State → ℝ)
  | .J2  => (![0, 1, 0, 1] : State → ℝ)

/-- A world: joint masses `u v = P(Y = 1, V = v)` and `w v = P(Y = 0, V = v)`. -/
structure World where
  u : State → ℝ
  w : State → ℝ

/-- Accuracy of action `a` in world `P`:
`∑_v [u_v · s_a(v) + w_v · (1 - s_a(v))]`. -/
def acc (P : World) (a : Action) : ℝ :=
  ∑ v : State, (P.u v * s a v + P.w v * (1 - s a v))

/-- Feasible worlds of the main class `W_K` for `K = 2` with floor `3/5`:
nonnegative masses, balanced prior `P(Y = 1) = P(Y = 0) = 1/2`, and both
judges' marginal accuracy at least `3/5`. -/
def IsWorld (P : World) : Prop :=
  (∀ v, 0 ≤ P.u v) ∧ (∀ v, 0 ≤ P.w v) ∧
  (∑ v : State, P.u v = 1 / 2) ∧ (∑ v : State, P.w v = 1 / 2) ∧
  acc P .J1 ≥ 3 / 5 ∧ acc P .J2 ≥ 3 / 5

end JudgeMinimax

end
