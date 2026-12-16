{-# OPTIONS --safe --cubical #-}
-- Independent transcription of the direct product and torus argument.
module CheckTorusGroup where

open import Agda.Primitive.Cubical renaming (primINeg to ~_)
open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import CheckUa using (Equiv; refl; transport; ua)
open import CheckHit using (Circle; base; Loops; Int; Above; Below; suc; zero;
    Torus; origin; lon; lat; pairT; split; joinSplit; splitEach;
    turns; winding; decodeEncode; encodeDecode; windingConcat)
open import CheckAlgebra using (Group; group; GroupIso; iso; Preserves; IsSet; _∙_; sym;
    inversePreserves; assocPath; unitL; unitR; contract; integerGroup)
open import CheckGroupPath using (GroupPath; groupPath)
open Group

private
  variable
    A B : Set

infixr 40 _×_
_×_ : Set → Set → Set
A × B = Σ A (λ _ → B)

prodSet : IsSet A → IsSet B → IsSet (A × B)
prodSet s t x y p q i j =
    s (fst x) (fst y) (λ r → fst (p r)) (λ r → fst (q r)) i j ,
    t (snd x) (snd y) (λ r → snd (p r)) (λ r → snd (q r)) i j

prodGroup : Group A → Group B → Group (A × B)
prodGroup G H = group (prodSet (set G) (set H))
    (λ x y → mul G (fst x) (fst y) , mul H (snd x) (snd y))
    (e G , e H) (λ x → inv G (fst x) , inv H (snd x))
    (λ x y z i → assoc G (fst x) (fst y) (fst z) i , assoc H (snd x) (snd y) (snd z) i)
    (λ x i → left G (fst x) i , left H (snd x) i)
    (λ x i → right G (fst x) i , right H (snd x) i)
    (λ x i → invL G (fst x) i , invL H (snd x) i)
    (λ x i → invR G (fst x) i , invR H (snd x) i)

Lattice = Int × Int
TorusLoops = origin ≡ origin

lonPart latPart : TorusLoops → Loops
lonPart p i = fst (split (p i))
latPart p i = snd (split (p i))

degrees : TorusLoops → Lattice
degrees p = winding (lonPart p) , winding (latPart p)

turnsT : Lattice → TorusLoops
turnsT z j = pairT (turns (fst z) j) (turns (snd z) j)

turnsWinding : (p : TorusLoops) → turnsT (degrees p) ≡ p
turnsWinding p = (λ i j → pairT (decodeEncode base (lonPart p) i j)
                                  (decodeEncode base (latPart p) i j)) ∙
                 (λ i j → joinSplit (p j) i)

windingTurns : (z : Lattice) → degrees (turnsT z) ≡ z
windingTurns (m , n) =
    (λ i → winding (λ j → fst (splitEach (turns m j) (turns n j) i)) ,
           winding (λ j → snd (splitEach (turns m j) (turns n j) i))) ∙
    (λ i → encodeDecode m i , encodeDecode n i)

torusLoopEquiv : Equiv TorusLoops Lattice
torusLoopEquiv = degrees , ((turnsT , turnsWinding) , (turnsT , windingTurns))

lattice = prodGroup integerGroup integerGroup
π₁T : Group TorusLoops
π₁T = group (transport (λ i → IsSet (ua torusLoopEquiv (~ i))) (set lattice))
    _∙_ refl sym assocPath unitL unitR (λ p → contract (sym p)) contract

preserves : Preserves π₁T lattice degrees
preserves p q i = windingConcat (lonPart p) (lonPart q) i , windingConcat (latPart p) (latPart q) i

π₁T≅ℤ² : GroupIso π₁T lattice
π₁T≅ℤ² = iso degrees turnsT preserves
     (inversePreserves {G = π₁T} {lattice} {degrees} {turnsT} preserves turnsWinding windingTurns)
     turnsWinding windingTurns

torusGroupPath : GroupPath π₁T lattice
torusGroupPath = groupPath π₁T≅ℤ²

mixed : degrees ((lon ∙ lon) ∙ sym lat) ≡ (Above (suc (suc zero)) , Below zero)
mixed = refl

torusGroupBeta : (p : TorusLoops) → transport (λ i → fst (torusGroupPath i)) p ≡ degrees p
torusGroupBeta p = refl
