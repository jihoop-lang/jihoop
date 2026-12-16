{-# OPTIONS --safe --cubical #-}
-- Manual cross-check of the group isomorphism and the field of two elements.
module CheckAlgebra where

open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primIMin to _∧_; primHComp to hcomp)
open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Bool
open import CheckUa using (refl; IsProp; transport; neg)
open import CheckHit using (Circle; base; loop; Loops; loopSpace; Nat; zero; suc;
                            Int; Above; Below; up; down; upDown; downUp;
                            winding; turns; decodeEncode; encodeDecode;
                            addNat; subNat; addInt; windingConcat)
open import CheckFamilies using (boolSet)

private
  variable
    A B : Set
    x y z w : A

IsSet : Set → Set
IsSet A = (x y : A) → IsProp (x ≡ y)

sym : x ≡ y → y ≡ x
sym p i = p (~ i)

infixr 30 _∙_
_∙_ : x ≡ y → y ≡ z → x ≡ z
(p ∙ q) i = hcomp (λ j → λ { (i = i0) → p i0 ; (i = i1) → q j }) (p i)

cong : (f : A → B) {x y : A} → x ≡ y → f x ≡ f y
cong f p i = f (p i)

record Group (A : Set) : Set where
  constructor group
  field
    set : IsSet A
    mul : A → A → A
    e : A
    inv : A → A
    assoc : (x y z : A) → mul (mul x y) z ≡ mul x (mul y z)
    left : (x : A) → mul e x ≡ x
    right : (x : A) → mul x e ≡ x
    invL : (x : A) → mul (inv x) x ≡ e
    invR : (x : A) → mul x (inv x) ≡ e

open Group

Preserves : Group A → Group B → (A → B) → Set
Preserves {A} G H f = (x y : A) → f (mul G x y) ≡ mul H (f x) (f y)

record GroupIso {A B : Set} (G : Group A) (H : Group B) : Set where
  constructor iso
  field
    f : A → B
    g : B → A
    hom : Preserves G H f
    back : Preserves H G g
    section : (x : A) → g (f x) ≡ x
    retract : (y : B) → f (g y) ≡ y

inversePreserves : {G : Group A} {H : Group B} {f : A → B} {g : B → A} →
    Preserves G H f → ((x : A) → g (f x) ≡ x) → ((y : B) → f (g y) ≡ y) → Preserves H G g
inversePreserves {G = G} {H} {f} {g} h l r x y i =
  hcomp (λ j → λ { (i = i0) → g (mul H (r x j) (r y j))
                  ; (i = i1) → l (mul G (g x) (g y)) j })
        (g (h (g x) (g y) (~ i)))

setFromNormalizer : (n : (x y : A) → x ≡ y → x ≡ y) →
    ((x : A) (p : x ≡ x) → n x x p ≡ refl) → IsSet A
setFromNormalizer {A} n h x y p =
  transport (λ i → (q : x ≡ p i) → (λ j → p (i ∧ j)) ≡ q) contract
  where
  contract : (q : x ≡ x) → refl ≡ q
  contract q = sym (h x q) ∙
    transport (λ i → n x (q i) (λ j → q (i ∧ j)) ≡ (λ j → q (i ∧ j))) (h x refl)

pred : Nat → Nat
pred zero = zero
pred (suc n) = n

normN : (n m : Nat) → n ≡ m → n ≡ m
normN zero zero p = refl
normN zero (suc _) p = p
normN (suc _) zero p = p
normN (suc n) (suc m) p = cong suc (normN n m (cong pred p))

normNLoop : (n : Nat) (p : n ≡ n) → normN n n p ≡ refl
normNLoop zero p = refl
normNLoop (suc n) p i j = suc (normNLoop n (cong pred p) i j)

index : Int → Nat
index (Above n) = n
index (Below n) = n

normI : (x y : Int) → x ≡ y → x ≡ y
normI (Above n) (Above m) p = cong Above (normN n m (cong index p))
normI (Above n) (Below m) p = p
normI (Below n) (Above m) p = p
normI (Below n) (Below m) p = cong Below (normN n m (cong index p))

normILoop : (x : Int) (p : x ≡ x) → normI x x p ≡ refl
normILoop (Above n) p i j = Above (normNLoop n (cong index p) i j)
normILoop (Below n) p i j = Below (normNLoop n (cong index p) i j)

intSet : IsSet Int
intSet = setFromNormalizer normI normILoop

