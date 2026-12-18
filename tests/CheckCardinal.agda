{-# OPTIONS --safe --cubical #-}
-- Cross-check the profile representation, the two enumerations of
-- countable sets, and the diagonal arguments using Agda's cubical paths.
module CheckCardinal where

open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primIMin to _∧_; primHComp to hcomp; primTransp to transp)
open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Nat using (Nat; zero; suc; _+_)
open import Agda.Builtin.Bool
open import CheckUa using (Equiv; refl; idEquiv; ua; propLine; transport; neg)
open import CheckAlgebra using (IsSet; sym; cong; _∙_)
open import CheckGroupPath using (isSetProp)
open import CheckQuotient using (Props; propsSet)
open import CheckFirstIso using (Trunc; inc; join; truncRec; Onto)

-- Each cardinal answers small proposition-valued questions on sets.
-- The second field expresses existence for propositions in Set₁.
Obj = Σ Set IsSet
Profile = (Obj → Props) → Props

eval : Obj → Profile
eval X P = P X

Presented : Profile → Set₂
Presented c = (P : Set₁) → ((x y : P) → x ≡ y) → ((X : Obj) → eval X ≡ c → P) → P

Cardinal = Σ Profile Presented

size : Obj → Cardinal
size X = eval X , (λ P h k → k X refl)

-- Fill the proof component pointwise. Its target P is a proposition.
cardinalSet : (x y : Cardinal) (p q : x ≡ y) → p ≡ q
cardinalSet x y p q i j = square i j , λ P h k →
  let z = center i j P h k in
  hcomp (λ t → λ { (i = i0) → h z (snd (p j) P h k) t
                  ; (i = i1) → h z (snd (q j) P h k) t
                  ; (j = i0) → h z (snd x P h k) t
                  ; (j = i1) → h z (snd y P h k) t }) z
  where
  square : I → I → Profile
  square r s Q = propsSet (fst x Q) (fst y Q)
      (λ t → fst (p t) Q) (λ t → fst (q t) Q) r s
  center : (r s : I) → Presented (square r s)
  center r s = transp (λ t → Presented (square r (s ∧ t))) (~ s) (snd x)

module Equality (X Y : Obj) where
  E = Equiv (fst X) (fst Y)

  read : size X ≡ size Y → Trunc E
  read p = transport (λ i → fst (fst (p i) question)) (inc (idEquiv (fst X)))
    where
    question : Obj → Props
    question Z = Trunc (Equiv (fst X) (fst Z)) , join

  write : Trunc E → size X ≡ size Y
  write (inc e) i =
    size (ua e i , propLine (λ j → IsSet (ua e j)) (snd X) (snd Y) isSetProp i)
  write (join e f i) = cardinalSet (size X) (size Y) (write e) (write f) i

  sameSize : Equiv (size X ≡ size Y) (Trunc E)
  sameSize = read , ((write , (λ p → cardinalSet _ _ _ p)) , (write , (λ t → join _ t)))

-- Identify two copies of the naturals by parity.
data Copies : Set where
  left right : Nat → Copies

double : Nat → Nat
double zero = zero
double (suc n) = suc (suc (double n))

interleave : Copies → Nat
interleave (left n) = double n
interleave (right n) = suc (double n)

step : Copies → Copies
step (left n) = right n
step (right n) = left (suc n)

split : Nat → Copies
split zero = left zero
split (suc n) = step (split n)

splitEven : (n : Nat) → split (double n) ≡ left n
splitEven zero = refl
splitEven (suc n) i = step (step (splitEven n i))

splitBack : (c : Copies) → split (interleave c) ≡ c
splitBack (left n) = splitEven n
splitBack (right n) = cong step (splitEven n)

stepNext : (c : Copies) → interleave (step c) ≡ suc (interleave c)
stepNext (left n) = refl
stepNext (right n) = refl

interleaveBack : (n : Nat) → interleave (split n) ≡ n
interleaveBack zero = refl
interleaveBack (suc n) = stepNext (split n) ∙ cong suc (interleaveBack n)

twoCopies : Equiv Copies Nat
twoCopies = interleave , ((split , splitBack) , (split , interleaveBack))

-- Enumerate pairs of naturals by increasing sum, then first coordinate.
Pair = Σ Nat (λ _ → Nat)

