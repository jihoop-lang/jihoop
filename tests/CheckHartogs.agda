{-# OPTIONS --safe --cubical #-}
-- Cross-check the induction on the quotient of order codes used by
-- Hartogs. The argument only needs well-foundedness of the source
-- relations. It does not need linearity or a choice of representatives.
module CheckHartogs where

open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import CheckUa using (IsProp)
open import CheckAlgebra using (Empty)
open import CheckQuotient using (Quot; [_]; predicate; indProp; Props; propExt)
open import CheckFirstIso using (Trunc; inc; join; truncRec; byTriples)

record Order : Set₁ where
  field
    El : Set
    lt : El → El → Set
    induction : (P : El → Set) → ((x : El) → IsProp (P x)) →
      ((x : El) → ((y : El) → lt y x → P y) → P x) → (x : El) → P x

open Order
private
  variable U V W : Order

record Increasing (U V : Order) : Set where
  constructor up
  field
    run : El U → El V
    mono : {x y : El U} → lt U x y → lt V (run x) (run y)

open Increasing

record Bounded (U V : Order) : Set where
  constructor bound
  field
    top : El V
    embedding : Increasing U V
    below : (x : El U) → lt V (run embedding x) top

open Bounded

compose : Increasing U V → Increasing V W → Increasing U W
compose f g = up (λ x → run g (run f x)) (λ r → mono g (mono f r))

pre : Trunc (Increasing U V) → Trunc (Bounded V W) → Trunc (Bounded U W)
pre r s = truncRec (λ f → truncRec (λ b →
    inc (bound (top b) (compose f (embedding b)) (λ x → below b (run f x)))) join s) join r

post : Trunc (Bounded U V) → Trunc (Increasing V W) → Trunc (Bounded U W)
post r s = truncRec (λ g → truncRec (λ b →
    inc (bound (run g (top b)) (compose (embedding b) g) (λ x → mono g (below b x)))) join r) join s

-- A bounded increasing endomap would move its bound down, and hence
-- also its image, indefinitely.
noBound : Bounded U U → Empty
noBound {U} (bound b f down) = induction U (λ x → lt U (run f x) x → Empty)
    (λ x p q i r → emptyProp (p r) (q r) i) (λ x ih r → ih (run f x) r (mono f r)) b (down b)
  where
  emptyProp : IsProp Empty
  emptyProp ()

module OrderTypes {C : Set} (D : C → Order) where
  Small : C → C → Set
  Small c d = Trunc (Increasing (D c) (D d))

  Same : C → C → Set
  Same c d = Σ (Small c d) (λ _ → Small d c)

  H = Quot Same

  -- Descend the bounded-map test, once in each argument.
  test : C → C → Props
  test c d = Trunc (Bounded (D c) (D d)) , join

  column : C → H → Props
  column c = predicate (test c) λ d e p → propExt (test c d) (test c e)
     (λ r → post r (fst p)) (λ r → post r (snd p))

  weaken : (c d : C) → Small c d → (h : H) → fst (column d h) → fst (column c h)
  weaken c d p = indProp (λ h → fst (column d h) → fst (column c h))
      (λ h f g i x → snd (column c h) (f x) (g x) i) (λ _ → pre p)

  relation : H → H → Props
  relation x y = predicate (λ c → column c y) (λ c d p →
    propExt (column c y) (column d y) (weaken d c (snd p) y) (weaken c d (fst p) y)) x

  Before : H → H → Set
  Before x y = fst (relation x y)

  module Induction (P : H → Set) (s : (x : H) → IsProp (P x))
                   (step : (x : H) → ((y : H) → Before y x → P y) → P x) where

    stepCode : (c : C) → ((d : C) → Trunc (Bounded (D d) (D c)) → P [ d ]) → P [ c ]
    stepCode c earlier = step [ c ] (indProp (λ y → Before y [ c ] → P y)
        (λ y f g i r → s y (f r) (g r) i) earlier)

    -- Work inside a single order D c. At x handle every code whose
    -- increasing map lands strictly before x. A bounded map into that
    -- code has its bound mapped to an earlier point.
    code : (c : C) → P [ c ]
    code c = stepCode c λ d → truncRec
        (λ b → all (top b) d (embedding b) (below b)) (s [ d ])
      where
      Q : El (D c) → Set
      Q x = (d : C) (g : Increasing (D d) (D c)) →
        ((a : El (D d)) → lt (D c) (run g a) x) → P [ d ]

      all : (x : El (D c)) → Q x
      all = induction (D c) Q (λ x u v i d g h → s [ d ] (u d g h) (v d g h) i)
        (λ x ih d g h → stepCode d λ e → truncRec
          (λ b → ih (run g (top b)) (h (top b)) e (compose (embedding b) g)
                    (λ a → mono g (below b a))) (s [ e ]))

    result : (x : H) → P x
    result = indProp P s code

  quotientOrder : Order
  El quotientOrder = H
  lt quotientOrder = Before
  induction quotientOrder = Induction.result

  noBoundedSelfMap : Bounded quotientOrder quotientOrder → Empty
  noBoundedSelfMap = noBound

  transitive : (x y z : H) → Before x y → Before y z → Before x z
  transitive = byTriples (λ x y z → Before x y → Before y z → Before x z)
      (λ x y z f g i p q → snd (relation x z) (f p q) (g p q) i)
      (λ a b c p q → pre (truncRec (λ t → inc (embedding t)) join p) q)

  segment : H → Order
  El (segment x) = Σ H (λ y → Before y x)
  lt (segment x) u v = Before (fst u) (fst v)
  induction (segment x) P s step (y , p) =
    Induction.result (λ z → (q : Before z x) → P (z , q))
      (λ z f g i q → s (z , q) (f q) (g q) i)
      (λ z ih q → step (z , q) λ w r → ih (fst w) r (snd w)) y p

  segmentMono : (x y : H) → Before x y → Bounded (segment x) (segment y)
  segmentMono x y r = bound (x , r)
    (up (λ w → fst w , transitive (fst w) x y (snd w) r) (λ p → p)) snd

  segmentBound : (x : H) → Bounded (segment x) quotientOrder
  segmentBound x = bound x (up fst (λ p → p)) snd

  Represents : Order → Set
  Represents U = Σ C (λ c → Σ (Trunc (Increasing U (D c))) (λ _ → Trunc (Increasing (D c) U)))

  strictly : {X Y : Order} (u : Represents X) (v : Represents Y) →
             Bounded X Y → Before [ fst u ] [ fst v ]
  strictly u v b = post (pre (snd (snd u)) (inc b)) (fst (snd v))

  -- If the quotient and all its proper segments had codes, the map
  -- sending a point to the class of its segment would be increasing
  -- and bounded by the code for the quotient itself.
  diagonal : Represents quotientOrder → ((x : H) → Represents (segment x)) → Empty
  diagonal full code = noBoundedSelfMap (bound [ fst full ] rank bounded)
    where
    rank : Increasing quotientOrder quotientOrder
    run rank x = [ fst (code x) ]
    mono rank {x} {y} p = strictly (code x) (code y) (segmentMono x y p)

    bounded : (x : H) → Before (run rank x) [ fst full ]
    bounded x = strictly (code x) full (segmentBound x)
