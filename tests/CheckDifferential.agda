{-# OPTIONS --safe --cubical #-}
-- Cross-check the relative Kähler presentation and both inverse laws
-- for the equivalence between linear maps and derivations.
module CheckDifferential where

open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Sigma
open import CheckUa using (refl; Equiv; IsProp; propLine)
open import CheckAlgebra using (Group; group; Preserves; _∙_; sym; cong)
open import CheckGroupPath using (propSet; overSet)
open import CheckFirstIso using (module Kernel)
open Group

-- For an R-algebra A only its operations and R → A occur in the
-- presentation. The proof works independently of the ring equations.
module Relative {R A : Set} (plus times : A → A → A) (one : A) (base : R → A) where
  record AModule (M : Set) : Set where
    constructor moduleOf
    field
      additive : Group M
      comm : (x y : M) → mul additive x y ≡ mul additive y x
      scale : A → M → M
      scaleSum : (a : A) → Preserves additive additive (scale a)
      sumScale : (x : M) (a b : A) → scale (plus a b) x ≡ mul additive (scale a x) (scale b x)
      scaleProd : (a b : A) (x : M) → scale (times a b) x ≡ scale a (scale b x)
      scaleOne : (x : M) → scale one x ≡ x
  open AModule

  record Derives {M : Set} (V : AModule M) (f : A → M) : Set where
    constructor laws
    field
      sum : (a b : A) → f (plus a b) ≡ mul (additive V) (f a) (f b)
      leibniz : (a b : A) → f (times a b) ≡ mul (additive V) (scale V a (f b)) (scale V b (f a))
      constants : (r : R) → f (base r) ≡ e (additive V)
  open Derives

  Derivation : {M : Set} → AModule M → Set
  Derivation {M} V = Σ (A → M) (Derives V)

  data Ω : Set where
    d : A → Ω
    z : Ω
    minus : Ω → Ω
    _⊕_ : Ω → Ω → Ω
    _·_ : A → Ω → Ω
    addAssoc : (x y w : Ω) → (x ⊕ y) ⊕ w ≡ x ⊕ (y ⊕ w)
    addComm : (x y : Ω) → x ⊕ y ≡ y ⊕ x
    zeroL : (x : Ω) → z ⊕ x ≡ x
    inverseL : (x : Ω) → minus x ⊕ x ≡ z
    scalarSum : (a : A) (x y : Ω) → a · (x ⊕ y) ≡ (a · x) ⊕ (a · y)
    sumScalar : (x : Ω) (a b : A) → plus a b · x ≡ (a · x) ⊕ (b · x)
    scalarProd : (a b : A) (x : Ω) → times a b · x ≡ a · (b · x)
    scalarOne : (x : Ω) → one · x ≡ x
    dSum : (a b : A) → d (plus a b) ≡ d a ⊕ d b
    dProd : (a b : A) → d (times a b) ≡ (a · d b) ⊕ (b · d a)
    dBase : (r : R) → d (base r) ≡ z
    squash : (x y : Ω) (p q : x ≡ y) → p ≡ q

  formGroup : Group Ω
  formGroup = group squash _⊕_ z minus addAssoc zeroL (λ x → addComm x z ∙ zeroL x)
                    inverseL (λ x → addComm x (minus x) ∙ inverseL x)

  forms : AModule Ω
  forms = moduleOf formGroup addComm _·_ scalarSum sumScalar scalarProd scalarOne

  universalD : Derivation forms
  universalD = d , laws dSum dProd dBase

  -- A proposition on Ω is proved by induction on the five point
  -- constructors. Uniqueness supplies every relation and square.
  module Induction (P : Ω → Set) (prop : (x : Ω) → IsProp (P x))
                   (gen : (a : A) → P (d a)) (nil : P z)
                   (neg : (x : Ω) → P x → P (minus x))
                   (add : (x y : Ω) → P x → P y → P (x ⊕ y))
                   (act : (a : A) (x : Ω) → P x → P (a · x)) where
    along : {x y : Ω} (p : x ≡ y) (u : P x) (v : P y) → PathP (λ i → P (p i)) u v
    along {y = y} p u v = propLine (λ i → P (p i)) u v (prop y)

    ind : (x : Ω) → P x
    ind (d a) = gen a
    ind z = nil
    ind (minus x) = neg x (ind x)
    ind (x ⊕ y) = add x y (ind x) (ind y)
    ind (a · x) = act a x (ind x)
    ind (addAssoc x y w i) = along (addAssoc x y w)
      (add (x ⊕ y) w (add x y (ind x) (ind y)) (ind w))
      (add x (y ⊕ w) (ind x) (add y w (ind y) (ind w))) i
    ind (addComm x y i) = along (addComm x y) (add x y (ind x) (ind y)) (add y x (ind y) (ind x)) i
    ind (zeroL x i) = along (zeroL x) (add z x nil (ind x)) (ind x) i
    ind (inverseL x i) = along (inverseL x) (add (minus x) x (neg x (ind x)) (ind x)) nil i
    ind (scalarSum a x y i) = along (scalarSum a x y)
      (act a (x ⊕ y) (add x y (ind x) (ind y)))
      (add (a · x) (a · y) (act a x (ind x)) (act a y (ind y))) i
    ind (sumScalar x a b i) = along (sumScalar x a b)
      (act (plus a b) x (ind x)) (add (a · x) (b · x) (act a x (ind x)) (act b x (ind x))) i
    ind (scalarProd a b x i) = along (scalarProd a b x)
      (act (times a b) x (ind x)) (act a (b · x) (act b x (ind x))) i
    ind (scalarOne x i) = along (scalarOne x) (act one x (ind x)) (ind x) i
    ind (dSum a b i) = along (dSum a b) (gen (plus a b)) (add (d a) (d b) (gen a) (gen b)) i
    ind (dProd a b i) = along (dProd a b) (gen (times a b))
      (add (a · d b) (b · d a) (act a (d b) (gen b)) (act b (d a) (gen a))) i
    ind (dBase r i) = along (dBase r) (gen (base r)) nil i
    ind (squash x y p q i j) =
      propLine (λ r → PathP (λ t → P (squash x y p q r t)) (ind x) (ind y))
               (λ t → ind (p t)) (λ t → ind (q t))
               (overSet (λ t → P (q t)) (ind x) (ind y) (propSet (prop y))) i j

  module Target {M : Set} (V : AModule M) where
    G = additive V
    s = scale V

    -- The relation cases use precisely the additive, module and
    -- derivation laws. The set proof handles the last square.
    eval : Derivation V → Ω → M
    eval u (d a) = fst u a
    eval u z = e G
    eval u (minus x) = inv G (eval u x)
    eval u (x ⊕ y) = mul G (eval u x) (eval u y)
    eval u (a · x) = s a (eval u x)
    eval u (addAssoc x y w i) = assoc G (eval u x) (eval u y) (eval u w) i
    eval u (addComm x y i) = comm V (eval u x) (eval u y) i
    eval u (zeroL x i) = left G (eval u x) i
    eval u (inverseL x i) = invL G (eval u x) i
    eval u (scalarSum a x y i) = scaleSum V a (eval u x) (eval u y) i
    eval u (sumScalar x a b i) = sumScale V (eval u x) a b i
    eval u (scalarProd a b x i) = scaleProd V a b (eval u x) i
    eval u (scalarOne x i) = scaleOne V (eval u x) i
    eval u (dSum a b i) = sum (snd u) a b i
    eval u (dProd a b i) = leibniz (snd u) a b i
    eval u (dBase r i) = constants (snd u) r i
    eval u (squash x y p q i j) =
      set G (eval u x) (eval u y) (λ r → eval u (p r)) (λ r → eval u (q r)) i j

    record LinearLaws (f : Ω → M) : Set where
      constructor linear
      field
        additiveMap : Preserves formGroup G f
        scalarMap : (a : A) (x : Ω) → f (a · x) ≡ s a (f x)
    open LinearLaws

    Linear : Set
    Linear = Σ (Ω → M) LinearLaws

    lift : Derivation V → Linear
    lift u = eval u , linear (λ _ _ → refl) (λ _ _ → refl)

    linearProp : (f : Ω → M) → IsProp (LinearLaws f)
    additiveMap (linearProp f u v i) x y = set G _ _ (additiveMap u x y) (additiveMap v x y) i
    scalarMap (linearProp f u v i) a x = set G _ _ (scalarMap u a x) (scalarMap v a x) i

    linearExt : (f g : Linear) → ((x : Ω) → fst f x ≡ fst g x) → f ≡ g
    linearExt f g p i = (λ x → p x i) ,
      propLine (λ j → LinearLaws (λ x → p x j)) (snd f) (snd g) (linearProp (fst g)) i

    Factor : Derivation V → Set
    Factor u = Σ Linear (λ f → (a : A) → fst f (d a) ≡ fst u a)

    canonical : (u : Derivation V) → Factor u
    canonical u = lift u , (λ _ → refl)

    -- Additivity alone forces preservation of zero and negatives.
    -- The only data to check for uniqueness are the values on da.
    unique : (u : Derivation V) (v : Factor u) → lift u ≡ fst v
    unique u ((f , h) , onD) = linearExt (lift u) (f , h) agree
      where
      module K = Kernel formGroup G f (additiveMap h)
      agree : (x : Ω) → eval u x ≡ f x
      agree = Induction.ind (λ x → eval u x ≡ f x) (λ x → set G _ _)
        (λ a → sym (onD a)) (sym K.unit)
        (λ x p → cong (inv G) p ∙ sym (K.mapInv x))
        (λ x y p q → (λ i → mul G (p i) (q i)) ∙ sym (additiveMap h x y))
        (λ a x p → cong (s a) p ∙ sym (scalarMap h a x))

    universal : (u : Derivation V) → Σ (Factor u) (λ c → (v : Factor u) → c ≡ v)
    universal u = canonical u , contract
      where
      contract : (v : Factor u) → canonical u ≡ v
      contract v i = unique u v i , propLine (λ j → (a : A) → fst (unique u v j) (d a) ≡ fst u a)
        (snd (canonical u)) (snd v) (λ l r k a → set G _ _ (l a) (r a) k) i

    restrict : Linear → Derivation V
    restrict (f , h) = (λ a → f (d a)) , laws
      (λ a b → cong f (dSum a b) ∙ additiveMap h (d a) (d b))
      (λ a b → cong f (dProd a b) ∙ additiveMap h (a · d b) (b · d a) ∙
        (λ i → mul G (scalarMap h a (d b) i) (scalarMap h b (d a) i)))
      (λ r → cong f (dBase r) ∙ Kernel.unit formGroup G f (additiveMap h))

    derivesProp : (f : A → M) → IsProp (Derives V f)
    sum (derivesProp f u v i) a b = set G _ _ (sum u a b) (sum v a b) i
    leibniz (derivesProp f u v i) a b = set G _ _ (leibniz u a b) (leibniz v a b) i
    constants (derivesProp f u v i) r = set G _ _ (constants u r) (constants v r) i

    roundTrip : (u : Derivation V) → restrict (lift u) ≡ u
    roundTrip u i = fst u , derivesProp (fst u) (snd (restrict (lift u))) (snd u) i

    kahlerEquiv : Equiv Linear (Derivation V)
    kahlerEquiv = restrict , ((lift , (λ f → unique (restrict f) (f , (λ _ → refl)))) , (lift , roundTrip))

-- For the dual numbers over 𝔽₂, take coefficients in the residue
-- field. Projection to the ε coefficient is a derivation, detecting
-- the nonzero universal form dε.
module DualPoint where
  open import Agda.Builtin.Bool
  open import CheckAlgebra using (f₂Add; xor; xorComm; and; andAssoc; distL; distR; Empty; nontrivial)
  open import CheckDerived using (R; addR)

  product : R → R → R
  product (a , b) (c , h) = and a c , xor (and a h) (and c b)

  open Relative addR product (true , false) (λ a → a , false)

  residue : AModule Bool
  residue = moduleOf f₂Add xorComm (λ x → and (fst x))
    (λ x → distL (fst x)) (λ m x y → distR m (fst x) (fst y))
    (λ x y → andAssoc (fst x) (fst y)) (λ m → refl)

  coefficient : Derivation residue
  coefficient = snd , laws (λ _ _ → refl) (λ _ _ → refl) (λ _ → refl)

  nonzero : d (false , true) ≡ z → Empty
  nonzero p = nontrivial (cong (Target.eval residue coefficient) p)
