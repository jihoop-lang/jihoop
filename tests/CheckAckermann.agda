{-# OPTIONS --safe --cubical #-}
-- The two nested inductions and closed formulas of lib/libmath/data/ackermann.jhp.
module CheckAckermann where

open import Agda.Builtin.Cubical.Path using (_≡_)
open import CheckUa using (refl)
open import CheckHit using (Nat; zero; suc)
open import CheckAlgebra using (cong; _∙_)

one two three : Nat
one = suc zero
two = suc one
three = suc two

iterate : (Nat → Nat) → Nat → Nat → Nat
iterate f x zero = x
iterate f x (suc n) = f (iterate f x n)

ack : Nat → Nat → Nat
ack zero = suc
ack (suc m) = iterate (ack m) (ack m one)

ackZero : (n : Nat) → ack zero n ≡ suc n
ackZero n = refl

ackSuccZero : (m : Nat) → ack (suc m) zero ≡ ack m one
ackSuccZero m = refl

ackStep : (m n : Nat) → ack (suc m) (suc n) ≡ ack m (ack (suc m) n)
ackStep m n = refl

ackOne : (n : Nat) → ack one n ≡ suc (suc n)
ackOne zero = refl
ackOne (suc n) = cong suc (ackOne n)

double powerTwo addThree : Nat → Nat
double = iterate (λ n → suc (suc n)) zero
powerTwo = iterate double one
addThree n = suc (suc (suc n))

ackTwo : (n : Nat) → ack two n ≡ addThree (double n)
ackTwo zero = refl
ackTwo (suc n) = ackOne (ack two n) ∙ cong suc (cong suc (ackTwo n))

ackThree : (n : Nat) → addThree (ack three n) ≡ powerTwo (addThree n)
ackThree zero = refl
ackThree (suc n) = cong addThree (ackTwo (ack three n)) ∙ cong double (ackThree n)
