{-# OPTIONS --safe --cubical #-}
-- Independent transcriptions of the indexed double cover, mutually
-- recursive trees and forests, and the identity and loop proofs.
module CheckFamilies where

open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primIMin to _∧_; primIMax to _∨_;
            primHComp to hcomp; primTransp to transp)
open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Cubical.Glue using (prim^unglue)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Bool
open import CheckUa using (refl; Equiv; ua; uaLine; src; onFace; transport; IsProp; propLine; flip; neg)
open import CheckHit using (Circle; base; loop; circleCover; Nat; zero; suc)

data Sheet : Circle → Set where
  red blue : Sheet base
  rise : PathP (λ i → Sheet (loop i)) red blue
  fall : PathP (λ i → Sheet (loop i)) blue red

Color = circleCover flip

dye : {x : Circle} → Sheet x → Color x
dye red = true
dye blue = false
dye (rise i) = uaLine flip true i
dye (fall i) = uaLine flip false i

move : Sheet base → Sheet base
move = transport (λ i → Sheet (loop i))

dyed : dye (move red) ≡ false
dyed = refl

again : dye (move (move red)) ≡ true
again = refl

track : Bool → (i : I) → Sheet (loop i)
track true i = fall i
track false i = rise i

pick : Bool → Sheet base
pick b = track b i1

pickStart : (b : Bool) → track (neg b) i0 ≡ pick b
pickStart true = refl
pickStart false = refl

project : (i : I) → Color (loop i) → Bool
project i c = prim^unglue {A = Bool} {φ = ~ i ∨ i} {T = src flip i} {e = onFace flip i} c

pickLoop : PathP (λ i → Color (loop i) → Sheet (loop i)) pick pick
pickLoop i c = hcomp (λ j → λ { (i = i0) → pickStart c j ; (i = i1) → pick c })
                      (track (project i c) i)

select : (x : Circle) → Color x → Sheet x
select base = pick
select (loop i) = pickLoop i

selectDye : {x : Circle} (z : Sheet x) → select x (dye z) ≡ z
selectDye red = refl
selectDye blue = refl
selectDye (rise i) t =
  hcomp (λ _ → λ { (i = i0) → red ; (i = i1) → blue ; (t = i1) → rise i }) (rise i)
selectDye (fall i) t =
  hcomp (λ _ → λ { (i = i0) → blue ; (i = i1) → red ; (t = i1) → fall i }) (fall i)

normBool : (x y : Bool) → x ≡ y → x ≡ y
normBool true true p = refl
normBool true false p = p
normBool false true p = p
normBool false false p = refl

normRefl : (x : Bool) → normBool x x refl ≡ refl
normRefl true = refl
normRefl false = refl

normPath : (x y : Bool) (p : x ≡ y) → normBool x y p ≡ p
normPath x y p = transport (λ i → normBool x (p i) (λ j → p (i ∧ j)) ≡ (λ j → p (i ∧ j)))
                           (normRefl x)

boolLoop : (x : Bool) (p : x ≡ x) → refl ≡ p
boolLoop true = normPath true true
boolLoop false = normPath false false

boolSet : (x y : Bool) → IsProp (x ≡ y)
boolSet x y p = transport (λ i → (q : x ≡ p i) → (λ j → p (i ∧ j)) ≡ q) (boolLoop x)

RightInv : Circle → Set
RightInv x = (b : Color x) → dye (select x b) ≡ b

dyeBase : RightInv base
dyeBase true = refl
dyeBase false = refl

rightProp : IsProp (RightInv base)
rightProp u v i b = boolSet (dye (pick b)) b (u b) (v b) i

dyeSelect : (x : Circle) → RightInv x
dyeSelect base = dyeBase
dyeSelect (loop i) = propLine (λ j → RightInv (loop j)) dyeBase dyeBase rightProp i

sheetEquiv : (x : Circle) → Equiv (Sheet x) (Color x)
sheetEquiv x = dye , ((select x , selectDye) , (select x , dyeSelect x))

sheetPath : (x : Circle) → Sheet x ≡ Color x
sheetPath x = ua (sheetEquiv x)

turnRed : move red ≡ blue
turnRed i = selectDye (move red) (~ i)

-- With an open z, Agda 2.8.0 leaves transpSheet stuck. Check the same
-- statement by retracting z to a point and proving both point cases.
turnPick : (b : Bool) → dye (move (pick b)) ≡ neg (dye (pick b))
turnPick true = refl
turnPick false = refl

turnColor : (z : Sheet base) → dye (move z) ≡ neg (dye z)
turnColor z = transport (λ i → dye (move (selectDye z i)) ≡ neg (dye (selectDye z i))) (turnPick (dye z))

-- Size-indexed trees and forests with a path constructor in each family.
plusNat : Nat → Nat → Nat
plusNat zero m = m
plusNat (suc n) m = suc (plusNat n m)

