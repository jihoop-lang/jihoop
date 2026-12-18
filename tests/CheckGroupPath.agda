{-# OPTIONS --safe --cubical #-}
-- Manual check of lib/libmath/algebra/grouppath.jhp using Agda's record transport.
module CheckGroupPath where

open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primHComp to hcomp; primTransp to transp;
            primIMin to _∧_; primIMax to _∨_)
open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Bool
open import CheckUa using (IsProp; Equiv; ua; uaBeta; uaBetaInv; transport;
                           backwards; propLine; refl; transportBack; backTransport; uaEta)
open import CheckHit using (toPathP; Loops; Int; winding; loopSpace; Above; Below; suc; zero)
open import CheckAlgebra using (IsSet; Group; group; GroupIso; π₁; integerGroup;
                                π₁≅ℤ; sym; _∙_; cong; Preserves; iso; contract; setFromNormalizer;
                                inversePreserves; addComm; negative)
open Group
open GroupIso using (f; g; hom; back; section; retract)

private
  variable
    A B : Set

propSet : IsProp A → IsSet A
propSet h x y p q i j =
  hcomp (λ k → λ { (i = i0) → h x (p j) k ; (i = i1) → h x (q j) k
                  ; (j = i0) → h x x k     ; (j = i1) → h x y k }) x

isSetProp : IsProp (IsSet A)
isSetProp s t i x y p q = propSet (s x y) p q (s x y p q) (t x y p q) i

lawSquare : (s : IsSet A) {x y a b : A} (p : x ≡ y) (q : a ≡ b)
            (l : x ≡ a) (r : y ≡ b) → PathP (λ i → p i ≡ q i) l r
lawSquare s p q l r = propLine (λ i → p i ≡ q i) l r (s _ _)

-- Equality of products implies equality of the units and inverses.
groupExt : (G H : Group A) → mul G ≡ mul H → G ≡ H
groupExt {A} G H op i = group (isSetProp s (set H) i) (op i) (u i) (λ x → v x i)
  (λ x y z → lawSquare s (λ j → op j (op j x y) z) (λ j → op j x (op j y z))
      (assoc G x y z) (assoc H x y z) i)
  (λ x → lawSquare s (λ j → op j (u j) x) refl (left G x) (left H x) i)
  (λ x → lawSquare s (λ j → op j x (u j)) refl (right G x) (right H x) i)
  (λ x → lawSquare s (λ j → op j (v x j) x) u (invL G x) (invL H x) i)
  (λ x → lawSquare s (λ j → op j x (v x j)) u (invR G x) (invR H x) i)
  where
  s = set G
  u : e G ≡ e H
  u = sym (right H (e G)) ∙ (λ j → op (~ j) (e G) (e H)) ∙ left G (e H)

  v : (x : A) → inv G x ≡ inv H x
  v x = sym (left H (inv G x)) ∙ cong (λ y → mul H y (inv G x)) (sym (invL H x)) ∙
        assoc H (inv H x) x (inv G x) ∙ cong (mul H (inv H x)) invPath ∙ right H (inv H x)
    where
    invPath : mul H x (inv G x) ≡ e H
    invPath = (λ j → op (~ j) x (inv G x)) ∙ invR G x ∙ u

asEquiv : {G : Group A} {H : Group B} → GroupIso G H → Equiv A B
asEquiv d = f d , ((g d , section d) , (g d , retract d))

BinOp : Set → Set
BinOp A = A → A → A

transportedProduct : {G : Group A} {H : Group B} (d : GroupIso G H) →
    transport (λ i → BinOp (ua (asEquiv d) i)) (mul G) ≡ mul H
