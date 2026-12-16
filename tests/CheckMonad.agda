{-# OPTIONS --safe --cubical #-}
-- A separate derivation of the Kleisli laws and the Writer instance.
module CheckMonad where

open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import CheckUa using (refl)
open import CheckHit using (Nat; zero; suc)
open import CheckAlgebra using (IsSet; _∙_; sym; cong)
open import CheckTorusGroup using (_×_; prodSet)
open import CheckYoneda using (Category)

record Monad {O : Set} (C : Category O) : Set where
  open Category C
  field
    T : O → O
    map : ∀ {x y} → Hom x y → Hom (T x) (T y)
    mapId : (x : O) → map (id x) ≡ id (T x)
    mapComp : ∀ {x y z} (f : Hom x y) (g : Hom y z) → map (f ⋆ g) ≡ map f ⋆ map g
    η : (x : O) → Hom x (T x)
    μ : (x : O) → Hom (T (T x)) (T x)
    ηNatural : ∀ {x y} (f : Hom x y) → η x ⋆ map f ≡ f ⋆ η y
    μNatural : ∀ {x y} (f : Hom x y) → μ x ⋆ map f ≡ map (map f) ⋆ μ y
    leftUnit : (x : O) → η (T x) ⋆ μ x ≡ id (T x)
    rightUnit : (x : O) → map (η x) ⋆ μ x ≡ id (T x)
    multiply : (x : O) → μ (T x) ⋆ μ x ≡ map (μ x) ⋆ μ x

module Kleisli {O : Set} (C : Category O) (M : Monad C) where
  open Category C
  open Monad M
  private
    variable
      w x y z : O

  bind : Hom x (T y) → Hom (T x) (T y)
  bind {y = y} f = map f ⋆ μ y

  unitBind : (f : Hom x (T y)) → η x ⋆ bind f ≡ f
  unitBind {x} {y} f =
    sym (assoc (η x) (map f) (μ y)) ∙ cong (_⋆ μ y) (ηNatural f) ∙
    assoc f (η (T y)) (μ y) ∙ cong (f ⋆_) (leftUnit y) ∙ right f

  bindUnit : (x : O) → bind (η x) ≡ id (T x)
  bindUnit = rightUnit

  μBind : (f : Hom x (T y)) → μ x ⋆ bind f ≡ bind (bind f)
  μBind {x} {y} f =
    sym (assoc (μ x) (map f) (μ y)) ∙ cong (_⋆ μ y) (μNatural f) ∙
    assoc (map (map f)) (μ (T y)) (μ y) ∙ cong (map (map f) ⋆_) (multiply y) ∙
    sym (assoc (map (map f)) (map (μ y)) (μ y)) ∙
    cong (_⋆ μ y) (sym (mapComp (map f) (μ y)))

  bindBind : (f : Hom x (T y)) (g : Hom y (T z)) → bind f ⋆ bind g ≡ bind (f ⋆ bind g)
  bindBind {y = y} {z} f g =
    assoc (map f) (μ y) (bind g) ∙ cong (map f ⋆_) (μBind g) ∙
    sym (assoc (map f) (map (bind g)) (μ z)) ∙ cong (_⋆ μ z) (sym (mapComp f (bind g)))

  K : Category O
  Category.Hom K x y = Hom x (T y)
  Category.homSet K x y = homSet x (T y)
  Category.id K = η
  Category._⋆_ K f g = f ⋆ bind g
  Category.left K = unitBind
  Category.right K {y = y} f = cong (f ⋆_) (bindUnit y) ∙ right f
  Category.assoc K f g h = assoc f (bind g) (bind h) ∙ cong (f ⋆_) (bindBind g h)

module Writer {W A : Set} (sw : IsSet W) (sa : IsSet A)
              (_·_ : W → W → W) (e : W)
              (l : (u : W) → e · u ≡ u) (r : (u : W) → u · e ≡ u)
              (a : (u v w : W) → (u · v) · w ≡ u · (v · w)) where
  Written : Nat → Set
  Written zero = A
  Written (suc n) = W × Written n

  writtenSet : (n : Nat) → IsSet (Written n)
  writtenSet zero = sa
  writtenSet (suc n) = prodSet sw (writtenSet n)

  C : Category Nat
  Category.Hom C x y = Written x → Written y
  Category.homSet C x y f g p q i j u =
    writtenSet y (f u) (g u) (λ k → p k u) (λ k → q k u) i j
  Category.id C _ u = u
  Category._⋆_ C f g u = g (f u)
  Category.left C _ = refl
  Category.right C _ = refl
  Category.assoc C _ _ _ = refl

  open Monad
  writer : Monad C
  T writer = suc
  map writer f (w , u) = w , f u
  mapId writer _ = refl
  mapComp writer _ _ = refl
  η writer _ u = e , u
  μ writer _ (u , v , x) = (u · v) , x
  ηNatural writer _ = refl
  μNatural writer _ = refl
  leftUnit writer _ i (w , x) = l w i , x
  rightUnit writer _ i (w , x) = r w i , x
  multiply writer _ i (u , v , w , x) = a u v w i , x
