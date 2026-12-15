; Rational digits. A is a powered numerator, v is the denominator.
; U A + V v = 1 is a supplied Bezout certificate.
(set-logic QF_NIA)
(declare-const A Int)
(declare-const v Int)
(declare-const U Int)
(declare-const V Int)
(declare-const B Int)
(declare-const X Int)
(declare-const Y Int)
(declare-const d Int)
(declare-const k Int)
(declare-const q Int)
(assert (>= v 2))
(define-fun unit ((a Int) (x Int) (y Int)) Bool (= (+ (* x a) (* y v)) 1))

; The base A=1 uses U=1,V=0. This closure gives a certificate for
; powers or products of units by ordinary finite induction.
(echo "prove bezout-product")
(push 1)
(assert (and (unit A U V) (unit B X Y)))
(check-sat)
(assert (not (unit (* A B) (* U X) (+ V (* U A Y)))))
(check-sat)
(pop 1)

; A d = k v implies d = v(U k + V d).
(echo "prove bezout-cancellation")
(push 1)
(assert (and (unit A U V) (= (* A d) (* k v))))
(check-sat)
(assert (not (= d (* v (+ (* U k) (* V d))))))
(check-sat)
(pop 1)

; d is the difference of two digits in {0,...,v-1}.
(echo "prove unique-last-digit")
(push 1)
(assert (and (= d (* v q)) (< (- v) d) (< d v)))
(check-sat)
(assert (not (= d 0)))
(check-sat)
(pop 1)

(echo "witness nonunit-collision")
(push 1)
(assert (and (= v 4) (= A 2) (= d 2) (= k 1)))
(check-sat)
(assert (and (< (- v) d) (< d v) (= (* A d) (* k v)) (not (= d 0))))
(check-sat)
(pop 1)
