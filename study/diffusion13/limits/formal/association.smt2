; Harris's inequality for decreasing events, one conditioning step.
; The conditional joint lower bounds encode the two induction hypotheses.
(set-logic QF_NRA)
(declare-const p Real)
(assert (and (< 0 p) (< p 1)))
(declare-const f0 Real)
(declare-const f1 Real)
(declare-const g0 Real)
(declare-const g1 Real)
(declare-const h0 Real)
(declare-const h1 Real)
(define-fun feasible ((f Real) (g Real) (h Real)) Bool
  (and (<= 0 h) (<= h f) (<= h g) (<= f 1) (<= g 1)
       (<= (+ f g) (+ 1 h)) (>= h (* f g))))
(define-fun mix ((x Real) (y Real)) Real (+ (* (- 1 p) x) (* p y)))
(define-fun joint () Real (mix h0 h1))
(define-fun separate () Real (* (mix f0 f1) (mix g0 g1)))
(assert (and (feasible f0 g0 h0) (feasible f1 g1 h1)))

(echo "prove harris-conditioning")
(push 1)
(assert (and (>= f0 f1) (>= g0 g1)))
(check-sat)
(assert (not (>= joint separate)))
(check-sat)
(pop 1)

(echo "witness opposite-monotonicities")
(push 1)
(assert (and (= p (/ 1 2)) (= f0 0) (= f1 1) (= g0 1) (= g1 0)))
(check-sat)
(assert (< joint separate))
(check-sat)
(pop 1)

; Two length-two routes share the conditioned edge. The conditional
; failures are independent on each slice, the unconditional ones are not.
(echo "witness shared-edge-failures")
(push 1)
(assert (and (= p (/ 1 2)) (= f0 1) (= g0 1) (= h0 1)
             (= f1 (/ 1 2)) (= g1 (/ 1 2)) (= h1 (/ 1 4))))
(check-sat)
(assert (and (= joint (/ 5 8)) (= separate (/ 9 16)) (> joint separate)))
(check-sat)
(pop 1)

; Threshold truncation. s is the probability of observing a cheap frontier.
; c is the conditional floor on complete failure, b an upper bound for
; conditional late success. Both bounds are supplied by the exploration.
(declare-const s Real)
(declare-const c Real)
(declare-const b Real)
(declare-const dead Real)
(declare-const late Real)
(echo "prove relative-tail-transfer")
(push 1)
(assert (and (<= 0 s) (<= s 1) (< 0 c) (<= c 1) (<= 0 b) (<= b 1)))
(assert (and (>= dead (* s c)) (<= late (* s b)) (<= 0 late) (<= (+ dead late) 1)))
(check-sat)
(assert (not (<= (* late c) (* dead b))))
(check-sat)
(pop 1)

; One induction step for surviving separated observation times.
; Current observation probability s is bounded by b, next by s - fail.
(declare-const fail Real)
(declare-const next Real)
(echo "prove observation-survival")
(push 1)
(assert (and (<= 0 s) (<= s b) (<= b 1) (< 0 c) (<= c 1)))
(assert (and (>= fail (* c s)) (<= 0 next) (<= next (- s fail))))
(check-sat)
(assert (not (<= next (* b (- 1 c)))))
(check-sat)
(pop 1)
