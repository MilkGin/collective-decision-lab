; Universal implications for the comb packing and the precision transition.
(set-logic QF_NRA)
(define-fun pos ((x Real)) Real (ite (> x 0) x 0))
(define-fun minimum ((x Real) (y Real)) Real (ite (< x y) x y))
(declare-const L Real)
(declare-const lam Real)
(declare-const c Real)
(declare-const t Real)
(declare-const logn Real)
; lam = ln(1/p), c = 3 ln v, logn = ln n. The identity works more generally.
(echo "prove saturation-split")
(push 1)
(assert (and (> lam 0) (> c 0) (>= t 0) (>= logn 0)))
(check-sat)
(assert (not (=
   (+ (minimum logn (pos (- L (* lam t))))
      (minimum (* c t) (pos (- L (* lam t) logn))))
   (- (pos (- L (* lam t))) (pos (- L logn (* (+ lam c) t)))))))
(check-sat)
(pop 1)

(declare-const n Real)
(declare-const eps Real)
(declare-const f0 Real)
(declare-const f1 Real)
(declare-const g0 Real)
(declare-const g1 Real)
(assert (and (> n 0) (> eps 0) (<= 0 f0) (<= f0 1) (<= 0 g0) (<= g0 1)
             (<= 0 f1) (<= f1 1) (<= 0 g1) (<= g1 1)))
(define-fun close ((a Real) (b Real) (radius Real)) Bool
   (and (<= (- a b) radius) (<= (- b a) radius)))

; f0,f1 and g0,g1 are successive coverages. For a comb of 2n nodes,
; an oriented count increment gap above 8n eps forces separation.
(echo "prove two-date-packing")
(push 1)
(assert (and (<= f0 f1) (<= g0 g1)
             (> (* 2 n (- (- f1 f0) (- g1 g0))) (* 8 n eps))))
(check-sat)
(assert (and (close f0 g0 (* 2 eps)) (close f1 g1 (* 2 eps))))
(check-sat)
(pop 1)

; Here f0,f1 are two layouts at probability p, g0,g1 the same layouts
; at q. A uniform error eps/2 yields diameter transfer in both directions.
(echo "prove perturbed-probabilities")
(push 1)
(assert (and (close f0 g0 (/ eps 2)) (close f1 g1 (/ eps 2))))
(check-sat)
(assert (not (and (=> (close f0 f1 (* 2 eps)) (close g0 g1 (* 3 eps)))
                  (=> (close g0 g1 eps) (close f0 f1 (* 2 eps))))))
(check-sat)
(pop 1)

; Precision induction for the signed coefficient net.
; x is the previous exponent, y the updated one. The limit b obeys
; (1+eta)b = 1-tau. The step spends exactly exponent 1-tau.
(declare-const m Real)
(declare-const tau Real)
(declare-const eta Real)
(declare-const x Real)
(declare-const y Real)
(declare-const b Real)
(echo "prove net-exponent-step")
(push 1)
(assert (and (>= m 1) (< 0 tau) (< tau 1) (> eta 0)
             (= (* (+ 1 eta) b) (- 1 tau)) (<= 0 x) (< x b)
             (= (* (+ m 1 eta) y) (+ (- 1 tau) (* m x)))))
(check-sat)
(assert (not (and (< x y) (< y b)
        (= (- (* (+ m 1 eta) y) (* m x)) (- 1 tau)))))
(check-sat)
(pop 1)
