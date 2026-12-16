; Arbitrary real coverage fraction f, cost c and Boolean decision.
; A fixed deadline gives extrema low and high in one message class.
(set-logic QF_LRA)
(declare-const low Real)
(declare-const high Real)
(declare-const eps Real)
(declare-const c Real)
(declare-const f Real)
(declare-const accept Bool)
(assert (and (<= 0 low) (<= low f) (<= f high) (<= high 1)))
(assert (and (<= 0 c) (<= c 1) (<= 0 eps)))
(define-fun mid () Real (/ (+ low high) 2))
(define-fun loss ((v Real) (cost Real) (take Bool)) Real
  (ite take (ite (< v cost) (- cost v) 0)
            (ite (> v cost) (- v cost) 0)))

; No shared binary action can keep both regrets within eps at the midpoint.
(echo "prove diameter-necessity")
(push 1)
(assert (> (- high low) (* 2 eps)))
(check-sat)
(assert (not (and (<= 0 mid) (<= mid 1)
                  (or (> (loss low mid accept) eps) (> (loss high mid accept) eps)))))
(check-sat)
(pop 1)

; The midpoint threshold works for every coverage in the closed interval.
(echo "prove diameter-sufficiency")
(push 1)
(assert (<= (- high low) (* 2 eps)))
(check-sat)
(assert (not (<= (loss f c (<= c mid)) eps)))
(check-sat)
(pop 1)

; At equality the midpoint does not separate the two endpoints.
(echo "witness equality-is-allowed")
(push 1)
(assert (and (= low 0) (= high 1) (= eps (/ 1 2))))
(check-sat)
(assert (and (= (- high low) (* 2 eps))
             (<= (loss low mid true) eps) (<= (loss high mid true) eps)
             (<= (loss low mid false) eps) (<= (loss high mid false) eps)))
(check-sat)
(pop 1)

; Replacing the midpoint by the lower endpoint can cause too much regret.
(echo "witness lower-endpoint-rule-fails")
(push 1)
(assert (and (= low 0) (= high 1) (= f high) (= c (/ 1 4)) (= eps (/ 1 2))))
(check-sat)
(assert (and (<= (- high low) (* 2 eps)) (> (loss f c (<= c low)) eps)))
(check-sat)
(pop 1)
