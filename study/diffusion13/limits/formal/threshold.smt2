; Block surplus and lower bounds from frontiers/threshold.tex.
; p in (0,1), L > 0, a = -ln(1-p), b = -ln(1-p^(2r)).
; The algebra accepts arbitrary a >= b > 0. No logarithms are evaluated.
(set-logic QF_NRA)
(declare-const p Real)
(assert (and (< 0 p) (< p 1)))

; u, v are the two hub probabilities by the deadline, f the failure
; probability of A one step earlier, P the number of added leaves.
; slack is the nonhub gain over k times the individual block surplus D.
(declare-const u Real)
(declare-const v Real)
(declare-const f Real)
(declare-const P Real)
(declare-const slack Real)
(define-fun residual () Real (- (+ slack u) v p (* p P f)))
(define-fun base () Bool
  (and (<= 0 u) (<= u 1) (<= 0 v) (<= v 1) (<= 0 f) (<= f 1)
       (>= u (- 1 f)) (>= P 0) (>= slack 0)))

(echo "prove padded-block-surplus")
(push 1)
(assert base)
(check-sat)
; X - kD >= -f - p - p P f >= -1 - p - p P f.
(assert (not (and (>= residual (- 0 f p (* p P f)))
                  (>= residual (- 0 1 p (* p P f))))))
(check-sat)
(pop 1)

; Six-arm attack in frontiers/gadget_check.py. The hub gap is -41/512.
(echo "witness hub-term-needed")
(push 1)
(assert base)
(assert (and (= p (/ 1 2)) (= u (/ 1 4)) (= v (/ 169 512))
             (= f (/ 3 4)) (= P 0) (= slack 0)))
(check-sat)
(assert (< residual (- 0 p (* p P f))))
(check-sat)
(pop 1)

; Let x = N(gap - p), Q the cycle rank, d the cut in one block.
; The statements relax counts to real numbers.
(declare-const Q Real)
(declare-const d Real)
(declare-const D Real)
(declare-const x Real)
(declare-const k Real)
(assert (and (>= Q 0) (> d 0)))
(echo "prove finite-copy-charge")
(push 1)
(assert (and (>= k 1) (>= x (- (* k D) 1 p))
             (<= x (* p (- (* k Q) (* k d) 1)))))
(check-sat)
(assert (not (<= (* k (- D (* p (- Q d)))) 1)))
(check-sat)
(pop 1)

; Taking arbitrarily many copies proves the next premise by Archimedes.
; The two route bounds on L are graph inputs, checked here only as premises.
(assert (<= D (* p (- Q d))))
(declare-const L Real)
(declare-const a Real)
(declare-const b Real)
(declare-const lam Real)
(assert (and (> L 0) (>= a b) (> b 0) (>= lam 0)))
(echo "prove cut-rank-bound")
(push 1)
(assert (and (> (+ D (* lam L)) 0) (<= L (* d a))))
(check-sat)
; Q/L > 1/a - lam/p.
(assert (not (> (* Q a p) (* L (- p (* lam a))))))
(check-sat)
(pop 1)

(echo "prove chord-rank-bound")
(push 1)
(assert (and (> (+ D (* lam L)) 0) (<= L (+ (* 2 Q a) (* d b)))))
(check-sat)
; Q/L > (1 - lam b/p)/(2a+b).
(assert (not (> (* Q p (+ (* 2 a) b)) (* L (- p (* lam b))))))
(check-sat)
(pop 1)

(echo "prove tree-surplus-bound")
(push 1)
(assert (and (= Q 0) (<= L (* d b))))
(check-sat)
; -D/L >= p/b.
(assert (not (>= (* (- D) b) (* p L))))
(check-sat)
(pop 1)
