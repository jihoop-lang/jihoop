{-# OPTIONS --safe --cubical #-}
-- Fundamental groups for arbitrary pointed small types.
module CheckFundamental where

open import Agda.Primitive.Cubical renaming (primINeg to ~_; primIMin to _∧_;
    primIMax to _∨_; primHComp to hcomp)
open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Sigma
open import CheckUa using (refl; IsProp; propLine; transport)
open import CheckAlgebra using (IsSet; Group; group; GroupIso; iso; Preserves; inversePreserves;
    cong; sym; _∙_; assocPath; unitL; unitR; contract)
open import CheckGroupPath using (arrowSet; propSet)
open import CheckSetTrunc using (ST; inc; squash; rec; indProp; ext)
open import CheckTorusGroup using (_×_; prodGroup)
open Group

private
  variable
    A B C : Set

rec₂ : (A → B → C) → IsSet C → ST A → ST B → C
rec₂ f s = rec (λ a → rec (f a) s) (arrowSet s)

byPairs : (P : ST A → ST B → Set) → ((x : ST A) (y : ST B) → IsProp (P x y)) →
          ((a : A) (b : B) → P (inc a) (inc b)) → (x : ST A) (y : ST B) → P x y
byPairs P s w x y = indProp (λ u → P u y) (λ u → s u y)
  (λ a → indProp (P (inc a)) (s (inc a)) (w a) y) x

byTriples : (P : ST A → ST A → ST A → Set) → ((x y z : ST A) → IsProp (P x y z)) →
            ((a b c : A) → P (inc a) (inc b) (inc c)) → (x y z : ST A) → P x y z
byTriples P s w x y z = indProp (λ u → P u y z) (λ u → s u y z)
  (λ a → byPairs (P (inc a)) (s (inc a)) (w a) y z) x

π₁ : A → Set
π₁ x = ST (x ≡ x)

fundamental : (x : A) → Group (π₁ x)
fundamental x = group squash op (inc refl) invert
    (byTriples (λ u v w → op (op u v) w ≡ op u (op v w)) (λ _ _ _ → squash _ _)
               (λ p q r → cong inc (assocPath p q r)))
    (indProp (λ u → op (inc refl) u ≡ u) (λ _ → squash _ _) (λ p → cong inc (unitL p)))
    (indProp (λ u → op u (inc refl) ≡ u) (λ _ → squash _ _) (λ p → cong inc (unitR p)))
    (indProp (λ u → op (invert u) u ≡ inc refl) (λ _ → squash _ _) (λ p → cong inc (contract (sym p))))
    (indProp (λ u → op u (invert u) ≡ inc refl) (λ _ → squash _ _) (λ p → cong inc (contract p)))
  where
  op : π₁ x → π₁ x → π₁ x
  op = rec₂ (λ p q → inc (p ∙ q)) squash
  invert : π₁ x → π₁ x
  invert = rec (λ p → inc (sym p)) squash

mapConcat : (f : A → B) {x : A} (p q : x ≡ x) → cong f (p ∙ q) ≡ cong f p ∙ cong f q
mapConcat f {x} p q t i = hcomp
  (λ j → λ { (i = i0) → f x ; (i = i1) → f (q (~ t ∨ j)) ; (t = i0) → f ((p ∙ q) i) })
  (f (hcomp (λ j → λ { (i = i0) → x ; (i = i1) → q (~ t ∧ j) ; (t = i1) → p i }) (p i)))

induced : (f : A → B) (x : A) → π₁ x → π₁ (f x)
induced f x = rec (λ p → inc (cong f p)) squash

inducedHom : (f : A → B) (x : A) → Preserves (fundamental x) (fundamental (f x)) (induced f x)
inducedHom f x = byPairs (λ u v → k (mul (fundamental x) u v) ≡ mul (fundamental (f x)) (k u) (k v))
    (λ _ _ → squash _ _) (λ p q → cong inc (mapConcat f p q))
  where k = induced f x

module Product {A B : Set} (x : A) (y : B) where
  z : A × B
  z = x , y

  split : π₁ z → π₁ x × π₁ y
  split p = induced fst z p , induced snd z p

  pair : π₁ x × π₁ y → π₁ z
  pair (p , q) = rec₂ (λ u v → inc (λ i → u i , v i)) squash p q

  G = fundamental z
  H = prodGroup (fundamental x) (fundamental y)

  preserves : Preserves G H split
  preserves p q i = inducedHom fst z p q i , inducedHom snd z p q i

  l : (u : π₁ z) → pair (split u) ≡ u
  l = indProp (λ u → pair (split u) ≡ u) (λ u → squash _ _) (λ _ → refl)

  r : (v : π₁ x × π₁ y) → split (pair v) ≡ v
  r (p , q) = byPairs (λ a b → split (pair (a , b)) ≡ (a , b))
      (λ _ _ → set H _ _) (λ _ _ → refl) p q

  pi1Product : GroupIso G H
  pi1Product = iso split pair preserves
    (inversePreserves {G = G} {H} {split} {pair} preserves l r) l r

data Sphere : Set where
  pole : Sphere
  surface : PathP (λ _ → pole ≡ pole) refl refl

toSphere : (z : Sphere) → ST (pole ≡ z)
toSphere pole = inc refl
toSphere (surface i j) = propLine
  (λ u → PathP (λ v → ST (pole ≡ surface u v)) (inc refl) (inc refl))
  refl refl (squash _ _) i j

unique : (z : Sphere) (t : ST (pole ≡ z)) → toSphere z ≡ t
unique z = indProp (λ t → toSphere z ≡ t) (squash (toSphere z))
    (λ p → transport (λ i → toSphere (p i) ≡ inc (λ j → p (i ∧ j))) refl)

data One : Set where
  star : One

center : (x : One) → star ≡ x
center star = refl

trivial : Group One
trivial = group (propSet (λ x y → sym (center x) ∙ center y))
    (λ _ _ → star) star (λ _ → star) (λ _ _ _ → refl) center center (λ _ → refl) (λ _ → refl)

sphereFundamental : GroupIso (fundamental pole) trivial
sphereFundamental = iso (λ _ → star) (λ _ → inc refl) (λ _ _ → refl)
    (λ _ _ → sym (cong inc (unitR refl))) (unique pole) center
