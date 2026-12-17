{-# OPTIONS --safe --cubical #-}
-- Independent calculations of points, fractions and gluing.
module CheckGeometry where

open import Agda.Primitive.Cubical using () renaming (primINeg to ~_)
open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Bool
open import CheckUa using (refl; Equiv; IsProp; propLine; transport)
open import CheckAlgebra using (IsSet; _∙_; sym; cong; xor; and; andComm; Empty; absurd; nontrivial)
open import CheckFamilies using (boolSet)
open import CheckQuotient using (isPropProp; propExt; Quot; [_]; rec; relate; squash; indProp)
open import CheckFirstIso using (Trunc; inc; join; truncRec)

private
  variable
    A B : Set

infixr 5 _×_
_×_ : Set → Set → Set
A × B = Σ A (λ _ → B)

pairProp : IsProp A → IsProp B → IsProp (A × B)
pairProp h k u v i = h (fst u) (fst v) i , k (snd u) (snd v) i

data Alt (A B : Set) : Set where
  left : A → Alt A B
  right : B → Alt A B

-- These results use only the operations and the point laws.
module Spectrum {A : Set} (add mul : A → A → A) (zero one : A) where
  record Filter (S : A → Set) : Set where
    field
      prop : (a : A) → IsProp (S a)
      unit : S one
      proper : S zero → Empty
      times : (x y : A) → S x → S y → S (mul x y)
      factors : (x y : A) → S (mul x y) → S x × S y
      plus : (x y : A) → S (add x y) → Trunc (Alt (S x) (S y))

  open Filter
  laws : (S : A → Set) → IsProp (Filter S)
  prop (laws S p q i) a = isPropProp (prop p a) (prop q a) i
  unit (laws S p q i) = prop p _ (unit p) (unit q) i
  proper (laws S p q i) u = no (proper p u) (proper q u) i
    where no : IsProp Empty
          no ()
  times (laws S p q i) x y u v = prop p _ (times p x y u v) (times q x y u v) i
  factors (laws S p q i) x y u =
    pairProp (prop p x) (prop p y) (factors p x y u) (factors q x y u) i
  plus (laws S p q i) x y u = join (plus p x y u) (plus q x y u) i

  Spec : Set₁
  Spec = Σ (A → Set) Filter

  D : A → Spec → Set
  D f p = fst p f

  D-mul : (x y : A) → D (mul x y) ≡ (λ p → D x p × D y p)
  D-mul x y i (S , p) = fst (propExt (S (mul x y) , prop p _)
    ((S x × S y) , pairProp (prop p x) (prop p y))
    (factors p x y) (λ t → times p x y (fst t) (snd t)) i)

  ext : (p q : Spec) → ((a : A) → D a p → D a q) → ((a : A) → D a q → D a p) → p ≡ q
  ext (S , p) (T , q) f g i = path i , propLine (λ j → Filter (path j)) p q (laws T) i
    where
    path : S ≡ T
    path j a = fst (propExt (S a , prop p a) (T a , prop q a) (f a) (g a) j)

-- Compute in the Boolean function ring, with pointwise operations.
R : Set
R = Bool → Bool

infixl 6 _+_
infixl 7 _·_
_+_ _·_ : R → R → R
(x + y) b = xor (x b) (y b)
(x · y) b = and (x b) (y b)

O I : R
O _ = false
I _ = true

open Spectrum _+_ _·_ O I
open Filter

mask : Bool → R
mask false false = true
mask false true = false
mask true false = false
mask true true = true

partition : mask false + mask true ≡ I
partition i false = true
partition i true = true

disjoint : mask false · mask true ≡ O
disjoint i false = false
disjoint i true = false

both : (x y : Bool) → and x y ≡ true → (x ≡ true) × (y ≡ true)
both true y t = refl , t
both false y t = absurd (nontrivial (sym t))

some : (x y : Bool) → xor x y ≡ true → Trunc (Alt (x ≡ true) (y ≡ true))
some true y t = inc (left refl)
some false y t = inc (right t)

point : Bool → Spec
fst (point b) x = x b ≡ true
prop (snd (point b)) x = boolSet (x b) true
unit (snd (point b)) = refl
proper (snd (point b)) t = nontrivial (sym t)
times (snd (point b)) x y p q i = and (p i) (q i)
factors (snd (point b)) x y = both (x b) (y b)
plus (snd (point b)) x y = some (x b) (y b)

Side : Spec → Set
Side p = Σ Bool (λ b → D (mask b) p)

apart : (p : Spec) → D (mask false) p → D (mask true) p → Empty
apart (S , p) u v = proper p (transport (λ i → S (disjoint i)) (times p _ _ u v))

unique : (p : Spec) (u v : Side p) → fst u ≡ fst v
unique p (false , u) (false , v) = refl
unique p (false , u) (true , v) = absurd (apart p u v)
unique p (true , u) (false , v) = absurd (apart p v u)
unique p (true , u) (true , v) = refl

sideProp : (p : Spec) → IsProp (Side p)
sideProp p u v i = unique p u v i , propLine (λ j → D (mask (unique p u v j)) p)
  (snd u) (snd v) (prop (snd p) _) i

choose : (p : Spec) → Side p
choose (S , p) = truncRec (λ { (left t) → false , t ; (right t) → true , t })
  (sideProp (S , p)) (plus p _ _ (transport (λ i → S (partition (~ i))) (unit p)))

label : Spec → Bool
label p = fst (choose p)

labelPoint : (b : Bool) → label (point b) ≡ b
labelPoint false = unique (point false) (choose (point false)) (false , refl)
labelPoint true = unique (point true) (choose (point true)) (true , refl)

-- Multiplying by mask b retains exactly the b coordinate.
axis : Bool → Bool → R
axis b v x = and (mask b x) v

masked : (b : Bool) (x : R) → mask b · x ≡ axis b (x b)
masked false x i false = x false
masked false x i true = false
masked true x i false = false
masked true x i true = x true

axisOne : (b : Bool) → axis b true ≡ mask b
axisOne b i x = andComm (mask b x) true i

axisZero : (b : Bool) → axis b false ≡ O
axisZero b i x = andComm (mask b x) false i

nonzero : (x : Bool) → (x ≡ false → Empty) → x ≡ true
nonzero true _ = refl
nonzero false h = absurd (h refl)

onSide : (p : Spec) (b : Bool) → D (mask b) p → point b ≡ p
onSide (S , p) b t = ext (point b) (S , p) f g
  where
  f : (x : R) → x b ≡ true → S x
  f x e = snd (factors p (mask b) x (transport (λ i → S (line (~ i))) t))
    where
    line = masked b x ∙ cong (axis b) e ∙ axisOne b
  g : (x : R) → S x → x b ≡ true
  g x u = nonzero (x b) (λ eq → proper p
    (transport (λ i → S ((masked b x ∙ cong (axis b) eq ∙ axisZero b) i)) (times p _ _ t u)))

twoPoints : Equiv Spec Bool
twoPoints = label , ((point , (λ p → onSide p (label p) (snd (choose p)))) , (point , labelPoint))

-- Present the stalk independently, by cross multiplication with an
-- extra allowed factor. All denominators have b coordinate one.
module At (b : Bool) where
  Den : Set
  Den = Σ R (λ s → s b ≡ true)

  Frac : Set
  Frac = R × Den

  Same : Frac → Frac → Set
  Same (x , s) (y , t) =
    Trunc (Σ Den (λ u → fst u · (x · fst t) ≡ fst u · (y · fst s)))

  Stalk : Set
  Stalk = Quot Same

  step : (x : R) (t u : Den) → (fst u · (x · fst t)) b ≡ x b
  step x t u = (λ i → and (snd u i) (and (x b) (snd t i))) ∙ andComm (x b) true

  read : Stalk → Bool
  read = rec boolSet (λ a → fst a b) λ { (x , s) (y , t) →
    truncRec (λ { (u , p) → sym (step x t u) ∙ (λ i → p i b) ∙ step y s u })
             (boolSet (x b) (y b)) }

  write : Bool → Stalk
  write v = [ (λ _ → v) , (I , refl) ]

  allowed : (x : Bool) → mask x x ≡ true
  allowed false = refl
  allowed true = refl

  recover : (z : Stalk) → write (read z) ≡ z
  recover = indProp (λ z → write (read z) ≡ z) (λ z → squash _ _) repr
    where
    repr : (a : Frac) → write (read [ a ]) ≡ [ a ]
    repr (x , s) = relate _ _ (inc ((mask b , allowed b) , line))
      where
      c : R
      c _ = x b
      line : mask b · (c · fst s) ≡ mask b · (x · I)
      line = masked b (c · fst s) ∙ (λ i → axis b (and (x b) (snd s i))) ∙ sym (masked b (x · I))

  stalkEquiv : Equiv Stalk Bool
  stalkEquiv = read , ((write , recover) , (write , λ _ → refl))

-- The choice-free part of gluing works for arbitrary set-valued
-- fibers and small covers, before the local regularity check.
module Glue {X : Set₁} {J : Set} (F : X → Set) (set : (x : X) → IsSet (F x))
    (V : J → X → Set) (cover : (x : X) → Trunc (Σ J (λ i → V i x)))
    (a : (i : J) (x : X) → V i x → F x)
    (compat : (i j : J) (x : X) (u : V i x) (v : V j x) → a i x u ≡ a j x v) where

  Matches : (x : X) → F x → Set
  Matches x z = (i : J) (t : V i x) → z ≡ a i x t

  Value : X → Set
  Value x = Σ (F x) (Matches x)

  agree : (x : X) (u v : Value x) → fst u ≡ fst v
  agree x u v = truncRec (λ { (i , t) → snd u i t ∙ sym (snd v i t) }) (set x _ _) (cover x)

  uniqueValue : (x : X) → IsProp (Value x)
  uniqueValue x u v k = agree x u v k ,
    propLine (λ l → Matches x (agree x u v l)) (snd u) (snd v)
      (λ r s l i t → set x _ _ (r i t) (s i t) l) k

  glue : (x : X) → Value x
  glue x = truncRec (λ { (i , t) → a i x t , λ j → compat i j x t }) (uniqueValue x) (cover x)

  restrict : (x : X) → Matches x (fst (glue x))
  restrict x = snd (glue x)

  only : (g : (x : X) → F x) → ((x : X) → Matches x (g x)) → (λ x → fst (glue x)) ≡ g
  only g h i x = agree x (glue x) (g x , h x) i

-- Evaluate the glued functions on the two points. Label each stalk
-- by the unique chart containing its point.
Fiber : Spec → Set
Fiber p = At.Stalk (label p)

Sections : Set₁
Sections = (p : Spec) → Fiber p

value : Sections → Spec → Bool
value s p = At.read (label p) (s p)

module Charts (v : R) where
  V : Bool → Spec → Set
  V b = D (mask b)

  a : (b : Bool) (p : Spec) → V b p → Fiber p
  a b p _ = At.write (label p) (v b)

  compat : (b c : Bool) (p : Spec) (t : V b p) (u : V c p) → a b p t ≡ a c p u
  compat b c p t u i = At.write (label p) (v (unique p (b , t) (c , u) i))

  open Glue Fiber (λ p → squash) V (λ p → inc (choose p)) a compat public using (glue; restrict)

  section : Sections
  section p = fst (glue p)

  eval : (p : Spec) → value section p ≡ v (label p)
  eval p = cong (At.read (label p)) (restrict p (label p) (snd (choose p)))

readBoth : Sections → R
readBoth s b = value s (point b)

glued : (v : R) → readBoth (Charts.section v) ≡ v
glued v i b = (Charts.eval v (point b) ∙ cong v (labelPoint b)) i

restore : (s : Sections) → Charts.section (readBoth s) ≡ s
restore s i p = (Charts.restrict (readBoth s) p (label p) (snd (choose p)) ∙
  (λ j → At.write (label p) (value s (onSide p (label p) (snd (choose p)) j))) ∙
  At.recover (label p) (s p)) i

twoSections : Equiv Sections R
twoSections = readBoth , ((Charts.section , restore) , (Charts.section , glued))
