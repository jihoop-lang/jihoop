{-# OPTIONS --safe --cubical #-}
-- Recover the two-loop presentation from a pushout of actual circles.
module CheckWedge where

open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primIMin to _∧_; primIMax to _∨_; primHComp to hcomp)
open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import CheckUa using (refl; Equiv)
open import Agda.Builtin.Sigma
open import CheckHit using (Circle; base; loop)
open import CheckAlgebra using (Group; GroupIso; iso; _∙_; cong)
open import CheckSetTrunc using (inc; squash; indProp)
open import CheckFundamental using (One; star; center; fundamental; induced; inducedHom)
open import CheckFreeGroup using (F₂; wa; wb)
open import CheckEight using (Eight; α; β; G₈; π₁Eight≅Free) renaming (base to crossing)
open GroupIso using (f; g; hom; back; section; retract)

data Pushout {A B C : Set} (l : C → A) (r : C → B) : Set where
  inL : A → Pushout l r
  inR : B → Pushout l r
  seam : (z : C) → inL (l z) ≡ inR (r z)

pin : One → Circle
pin _ = base

Wedge = Pushout pin pin
o : Wedge
o = inL base

p q : o ≡ o
p i = inL (loop i)
q i = hcomp (λ j → λ { (i = i0) → seam star (~ j) ; (i = i1) → seam star (~ j) })
            (inR (loop i))

slide : PathP (λ t → PathP (λ _ → Wedge) (seam star t) (seam star t)) q (λ i → inR (loop i))
slide t i = hcomp (λ j → λ { (i = i0) → seam star (t ∨ ~ j)
                            ; (i = i1) → seam star (t ∨ ~ j)
                            ; (t = i1) → inR (loop i) }) (inR (loop i))

collapse : Wedge → Eight
collapse (inL base) = crossing
collapse (inL (loop i)) = α i
collapse (inR base) = crossing
collapse (inR (loop i)) = β i
collapse (seam _ _) = crossing

expand : Eight → Wedge
expand crossing = o
expand (α i) = p i
expand (β i) = q i

ce : (t : Eight) → collapse (expand t) ≡ t
ce crossing = refl
ce (α i) = refl
ce (β i) j = collapse (slide j i)

ec : (z : Wedge) → expand (collapse z) ≡ z
ec (inL base) = refl
ec (inL (loop i)) = refl
ec (inR base) = seam star
ec (inR (loop i)) j = slide j i
ec (seam z i) j = hcomp
  (λ k → λ { (i = i0) → o ; (i = i1) → seam (center z (~ k)) j
           ; (j = i0) → o ; (j = i1) → seam z i }) (seam z (i ∧ j))

wedgeEquiv : Equiv Wedge Eight
wedgeEquiv = collapse , ((expand , ec) , (expand , ce))

wedgeIso : GroupIso (fundamental o) G₈
wedgeIso = iso (induced collapse o) (induced expand crossing)
  (inducedHom collapse o) (inducedHom expand crossing)
  (indProp (λ z → induced expand crossing (induced collapse o z) ≡ z)
     (λ _ → squash _ _) (λ r i → inc (λ j → ec (r j) i)))
  (indProp (λ z → induced collapse o (induced expand crossing z) ≡ z)
     (λ _ → squash _ _) (λ r i → inc (λ j → ce (r j) i)))

compose : {A B C : Set} {G : Group A} {H : Group B}
          {K : Group C} → GroupIso G H → GroupIso H K → GroupIso G K
compose d e = iso (λ x → f e (f d x)) (λ y → g d (g e y))
  (λ x y → cong (f e) (hom d x y) ∙ hom e (f d x) (f d y))
  (λ x y → cong (g d) (back e x y) ∙ back d (g e x) (g e y))
  (λ x → cong (g d) (section e (f d x)) ∙ section d x)
  (λ y → cong (f e) (retract d (g e y)) ∙ retract e y)

π₁Wedge≅Free : GroupIso (fundamental o) F₂
π₁Wedge≅Free = compose wedgeIso π₁Eight≅Free

first : f π₁Wedge≅Free (inc p) ≡ wa
first = refl

second : f π₁Wedge≅Free (inc q) ≡ wb
second t = f π₁Eight≅Free (inc (λ i → collapse (slide t i)))
