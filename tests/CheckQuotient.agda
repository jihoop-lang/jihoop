{-# OPTIONS --safe --cubical #-}
-- Set quotients, their eliminators, and the equivalence on functions.
module CheckQuotient where

open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Sigma
open import CheckUa using (refl; Equiv; IsProp; propLine)
open import CheckAlgebra using (IsSet)
open import CheckGroupPath using (overSet; propSet; arrowSet)
import CheckSetTrunc as ST

private
  variable
    A B : Set
    R : A → A → Set

data Quot {A : Set} (R : A → A → Set) : Set where
  [_] : A → Quot R
  relate : (a b : A) → R a b → [ a ] ≡ [ b ]
  squash : (x y : Quot R) (p q : x ≡ y) → p ≡ q

Respects : (A → A → Set) → (A → B) → Set
Respects {A} R f = (a b : A) → R a b → f a ≡ f b

rec : IsSet B → (f : A → B) → Respects R f → Quot R → B
rec s f h [ a ] = f a
rec s f h (relate a b r i) = h a b r i
rec s f h (squash x y p q i j) =
  s (rec s f h x) (rec s f h y) (λ r → rec s f h (p r)) (λ r → rec s f h (q r)) i j

ind : {R : A → A → Set} → (P : Quot R → Set) → ((x : Quot R) → IsSet (P x)) →
      (f : (a : A) → P [ a ]) →
      ((a b : A) (r : R a b) → PathP (λ i → P (relate a b r i)) (f a) (f b)) →
      (z : Quot R) → P z
ind P s f h [ a ] = f a
ind P s f h (relate a b r i) = h a b r i
ind P s f h (squash x y p q i j) =
  propLine (λ r → PathP (λ t → P (squash x y p q r t)) (ind P s f h x) (ind P s f h y))
           (λ t → ind P s f h (p t)) (λ t → ind P s f h (q t))
           (overSet (λ t → P (q t)) (ind P s f h x) (ind P s f h y) (s y)) i j

indProp : {R : A → A → Set} → (P : Quot R → Set) → ((x : Quot R) → IsProp (P x)) →
          ((a : A) → P [ a ]) → (z : Quot R) → P z
indProp P h f = ind P (λ x → propSet (h x)) f
  (λ a b r → propLine (λ i → P (relate a b r i)) (f a) (f b) (h [ b ]))

ext : {R : A → A → Set} → IsSet B → (f g : Quot R → B) →
      ((a : A) → f [ a ] ≡ g [ a ]) → f ≡ g
ext s f g h i x = indProp (λ y → f y ≡ g y) (λ y → s (f y) (g y)) h x i

Compatible : (A → A → Set) → Set → Set
Compatible {A} R B = Σ (A → B) (Respects R)

universal : {R : A → A → Set} → IsSet B → Equiv (Quot R → B) (Compatible R B)
universal {A} {B} {R} s =
  restrict , ((lift , (λ g → ext s (lift (restrict g)) g (λ _ → refl))) , (lift , (λ _ → refl)))
  where
  restrict : (Quot R → B) → Compatible R B
  restrict g = (λ a → g [ a ]) , (λ a b r i → g (relate a b r i))
  lift : Compatible R B → Quot R → B
  lift t = rec s (fst t) (snd t)

rec₂ : {R : A → A → Set} → IsSet B → (f : A → A → B) →
       ((a b : A) → R a b → (c : A) → f a c ≡ f b c) →
       ((a : A) → Respects R (f a)) → Quot R → Quot R → B
rec₂ {R = R} s f l r = rec (arrowSet s) row (λ a b w → ext s (row a) (row b) (l a b w))
  where
  row = λ a → rec {R = R} s (f a) (r a)

byEquality : Equiv (Quot {A} _≡_) (ST.ST A)
byEquality {A} = f , ((g , (λ x i → l i x)) , (g , (λ x i → r i x)))
  where
  f : Quot {A} _≡_ → ST.ST A
  f = rec ST.squash ST.inc (λ _ _ p i → ST.inc (p i))
  g : ST.ST A → Quot {A} _≡_
  g = ST.rec [_] squash
  l : (λ x → g (f x)) ≡ (λ x → x)
  l = ext squash _ _ (λ _ → refl)
  r : (λ x → f (g x)) ≡ (λ x → x)
  r = ST.ext ST.squash _ _ (λ _ → refl)

-- Decode equality of classes when the relation is a propositional
-- equivalence relation.
open import CheckUa using (typePathExt; transport; ua)
open import CheckGroupPath using (totalPathExt)

Props : Set₁
Props = Σ Set IsProp

isPropProp : IsProp (IsProp A)
isPropProp h k i x y = propSet h x y (h x y) (k x y) i

propsSet : (x y : Props) (p q : x ≡ y) → p ≡ q
propsSet x y p q =
  totalPathExt IsProp (λ _ → propSet isPropProp) p q
    (typePathExt (λ i → fst (p i)) (λ i → fst (q i)) (λ a → snd y _ _))

propExt : (x y : Props) → (fst x → fst y) → (fst y → fst x) → x ≡ y
propExt x y f g i = ua w i , propLine (λ j → IsProp (ua w j)) (snd x) (snd y) isPropProp i
  where
  w : Equiv (fst x) (fst y)
  w = f , ((g , (λ a → snd x (g (f a)) a)) , (g , (λ b → snd y (f (g b)) b)))

predicate : {R : A → A → Set} → (P : A → Props) →
            ((x y : A) → R x y → P x ≡ P y) → Quot R → Props
predicate P h [ a ] = P a
predicate P h (relate x y r i) = h x y r i
predicate P h (squash x y p q i j) = propsSet (predicate P h x) (predicate P h y)
    (λ r → predicate P h (p r)) (λ r → predicate P h (q r)) i j

effective : (R : A → A → Set) → ((x y : A) → IsProp (R x y)) →
            ((x : A) → R x x) → ((x y : A) → R x y → R y x) →
            ((x y z : A) → R x y → R y z → R x z) →
            (a b : A) → PathP (λ _ → Quot R) [ a ] [ b ] → R a b
effective {A} R prop self rev join a b p = transport (λ i → fst (D (p i))) (self a)
  where
  P : A → Props
  P x = R a x , prop a x
  D : Quot R → Props
  D = predicate P (λ x y r → propExt (P x) (P y)
                    (λ u → join a x y u r) (λ v → join a y x v (rev x y r)))
