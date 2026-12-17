{-# OPTIONS --safe --cubical #-}
-- Independent checks of the normalized bar and the shifted ideal.
-- Use faces on pairs of coefficients and explicit vertex coordinates.
module CheckDerived where

open import Agda.Builtin.Bool
open import Agda.Builtin.Nat using (Nat; zero; suc)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Unit
open import Agda.Builtin.Cubical.Path using (_≡_)
open import CheckUa using (refl; Equiv)
open import CheckAlgebra using (_∙_; sym; cong; xor; xorComm; and; Empty; nontrivial)
open import CheckFamilies using (boolSet)
open import CheckQuotient using (Quot; [_]; squash; rec; indProp)

data More (A : Set) : Set where
  first : More A
  next : A → More A

Fin : Nat → Set
Fin zero = Empty
Fin (suc n) = More (Fin n)

Pair : Set → Set
Pair A = Σ A (λ _ → A)

module Bar (A : Set) (z : A) (add : A → A → A) (left : (a : A) → add z a ≡ a)
           (scale : A → A) (kills : scale z ≡ z) where
  B : Nat → Set
  B zero = A
  B (suc n) = Pair (B n)

  zeroB : (n : Nat) → B n
  zeroB zero = z
  zeroB (suc n) = zeroB n , zeroB n

  plus : (n : Nat) → B n → B n → B n
  plus zero = add
  plus (suc n) (a , b) (c , d) = plus n a c , plus n b d

  unit : (n : Nat) (x : B n) → plus n (zeroB n) x ≡ x
  unit zero = left
  unit (suc n) (a , b) i = unit n a i , unit n b i

  -- d₀ sets t₁ to zero. d₁ identifies the first two variables,
  -- killing the coefficient of t₁t₂. Later faces act on both halves.
  face : (n : Nat) → Fin (suc n) → B (suc n) → B n
  face n first (x , y) = x
  face (suc n) (next first) ((a , b) , (c , d)) = a , plus n b c
  face (suc n) (next (next j)) (x , y) = face n (next j) x , face n (next j) y

  face-zero : (n : Nat) (j : Fin (suc n)) → face n j (zeroB (suc n)) ≡ zeroB n
  face-zero n first = refl
  face-zero (suc n) (next first) i = zeroB n , unit n (zeroB n) i
  face-zero (suc n) (next (next j)) i = face-zero n (next j) i , face-zero n (next j) i

  shift : (n : Nat) (j : Fin (suc n)) (b : B (suc n)) →
          face (suc n) (next j) (zeroB (suc n) , b) ≡ (zeroB n , face n j b)
  shift n first (x , y) i = zeroB n , unit n x i
  shift n (next j) b i = face-zero n (next j) i , face n (next j) b

  Normal : (n : Nat) → B n → Set
  Normal zero a = ⊤
  Normal (suc n) x = (j : Fin (suc n)) → face n j x ≡ zeroB n

  top : (n : Nat) → A → B n
  top zero a = a
  top (suc n) a = zeroB n , top n a

  read : (n : Nat) → B n → A
  read zero a = a
  read (suc n) (x , y) = read n y

  normalized : (n : Nat) (a : A) → Normal n (top n a)
  normalized zero a = tt
  normalized (suc n) a first = refl
  normalized (suc (suc n)) a (next j) = shift n j (top (suc n) a) ∙
    (λ i → zeroB n , normalized (suc n) a j i)

  tail : (n : Nat) (x y : B n) → Normal (suc n) (x , y) → Normal n y
  tail zero x y p = tt
  tail (suc n) x y p j = cong snd
    (sym (shift n j y) ∙ (λ i → face (suc n) (next j) (sym (p first) i , y)) ∙ p (next j))

  recover : (n : Nat) (x : B n) → Normal n x → top n (read n x) ≡ x
  recover zero a p = refl
  recover (suc n) (x , y) p i = sym (p first) i , recover n y (tail n x y p) i

  extract : (n : Nat) (a : A) → read n (top n a) ≡ a
  extract zero a = refl
  extract (suc n) a = extract n a

  last : (n : Nat) → B (suc n) → B n
  last zero (a , b) = add a (scale b)
  last (suc n) (x , y) = last n x , last n y

  last-zero : (n : Nat) → last n (zeroB (suc n)) ≡ zeroB n
  last-zero zero = left (scale z) ∙ kills
  last-zero (suc n) i = last-zero n i , last-zero n i

  last-top : (n : Nat) (a : A) → last n (top (suc n) a) ≡ top n (scale a)
  last-top zero a = left (scale a)
  last-top (suc n) a i = last-zero n i , last-top n a i

  d : Nat → A → A
  d n a = read n (last n (top (suc n) a))

  formula : (n : Nat) (a : A) → d n a ≡ scale a
  formula n a = cong (read n) (last-top n a) ∙ extract n (scale a)

-- First take the one-sided bar over the dual numbers. Multiplication
-- by ε sends (a,b) to (0,a). Every cycle (0,b) lifts to (b,0).
R = Pair Bool

zeroR : R
zeroR = false , false

addR : R → R → R
addR (a , b) (c , d) = xor a c , xor b d

timesE : R → R
timesE (a , b) = false , a

module P = Bar R zeroR addR (λ a → refl) timesE refl
module K = Bar Bool false xor (λ a → refl) (λ _ → false) refl

lift : (n : Nat) (x : R) → fst x ≡ false → Σ R (λ y → P.d n y ≡ x)
lift n (a , b) p = (b , false) , (P.formula n (b , false) ∙ (λ i → sym p i , b))

exact : (n : Nat) (x : R) → P.d n x ≡ zeroR → Σ R (λ y → P.d (suc n) y ≡ x)
exact n x p = lift (suc n) x (cong snd (sym (P.formula n x) ∙ p))

base-change : (n : Nat) (x : R) → fst (P.d n x) ≡ K.d n (fst x)
base-change n x = cong fst (P.formula n x) ∙ sym (K.formula n (fst x))

-- Every coefficient is now a cycle. Quotient by addition of actual
-- boundaries and exhibit both inverse laws for reading the class.
module Homology (n : Nat) where
  Related : Bool → Bool → Set
  Related a b = Σ Bool (λ x → xor a (K.d n x) ≡ b)

  H = Quot Related

  respects : (a b : Bool) → Related a b → a ≡ b
  respects a b (x , p) = xorComm false a ∙ cong (xor a) (sym (K.formula n x)) ∙ p

  get : H → Bool
  get = rec boolSet (λ a → a) respects

  back : (x : H) → [ get x ] ≡ x
  back = indProp (λ x → [ get x ] ≡ x) (λ x → squash _ _) (λ _ → refl)

  result : Equiv H Bool
  result = get , (([_] , back) , ([_] , λ a → refl))

  distinct : [ true ] ≡ [ false ] → Empty
  distinct p = nontrivial (cong get p)

-- Independent coordinates for the square-zero ideal of A ⊕ M[1].
-- In dimension n omit the last vertex, whose value is fixed at zero.
-- The first two faces both preserve this basepoint when n ≥ 2.
module Shift (M : Set) (z : M) where
  V : Nat → Set
  V n = Fin n → M

  d₀ : (n : Nat) → V (suc n) → V n
  d₀ n f i = f (next i)

  d₁ : (n : Nat) → V (suc (suc n)) → V (suc n)
  d₁ n f first = f first
  d₁ n f (next i) = f (next (next i))

  vanish : (n : Nat) (f : V (suc (suc n))) →
    d₀ (suc n) f ≡ (λ _ → z) → d₁ n f ≡ (λ _ → z) → f ≡ (λ _ → z)
  vanish n f p q t first = q t first
  vanish n f p q t (next i) = p t i

  read : V 1 → M
  read f = f first

  write : M → V 1
  write x _ = x

  back : (f : V 1) → write (read f) ≡ f
  back f t first = f first

  degree-one : Equiv (V 1) M
  degree-one = read , ((write , back) , (write , λ _ → refl))

-- In the two-point example the remaining face of a triangle changes
-- basepoint, so its value at vertex 0 is f(0) - f(1).
module TwoPoints where
  open Shift Bool false

  boundary : V 2 → Bool
  boundary f = xor (f first) (f (next first))

  Related : Bool → Bool → Set
  Related a b = Σ (V 2) (λ f → Σ (d₀ 1 f ≡ (λ _ → false)) (λ _ →
    Σ (d₁ 0 f ≡ (λ _ → false)) (λ _ → xor a (boundary f) ≡ b)))

  respects : (a b : Bool) → Related a b → a ≡ b
  respects a b (f , p , q , h) =
    xorComm false a ∙ cong (xor a) (sym (cong boundary (vanish 0 f p q))) ∙ h

  H = Quot Related

  get : H → Bool
  get = rec boolSet (λ x → x) respects

  round-trip : (x : H) → [ get x ] ≡ x
  round-trip = indProp (λ x → [ get x ] ≡ x) (λ x → squash _ _) (λ _ → refl)

  result : Equiv H Bool
  result = get , (([_] , round-trip) , ([_] , λ _ → refl))

  act : Pair Bool → H → H
  act e x = [ and (fst e) (get x) ]

  left : (x : H) → act (true , false) x ≡ x
  left = round-trip

  right : (x : H) → act (false , true) x ≡ [ false ]
  right x = refl
