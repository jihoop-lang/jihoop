{-# OPTIONS --safe --cubical #-}
-- A separate transcription of the jihoop circle and torus arguments.
-- Run from a directory containing this file and CheckUa.agda.
module CheckHit where

open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primIMin to _∧_; primIMax to _∨_;
            primHComp to hcomp; primTransp to transp)
open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Sigma
open import CheckUa using (refl; Equiv; ua; transport)

data Circle : Set where
  base : Circle
  loop : base ≡ base

Loops = base ≡ base

circleInd : (P : Circle → Set) → (b : P base) →
            PathP (λ i → P (loop i)) b b → (x : Circle) → P x
circleInd P b l base = b
circleInd P b l (loop i) = l i

circleCover : {A : Set} → Equiv A A → Circle → Set
circleCover {A} e base = A
circleCover e (loop i) = ua e i

-- Each negative integer has a unique representation, with Below zero
-- representing minus one.
data Nat : Set where
  zero : Nat
  suc : Nat → Nat

data Int : Set where
  Above Below : Nat → Int

up down : Int → Int
up (Above n) = Above (suc n)
up (Below zero) = Above zero
up (Below (suc n)) = Below n
down (Below n) = Below (suc n)
down (Above zero) = Below zero
down (Above (suc n)) = Above n

downUp : (z : Int) → down (up z) ≡ z
downUp (Above n) = refl
downUp (Below zero) = refl
downUp (Below (suc n)) = refl

upDown : (z : Int) → up (down z) ≡ z
upDown (Below n) = refl
upDown (Above zero) = refl
upDown (Above (suc n)) = refl

successor : Equiv Int Int
successor = up , ((down , downUp) , (down , upDown))

Cover = circleCover successor

encodePath : (x : Circle) → base ≡ x → Cover x
encodePath x p = transport (λ i → Cover (p i)) (Above zero)

winding = encodePath base

concat : Loops → Loops → Loops
concat p q i = hcomp (λ j → λ { (i = i0) → base ; (i = i1) → q j }) (p i)

reverse : Loops
reverse i = loop (~ i)

cancelBack : (p : Loops) → concat (concat p reverse) loop ≡ p
cancelBack p t i =
  hcomp (λ j → λ { (i = i0) → base
                  ; (i = i1) → loop j
                  ; (t = i1) → hcomp (λ k → λ { (i = i0) → base
                                               ; (i = i1) → loop (j ∨ ~ k)
                                               ; (j = i1) → p i }) (p i) })
        (concat p reverse i)

forward backward : Nat → Loops
forward zero = refl
forward (suc n) = concat (forward n) loop
backward zero = refl
backward (suc n) = concat (backward n) reverse

turns : Int → Loops
turns (Above n) = forward n
turns (Below n) = backward (suc n)

turnsStep : (z : Int) → concat (turns (down z)) loop ≡ turns z
turnsStep (Above zero) = cancelBack refl
turnsStep (Above (suc n)) = refl
turnsStep (Below n) = cancelBack (backward (suc n))

toPathP : {X Y : Set} (p : X ≡ Y) (x : X) (y : Y) →
          transport p x ≡ y → PathP (λ i → p i) x y
toPathP p x y h i =
  hcomp (λ k → λ { (i = i0) → x ; (i = i1) → h k }) (transp (λ j → p (i ∧ j)) (~ i) x)

Decode : Circle → Set
Decode x = Cover x → base ≡ x

turnsLine : PathP (λ i → Decode (loop i)) turns turns
turnsLine = toPathP (λ i → Decode (loop i)) turns turns (λ j z → turnsStep z j)

decodePath : (x : Circle) → Decode x
decodePath = circleInd Decode turns turnsLine

decodeEncode : (x : Circle) (p : base ≡ x) → decodePath x (encodePath x p) ≡ p
decodeEncode x p =
  transport (λ i → decodePath (p i) (encodePath (p i) (λ j → p (i ∧ j))) ≡ (λ j → p (i ∧ j))) refl

countForward : (n : Nat) → winding (forward n) ≡ Above n
countForward zero = refl
countForward (suc k) i = up (countForward k i)

countBackward : (n : Nat) → winding (backward (suc n)) ≡ Below n
countBackward zero = refl
countBackward (suc k) i = down (countBackward k i)

encodeDecode : (z : Int) → winding (turns z) ≡ z
encodeDecode (Above n) = countForward n
encodeDecode (Below n) = countBackward n

circleLoops : Equiv Loops Int
circleLoops = winding , ((turns , decodeEncode base) , (turns , encodeDecode))

loopSpace : Loops ≡ Int
loopSpace = ua circleLoops

addNat subNat : Int → Nat → Int
addNat z zero = z
addNat z (suc n) = up (addNat z n)
subNat z zero = z
subNat z (suc n) = down (subNat z n)

addInt : Int → Int → Int
addInt z (Above n) = addNat z n
addInt z (Below n) = subNat z (suc n)

follow : Loops → Int → Int
follow p z = transport (λ i → Cover (p i)) z

followForward : (z : Int) (n : Nat) → follow (forward n) z ≡ addNat z n
followForward z zero = refl
followForward z (suc n) i = up (followForward z n i)

followBackward : (z : Int) (n : Nat) → follow (backward n) z ≡ subNat z n
followBackward z zero = refl
followBackward z (suc n) i = down (followBackward z n i)

followTurns : (z w : Int) → follow (turns w) z ≡ addInt z w
followTurns z (Above n) = followForward z n
followTurns z (Below n) = followBackward z (suc n)

windingConcat : (p q : Loops) → winding (concat p q) ≡ addInt (winding p) (winding q)
windingConcat p q i =
  hcomp (λ j → λ { (i = i0) → follow (decodeEncode base q j) (winding p)
                  ; (i = i1) → followTurns (winding p) (winding q) j })
        (follow (turns (winding q)) (winding p))

one : transport loopSpace loop ≡ Above (suc zero)
one = refl
negative : winding reverse ≡ Below zero
negative = refl
two : winding (concat loop loop) ≡ Above (suc (suc zero))
two = refl
none : winding (concat reverse loop) ≡ Above zero
none = refl

data Torus : Set where
  origin : Torus
  lon lat : origin ≡ origin
  tile : PathP (λ i → lon i ≡ lon i) lat lat

Product = Σ Circle (λ _ → Circle)

split : Torus → Product
split origin = base , base
split (lon i) = loop i , base
split (lat j) = base , loop j
split (tile i j) = loop i , loop j

pairT : Circle → Circle → Torus
pairT base base = origin
pairT base (loop j) = lat j
pairT (loop i) base = lon i
pairT (loop i) (loop j) = tile i j

joinT : Product → Torus
joinT p = pairT (fst p) (snd p)

joinSplit : (t : Torus) → joinT (split t) ≡ t
joinSplit origin = refl
joinSplit (lon i) = refl
joinSplit (lat j) = refl
joinSplit (tile i j) = refl

splitEach : (x y : Circle) → split (pairT x y) ≡ (x , y)
splitEach base base = refl
splitEach base (loop j) = refl
splitEach (loop i) base = refl
splitEach (loop i) (loop j) = refl

torusEquiv : Equiv Torus Product
torusEquiv = split , ((joinT , joinSplit) , (joinT , (λ p → splitEach (fst p) (snd p))))

torusPath : Torus ≡ Product
torusPath = ua torusEquiv
