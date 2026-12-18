{-# OPTIONS --safe --cubical #-}
-- Manual transcription of the syntax in lib/libmath/data/context.jhp and its
-- simultaneous interpretation. No postulates or termination overrides.
module CheckInductive where

open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primIMin to _∧_; primTransp to transp)
open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Bool
open import Agda.Builtin.Unit renaming (⊤ to One; tt to star)
open import CheckUa using (refl; transport; ua; uaLine; uaProject; flip; neg; twice)

mutual
  data Ctx : Set
  data Ty : Ctx → Set
  data Tm : (g : Ctx) → Ty g → Set

  data Ctx where
    emptyCtx : Ctx
    extend : (g : Ctx) → Ty g → Ctx

  data Ty where
    bitTy : (g : Ctx) → Ty g
    piTy : (g : Ctx) (a : Ty g) → Ty (extend g a) → Ty g
    liftTy : (g : Ctx) (a b : Ty g) → Ty (extend g a)
    chooseTy : (g : Ctx) → Ty g → Ty g → Ty (extend g (bitTy g))
    substTy : (g : Ctx) (a : Ty g) → Ty (extend g a) → Tm g a → Ty g

  data Tm where
    literal : (g : Ctx) → Bool → Tm g (bitTy g)
    newest : (g : Ctx) (a : Ty g) → Tm (extend g a) (liftTy g a a)
    weaken : (g : Ctx) (a b : Ty g) → Tm g b → Tm (extend g a) (liftTy g a b)
    chooseTm : (g : Ctx) (a b : Ty g) → Tm g a → Tm g b → Tm (extend g (bitTy g)) (chooseTy g a b)
    lamTm : (g : Ctx) (a : Ty g) (b : Ty (extend g a)) → Tm (extend g a) b → Tm g (piTy g a b)
    appTm : (g : Ctx) (a : Ty g) (b : Ty (extend g a)) →
            Tm g (piTy g a b) → (u : Tm g a) → Tm g (substTy g a b u)

EnvUnit : Set
EnvUnit = One

startEnv : EnvUnit
startEnv = star

select : Set → Set → Bool → Set
select A B true = A
select A B false = B

selectValue : {A B : Set} → A → B → (x : Bool) → select A B x
selectValue a b true = a
selectValue a b false = b

mutual
  Env : Ctx → Set
  Env emptyCtx = EnvUnit
  Env (extend g a) = Σ (Env g) (El a)

  El : {g : Ctx} → Ty g → Env g → Set
  El (bitTy g) ρ = Bool
  El (piTy g a b) ρ = (x : El a ρ) → El b (ρ , x)
  El (liftTy g a b) ρ = El b (fst ρ)
  El (chooseTy g a b) ρ = select (El a (fst ρ)) (El b (fst ρ)) (snd ρ)
  El (substTy g a b u) ρ = El b (ρ , evalTm u ρ)

  evalTm : {g : Ctx} {a : Ty g} → Tm g a → (ρ : Env g) → El a ρ
  evalTm (literal g b) ρ = b
  evalTm (newest g a) ρ = snd ρ
  evalTm (weaken g a b t) ρ = evalTm t (fst ρ)
  evalTm (chooseTm g a b u v) ρ = selectValue (evalTm u (fst ρ)) (evalTm v (fst ρ)) (snd ρ)
  evalTm (lamTm g a b t) ρ = λ x → evalTm t (ρ , x)
  evalTm (appTm g a b f u) ρ = evalTm f ρ (evalTm u ρ)

β : (g : Ctx) (a : Ty g) (b : Ty (extend g a)) (t : Tm (extend g a) b) (u : Tm g a) (ρ : Env g) →
    evalTm (appTm g a b (lamTm g a b t) u) ρ ≡ evalTm t (ρ , evalTm u ρ)
β g a b t u ρ = refl

idTy : {g : Ctx} → Ty g → Ty g
idTy {g} a = piTy g a (liftTy g a a)

idTm : {g : Ctx} (a : Ty g) → Tm g (idTy a)
idTm {g} a = lamTm g a (liftTy g a a) (newest g a)

idResult : (g : Ctx) (a : Ty g) (ρ : Env g) (x : El a ρ) → evalTm (idTm a) ρ x ≡ x
idResult g a ρ x = refl

bit = bitTy emptyCtx
outTy = chooseTy emptyCtx bit (idTy bit)
pick = lamTm emptyCtx bit outTy (chooseTm emptyCtx bit (idTy bit) (literal emptyCtx true) (idTm bit))
applyBit : (b : Bool) → Tm emptyCtx (substTy emptyCtx bit outTy (literal emptyCtx b))
applyBit = λ b → appTm emptyCtx bit outTy pick (literal emptyCtx b)

asBit : evalTm (applyBit true) startEnv ≡ true
asBit = refl
asFunction : (b : Bool) → evalTm (applyBit false) startEnv b ≡ b
asFunction b = refl

-- A higher example. The interpretation of State depends on the
-- interpretation of World along the entire generating loop.
mutual
  data World : Set
  data State : World → Set

  data World where
    hub : World
    spin : hub ≡ hub
    shift : (w : World) → State w → World

  data State where
    black white : State hub
    switch : PathP (λ i → State (spin i)) black white
    switchBack : PathP (λ i → State (spin i)) white black
    next : (w : World) (s : State w) → State (shift w s)

mutual
  Fiber : World → Set
  Fiber hub = Bool
  Fiber (spin i) = ua flip i
  Fiber (shift w s) = readState s ≡ readState s

  readState : {w : World} → State w → Fiber w
  readState black = true
  readState white = false
  readState (switch i) = uaLine flip true i
  readState (switchBack i) = uaLine flip false i
  readState (next w s) = refl

ride : State hub → State hub
ride = transport (λ i → State (spin i))

rideAny : (s : State hub) → readState (ride s) ≡ neg (readState s)
-- In Agda, transport in the indexed HIT can stay neutral. Follow the
-- prefix of the loop and project the resulting path over ua instead.
rideAny s i = uaProject flip (readState s) (readState (ride s))
               (λ j → readState (transp (λ k → State (spin (k ∧ j))) (~ j) s)) (~ i)

rideTwice : readState (ride (ride black)) ≡ true
rideTwice = rideAny (ride black) ∙ cong neg (rideAny black) ∙ twice true
  where
  open import Agda.Primitive.Cubical using (primHComp; i0; i1)
  infixr 25 _∙_
  _∙_ : {x y z : Bool} → x ≡ y → y ≡ z → x ≡ z
  (p ∙ q) i = primHComp (λ j → λ { (i = i0) → p i0 ; (i = i1) → q j }) (p i)
  cong : (f : Bool → Bool) {x y : Bool} → x ≡ y → f x ≡ f y
  cong f p i = f (p i)
