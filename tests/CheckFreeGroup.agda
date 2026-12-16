{-# OPTIONS --safe --cubical #-}
-- Independent check of reduction, the group structure and freeness.
module CheckFreeGroup where

open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Bool
open import Agda.Builtin.Unit
open import Agda.Builtin.Sigma
open import CheckUa using (refl; transport; Equiv; IsProp; propLine)
open import CheckAlgebra using (Empty; Group; group; IsSet; Preserves; setFromNormalizer;
                               _∙_; sym; cong; contract)
open import CheckGroupPath using (injectiveSet; preservesProp; uniqueInverse)
open import CheckTorusGroup using (_×_)
open Group

private
  variable
    A B : Set

data Dec (P : Set) : Set where
  yes : P → Dec P
  no : (P → Empty) → Dec P

DecEq : Set → Set
DecEq A = (x y : A) → Dec (x ≡ y)

apart : true ≡ false → Empty
apart p = transport (λ i → T (p i)) tt
  where
  T : Bool → Set
  T true = ⊤
  T false = Empty

data Letter : Set where
  a a⁻ b b⁻ : Letter

flip : Letter → Letter
flip a = a⁻
flip a⁻ = a
flip b = b⁻
flip b⁻ = b

first positive : Letter → Bool
first a = true
first a⁻ = true
first b = false
first b⁻ = false
positive a = true
positive a⁻ = false
positive b = true
positive b⁻ = false

letters : DecEq Letter
letters a a = yes refl
letters a a⁻ = no (λ p → apart (cong positive p))
letters a b = no (λ p → apart (cong first p))
letters a b⁻ = no (λ p → apart (cong first p))
letters a⁻ a = no (λ p → apart (cong positive (sym p)))
letters a⁻ a⁻ = yes refl
letters a⁻ b = no (λ p → apart (cong first p))
letters a⁻ b⁻ = no (λ p → apart (cong first p))
letters b a = no (λ p → apart (cong first (sym p)))
letters b a⁻ = no (λ p → apart (cong first (sym p)))
letters b b = yes refl
letters b b⁻ = no (λ p → apart (cong positive p))
letters b⁻ a = no (λ p → apart (cong first (sym p)))
letters b⁻ a⁻ = no (λ p → apart (cong first (sym p)))
letters b⁻ b = no (λ p → apart (cong positive (sym p)))
letters b⁻ b⁻ = yes refl

infixl 40 _▻_
data Raw : Set where
  ε : Raw
  _▻_ : Raw → Letter → Raw

prefix : Raw → Raw
prefix ε = ε
prefix (u ▻ m) = u

letter : Raw → Letter
letter ε = a
letter (u ▻ m) = m

empty : Raw → Bool
empty ε = true
empty (u ▻ m) = false

spellings : DecEq Raw
spellings ε ε = yes refl
spellings ε (v ▻ l) = no (λ p → apart (cong empty p))
spellings (u ▻ m) ε = no (λ p → apart (cong empty (sym p)))
spellings (u ▻ m) (v ▻ l) with spellings u v | letters m l
... | no n | _ = no (λ p → n (cong prefix p))
... | yes _ | no n = no (λ p → n (cong letter p))
... | yes p | yes q = yes (λ i → p i ▻ q i)

absurd : Empty → A
absurd ()

hedberg : DecEq A → IsSet A
hedberg {A} d = setFromNormalizer norm contracts
  where
  choose : {P : Set} → Dec P → P → P
  choose (yes x) _ = x
  choose (no n) x = absurd (n x)

  constant : {P : Set} (t : Dec P) (x y : P) → choose t x ≡ choose t y
  constant (yes _) x y = refl
  constant (no n) x y = absurd (n x)

  c : (x : A) → x ≡ x
  c x = choose (d x x) refl

  norm : (x y : A) → x ≡ y → x ≡ y
  norm x y p = sym (c x) ∙ choose (d x y) p

  contracts : (x : A) (p : x ≡ x) → norm x x p ≡ refl
  contracts x p = cong (sym (c x) ∙_) (constant (d x x) p refl) ∙ contract (sym (c x))

pushRaw : Raw → Letter → Raw
pushRaw ε l = ε ▻ l
pushRaw (u ▻ m) l with letters m (flip l)
... | yes _ = u
... | no _ = u ▻ m ▻ l

pop : (w : Raw) (l : Letter) → pushRaw (w ▻ l) (flip l) ≡ w
pop w a = refl
pop w a⁻ = refl
pop w b = refl
pop w b⁻ = refl

Reduced : Raw → Set
Reduced ε = ⊤
Reduced (u ▻ m) = Reduced u × (pushRaw u m ≡ u ▻ m)

prop : (w : Raw) → IsProp (Reduced w)
prop ε p q = refl
prop (u ▻ m) p q i =
  prop u (fst p) (fst q) i , hedberg spellings _ _ (snd p) (snd q) i

Word = Σ Raw Reduced

wordExt : (x y : Word) → fst x ≡ fst y → x ≡ y
wordExt x y p i = p i , propLine (λ j → Reduced (p j)) (snd x) (snd y) (prop (fst y)) i

wordSet : IsSet Word
wordSet = injectiveSet fst (hedberg spellings) wordExt

pushCases : (w : Raw) (l : Letter) (P : Raw → Set) →
  (pushRaw w l ≡ w ▻ l → P (w ▻ l)) →
  ((u : Raw) → w ≡ u ▻ flip l → P u) → P (pushRaw w l)
pushCases ε l P keep drop = keep refl
pushCases (u ▻ m) l P keep drop with letters m (flip l)
... | yes p = drop u (cong (u ▻_) p)
... | no _ = keep refl

one : Word
one = ε , tt

push : Word → Letter → Word
push (w , h) l = pushRaw w l ,
  pushCases w l Reduced (λ p → h , p) (λ u p → fst (transport (λ i → Reduced (p i)) h))

undo : (x : Word) (l : Letter) → push (push x l) (flip l) ≡ x
undo (w , h) l = wordExt _ _ (pushCases w l (λ v → pushRaw v (flip l) ≡ w)
    (λ _ → pop w l) (λ u p → snd (transport (λ i → Reduced (p i)) h) ∙ sym p))

Reversible : (A → Letter → A) → Set
Reversible {A} step = (x : A) (l : Letter) → step (step x (flip l)) l ≡ x

back : Reversible push
back w a = undo w a⁻
back w a⁻ = undo w a
back w b = undo w b⁻
back w b⁻ = undo w b

action : Letter → Equiv Word Word
action l = (λ x → push x l) ,
  (((λ x → push x (flip l)) , (λ x → undo x l)) , ((λ x → push x (flip l)) , (λ x → back x l)))

read : A → (A → Letter → A) → Raw → A
read x step ε = x
read x step (w ▻ l) = step (read x step w) l

run : Word → Raw → Word
run x = read x push

reduce : Raw → Word
reduce = run one

fixed : (w : Raw) (h : Reduced w) → reduce w ≡ (w , h)
fixed ε h = refl
fixed (w ▻ l) (h , p) = wordExt _ _ (cong (λ x → pushRaw (fst x) l) (fixed w h) ∙ p)

module Fold {A : Set} (s : A) (step : A → Letter → A) (rev : Reversible step) where
  r = read s step

  readPush : (w : Raw) (l : Letter) → r (pushRaw w l) ≡ step (r w) l
  readPush w l = pushCases w l (λ v → r v ≡ step (r w) l) (λ _ → refl)
    (λ u p → sym (rev (r u) l) ∙ cong (λ v → step (r v) l) (sym p))

  readRun : (x : Word) (w : Raw) → r (fst (run x w)) ≡ read (r (fst x)) step w
  readRun x ε = refl
  readRun x (u ▻ l) = readPush (fst (run x u)) l ∙ cong (λ t → step t l) (readRun x u)

infixl 35 _*_
_*_ : Word → Word → Word
x * y = run x (fst y)

assocW : (x y z : Word) → x * y * z ≡ x * (y * z)
assocW x y z = sym (Fold.readRun x push back y (fst z))

reverseRun : Raw → Word → Word
reverseRun ε x = x
reverseRun (w ▻ l) x = reverseRun w (push x (flip l))

runReverse : (w : Raw) (x : Word) → run (reverseRun w x) w ≡ x
runReverse ε x = refl
runReverse (w ▻ l) x = cong (λ t → push t l) (runReverse w (push x (flip l))) ∙ back x l

reverseForward : (w : Raw) (x : Word) → reverseRun w (run x w) ≡ x
reverseForward ε x = refl
reverseForward (w ▻ l) x = cong (reverseRun w) (undo (run x w) l) ∙ reverseForward w x

revW : Word → Word
revW x = reverseRun (fst x) one

invLW : (x : Word) → revW x * x ≡ one
invLW x = runReverse (fst x) one

invRW : (x : Word) → x * revW x ≡ one
invRW (w , h) = sym (reverseForward w (x * revW x))
  ∙ cong (reverseRun w) (assocW x (revW x) x ∙ cong (x *_) (invLW x) ∙ sym (fixed w h))
  ∙ reverseForward w one
  where x = w , h

F₂ : Group Word
F₂ = group wordSet _*_ one revW assocW (λ x → fixed (fst x) (snd x)) (λ _ → refl) invLW invRW

Hom : Group A → Group B → Set
Hom {A} {B} G H = Σ (A → B) (Preserves G H)

homExt : {G : Group A} {H : Group B} (f g : Hom G H) →
         ((x : A) → fst f x ≡ fst g x) → f ≡ g
homExt {G = G} {H} f g p i = (λ x → p x i) ,
  propLine (λ j → Preserves G H (λ x → p x j)) (snd f) (snd g)
           (preservesProp {G = G} {H} {fst g}) i

module HomLaws {A B : Set} (G : Group A) (H : Group B) (h : Hom G H) where
  f = fst h
  infixl 35 _·_
  _·_ = mul H

  idLaw : f (e G) ≡ e H
  idLaw = sym (left H t) ∙ cong (_· t) (sym (invL H t)) ∙
          assoc H (inv H t) t t ∙
          cong (inv H t ·_) (sym (snd h (e G) (e G)) ∙ cong f (left G (e G))) ∙ invL H t
    where t = f (e G)

  inverseLaw : (x : A) → f (inv G x) ≡ inv H (f x)
  inverseLaw x = sym (uniqueInverse H (f x) (f (inv G x))
    (sym (snd h x (inv G x)) ∙ cong f (invR G x) ∙ idLaw))

wa wb : Word
wa = push one a
wb = push one b

module Free {A : Set} (G : Group A) where
  infixl 35 _·_
  _·_ = mul G

  value : A × A → Letter → A
  value t a = fst t
  value t a⁻ = inv G (fst t)
  value t b = snd t
  value t b⁻ = inv G (snd t)

  step : A × A → A → Letter → A
  step t x l = x · value t l

  cancel : (x y z : A) → y · z ≡ e G → x · y · z ≡ x
  cancel x y z p = assoc G x y z ∙ cong (x ·_) p ∙ right G x

  reversible : (t : A × A) → Reversible (step t)
  reversible t x a = cancel x _ _ (invL G (fst t))
  reversible t x a⁻ = cancel x _ _ (invR G (fst t))
  reversible t x b = cancel x _ _ (invL G (snd t))
  reversible t x b⁻ = cancel x _ _ (invR G (snd t))

  eval : A × A → Word → A
  eval t x = read (e G) (step t) (fst x)

  translate : (t : A × A) (s : A) (w : Raw) →
              read s (step t) w ≡ s · read (e G) (step t) w
  translate t s ε = sym (right G s)
  translate t s (w ▻ l) = cong (_· value t l) (translate t s w) ∙
                           assoc G s (read (e G) (step t) w) (value t l)

  extend : A × A → Hom F₂ G
  extend t = eval t , λ x y → Fold.readRun (e G) (step t) (reversible t) x (fst y)
                                 ∙ translate t (eval t x) (fst y)

  images : Hom F₂ G → A × A
  images h = fst h wa , fst h wb

  signed : (h : Hom F₂ G) (l : Letter) → fst h (push one l) ≡ value (images h) l
  signed h a = refl
  signed h a⁻ = HomLaws.inverseLaw F₂ G h wa
  signed h b = refl
  signed h b⁻ = HomLaws.inverseLaw F₂ G h wb

  reads : (h : Hom F₂ G) (w : Raw) →
          fst h (reduce w) ≡ read (e G) (step (images h)) w
  reads h ε = HomLaws.idLaw F₂ G h
  reads h (w ▻ l) = snd h (reduce w) (push one l) ∙ (λ i → reads h w i · signed h l i)

  unique : (h : Hom F₂ G) → extend (images h) ≡ h
  unique h = homExt {G = F₂} {G} (extend (images h)) h (λ x → sym (reads h (fst x)) ∙ cong (fst h) (fixed (fst x) (snd x)))

  universal : Equiv (Hom F₂ G) (A × A)
  universal = images , ((extend , unique) , (extend , λ t i → left G (fst t) i , left G (snd t) i))
