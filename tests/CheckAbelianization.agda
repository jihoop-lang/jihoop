{-# OPTIONS --safe --cubical #-}
-- The map to the torus is universal for maps to abelian groups.
module CheckAbelianization where

open import Agda.Builtin.Cubical.Path using (_≡_)
open import Agda.Builtin.Sigma
open import CheckUa using (refl; Equiv)
open import CheckHit using (Int; Above; Below; zero; suc; addInt; turns; Torus; origin; lon; lat)
import CheckHit as C
open import CheckAlgebra using (Empty; Group; GroupIso; Preserves; cong; sym; _∙_; unitL;
                               integerGroup; π₁≅ℤ; intInd; zeroAdd)
open import CheckSetTrunc using (rec; inc)
open import CheckFundamental using (mapConcat; byPairs)
open import CheckTorusGroup using (Lattice; lattice; degrees; preserves)
open import CheckFreeGroup using (Hom; homExt; apart; first; letter; module HomLaws; module Free)
open import CheckEight using (Eight; base; α; β; Ω; Π; G₈; commutator; classWord; module Based)
open Group

attach : Eight → Torus
attach base = origin
attach (α i) = lon i
attach (β i) = lat i

count : Π → Lattice
count = rec (λ p → degrees (cong attach p)) (set lattice)

counts : Preserves G₈ lattice count
counts = byPairs (λ x y → count (mul G₈ x y) ≡ mul lattice (count x) (count y))
    (λ _ _ → set lattice _ _)
    (λ p q → cong degrees (mapConcat attach p q) ∙ preserves (cong attach p) (cong attach q))

z₀ = Above zero
z₁ = Above (suc zero)

countLetters : (z : Π) → Free.eval lattice ((z₁ , z₀) , (z₀ , z₁)) (classWord z) ≡ count z
countLetters z i = fst (Based.unique lattice (count , counts) i) z

trivial : count (inc commutator) ≡ (z₀ , z₀)
trivial = refl

circle : Ω → C.Circle → Eight
circle p C.base = base
circle p (C.loop i) = p i

axis : Ω → Int → Π
axis p n = inc (cong (circle p) (turns n))

axisOne : (p : Ω) → axis p z₁ ≡ inc p
axisOne p = cong (λ q → inc (cong (circle p) q)) (unitL C.loop)

axisMul : (p : Ω) → Preserves integerGroup G₈ (axis p)
axisMul p m n = cong inc (cong (cong (circle p)) (GroupIso.back π₁≅ℤ m n)
                          ∙ mapConcat (circle p) (turns m) (turns n))

onIntegers : (f g : Hom integerGroup lattice) → fst f z₁ ≡ fst g z₁ →
             (n : Int) → fst f n ≡ fst g n
onIntegers f g one = intInd P atZero (step z₁ one) (step (Below zero) minusOne)
  where
  P : Int → Set
  P z = fst f z ≡ fst g z
  atZero = HomLaws.idLaw integerGroup lattice f ∙ sym (HomLaws.idLaw integerGroup lattice g)
  minusOne = HomLaws.inverseLaw integerGroup lattice f z₁ ∙ cong (inv lattice) one ∙
             sym (HomLaws.inverseLaw integerGroup lattice g z₁)
  step : (n : Int) → P n → (z : Int) → P z → P (addInt z n)
  step n q z p = snd f z n ∙ (λ i → mul lattice (p i) (q i)) ∙ sym (snd g z n)

components : Ω → Hom integerGroup lattice
components p = (λ n → count (axis p n)) , λ m n →
   cong count (axisMul p m n) ∙ counts (axis p m) (axis p n)

xAxis : (m : Int) → count (axis α m) ≡ (m , z₀)
xAxis = onIntegers (components α) ((λ m → m , z₀) , (λ _ _ → refl)) refl

yAxis : (n : Int) → count (axis β n) ≡ (z₀ , n)
yAxis = onIntegers (components β) ((λ n → z₀ , n) , (λ _ _ → refl)) refl

lift : Lattice → Π
lift (m , n) = mul G₈ (axis α m) (axis β n)

section : (z : Lattice) → count (lift z) ≡ z
section (m , n) = counts (axis α m) (axis β n) ∙
  (λ i → mul lattice (xAxis m i) (yAxis n i)) ∙ (λ i → m , zeroAdd n i)

liftIsNotHom : Preserves lattice G₈ lift → Empty
liftIsNotHom h = apart (cong (λ z → first (letter (fst (classWord z)))) (sym (h (z₀ , z₁) (z₁ , z₀))))

module Abelian {A : Set} (G : Group A) (comm : (x y : A) → mul G x y ≡ mul G y x) where
  infixl 35 _·_
  _·_ = mul G

  exchange : (x y z w : A) → (x · y) · (z · w) ≡ (x · z) · (y · w)
  exchange x y z w = assoc G x y (z · w) ∙
    cong (x ·_) (sym (assoc G y z w) ∙ cong (_· w) (comm y z) ∙ assoc G z y w)
    ∙ sym (assoc G x z (y · w))

  restrict : Hom lattice G → Hom G₈ G
  restrict k = (λ z → fst k (count z)) ,
    λ x y → cong (fst k) (counts x y) ∙ snd k (count x) (count y)

  descend : Hom G₈ G → Hom lattice G
  descend (h , hom) = (λ z → h (lift z)) , combine
    where
    expand : (m n : Int) → h (lift (m , n)) ≡ h (axis α m) · h (axis β n)
    expand m n = hom (axis α m) (axis β n)

    part : (p : Ω) (x y : Int) → h (axis p (addInt x y)) ≡ h (axis p x) · h (axis p y)
    part p x y = cong h (axisMul p x y) ∙ hom (axis p x) (axis p y)

    combine : Preserves lattice G (λ z → h (lift z))
    combine (m , n) (r , s) = expand (addInt m r) (addInt n s) ∙
        (λ i → part α m r i · part β n s i) ∙
        exchange (h (axis α m)) (h (axis α r)) (h (axis β n)) (h (axis β s)) ∙
        sym (λ i → expand m n i · expand r s i)

  factor : (h : Hom G₈ G) → restrict (descend h) ≡ h
  factor h = sym (Based.unique G (restrict (descend h))) ∙
      cong (Based.extend G) (λ i → fst h (p i) , fst h (q i)) ∙ Based.unique G h
    where
    p = right G₈ (axis α z₁) ∙ axisOne α
    q = left G₈ (axis β z₁) ∙ axisOne β

  unique : (k : Hom lattice G) → descend (restrict k) ≡ k
  unique k = homExt {G = lattice} {G} (descend (restrict k)) k (λ z → cong (fst k) (section z))

  abelianization : Equiv (Hom lattice G) (Hom G₈ G)
  abelianization = restrict , ((descend , unique) , (descend , factor))