mutual
  data Tree (A : Set) : Nat → Set where
    node : (n : Nat) → A → Forest A n → Tree A (suc n)
    twist : (n : Nat) (a : A) (xs : Forest A n) → node n a xs ≡ node n a xs

  data Forest (A : Set) : Nat → Set where
    bare : Forest A zero
    grow : (n m : Nat) → Tree A n → Forest A m → Forest A (plusNat n m)
    swapTrees : (n m : Nat) (x y : Tree A n) (xs : Forest A m) →
      grow n (plusNat n m) x (grow n m y xs) ≡ grow n (plusNat n m) y (grow n m x xs)

mutual
  mapTree : {A B : Set} {n : Nat} → Tree A n → (A → B) → Tree B n
  mapTree (node n a xs) f = node n (f a) (mapForest xs f)
  mapTree (twist n a xs i) f = twist n (f a) (mapForest xs f) i

  mapForest : {A B : Set} {n : Nat} → Forest A n → (A → B) → Forest B n
  mapForest bare f = bare
  mapForest (grow n m x xs) f = grow n m (mapTree x f) (mapForest xs f)
  mapForest (swapTrees n m x y xs i) f = swapTrees n m (mapTree x f) (mapTree y f) (mapForest xs f) i

mutual
  mapTreeId : {A : Set} {n : Nat} (t : Tree A n) → mapTree t (λ a → a) ≡ t
  mapTreeId (node n a xs) j = node n a (mapForestId xs j)
  mapTreeId (twist n a xs i) j = twist n a (mapForestId xs j) i

  mapForestId : {A : Set} {n : Nat} (xs : Forest A n) → mapForest xs (λ a → a) ≡ xs
  mapForestId bare = refl
  mapForestId (grow n m x xs) j = grow n m (mapTreeId x j) (mapForestId xs j)
  mapForestId (swapTrees n m x y xs i) j =
    swapTrees n m (mapTreeId x j) (mapTreeId y j) (mapForestId xs j) i

-- The ordinary indexed identity type and cubical paths are equivalent.
data Id (A : Set) (x : A) : A → Set where
  same : Id A x x

idInd : (A : Set) (x : A) (P : (y : A) → Id A x y → Set) →
        P x same → (y : A) (e : Id A x y) → P y e
idInd A x P d .x same = d

idToPath : {A : Set} {x y : A} → Id A x y → x ≡ y
idToPath same = refl

pathToId : {A : Set} {x y : A} → x ≡ y → Id A x y
pathToId {A} {x} p = transport (λ i → Id A x (p i)) same

idPathId : {A : Set} {x y : A} (e : Id A x y) → pathToId (idToPath e) ≡ e
idPathId {A} {x} same j = transp (λ _ → Id A x x) j same

pathIdPath : {A : Set} {x y : A} (p : x ≡ y) → idToPath (pathToId p) ≡ p
pathIdPath {A} {x} p = transport (λ j → idToPath (pathToId (λ i → p (i ∧ j))) ≡ (λ i → p (i ∧ j)))
                                (λ j → idToPath (transp (λ _ → Id A x x) j same))

idPathEquiv : (A : Set) (x y : A) → Equiv (Id A x y) (x ≡ y)
idPathEquiv A x y = idToPath , ((pathToId , idPathId) , (pathToId , pathIdPath))

idPath : (A : Set) (x y : A) → Id A x y ≡ (x ≡ y)
idPath A x y = ua (idPathEquiv A x y)

-- A nontrivial inhabitant of the indexed identity family.
open import CheckHit using (Int; Above; Below; winding; loopSpace; reverse)

LoopId = Id Circle base base

idForward : winding (idToPath (pathToId loop)) ≡ Above (suc zero)
idForward = refl

idBackward : winding (idToPath (pathToId reverse)) ≡ Below zero
idBackward = refl

zeroCase : Int → Bool
zeroCase (Above zero) = true
zeroCase (Above (suc _)) = false
zeroCase (Below _) = false

ifType : Bool → Set → Set
ifType true X = X
ifType false X = Bool

idDistinct : pathToId loop ≡ same → (X : Set) → X
idDistinct p X = transport (λ i → ifType (zeroCase (winding (idToPath (p i)))) X) true

open import CheckUa using (uaBeta)

idLoopSpace : LoopId ≡ Int
idLoopSpace i = hcomp (λ j → λ { (i = i0) → LoopId ; (i = i1) → loopSpace j }) (idPath Circle base base i)

idLoopBeta : (e : LoopId) → transport idLoopSpace e ≡ winding (idToPath e)
idLoopBeta e i = winding (uaBeta (idPathEquiv Circle base base) (transp (λ _ → LoopId) i e) i)
