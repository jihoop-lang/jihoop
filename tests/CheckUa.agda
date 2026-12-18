{-# OPTIONS --safe --cubical #-}
-- Manual translation of lib/libmath/foundations/cubical.jhp and
-- lib/libmath/foundations/univalence.jhp. This cross-check covers the
-- mathematical argument. It does not check the jihoop kernel.
module CheckUa where

open import Agda.Primitive using (_⊔_)
open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primIMin to _∧_; primIMax to _∨_;
            primHComp to hcomp; primTransp to transp)
open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Cubical.Glue using (primGlue; prim^glue; prim^unglue; _≃_; isEquiv; equiv-proof)

-- The two inverses used by jihoop need not agree by definition.
BiInv : ∀ {a b} (A : Set a) (B : Set b) → (A → B) → Set (a ⊔ b)
BiInv A B f = Σ (Σ (B → A) (λ l → (x : A) → l (f x) ≡ x))
                (λ _ → Σ (B → A) (λ g → (y : B) → f (g y) ≡ y))

Equiv : ∀ {a b} (A : Set a) (B : Set b) → Set (a ⊔ b)
Equiv A B = Σ (A → B) (BiInv A B)

refl : ∀ {a} {A : Set a} {x : A} → x ≡ x
refl {x = x} _ = x

idEquiv : (A : Set) → Equiv A A
idEquiv A = (λ x → x) , (((λ x → x) , (λ x → refl)) , ((λ x → x) , (λ x → refl)))

-- Convert the witnesses into contractible fibers for Agda's Glue.
module Fibers {a b} (A : Set a) (B : Set b) (f : A → B) (l g : B → A)
              (α : (x : A) → l (f x) ≡ x) (ε : (y : B) → f (g y) ≡ y) where
  η : (x : A) → g (f x) ≡ x
  η x i = hcomp (λ j → λ { (i = i0) → α (g (f x)) j
                          ; (i = i1) → α x j }) (l (ε (f x) i))

  -- Join ε y to p at their common target. Lift the bottom edge
  -- to a path from g y to x and adjust the square along that path.
  module Witness (y : B) (x : A) (p : f x ≡ y) where
    square : I → I → B
    square i j = hcomp (λ k → λ { (i = i0) → ε y (j ∨ ~ k)
                                 ; (i = i1) → p (j ∨ ~ k)
                                 ; (j = i1) → y }) y

    lift : I → I → A
    lift i t = hcomp (λ k → λ { (i = i0) → η (g y) (t ∧ k)
                               ; (i = i1) → η x (t ∧ k)
                               ; (t = i0) → g (square i i0) }) (g (square i i0))

    line : g y ≡ x
    line i = lift i i1

    correction : I → I → A
    correction i k = hcomp (λ r → λ { (k = i0) → lift i (~ r)
                                     ; (k = i1) → η (line i) (~ r)
                                     ; (i = i0) → η (g y) (~ r)
                                     ; (i = i1) → η x (~ r) }) (line i)

    -- Map the square into A and adjust its bottom to g (f (line i)).
    R : I → I → A
    R i j = hcomp (λ k → λ { (j = i0) → correction i k
                            ; (j = i1) → g y
                            ; (i = i0) → g (ε y j)
                            ; (i = i1) → g (p j) }) (g (square i j))

    -- Map back to B and use ε on all four faces.
    P : I → I → B
    P i j = hcomp (λ k → λ { (j = i0) → ε (f (line i)) k
                            ; (j = i1) → ε y k
                            ; (i = i0) → ε (ε y j) k
                            ; (i = i1) → ε (p j) k }) (f (R i j))

  proof : isEquiv f
  proof .equiv-proof y .fst = g y , ε y
  proof .equiv-proof y .snd (x , p) i = Witness.line y x p i , (λ j → Witness.P y x p i j)

toNative : ∀ {a b} {A : Set a} {B : Set b} → Equiv A B → A ≃ B
toNative {A = A} {B = B} (f , ((l , α) , (g , ε))) = f , Fibers.proof A B f l g α ε

src : {A B : Set} → Equiv A B → (i : I) → Partial (~ i ∨ i) Set
src {A} {B} e i (i = i0) = A
src {A} {B} e i (i = i1) = B

onFace : {A B : Set} → (e : Equiv A B) → (i : I) → PartialP (~ i ∨ i) (λ o → src e i o ≃ B)
onFace {A} {B} e i (i = i0) = toNative e
onFace {A} {B} e i (i = i1) = toNative (idEquiv B)

ua : {A B : Set} → Equiv A B → A ≡ B
ua {A} {B} e i = primGlue B {φ = ~ i ∨ i} (src e i) (onFace e i)

transport : {A B : Set} → A ≡ B → A → B
transport p x = transp (λ i → p i) i0 x

uaBeta : {A B : Set} (e : Equiv A B) (x : A) → transport (ua e) x ≡ fst e x
uaBeta {B = B} e x j = transp (λ _ → B) j (fst e x)

uaLine : {A B : Set} (e : Equiv A B) (x : A) → PathP (λ i → ua e i) x (fst e x)
uaLine {A} {B} e x i = prim^glue {A = B} {φ = ~ i ∨ i} {T = src e i} {e = onFace e i}
                                (λ { (i = i0) → x ; (i = i1) → fst e x }) (fst e x)

uaProject : {A B : Set} (e : Equiv A B) (x : A) (y : B)
            → PathP (λ i → ua e i) x y → fst e x ≡ y
uaProject {A} {B} e x y p i = prim^unglue {A = B} {φ = ~ i ∨ i} {T = src e i} {e = onFace e i} (p i)

backwards : {A B : Set} → A ≡ B → B → A
backwards p y = transport (λ i → p (~ i)) y

