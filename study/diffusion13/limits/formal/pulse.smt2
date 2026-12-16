; Integer and Boolean parts of a mixed-endpoint comb signal.
; d is any earlier or current deadline. The row is 0,...,ell.
(set-logic QF_LIA)
(declare-const t Int)
(declare-const ell Int)
(declare-const d Int)
(declare-const x Int)
(declare-const leaf Bool)
(declare-const i Int)
(define-fun z () Int (- t 2))
(define-fun y () Int (- t 1))
(define-fun dist ((s Int) (sourceLeaf Bool) (v Int) (targetLeaf Bool)) Int
  (ite (and (= s v) (= sourceLeaf targetLeaf)) 0
       (+ (ite (> s v) (- s v) (- v s))
          (ite sourceLeaf 1 0) (ite targetLeaf 1 0))))
(define-fun meet ((v Int) (b Bool) (deadline Int)) Bool
   (and (<= (dist 0 true v b) deadline) (<= (dist ell true v b) deadline)))
(define-fun eligible ((mark Int)) Bool
   (and (meet x leaf d) (not (and leaf (= x mark)))))
(assert (and (<= 4 t) (<= t ell) (<= 0 d) (<= d t)))
(define-fun span () Bool (<= ell (- (* 2 t) 4)))

; At z the farther endpoint has distance t, at y it has distance t+1.
(echo "prove pulse-endpoint-distances")
(push 1)
(assert span)
(check-sat)
(assert (not (and (< 0 z) (< z y) (< y ell)
             (meet z true t) (not (meet z true (- t 1)))
             (meet y true (+ t 1)) (not (meet y true t)))))
(check-sat)
(pop 1)

; On a joint route, any other interior seed with open pendant can
; block at least one step earlier. Neither external spine seed is in range.
(echo "prove pulse-blocker-distances")
(push 1)
(assert (and span (meet x leaf d) (< 0 i) (< i ell)))
(check-sat)
(assert (not (and (< 0 x) (< x ell) (< (dist i true x leaf) d)
                  (> (dist (- 0 ell 3) false x leaf) t)
                  (> (dist (+ ell ell 3) false x leaf) t))))
(check-sat)
(pop 1)

; An arbitrary target changes eligibility only if it is the leaf at z
; and the deadline is t. Eligibility here ignores all fixed marks.
(echo "prove pulse-only-one-target")
(push 1)
(assert span)
(check-sat)
(assert (not (= (- (ite (eligible y) 1 0) (ite (eligible z) 1 0))
                (ite (and (= d t) (= x z) leaf) 1 0))))
(check-sat)
(pop 1)

(echo "witness pulse-span-essential")
(push 1)
(assert (and (= t 4) (= ell (- (* 2 t) 3)) (= x z) leaf (= d t)))
(check-sat)
(assert (and (not span) (not (meet z true t))
             (= (ite (eligible y) 1 0) (ite (eligible z) 1 0))))
(check-sat)
(pop 1)

; left, right are open route events. common is activation by any
; other source in the same edge state. No independence is assumed.
(declare-const left Bool)
(declare-const right Bool)
(declare-const common Bool)
(define-fun hit ((a Bool) (b Bool)) Int
   (ite (or common (and a left) (and b right)) 1 0))
(define-fun mixed () Int
   (+ (- (hit true true) (hit true false) (hit false true)) (hit false false)))
(echo "prove mixed-indicator")
(push 1)
(check-sat)
(assert (not (= mixed (ite (and left right (not common)) (- 1) 0))))
(check-sat)
(pop 1)

(echo "witness common-hit-essential")
(push 1)
(assert (and left right common))
(check-sat)
(assert (not (= mixed (ite (and left right) (- 1) 0))))
(check-sat)
(pop 1)

; Entire window j=0,...,T. Unlike d, j can be strictly larger than t.
(declare-const j Int)
(declare-const T Int)
(declare-const G Int)
(assert (and span (<= t T) (<= 0 j) (<= j T) (> G 0)))
(define-fun protected () Bool (= G (+ T 1)))
(define-fun Ldist ((v Int)) Int (dist (- G) false v true))
(define-fun Rdist ((v Int)) Int (dist (+ ell G) false v true))

; For targets anywhere on the row (even outside [0,ell]), the union of
; the two spine paths contains each interior site. The following two
; flags couple the location of the switched mark using the same
; open/closed bit for its pendant, with all other blockers held fixed.
(declare-const live Bool)
(define-fun mixed-at ((w Int)) Int
  (ite (and left right (meet x leaf j) (not common)
            (not (and live (<= (dist w true x leaf) j)))) (- 1) 0))
(echo "prove nonswitched-cancellation")
(push 1)
(assert (and protected (not (and leaf (or (= x z) (= x y))))))
(check-sat)
(assert (not (and (= (mixed-at z) (mixed-at y))
             (=> (meet x leaf j) (and (< (dist z true x leaf) j)
                                       (< (dist y true x leaf) j))))))
(check-sat)
(pop 1)

; For either switched target, all other interior marks can block. Neither
; boundary seed is within the window. Distances here assume open paths.
(echo "prove full-window-blockers")
(push 1)
(assert (and protected (or (= x z) (= x y)) (meet x true j)
             (< 0 i) (< i ell) (not (= i x))))
(check-sat)
(assert (not (and (< (dist i true x true) j)
                  (> (Ldist x) T) (> (Rdist x) T))))
(check-sat)
(pop 1)

; Normalize by the common positive factor p^(ell+3) (1-p)^K.
; A marked target contributes zero. For an unmarked switched target
; the remaining guard edges may still block the mixed signal.
(declare-const leftGuard Bool)
(declare-const rightGuard Bool)
(define-fun normalized ((v Int) (w Int)) Int
  (ite (and (not (= v w)) (meet v true j)
            (not (and leftGuard (<= (Ldist v) j)))
            (not (and rightGuard (<= (Rdist v) j)))) (- 1) 0))
(define-fun sum-at ((w Int)) Int (+ (normalized z w) (normalized y w)))
(define-fun contrast () Int (- (sum-at z) (sum-at y)))
(echo "prove full-window-pulse")
(push 1)
(assert protected)
(check-sat)
(assert (not (and (= (meet z true j) (>= j t))
                  (= (meet y true j) (> j t))
                  (= contrast (ite (= j t) 1 0)))))
(check-sat)
(pop 1)

; There is a second pulse if the readout runs past the guard length.
; At j=9 only y can be blocked, by seven additional open spine edges.
; With K=1 the total multiplicative weight is p^14 (1-p).
(echo "witness short-guard-nine")
(push 1)
(assert (and (= j 9) (= T 9) (= G 7) (= ell 4) (= t 4) rightGuard))
(check-sat)
(assert (and (> j t) (= contrast 1) (= (Rdist y) 9)
             (> (Ldist y) j) (> (Ldist z) j) (> (Rdist z) j)
             (= (+ ell 3 G) 14)))
(check-sat)
(pop 1)
