{-# OPTIONS --safe --cubical #-}
-- Independent encode-decode proof with a reduced-word fiber.
module CheckEight where

open import Agda.Primitive.Cubical
  renaming (primINeg to ~_; primIMin to _∧_; primHComp to hcomp; primTransp to transp)
open import Agda.Builtin.Cubical.Path using (_≡_; PathP)
open import Agda.Builtin.Sigma
open import Agda.Builtin.Bool
open import CheckUa using (refl; Equiv; ua; transport; IsProp; propLine)
open import CheckHit using (toPathP)
open import CheckAlgebra using (Group; GroupIso; iso; IsSet; Empty; Preserves; inversePreserves;
                               sym; _∙_; cong; contract; assocPath; unitR)
open import CheckGroupPath using (GroupPath; groupPath; isSetProp)
open import CheckSetTrunc using (inc; rec; indProp; squash)
open import CheckFundamental using (π₁; fundamental; byPairs)
open import CheckTorusGroup using (_×_)
open import CheckFreeGroup
open Group

data Eight : Set where
  base : Eight
  α β : base ≡ base

Ω = base ≡ base

arc : Letter → Ω
arc a = α
arc a⁻ = sym α
arc b = β
arc b⁻ = sym β

step : Ω → Letter → Ω
step p l = p ∙ arc l

cancel : (p q : Ω) → (p ∙ sym q) ∙ q ≡ p
cancel p q = assocPath p (sym q) q ∙ cong (p ∙_) (contract (sym q)) ∙ unitR p

rev : Reversible step
rev p a = cancel p α
rev p a⁻ = cancel p (sym α)
rev p b = cancel p β
rev p b⁻ = cancel p (sym β)

spell : Raw → Ω
spell = read refl step

trace : Word → Ω
trace w = spell (fst w)

Cover : Eight → Set
Cover base = Word
Cover (α i) = ua (action a) i
Cover (β i) = ua (action b) i

encode : (t : Eight) → base ≡ t → Cover t
encode t p = transport (λ i → Cover (p i)) one

code = encode base

Decode : Eight → Set
Decode t = Cover t → base ≡ t

traceUndo : (w : Raw) (l : Letter) → step (spell (pushRaw w (flip l))) l ≡ spell w
traceUndo w l = cong (λ p → step p l) (Fold.readPush refl step rev w (flip l)) ∙ rev (spell w) l

decode : (t : Eight) → Decode t
decode base = trace
decode (α i) = toPathP (λ j → Decode (α j)) trace trace (λ j x → traceUndo (fst x) a j) i
decode (β i) = toPathP (λ j → Decode (β j)) trace trace (λ j x → traceUndo (fst x) b j) i

decodeEncode : (t : Eight) (p : base ≡ t) → decode t (encode t p) ≡ p
decodeEncode t p = transport
  (λ i → decode (p i) (encode (p i) (λ j → p (i ∧ j))) ≡ (λ j → p (i ∧ j))) refl

follow : Ω → Word → Word
follow p x = transport (λ i → Cover (p i)) x

followStep : (p : Ω) (x : Word) (l : Letter) →
  fst (follow (step p l) x) ≡ pushRaw (fst (follow p x)) l
followStep p x a i = pushRaw (fst (follow p (transp (λ _ → Word) i x))) a
followStep p x a⁻ i = pushRaw (fst (follow p (transp (λ _ → Word) i x))) a⁻
followStep p x b i = pushRaw (fst (follow p (transp (λ _ → Word) i x))) b
followStep p x b⁻ i = pushRaw (fst (follow p (transp (λ _ → Word) i x))) b⁻

followSpell : (x : Word) (w : Raw) → follow (spell w) x ≡ run x w
followSpell x ε = wordExt _ _ refl
followSpell x (u ▻ l) = wordExt _ _ (followStep (spell u) x l ∙
    cong (λ t → pushRaw (fst t) l) (followSpell x u))

readTrace : (x : Word) → code (trace x) ≡ x
readTrace x = followSpell one (fst x) ∙ fixed (fst x) (snd x)

loopEquiv : Equiv Ω Word
loopEquiv = code , ((trace , decodeEncode base) , (trace , readTrace))

loopSet : IsSet Ω
loopSet = transport (λ i → IsSet (ua loopEquiv (~ i))) wordSet

readConcat : (p q : Ω) → code (p ∙ q) ≡ code p * code q
readConcat p q i = hcomp
   (λ j → λ { (i = i0) → follow (decodeEncode base q j) (code p)
            ; (i = i1) → followSpell (code p) (fst (code q)) j })
   (follow (trace (code q)) (code p))

byProp : (P : Eight → Set) → ((t : Eight) → IsProp (P t)) → P base → (t : Eight) → P t
byProp P h x base = x
byProp P h x (α i) = propLine (λ j → P (α j)) x x (h base) i
byProp P h x (β i) = propLine (λ j → P (β j)) x x (h base) i

coverSet : (t : Eight) → IsSet (Cover t)
coverSet = byProp (λ t → IsSet (Cover t)) (λ _ → isSetProp) wordSet

encodeDecode : (t : Eight) (x : Cover t) → encode t (decode t x) ≡ x
encodeDecode = byProp (λ t → (x : Cover t) → encode t (decode t x) ≡ x)
  (λ t f g i x → coverSet t _ _ (f x) (g x) i) readTrace

Total = Σ Eight Cover

contraction : (z : Total) → (base , one) ≡ z
contraction (t , x) i = p i , toPathP (λ j → Cover (p j)) one x (encodeDecode t x) i
  where p = decode t x

pathSet : (t u : Eight) → IsSet (t ≡ u)
pathSet t u = byProp (λ x → IsSet (x ≡ u)) (λ _ → isSetProp)
  (byProp (λ y → IsSet (base ≡ y)) (λ _ → isSetProp) loopSet u) t

Π = π₁ base
G₈ = fundamental base

classWord : Π → Word
classWord = rec code wordSet

backClass : Word → Π
backClass x = inc (trace x)

backLeft : (z : Π) → backClass (classWord z) ≡ z
backLeft = indProp (λ z → backClass (classWord z) ≡ z) (λ _ → squash _ _)
    (λ p → cong inc (decodeEncode base p))

classHom : Preserves G₈ F₂ classWord
classHom = byPairs (λ u v → classWord (mul G₈ u v) ≡ classWord u * classWord v)
    (λ _ _ → wordSet _ _) readConcat

π₁Eight≅Free : GroupIso G₈ F₂
π₁Eight≅Free = iso classWord backClass classHom
  (inversePreserves {G = G₈} {F₂} {classWord} {backClass} classHom backLeft readTrace)
  backLeft readTrace

eightGroupPath : GroupPath G₈ F₂
eightGroupPath = groupPath π₁Eight≅Free

commutator : Ω
commutator = (α ∙ β) ∙ sym (β ∙ α)

normal : fst (classWord (inc commutator)) ≡ ε ▻ a ▻ b ▻ a⁻ ▻ b⁻
normal = refl

nontrivial : inc commutator ≡ e G₈ → Empty
nontrivial p = apart (cong (λ x → empty (fst (classWord x))) (sym p))

nonabelian : mul G₈ (inc α) (inc β) ≡ mul G₈ (inc β) (inc α) → Empty
nonabelian p = apart (cong (λ x → first (letter (fst (classWord x)))) (sym p))

module Based {A : Set} (G : Group A) where
  images : Hom G₈ G → A × A
  images h = fst h (inc α) , fst h (inc β)

  extend : A × A → Hom G₈ G
  extend t = (λ z → fst k (classWord z)) ,
    λ x y → cong (fst k) (classHom x y) ∙ snd k (classWord x) (classWord y)
    where k = Free.extend G t

  unique : (h : Hom G₈ G) → extend (images h) ≡ h
  unique h = homExt {G = G₈} {G} (extend (images h)) h agree
    where
    k : Hom F₂ G
    k = (λ x → fst h (backClass x)) , λ x y →
        cong (fst h) (GroupIso.back π₁Eight≅Free x y) ∙ snd h (backClass x) (backClass y)

    agree : (z : Π) → fst (extend (images h)) z ≡ fst h z
    agree z i = hcomp
      (λ j → λ { (i = i0) → Free.eval G (fst h (backLeft (inc α) j) ,
                                          fst h (backLeft (inc β) j)) (classWord z)
               ; (i = i1) → fst h (backLeft z j) })
      (fst (Free.unique G k i) (classWord z))

  universal : Equiv (Hom G₈ G) (A × A)
  universal = images , ((extend , unique) , (extend , λ t i → left G (fst t) i , left G (snd t) i))