transportedProduct {B = B} {G} {H} d i x y =
  hcomp (λ j → λ { (i = i0) → uaBeta E (mul G (invMap x) (invMap y)) (~ j)
                  ; (i = i1) → mul H (roundTrip x j) (roundTrip y j) })
        (hom d (invMap x) (invMap y) i)
  where
  E = asEquiv d
  invMap = backwards (ua E)
  roundTrip : (z : B) → f d (invMap z) ≡ z
  roundTrip z = cong (f d) (uaBetaInv E z) ∙ retract d z

Groups : Set₁
Groups = Σ Set Group

groupPath : {G : Group A} {H : Group B} → GroupIso G H →
            PathP (λ _ → Groups) (A , G) (B , H)
groupPath {G = G} {H} d i =
  ua (asEquiv d) i , toPathP P G H (groupExt (transport P G) H (transportedProduct d)) i
  where
  P : Group _ ≡ Group _
  P j = Group (ua (asEquiv d) j)

circleGroupPath : PathP (λ _ → Groups) (Loops , π₁) (Int , integerGroup)
circleGroupPath = groupPath π₁≅ℤ

underlyingPath : (λ i → fst (circleGroupPath i)) ≡ loopSpace
underlyingPath = refl

circleGroupBeta : (p : Loops) → transport (λ i → fst (circleGroupPath i)) p ≡ winding p
circleGroupBeta p = refl

-- On a fixed carrier, group structures form a set.
arrowSet : IsSet B → IsSet (A → B)
arrowSet s f g p q i j x = s (f x) (g x) (λ r → p r x) (λ r → q r x) i j

injectiveSet : (f : A → B) → IsSet B → ((x y : A) → f x ≡ f y → x ≡ y) → IsSet A
injectiveSet {A} f s ext = setFromNormalizer n contracts
  where
  c : (x : A) → x ≡ x
  c x = ext x x refl

  n : (x y : A) → x ≡ y → x ≡ y
  n x y p = sym (c x) ∙ ext x y (cong f p)

  contracts : (x : A) (p : x ≡ x) → n x x p ≡ refl
  contracts x p = (λ i → sym (c x) ∙ ext x x (s (f x) (f x) (cong f p) refl i)) ∙
                    contract (sym (c x))

groupStructureSet : IsSet (Group A)
groupStructureSet G H = injectiveSet mul (arrowSet (arrowSet (set G))) groupExt G H

overSet : (p : A ≡ B) (x : A) (y : B) → IsSet B → IsProp (PathP (λ i → p i) x y)
overSet p x y s =
  transport (λ i → IsProp (PathP (λ j → p (~ i ∨ j)) (transp (λ j → p (~ i ∧ j)) i x) y))
            (s (transport p x) y)

totalPathExt : {X : Set₁} (P : X → Set) → ((x : X) → IsSet (P x)) →
               {x y : Σ X P} (p q : x ≡ y) →
               PathP (λ _ → fst x ≡ fst y) (λ j → fst (p j)) (λ j → fst (q j)) → p ≡ q
totalPathExt P s {x} {y} p q r i j =
  r i j , propLine (λ t → PathP (λ k → P (r t k)) (snd x) (snd y))
                     (λ k → snd (p k)) (λ k → snd (q k))
                     (overSet (λ k → P (fst (q k))) (snd x) (snd y) (s (fst y))) i j

-- Transport preserves the group law by splitting it at i.
GroupPath : Group A → Group B → Set₁
GroupPath {A} {B} G H = PathP (λ _ → Groups) (A , G) (B , H)

pathIso : {G : Group A} {H : Group B} → GroupPath G H → GroupIso G H
pathIso {G = G} {H} p =
  iso (transport q) (backwards q) h
      (inversePreserves {G = G} {H} {transport q} {backwards q} h (transportBack q) (backTransport q))
      (transportBack q) (backTransport q)
  where
  q : _ ≡ _
  q i = fst (p i)
  h : Preserves G H (transport q)
  h x y i = transp (λ j → q (i ∨ j)) i
      (mul (snd (p i)) (transp (λ j → q (i ∧ j)) (~ i) x) (transp (λ j → q (i ∧ j)) (~ i) y))