origin = Above zero

intInd : (P : Int → Set) → P origin →
         ((x : Int) → P x → P (up x)) → ((x : Int) → P x → P (down x)) →
         (x : Int) → P x
intInd P b u d (Above n) = pos n
  where
  pos : (k : Nat) → P (Above k)
  pos zero = b
  pos (suc k) = u (Above k) (pos k)
intInd P b u d (Below n) = minus n
  where
  minus : (k : Nat) → P (Below k)
  minus zero = d origin b
  minus (suc k) = d (Below k) (minus k)

Commutes : (Int → Int) → (Int → Int) → Set
Commutes f step = (z : Int) → f (step z) ≡ step (f z)

addUp : (x : Int) → Commutes (addInt x) up
addUp x (Above _) = refl
addUp x (Below zero) = sym (upDown x)
addUp x (Below (suc k)) = sym (upDown (subNat x (suc k)))

addDown : (x : Int) → Commutes (addInt x) down
addDown x (Above zero) = refl
addDown x (Above (suc k)) = sym (downUp (addNat x k))
addDown x (Below _) = refl

translateAdd : (f : Int → Int) → Commutes f up →
               (x : Int) (n : Nat) → addNat (f x) n ≡ f (addNat x n)
translateAdd f h x zero = refl
translateAdd f h x (suc n) = cong up (translateAdd f h x n) ∙ sym (h (addNat x n))

translateSub : (f : Int → Int) → Commutes f down →
               (x : Int) (n : Nat) → subNat (f x) n ≡ f (subNat x n)
translateSub f h x zero = refl
translateSub f h x (suc n) = cong down (translateSub f h x n) ∙ sym (h (subNat x n))

translate : (f : Int → Int) → Commutes f up → Commutes f down →
            (x y : Int) → addInt (f x) y ≡ f (addInt x y)
translate f h k x (Above n) = translateAdd f h x n
translate f h k x (Below n) = translateSub f k x (suc n)

zeroAdd : (x : Int) → addInt origin x ≡ x
zeroAdd = intInd (λ x → addInt origin x ≡ x) refl
  (λ x p → addUp origin x ∙ cong up p)
  (λ x p → addDown origin x ∙ cong down p)

steps : Commutes up down
steps z = upDown z ∙ sym (downUp z)

upAdd = translate up (λ _ → refl) steps
downAdd = translate down (λ z → sym (steps z)) (λ _ → refl)

addComm : (x y : Int) → addInt x y ≡ addInt y x
addComm x = intInd (λ z → addInt x z ≡ addInt z x) (sym (zeroAdd x))
  (λ z p i → hcomp (λ j → λ { (i = i0) → addUp x z (~ j)
                            ; (i = i1) → upAdd z x (~ j) }) (up (p i)))
  (λ z p i → hcomp (λ j → λ { (i = i0) → addDown x z (~ j)
                            ; (i = i1) → downAdd z x (~ j) }) (down (p i)))

negative : Int → Int
negative (Above n) = subNat origin n
negative (Below n) = Above (suc n)

cancelPos : (n : Nat) → addNat (subNat origin n) n ≡ origin
cancelPos zero = refl
cancelPos (suc k) i =
  hcomp (λ j → λ { (i = i0) → up (downAdd (subNat origin k) (Above k) (~ j))
                  ; (i = i1) → upDown origin j }) (up (down (cancelPos k i)))

cancelNeg : (n : Nat) → subNat (Above n) n ≡ origin
cancelNeg zero = refl
cancelNeg (suc k) i =
  hcomp (λ j → λ { (i = i0) → down (translateSub up steps (Above k) k (~ j))
                  ; (i = i1) → downUp origin j }) (down (up (cancelNeg k i)))

negAdd : (x : Int) → addInt (negative x) x ≡ origin
negAdd (Above n) = cancelPos n
negAdd (Below n) = cancelNeg (suc n)

integerGroup : Group Int
integerGroup = group intSet addInt origin negative
  (λ x → translate (addInt x) (addUp x) (addDown x)) zeroAdd (λ _ → refl)
  negAdd (λ x → addComm x (negative x) ∙ negAdd x)

unitR : (p : x ≡ y) → p ∙ refl ≡ p
unitR p t i = hcomp (λ j → λ { (i = i0) → p i0 ; (i = i1) → p i1 ; (t = i1) → p i }) (p i)

