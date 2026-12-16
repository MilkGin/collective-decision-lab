; All integer corner inequalities from constructions.tex (star-scalar).
; No degree bound. Multiply both sides by 256. When m=b+z >= 6,
; use 0 for the three nonnegative terms f(b+a), phi, W on the left
; and upper bound f(m) by 1 on the right. At m<6 every term is exact.
(set-logic QF_LIA)
(declare-const c Int)
(declare-const a Int)
(declare-const b Int)
(declare-const z Int)
(define-fun m () Int (+ b z))
(define-fun G () Int (ite (= c 0) 0 (ite (= c 1) 64 (ite (= c 2) 128 160))))
(define-fun phi ((k Int)) Int
   (ite (or (= k 0) (> k c)) 0 (ite (= k 1) 128 160)))
; F(k)=128(1-2^-k) on k=0,...,6. The last branch is unused for k>6.
(define-fun F ((k Int)) Int
   (ite (= k 0) 0 (ite (= k 1) 64 (ite (= k 2) 96 (ite (= k 3) 112
   (ite (= k 4) 120 (ite (= k 5) 124 126)))))))
(define-fun W ((n Int)) Int
   (ite (= m 0) (* 64 n) (ite (= m 1) (* 32 n) (ite (= m 2) (* 16 n)
   (ite (= m 3) (* 8 n) (ite (= m 4) (* 4 n) (* 2 n)))))))
(define-fun lhs () Int
   (+ (* 128 b) (* 384 z)
      (ite (< m 6) (+ (* 2 (F (+ b a))) (phi (+ b a)) (W (- c m))) 0)))
(define-fun U () Int (ite (< m 6) (F m) 128))
(define-fun rhs () Int (+ G U (ite (= a 0) (* 3 U) 128)))
(echo "prove all-tree-corners")
(push 1)
(assert (and (<= 0 a) (<= a 1) (<= 0 z) (<= 0 b) (<= m c)))
(check-sat)
(assert (< lhs rhs))
(check-sat)
(pop 1)

; Quantitative margin for corners with a positive incoming indicator
; or at least one upward value equal to one.
(echo "prove active-corner-margin")
(push 1)
(assert (and (<= 0 a) (<= a 1) (<= 0 z) (<= 0 b) (<= m c)
             (>= c 1) (or (>= (+ b a) 1) (>= z 1))))
(check-sat)
(assert (< (- lhs rhs) 32))
(check-sat)
(pop 1)

; A-seeds have c/2 in receipts before pair deductions. Subtract G
; using unadjusted bonuses. The remaining c/4 is enough for c pairs,
; since each of the two terminals loses at most 1/8.
(echo "prove reserve-for-pairs")
(push 1)
(assert (>= c 0))
(check-sat)
(assert (< (- (* 128 c) G) (* 64 c)))
(check-sat)
(pop 1)

; A local balance can be negative after adjusting a pair. At x with one
; nonseed child w=0, a=b=z=0, the unadjusted balance vanishes. The full
; proof pays both deductions from the global reserve.
(echo "witness adjustment-without-reserve")
(push 1)
(assert (and (= c 1) (= a 0) (= b 0) (= z 0)))
(check-sat)
(assert (and (= lhs rhs) (< (- lhs 32) rhs)))
(check-sat)
(pop 1)