groupEta : {G : Group A} {H : Group B} (p : GroupPath G H) → groupPath (pathIso p) ≡ p
groupEta p = totalPathExt Group (λ _ → groupStructureSet) (groupPath (pathIso p)) p
                          (uaEta (λ i → fst (p i)))

preservesProp : {G : Group A} {H : Group B} {u : A → B} → IsProp (Preserves G H u)
preservesProp {H = H} p q i x y = set H _ _ (p x y) (q x y) i

isoExt : {G : Group A} {H : Group B} (d t : GroupIso G H) →
         f d ≡ f t → g d ≡ g t → d ≡ t
isoExt {A} {B} {G} {H} d t u v i = iso (u i) (v i)
  (propLine (λ j → Preserves G H (u j)) (hom d) (hom t)
      (preservesProp {G = G} {H} {f t}) i)
  (propLine (λ j → Preserves H G (v j)) (back d) (back t)
      (preservesProp {G = H} {G} {g t}) i)
  (propLine (λ j → (x : A) → v j (u j x) ≡ x) (section d) (section t)
      (λ a b j x → set G _ _ (a x) (b x) j) i)
  (propLine (λ j → (y : B) → u j (v j y) ≡ y) (retract d) (retract t)
      (λ a b j y → set H _ _ (a y) (b y) j) i)

groupIsoEta : {G : Group A} {H : Group B} (d : GroupIso G H) → pathIso (groupPath d) ≡ d
groupIsoEta d = isoExt (pathIso (groupPath d)) d
                (λ i x → uaBeta (asEquiv d) x i) (λ i y → uaBetaInv (asEquiv d) y i)

groupUnivalence : (G : Group A) (H : Group B) → Equiv (GroupPath G H) (GroupIso G H)
groupUnivalence G H = pathIso , ((groupPath , groupEta) , (groupPath , groupIsoEta))

-- The sign automorphism induces a nonconstant loop of groups.
uniqueInverse : (G : Group A) (x y : A) → mul G x y ≡ e G → inv G x ≡ y
uniqueInverse G x y h = sym (right G (inv G x)) ∙ cong (mul G (inv G x)) (sym h) ∙
    sym (assoc G (inv G x) x y) ∙ cong (λ a → mul G a y) (invL G x) ∙ left G y

inverseProduct : (G : Group A) (x y : A) → inv G (mul G x y) ≡ mul G (inv G y) (inv G x)
inverseProduct G x y = uniqueInverse G (mul G x y) (mul G (inv G y) (inv G x))
  (sym (assoc G (mul G x y) (inv G y) (inv G x)) ∙
   cong (λ a → mul G a (inv G x)) cancel ∙ invR G x)
  where
  cancel : mul G (mul G x y) (inv G y) ≡ x
  cancel = assoc G x y (inv G y) ∙ cong (mul G x) (invR G y) ∙ right G x

inversionIso : (G : Group A) → ((x y : A) → mul G x y ≡ mul G y x) → GroupIso G G
inversionIso {A} G comm = iso (inv G) (inv G) h h involution involution
  where
  h : Preserves G G (inv G)
  h x y = inverseProduct G x y ∙ comm (inv G y) (inv G x)
  involution : (x : A) → inv G (inv G x) ≡ x
  involution x = uniqueInverse G (inv G x) x (invL G x)

changeSign : GroupPath integerGroup integerGroup
changeSign = groupPath (inversionIso integerGroup addComm)

signBeta : (z : Int) → transport (λ i → fst (changeSign i)) z ≡ negative z
signBeta z = refl

signNontrivial : changeSign ≡ refl → (X : Set) → X
signNontrivial p X = transport (λ i → classify (transport (λ j → fst (p i j)) (Above (suc zero)))) true
  where
  classify : Int → Set
  classify (Above _) = X
  classify (Below _) = Bool
