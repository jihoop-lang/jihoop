{-# OPTIONS --safe --cubical #-}
-- Signed parity descends to a group isomorphism with the additive group of F₂.
module CheckModTwo where

open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Bool
open import CheckUa using (refl; neg; twice; transport)
open import CheckHit using (Nat; Int; Above; Below; zero; suc; up; down; addInt; upDown; downUp)
open import CheckAlgebra using (intInd; origin; addUp; addDown; upAdd; downAdd;
    integerGroup; f₂Add; xor; xorComm; xorSelf; sym; _∙_; cong; Preserves; GroupIso)
open import CheckGroupPath using (GroupPath; groupPath)
open import CheckFirstIso using (module Kernel; Onto; inc)
open import CheckQuotient using ([_])

parity : Nat → Bool
parity zero = false
parity (suc n) = neg (parity n)

odd : Int → Bool
odd (Above n) = parity n
odd (Below n) = neg (parity n)

oddUp : (x : Int) → odd (up x) ≡ neg (odd x)
oddUp (Above _) = refl
oddUp (Below zero) = refl
oddUp (Below (suc k)) = sym (twice (neg (parity k)))

oddDown : (x : Int) → odd (down x) ≡ neg (odd x)
oddDown (Below _) = refl
oddDown (Above zero) = refl
oddDown (Above (suc k)) = sym (twice (parity k))

xorNeg : (a b : Bool) → xor a (neg b) ≡ neg (xor a b)
xorNeg true _ = refl
xorNeg false _ = refl

oddAdd : Preserves integerGroup f₂Add odd
oddAdd x = intInd P (sym (xorComm (odd x) false))
    (step up (addUp x) oddUp) (step down (addDown x) oddDown)
  where
  P = λ y → odd (addInt x y) ≡ xor (odd x) (odd y)
  step : (s : Int → Int) → ((z : Int) → addInt x (s z) ≡ s (addInt x z)) →
         ((z : Int) → odd (s z) ≡ neg (odd z)) → (y : Int) → P y → P (s y)
  step s move flip y p = cong odd (move y) ∙ flip (addInt x y) ∙ cong neg p ∙
      sym (xorNeg (odd x) (odd y)) ∙ cong (xor (odd x)) (sym (flip y))

onto : Onto odd
onto true = inc (Above (suc zero) , refl)
onto false = inc (origin , refl)

open Kernel integerGroup f₂Add odd oddAdd

modTwoIso : GroupIso quotientGroup f₂Add
modTwoIso = firstIso onto

modTwoPath : GroupPath quotientGroup f₂Add
modTwoPath = groupPath modTwoIso

modTwoBeta : (x : Int) → transport (λ i → fst (modTwoPath i)) [ x ] ≡ odd x
modTwoBeta x = refl

double : Int → Int
double x = addInt x x

rebuild : Int → Bool → Int
rebuild k false = double k
rebuild k true = up (double k)

next prev : Int → Bool → Int
next k false = k
next k true = up k
prev k false = down k
prev k true = k

stepUp : (k : Int) (b : Bool) → rebuild (next k b) (neg b) ≡ up (rebuild k b)
stepUp k false = refl
stepUp k true = upAdd k (up k) ∙ cong up (addUp k k)

stepDown : (k : Int) (b : Bool) → rebuild (prev k b) (neg b) ≡ down (rebuild k b)
stepDown k true = sym (downUp (double k))
stepDown k false = cong up (downAdd k (down k) ∙ cong down (addDown k k)) ∙ upDown (down (double k))

Division : Int → Set
Division x = Σ Int (λ k → rebuild k (odd x) ≡ x)

divide : (x : Int) → Division x
divide = intInd Division (origin , refl) (step up next oddUp stepUp) (step down prev oddDown stepDown)
  where
  step : (s : Int → Int) (move : Int → Bool → Int) →
         ((z : Int) → odd (s z) ≡ neg (odd z)) →
         ((k : Int) (b : Bool) → rebuild (move k b) (neg b) ≡ s (rebuild k b)) →
         (x : Int) → Division x → Division (s x)
  step s move flip rule x (k , p) = move k (odd x) ,
      (cong (rebuild (move k (odd x))) (flip x) ∙ rule k (odd x) ∙ cong s p)

evenHalf : (x : Int) → odd x ≡ false → Σ Int (λ k → double k ≡ x)
evenHalf x p = fst (divide x) , (cong (rebuild (fst (divide x))) (sym p) ∙ snd (divide x))

doubleEven : (k : Int) → odd (double k) ≡ false
doubleEven k = oddAdd k k ∙ xorSelf (odd k)