uaBetaInv : {A B : Set} (e : Equiv A B) (y : B) → backwards (ua e) y ≡ fst (snd (snd e)) y
uaBetaInv {B = B} e y j = fst (snd (snd e)) (transp (λ _ → B) j y)

transportBack : {A B : Set} (p : A ≡ B) (x : A) → backwards p (transport p x) ≡ x
transportBack p x j =
  transp (λ i → p (~ i ∧ ~ j)) j (transp (λ k → p (k ∧ ~ j)) j x)

backTransport : {A B : Set} (p : A ≡ B) (y : B) → transport p (backwards p y) ≡ y
backTransport p y j =
  transp (λ i → p (i ∨ j)) j (transp (λ k → p (~ k ∨ j)) j y)

pathToEquiv : {A B : Set} → A ≡ B → Equiv A B
pathToEquiv p = transport p , ((backwards p , transportBack p) , (backwards p , backTransport p))

-- The general argument from lib/libmath/foundations/univalence.jhp.
IsProp : Set → Set
IsProp A = (x y : A) → x ≡ y

IdWitness : Set → Set
IdWitness A = Σ (A → A) (λ g → (x : A) → g x ≡ x)

idCenter : (A : Set) → IdWitness A
idCenter A = (λ x → x) , (λ x → refl)

contractId : (A : Set) (p : IdWitness A) → p ≡ idCenter A
contractId A p i = (λ x → snd p x i) , (λ x j → snd p x (i ∨ j))

sameWitness : (A : Set) (p q : IdWitness A) → p ≡ q
sameWitness A p q i = hcomp (λ j → λ { (i = i0) → contractId A p (~ j)
                                      ; (i = i1) → contractId A q (~ j) }) (idCenter A)

idBiInv : (A : Set) → IsProp (BiInv A A (λ x → x))
idBiInv A p q i = sameWitness A (fst p) (fst q) i , sameWitness A (snd p) (snd q) i

biInvProp : {A B : Set} (e : Equiv A B) → IsProp (BiInv A B (fst e))
biInvProp {A} e =
  transport (λ i → IsProp (BiInv A (ua e i) (λ x → uaLine e x i))) (idBiInv A)

propLine : {X Y : Set} (p : X ≡ Y) (x : X) (y : Y) → IsProp Y → PathP (λ i → p i) x y
propLine p x y h i = hcomp (λ k → λ { (i = i0) → x
                                     ; (i = i1) → h (transport p x) y k })
                           (transp (λ j → p (i ∧ j)) (~ i) x)

equivExt : {A B : Set} (e f : Equiv A B) → ((x : A) → fst e x ≡ fst f x) → e ≡ f
equivExt {A} {B} e f h i = (λ x → h x i) ,
  propLine (λ j → BiInv A B (λ x → h x j)) (snd e) (snd f) (biInvProp f) i

uaRight : {A B : Set} (e : Equiv A B) → pathToEquiv (ua e) ≡ e
uaRight e = equivExt (pathToEquiv (ua e)) e (uaBeta e)

basedUa : {A B : Set} → Equiv A B → A ≡ B
basedUa {A} e i =
  hcomp (λ j → λ { (i = i0) → ua (pathToEquiv (refl {x = A})) j
                  ; (i = i1) → ua e j }) A

basedUaLeft : {A B : Set} (p : A ≡ B) → basedUa (pathToEquiv p) ≡ p
basedUaLeft {A} p t i =
  hcomp (λ j → λ { (i = i0) → ua (pathToEquiv (refl {x = A})) j
                  ; (i = i1) → ua (pathToEquiv p) j
                  ; (t = i1) → ua (pathToEquiv (λ r → p (i ∧ r))) j }) A

uaEta : {A B : Set} (p : A ≡ B) → ua (pathToEquiv p) ≡ p
uaEta {A} {B} p i =
  hcomp {A = A ≡ B} (λ j → λ { (i = i0) → basedUaLeft (ua (pathToEquiv p)) j
                              ; (i = i1) → basedUaLeft p j })
                    (basedUa (uaRight (pathToEquiv p) i))

univalence : (A B : Set) → Equiv (A ≡ B) (Equiv A B)
univalence A B = pathToEquiv , ((ua , uaEta) , (ua , uaRight))

-- Also express the result with Agda's native outer equivalence.
nativeUnivalence : (A B : Set) → (A ≡ B) ≃ Equiv A B
nativeUnivalence A B = toNative (univalence A B)

typePathExt : {A B : Set} (p q : A ≡ B) → ((x : A) → transport p x ≡ transport q x) → p ≡ q
typePathExt {A} {B} p q h i =
  hcomp {A = A ≡ B} (λ j → λ { (i = i0) → uaEta p j
                              ; (i = i1) → uaEta q j })
                    (ua (equivExt (pathToEquiv p) (pathToEquiv q) h i))

uaId : (A : Set) → ua (idEquiv A) ≡ refl
uaId A = typePathExt (ua (idEquiv A)) refl (λ x → refl)

open import Agda.Builtin.Bool
neg : Bool → Bool
neg true = false
neg false = true

twice : (b : Bool) → neg (neg b) ≡ b
twice true = refl
twice false = refl

flip : Equiv Bool Bool
flip = neg , ((neg , twice) , (neg , twice))

computes : transport (ua flip) true ≡ false
computes = refl

twoLoops : ua flip ≡ refl → false ≡ true
twoLoops p i = transport (p i) true

flippedTwice : Bool ≡ Bool
flippedTwice i =
  hcomp (λ j → λ { (i = i0) → Bool ; (i = i1) → ua flip j }) (ua flip i)

orderTwo : flippedTwice ≡ refl
orderTwo = typePathExt flippedTwice refl twice
