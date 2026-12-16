{-# OPTIONS --safe --cubical #-}
-- Independent proof for small categories and set-valued presheaves.
module CheckYoneda where

open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import CheckUa using (refl; IsProp; propLine; Equiv; BiInv)
open import CheckAlgebra using (IsSet; _∙_; cong; sym)

record Category (O : Set) : Set₁ where
  infixl 25 _⋆_
  field
    Hom : O → O → Set
    homSet : (x y : O) → IsSet (Hom x y)
    id : (x : O) → Hom x x
    _⋆_ : ∀ {x y z} → Hom x y → Hom y z → Hom x z
    left  : ∀ {x y} (f : Hom x y) → id x ⋆ f ≡ f
    right : ∀ {x y} (f : Hom x y) → f ⋆ id y ≡ f
    assoc : ∀ {w x y z} (f : Hom w x) (g : Hom x y) (h : Hom y z) →
            (f ⋆ g) ⋆ h ≡ f ⋆ (g ⋆ h)

module Yoneda {O : Set} (C : Category O) where
  open Category C

  record Presheaf : Set₁ where
    field
      F : O → Set
      set : (x : O) → IsSet (F x)
      res : ∀ {x y} → Hom x y → F y → F x
      unit : ∀ {x} (u : F x) → res (id x) u ≡ u
      comp : ∀ {x y z} (f : Hom x y) (g : Hom y z) (u : F z) →
             res (f ⋆ g) u ≡ res f (res g u)

  open Presheaf

  Y : O → Presheaf
  F (Y a) x = Hom x a
  set (Y a) x = homSet x a
  res (Y a) f h = f ⋆ h
  unit (Y a) = left
  comp (Y a) = assoc

  Components : Presheaf → Presheaf → Set
  Components P Q = (x : O) → F P x → F Q x

  Natural : (P Q : Presheaf) → Components P Q → Set
  Natural P Q t = (x y : O) (f : Hom x y) (u : F P y) →
                  res Q f (t y u) ≡ t x (res P f u)

  infix 10 _⇒_
  record _⇒_ (P Q : Presheaf) : Set where
    constructor trans
    field
      at : Components P Q
      natural : Natural P Q at

  open _⇒_

  private
    variable
      a b c : O
      P Q R : Presheaf

  naturalProp : (t : Components P Q) → IsProp (Natural P Q t)
  naturalProp {Q = Q} t p q i x y f u = set Q x _ _ (p x y f u) (q x y f u) i

  ext : (s t : P ⇒ Q) → ((x : O) (u : F P x) → at s x u ≡ at t x u) → s ≡ t
  ext {P} {Q} s t h i =
    trans (p i) (propLine (λ j → Natural P Q (p j)) (natural s) (natural t)
                  (naturalProp {P} {Q} (at t)) i)
    where
    p : at s ≡ at t
    p j x u = h x u j

  identity : P ⇒ P
  identity = trans (λ _ u → u) (λ _ _ _ _ → refl)

  infixl 20 _▷_
  _▷_ : P ⇒ Q → Q ⇒ R → P ⇒ R
  trans s p ▷ trans t q = trans (λ x u → t x (s x u))
    (λ x y f u → q x y f (s y u) ∙ cong (t x) (p x y f u))

  evaluate : Y a ⇒ P → F P a
  evaluate {a} t = at t a (id a)

  lift : F P a → Y a ⇒ P
  lift {P} u = trans (λ _ f → res P f u) (λ _ _ f g → sym (comp P f g u))

  β : (u : F P a) → evaluate (lift {P} {a} u) ≡ u
  β {P} u = unit P u

  η : (t : Y a ⇒ P) → lift (evaluate t) ≡ t
  η {a} t = ext (lift (evaluate t)) t λ x f →
    natural t x a f (id a) ∙ cong (at t x) (right f)

  yoneda : (a : O) (P : Presheaf) → Equiv (Y a ⇒ P) (F P a)
  yoneda a P = evaluate , ((lift , η) , (lift , β {P} {a}))

  post : Hom a b → Y a ⇒ Y b
  post {a} {b} = lift {Y b} {a}

  inObject : (f : Hom a b) (t : Y b ⇒ P) → res P f (evaluate t) ≡ evaluate (post f ▷ t)
  inObject {a} f t = (λ i → at (η t i) a f) ∙ cong (at t a) (sym (left f))

  inPresheaf : (t : Y a ⇒ P) (s : P ⇒ Q) → evaluate (t ▷ s) ≡ at s a (evaluate t)
  inPresheaf t s = refl

  liftInPresheaf : (s : P ⇒ Q) (u : F P a) →
                   lift {P} {a} u ▷ s ≡ lift {Q} {a} (at s a u)
  liftInPresheaf {P} {Q} {a} s u =
    ext (lift u ▷ s) (lift (at s a u)) λ x f → sym (natural s x a f u)

  liftInObject : (f : Hom a b) (u : F P b) →
                 lift {P} {a} (res P f u) ≡ post f ▷ lift {P} {b} u
  liftInObject {P = P} f u =
    ext (lift (res P f u)) (post f ▷ lift u) λ x h → sym (comp P h f u)

  postId : (a : O) → post (id a) ≡ identity
  postId a = ext (post (id a)) identity λ x h → right h

  postComp : (f : Hom a b) (g : Hom b c) → post (f ⋆ g) ≡ post f ▷ post g
  postComp {c = c} f g = liftInObject {P = Y c} f g

  fullyFaithful : (a b : O) → BiInv (Hom a b) (Y a ⇒ Y b) post
  fullyFaithful a b = (evaluate , β {Y b} {a}) , (evaluate , η)