tri : Nat → Nat
tri zero = zero
tri (suc n) = suc n + tri n

rank : Pair → Nat
rank (x , y) = x + tri (x + y)

next : Pair → Pair
next (x , zero) = zero , suc x
next (x , suc y) = suc x , y

pair : Nat → Pair
pair zero = zero , zero
pair (suc n) = next (pair n)

plusZero : (n : Nat) → n + zero ≡ n
plusZero zero = refl
plusZero (suc n) = cong suc (plusZero n)

plusSuc : (n m : Nat) → n + suc m ≡ suc (n + m)
plusSuc zero m = refl
plusSuc (suc n) m = cong suc (plusSuc n m)

rankNext : (p : Pair) → rank (next p) ≡ suc (rank p)
rankNext (x , zero) i = suc (x + tri (plusZero x (~ i)))
rankNext (x , suc y) i = suc (x + tri (plusSuc x y (~ i)))

rankPair : (n : Nat) → rank (pair n) ≡ n
rankPair zero = refl
rankPair (suc n) = rankNext (pair n) ∙ cong suc (rankPair n)

walk : (x y n : Nat) → pair n ≡ (zero , x + y) → pair (x + n) ≡ (x , y)
walk zero y n h = h
walk (suc x) y n h = cong next (walk x (suc y) n (h ∙ (λ i → zero , plusSuc x y (~ i))))

start : (n : Nat) → pair (tri n) ≡ (zero , n)
start zero = refl
start (suc n) = cong next (walk n zero (tri n) (start n ∙ (λ i → zero , plusZero n (~ i))))

pairing : Equiv Pair Nat
pairing = rank , ((pair , (λ { (x , y) → walk x y (tri (x + y)) (start (x + y)) })) ,
                  (pair , rankPair))

-- A witness outside the image of every map, stronger than non-surjectivity.
data Empty : Set where

Escape : Set → Set → Set
Escape A B = (f : A → B) → Σ B (λ y → (x : A) → f x ≡ y → Empty)

notOnto : {A B : Set} → Escape A B → (f : A → B) → Onto f → Empty
notOnto e f onto = truncRec (λ w → snd (e f) (fst w) (snd w)) (λ ()) (onto (fst (e f)))

test : Bool → Set
test false = Empty
test true = Bool

apart : (b : Bool) → b ≡ neg b → Empty
apart true p = transport (λ i → test (p i)) true
apart false p = transport (λ i → test (p (~ i))) true

cantor : (A : Set) → Escape A (A → Bool)
cantor A f = (λ x → neg (f x x)) , (λ x p → apart (f x x) (λ i → p i x))

koenig : {I : Set} (X Y : I → Set) → ((i : I) → Escape (X i) (Y i)) →
         Escape (Σ I X) ((i : I) → Y i)
koenig {I} X Y miss f = (λ i → fst (d i)) , (λ { (i , a) p → snd (d i) a (λ t → p t i) })
  where
  d : (i : I) → Σ (Y i) (λ y → (x : X i) → f (i , x) i ≡ y → Empty)
  d i = miss i (λ x → f (i , x) i)

beth : Nat → Set
beth zero = Nat
beth (suc n) = beth n → Bool

BethOmega = Σ Nat beth

-- Project a tagged element by recursion on both tags, without transport.
lookup : (X : Nat → Set) (n m : Nat) → X n → X m → X n
lookup X zero zero d x = x
lookup X zero (suc m) d x = d
lookup X (suc n) zero d x = d
lookup X (suc n) (suc m) d x = lookup (λ k → X (suc k)) n m d x

here : (X : Nat → Set) (n : Nat) (d x : X n) → lookup X n n d x ≡ x
here X zero d x = refl
here X (suc n) d x = here (λ k → X (suc k)) n d x

stage : (n : Nat) → Escape (beth n) BethOmega
stage n f = (suc n , fst d) , (λ x p → snd d x
    (cong project p ∙ here beth (suc n) (λ _ → false) (fst d)))
  where
  project : BethOmega → beth (suc n)
  project (m , x) = lookup beth (suc n) m (λ _ → false) x
  d = cantor (beth n) (λ x → project (f x))

noList : (f : BethOmega → Nat → BethOmega) → Onto f → Empty
noList = notOnto (koenig beth (λ _ → BethOmega) stage)