unitL : (p : x ≡ y) → refl ∙ p ≡ p
unitL p t i = hcomp (λ j → λ { (i = i0) → p i0 ; (i = i1) → p j ; (t = i1) → p (i ∧ j) }) (p i0)

contract : (p : x ≡ y) → p ∙ sym p ≡ refl
contract p t i =
  hcomp (λ j → λ { (i = i0) → p i0 ; (i = i1) → p (~ j) ; (t = i1) → p (i ∧ ~ j) }) (p i)

assocPath : (p : x ≡ y) (q : y ≡ z) (r : z ≡ w) → (p ∙ q) ∙ r ≡ p ∙ (q ∙ r)
assocPath p q r =
  transport (λ i → (p ∙ q) ∙ (λ j → r (i ∧ j)) ≡ p ∙ (q ∙ (λ j → r (i ∧ j))))
            (unitR (p ∙ q) ∙ cong (λ s → p ∙ s) (sym (unitR q)))

π₁ : Group Loops
π₁ = group (transport (λ i → IsSet (loopSpace (~ i))) intSet)
           _∙_ refl sym assocPath unitL unitR (λ p → contract (sym p)) contract

π₁≅ℤ : GroupIso π₁ integerGroup
π₁≅ℤ = iso winding turns windingConcat
       (inversePreserves {G = π₁} {integerGroup} {winding} {turns}
           windingConcat (decodeEncode base) encodeDecode)
       (decodeEncode base) encodeDecode

data Empty : Set where

record Field (A : Set) : Set where
  constructor fieldOf
  field
    additive : Group A
  _+_ = mul additive
  field
    abelian : (x y : A) → x + y ≡ y + x
    _*_ : A → A → A
    one : A
    timesAssoc : (x y z : A) → (x * y) * z ≡ x * (y * z)
    timesComm : (x y : A) → x * y ≡ y * x
    oneTimes : (x : A) → one * x ≡ x
    timesOne : (x : A) → x * one ≡ x
    distL : (x y z : A) → x * (y + z) ≡ (x * y) + (x * z)
    distR : (x y z : A) → (y + z) * x ≡ (y * x) + (z * x)
    nontrivial : one ≡ e additive → Empty
    reciprocal : (x : A) → (x ≡ e additive → Empty) → Σ A (λ y → x * y ≡ one)

xor and : Bool → Bool → Bool
xor true y = neg y
xor false y = y
and true y = y
and false y = false

xorAssoc : (x y z : Bool) → xor (xor x y) z ≡ xor x (xor y z)
xorAssoc false _ _ = refl
xorAssoc true false _ = refl
xorAssoc true true true = refl
xorAssoc true true false = refl

xorComm : (x y : Bool) → xor x y ≡ xor y x
xorComm true true = refl
xorComm true false = refl
xorComm false true = refl
xorComm false false = refl

xorSelf : (x : Bool) → xor x x ≡ false
xorSelf false = refl
xorSelf true = refl

f₂Add : Group Bool
f₂Add = group boolSet xor false (λ x → x) xorAssoc (λ _ → refl)
              (λ x → xorComm x false) xorSelf xorSelf

andComm : (x y : Bool) → and x y ≡ and y x
andComm true true = refl
andComm true false = refl
andComm false true = refl
andComm false false = refl

andAssoc : (x y z : Bool) → and (and x y) z ≡ and x (and y z)
andAssoc true _ _ = refl
andAssoc false _ _ = refl

distL : (x y z : Bool) → and x (xor y z) ≡ xor (and x y) (and x z)
distL true _ _ = refl
distL false _ _ = refl

distR : (x y z : Bool) → and (xor y z) x ≡ xor (and y x) (and z x)
distR x y z i =
  hcomp (λ j → λ { (i = i0) → andComm x (xor y z) j
                  ; (i = i1) → xor (andComm x y j) (andComm x z j) }) (distL x y z i)

fiber : Bool → Set
fiber true = Bool
fiber false = Empty

nontrivial : true ≡ false → Empty
nontrivial p = transport (λ i → fiber (p i)) true

absurd : Empty → A
absurd ()

reciprocal : (x : Bool) → (x ≡ false → Empty) → Σ Bool (λ y → and x y ≡ true)
reciprocal true h = true , refl
reciprocal false h = absurd (h refl)

𝔽₂ : Field Bool
𝔽₂ = fieldOf f₂Add xorComm and true andAssoc andComm (λ _ → refl)
             (λ x → andComm x true) distL distR nontrivial reciprocal
