{-# OPTIONS --safe --cubical #-}
-- Independent derivation of the quotient by a kernel. Work directly
-- with f(x⁻¹ y) = 1, and use only propositional surjectivity.
module CheckFirstIso where

open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import CheckUa using (refl; IsProp; propLine)
open import CheckAlgebra using (Group; group; GroupIso; iso; Preserves; sym; cong; _∙_; inversePreserves)
open import CheckQuotient using (Quot; [_]; relate; squash; rec; rec₂; indProp)
open Group

private
  variable
    A B : Set

data Trunc (A : Set) : Set where
  inc : A → Trunc A
  join : (x y : Trunc A) → x ≡ y

truncRec : (A → B) → IsProp B → Trunc A → B
truncRec f s (inc x) = f x
truncRec f s (join x y i) = s (truncRec f s x) (truncRec f s y) i

Fiber : (A → B) → B → Set
Fiber {A} f y = Σ A (λ x → f x ≡ y)

Onto : (A → B) → Set
Onto {B = B} f = (b : B) → Trunc (Fiber f b)

byPairs : {R : A → A → Set} → (P : Quot R → Quot R → Set) →
          ((x y : Quot R) → IsProp (P x y)) → ((a b : A) → P [ a ] [ b ]) →
          (x y : Quot R) → P x y
byPairs P s w x y = indProp (λ u → P u y) (λ u → s u y)
    (λ a → indProp (P [ a ]) (s [ a ]) (w a) y) x

byTriples : {R : A → A → Set} → (P : Quot R → Quot R → Quot R → Set) →
            ((x y z : Quot R) → IsProp (P x y z)) → ((a b c : A) → P [ a ] [ b ] [ c ]) →
            (x y z : Quot R) → P x y z
byTriples P s w x y z = indProp (λ u → P u y z) (λ u → s u y z)
    (λ a → byPairs (P [ a ]) (s [ a ]) (w a) y z) x

module Kernel {A B : Set} (G : Group A) (H : Group B) (f : A → B) (pres : Preserves G H f) where
  d : A → A → A
  d x y = mul G (inv G x) y

  R : A → A → Set
  R x y = f (d x y) ≡ e H

  unit : f (e G) ≡ e H
  unit = sym (left H a) ∙ cong (λ x → mul H x a) (sym (invL H a)) ∙
         assoc H (inv H a) a a ∙ cong (mul H (inv H a)) (sym (pres (e G) (e G)) ∙
         cong f (left G (e G))) ∙ invL H a
    where a = f (e G)

  mapInv : (x : A) → f (inv G x) ≡ inv H (f x)
  mapInv x = sym (right H v) ∙ cong (mul H v) (sym (invR H a)) ∙
      sym (assoc H v a (inv H a)) ∙
      cong (λ t → mul H t (inv H a)) (sym (pres (inv G x) x) ∙ cong f (invL G x) ∙ unit) ∙
      left H (inv H a)
    where
    a = f x
    v = f (inv G x)

  toR : (x y : A) → f x ≡ f y → R x y
  toR x y p = pres (inv G x) y ∙ cong (mul H (f (inv G x))) (sym p) ∙
               sym (pres (inv G x) x) ∙ cong f (invL G x) ∙ unit

  fromR : (x y : A) → R x y → f x ≡ f y
  fromR x y p = sym (right H (f x)) ∙ cong (mul H (f x)) (sym p) ∙
      sym (pres x (d x y)) ∙ cong f (sym (assoc G x (inv G x) y) ∙
          cong (λ t → mul G t y) (invR G x) ∙ left G y)

  Q = Quot R

  op : Q → Q → Q
  op = rec₂ squash (λ a b → [ mul G a b ])
      (λ a b r c → relate _ _ (toR _ _ (pres a c ∙
        cong (λ t → mul H t (f c)) (fromR a b r) ∙ sym (pres b c))))
      (λ a b c r → relate _ _ (toR _ _ (pres a b ∙
        cong (mul H (f a)) (fromR b c r) ∙ sym (pres a c))))

  invert : Q → Q
  invert = rec squash (λ a → [ inv G a ]) (λ a b r → relate _ _
      (toR _ _ (mapInv a ∙ cong (inv H) (fromR a b r) ∙ sym (mapInv b))))

  quotientGroup : Group Q
  quotientGroup = group squash op [ e G ] invert
      (byTriples (λ x y z → op (op x y) z ≡ op x (op y z)) (λ _ _ _ → squash _ _)
        (λ a b c → cong [_] (assoc G a b c)))
      (indProp (λ x → op [ e G ] x ≡ x) (λ _ → squash _ _) (λ a → cong [_] (left G a)))
      (indProp (λ x → op x [ e G ] ≡ x) (λ _ → squash _ _) (λ a → cong [_] (right G a)))
      (indProp (λ x → op (invert x) x ≡ [ e G ]) (λ _ → squash _ _) (λ a → cong [_] (invL G a)))
      (indProp (λ x → op x (invert x) ≡ [ e G ]) (λ _ → squash _ _) (λ a → cong [_] (invR G a)))

  lift : Q → B
  lift = rec (set H) f fromR

  liftHom : Preserves quotientGroup H lift
  liftHom = byPairs (λ x y → lift (op x y) ≡ mul H (lift x) (lift y)) (λ _ _ → set H _ _) pres

  injective : (x y : Q) → lift x ≡ lift y → x ≡ y
  injective = byPairs (λ x y → lift x ≡ lift y → x ≡ y)
      (λ x y u v i p → squash x y (u p) (v p) i)
      (λ a b p → relate a b (toR a b p))

  fiberProp : (y : B) → IsProp (Fiber lift y)
  fiberProp y (x , p) (z , q) i = r i , propLine (λ j → lift (r j) ≡ y) p q (set H (lift z) y) i
    where r = injective x z (p ∙ sym q)

  firstIso : Onto f → GroupIso quotientGroup H
  firstIso onto = iso lift g liftHom
      (inversePreserves {G = quotientGroup} {H} {lift} {g} liftHom l r) l r
    where
    pre : (b : B) → Fiber lift b
    pre b = truncRec (λ t → [ fst t ] , snd t) (fiberProp b) (onto b)
    g = λ b → fst (pre b)
    r = λ b → snd (pre b)
    l = λ x → injective (g (lift x)) x (r (lift x))
