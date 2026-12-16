{-# OPTIONS --safe --cubical #-}
-- Independent nested declarations and simultaneous induction on their lists.
module CheckRose where

open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.List using (List; []; _∷_)
open import CheckUa using (refl)

data Rose (A : Set) : Set where
  rose : A → List (Rose A) → Rose A

mutual
  roseMap : {A B : Set} → (A → B) → Rose A → Rose B
  roseMap f (rose x xs) = rose (f x) (rosesMap f xs)

  rosesMap : {A B : Set} → (A → B) → List (Rose A) → List (Rose B)
  rosesMap f [] = []
  rosesMap f (x ∷ xs) = roseMap f x ∷ rosesMap f xs

mutual
  roseMapId : {A : Set} (t : Rose A) → roseMap (λ x → x) t ≡ t
  roseMapId (rose x xs) i = rose x (rosesMapId xs i)

  rosesMapId : {A : Set} (ts : List (Rose A)) → rosesMap (λ x → x) ts ≡ ts
  rosesMapId [] = refl
  rosesMapId (x ∷ xs) i = roseMapId x i ∷ rosesMapId xs i

module Compose {A B C : Set} (f : A → B) (g : B → C) where
  mutual
    law : (t : Rose A) → roseMap g (roseMap f t) ≡ roseMap (λ x → g (f x)) t
    law (rose x xs) i = rose (g (f x)) (laws xs i)

    laws : (xs : List (Rose A)) → rosesMap g (rosesMap f xs) ≡ rosesMap (λ x → g (f x)) xs
    laws [] = refl
    laws (x ∷ xs) i = law x i ∷ laws xs i

-- The path endpoint reconstructs a cons cell from two smaller arguments.
data Pruned : Set where
  bundle : List Pruned → Pruned
  discard : (x : Pruned) (xs : List Pruned) → bundle (x ∷ xs) ≡ bundle xs

mutual
  walk : Pruned → Pruned
  walk (bundle xs) = bundle (walks xs)
  walk (discard x xs i) = discard (walk x) (walks xs) i

  walks : List Pruned → List Pruned
  walks [] = []
  walks (x ∷ xs) = walk x ∷ walks xs

mutual
  walkId : (x : Pruned) → walk x ≡ x
  walkId (bundle xs) i = bundle (walksId xs i)
  walkId (discard x xs j) i = discard (walkId x i) (walksId xs i) j

  walksId : (xs : List Pruned) → walks xs ≡ xs
  walksId [] = refl
  walksId (x ∷ xs) i = walkId x i ∷ walksId xs i
