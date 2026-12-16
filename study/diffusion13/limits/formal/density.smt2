; The positive-density variational bound, scalar steps for any real p.
(set-logic QF_NRA)
(declare-const p Real)
(assert (and (< 0 p) (< p 1)))

; Dilution gives y M(x) >= x M(y) + (y-x) p.
; Last-edge charging gives M(y) <= p(1+y).
(declare-const x Real)
(declare-const y Real)
(declare-const Mx Real)
(declare-const My Real)
(echo "prove density-lipschitz")
(push 1)
(assert (and (<= 0 x) (< x y) (<= p Mx) (<= Mx My) (<= My 1)))
(assert (>= (* y Mx) (+ (* x My) (* (- y x) p))))
(assert (<= My (* p (+ 1 y))))
(check-sat)
(assert (not (<= (- My Mx) (* p (- y x)))))
(check-sat)
(pop 1)

; M is evaluated at rho and T at rho+(k-1)/N.
; g = F_infinity - F_0. k >= 1 seeds, N total vertices.
(declare-const N Real)
(declare-const k Real)
(declare-const g Real)
(declare-const M Real)
(declare-const T Real)
(assert (and (>= N k) (>= k 1) (>= g 0) (<= (+ (* N g) k) N)))
(assert (and (<= p M) (<= M T) (<= T 1) (<= (* N (- T M)) (* p (- k 1)))))
(echo "prove strict-root-contraction")
(push 1)
(assert (<= (+ (* N g) (* p k)) (* N T)))
(check-sat)
(assert (not (and (<= (* N g) (- (* N M) p)) (< g M))))
(check-sat)
(pop 1)

; Scalar countermodel only. Removing the pk padding term leaves the
; inequality too weak, even with all the other scalar restrictions.
(echo "witness padding-cannot-be-dropped")
(push 1)
(assert (and (= p (/ 1 2)) (= N 8) (= k 2)
             (= M (/ 1 2)) (= T (/ 9 16)) (= g T)))
(assert (<= (* N g) (* N T)))
(check-sat)
(assert (> g M))
(check-sat)
(pop 1)
