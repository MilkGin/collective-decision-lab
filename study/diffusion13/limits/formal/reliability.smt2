; Algebra in reliability.tex. Probabilities, exponents and counts are real.
(set-logic QF_NRA)
(declare-const p Real)
(assert (and (> p 0) (< p 1)))
(define-fun a () Real (- 1 p))
(define-fun g2 () Real (- 1 (* p p)))
(define-fun g3 () Real (- (+ a (* a a)) (* a a a)))
(define-fun g4 () Real (- (* 2 a a) (* a a a a)))

; Strictness excludes internal degree 3, 4, and the high-degree case
; from equality in the deletion proof. The last comparison gives
; g2^5 < a^2, hence 2 kappa_1/5 < kappa_2.
(echo "prove two-terminal-deletion")
(push 1)
(assert (>= (* 2 p) 1))
(check-sat)
(assert (not (and (> g3 (* g2 g2)) (> g4 (* g2 g2 g2))
                  (< (* g2 g2 g2 g2 g2) (* a a)))))
(check-sat)
(pop 1)

; The high-degree comparison alone fails for some p below one half.
(echo "witness high-degree-step-small-p")
(push 1)
(assert (= p (/ 1 4)))
(check-sat)
(assert (> (* g2 g2 g2 g2 g2) (* a a)))
(check-sat)
(pop 1)

; x is unconditional reach, y conditional on the other supports failing.
; The retained bundle succeeds with probability f, the full one with F.
(declare-const x Real)
(declare-const y Real)
(declare-const f Real)
(declare-const F Real)
(define-fun miss ((u Real) (v Real)) Real (- 1 (* u v)))
(echo "prove bundle-restoration")
(push 1)
(assert (and (<= 0 y) (<= y x) (<= x 1) (<= 0 f) (<= f F) (< F 1)))
(check-sat)
(assert (not (and (> (miss y f) 0) (> (miss x f) 0)
                  (>= (* (miss y F) (miss x f)) (* (miss x F) (miss y f))))))
(check-sat)
(pop 1)

; y is now the probability P_i that all other supports fail to reach
; their center. F is f_s, at least p. The center and support suffice.
(echo "prove grouped-gain")
(push 1)
(assert (and (<= 0 y) (<= y 1) (<= p F) (<= F 1)))
(check-sat)
(assert (not (>= (+ (* p F y) (* (- 1 F) p (- 1 y))) (* p p (- 1 F)))))
(check-sat)
(pop 1)

; At p=1/2 write R=d+2Z+W. L is the reliability exponent.
; Only K>0 is needed for these implications. Substitute K=ln(4/3).
(declare-const Q Real)
(declare-const R Real)
(declare-const K Real)
(declare-const L Real)
(declare-const lam Real)
(assert (and (= (* 2 p) 1) (> K 0) (> L 0) (>= Q 0) (>= R 0)
             (>= lam 0) (< R (+ Q (* 2 lam L)))))
(echo "prove rank-any-radius")
(push 1)
(assert (<= (* 25 L) (+ (* 25 K Q) (* 16 K R))))
(check-sat)
(assert (not (> (* 41 K Q) (* L (- 25 (* 32 K lam))))))
(check-sat)
(pop 1)

(echo "prove rank-large-radius")
(push 1)
(assert (<= (* 7 L) (+ (* 7 K Q) (* 4 K R))))
(check-sat)
(assert (not (> (* 11 K Q) (* L (- 7 (* 8 K lam))))))
(check-sat)
(pop 1)
