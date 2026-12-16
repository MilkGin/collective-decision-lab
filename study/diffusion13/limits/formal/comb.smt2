; Anti-cancellation in two-sided comb rows. These claims verify the
; algebra of weighted readings, given the row's probability decomposition.
(set-logic QF_NRA)

; W is one weight and w the next smaller one. tail bounds the total
; absolute mass after w. The zero tail starts the finite induction.
(declare-const W Real)
(declare-const w Real)
(declare-const tail Real)
(assert (> W 0))
(echo "prove geometric-tail-step")
(push 1)
(assert (and (<= 0 w) (<= (* 4 w) W) (<= 0 tail) (<= (* 3 tail) w)))
(check-sat)
(assert (not (<= (* 3 (+ w tail)) W)))
(check-sat)
(pop 1)

; Orient readings u, v so their first differing slot contributes +W.
; The remainder lies in [-W/3,W/3]. radius is 8n eps in the paper.
(declare-const u Real)
(declare-const v Real)
(declare-const rem Real)
(declare-const radius Real)
(define-fun spacing () Bool
  (and (= (- u v) (+ W rem)) (<= (- W) (* 3 rem)) (<= (* 3 rem) W)
       (>= radius 0)))
(define-fun both-near () Bool
  (and (<= (- radius) u) (<= u radius) (<= (- radius) v) (<= v radius)))

(echo "prove at-most-one-near")
(push 1)
(assert (and spacing (< (* 3 radius) W)))
(check-sat)
(assert both-near)
(check-sat)
(pop 1)

; Equality is unsafe in this closed scalar relaxation. The finite
; geometric tail in a specific graph might obey a strict improvement.
(echo "witness interval-equality")
(push 1)
(assert (and spacing (= W 3) (= rem (- 1)) (= radius 1) (= u 1) (= v (- 1))))
(check-sat)
(assert both-near)
(check-sat)
(pop 1)

; One prefix scan, moving one step toward the column. z is the
; previously accumulated reach probability, p the edge probability.
; A new marked leaf reaches the parent across a fresh pendant edge.
; Then one fresh spine edge transmits the result one site inward.
(declare-const p Real)
(declare-const z Real)
(declare-const a Real)
(declare-const new Real)
(echo "prove prefix-update")
(push 1)
(assert (and (> p 0) (< p 1) (<= 0 z) (<= z 1)))
(assert (= a (- 1 p)))
(assert (= new (* p (- 1 (* a (- 1 z))))))
(check-sat)
(assert (not (and (= new (+ (* p p) (* a p z))) (<= 0 new) (<= new p))))
(check-sat)
(pop 1)
