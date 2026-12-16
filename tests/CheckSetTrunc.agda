{-# OPTIONS --safe --cubical #-}
-- Independent check of the square constructor and its induction rules.
module CheckSetTrunc where

open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Sigma
open import CheckUa using (refl; Equiv; IsProp; propLine)
open import CheckHit using (Circle; base; loop)
open import CheckAlgebra using (IsSet)
open import CheckGroupPath using (overSet; propSet)

private
  variable
    A B : Set

data ST (A : Set) : Set where
  inc : A → ST A
  squash : (x y : ST A) (p q : x ≡ y) → p ≡ q

rec : (A → B) → IsSet B → ST A → B
rec f s (inc a) = f a
rec f s (squash x y p q i j) =
  s (rec f s x) (rec f s y) (λ r → rec f s (p r)) (λ r → rec f s (q r)) i j

ind : (P : ST A → Set) → ((x : ST A) → IsSet (P x)) →
      ((a : A) → P (inc a)) → (z : ST A) → P z
ind P s f (inc a) = f a
ind P s f (squash x y p q i j) =
  propLine (λ r → PathP (λ t → P (squash x y p q r t)) (ind P s f x) (ind P s f y))
           (λ t → ind P s f (p t)) (λ t → ind P s f (q t))
           (overSet (λ t → P (q t)) (ind P s f x) (ind P s f y) (s y)) i j

indProp : (P : ST A → Set) → ((x : ST A) → IsProp (P x)) →
          ((a : A) → P (inc a)) → (z : ST A) → P z
indProp P h = ind P (λ x → propSet (h x))

ext : IsSet B → (f g : ST A → B) → ((a : A) → f (inc a) ≡ g (inc a)) → f ≡ g
ext s f g h i t = indProp (λ x → f x ≡ g x) (λ x → s (f x) (g x)) h t i

universal : IsSet B → Equiv (ST A → B) (A → B)
universal s = (λ g a → g (inc a)) , ((extend , (λ g → ext s (extend (λ a → g (inc a))) g (λ _ → refl))) ,
                                        (extend , (λ _ → refl)))
  where
  extend = λ f → rec f s

alreadySet : IsSet A → Equiv (ST A) A
alreadySet {A} s = forget , ((inc , (λ t i → back i t)) , (inc , (λ _ → refl)))
  where
  forget = rec (λ a → a) s
  back : (λ t → inc (forget t)) ≡ (λ t → t)
  back = ext squash _ _ (λ _ → refl)

center : (z : ST Circle) → inc base ≡ z
center = indProp (λ z → inc base ≡ z) (squash (inc base)) fromCircle
  where
  fromCircle : (t : Circle) → inc base ≡ inc t
  fromCircle base = refl
  fromCircle (loop i) = propLine (λ j → inc base ≡ inc (loop j)) refl refl
                          (squash (inc base) (inc base)) i

-- The same kind of recursive argument can occur on point constructors
-- and in the boundary of a later cell.
data Tracked (A : Set) : Set where
  tag : A → Tracked A
  stash : (x : Tracked A) → x ≡ x → Tracked A
  replay : (x y : Tracked A) → x ≡ y → x ≡ y
  remember : (x y : Tracked A) (p : x ≡ y) → replay x y p ≡ p

copy : Tracked A → Tracked A
copy (tag x) = tag x
copy (stash x p) = stash (copy x) (λ i → copy (p i))
copy (replay x y p j) = replay (copy x) (copy y) (λ i → copy (p i)) j
copy (remember x y p j k) = remember (copy x) (copy y) (λ i → copy (p i)) j k

copyId : (x : Tracked A) → copy x ≡ x
copyId (tag x) = refl
copyId (stash x p) t = stash (copyId x t) (λ i → copyId (p i) t)
copyId (replay x y p j) t = replay (copyId x t) (copyId y t) (λ i → copyId (p i) t) j
copyId (remember x y p j k) t = remember (copyId x t) (copyId y t) (λ i → copyId (p i) t) j k
