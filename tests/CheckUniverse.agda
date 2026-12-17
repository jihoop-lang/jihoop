{-# OPTIONS --safe --cubical #-}
-- Independent check of the dependent square in cubical/universe.jhp.
-- The two dimensions of E are composition across the box and height
-- above the base. The prescribed sides can have arbitrary extent φ.
module CheckUniverse where

open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primIMin to _∧_; primComp to comp)
open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Cubical.Sub renaming (primSubOut to outS)

-- Fill down from the upper endpoint, keeping height j.
down : (T : I → Set) → T i1 → (j : I) → T j
down T y j = comp (λ r → T (~ ((~ j) ∧ r))) (λ r → λ { (j = i1) → y }) y

module Face (E : I → I → Set) (φ : I)
            (u : (i : I) → Partial φ (E i i1))
            (base : Sub (E i0 i1) φ (u i0)) where
  x : E i0 i1
  x = outS base

  cap : E i1 i0
  cap = comp (λ i → E i i0)
             (λ i → λ { (φ = i1) → down (E i) (u i itIsOne) i0 })
             (down (E i0) x i0)

  top : E i1 i1
  top = comp (λ i → E i i1) u x

  fillTop : (i : I) → E i i1
  fillTop i = comp (λ r → E (i ∧ r) i1)
                   (λ r → λ { (φ = i1) → u (i ∧ r) itIsOne
                             ; (i = i0) → x }) x

  -- Agda checks both endpoints, including the unconstrained φ case.
  square : PathP (E i1) cap top
  square j = comp (λ i → E i j)
                  (λ i → λ { (φ = i1) → down (E i) (u i itIsOne) j
                            ; (j = i1) → fillTop i })
                  (down (E i0) x j)

  -- On the intersection the two descriptions of the side must agree.
  -- With the spanning face active the result is the top composition.
  up : I → E i1 i1
  up δ = comp (E i1)
              (λ j → λ { (φ = i1) → down (E i1) (u i1 itIsOne) j
                        ; (δ = i1) → square j }) cap

  onSpan : up i1 ≡ top
  onSpan _ = top

  onSide : (δ : I) → PartialP φ (λ o → up δ ≡ u i1 o)
  onSide δ (φ = i1) = λ _ → up δ
