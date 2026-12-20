# The fundamental group of the figure eight

The two circles share one point. Start there, travel around the first
circle, then around the second. Reversing the order gives a different
loop class. The [proof](../lib/libmath/topology/eightgroup.jhp) identifies π₁(S¹ ∨ S¹)
with the free group on two generators. It also decides whether two
based loops represent the same class.

$$
\pi_1(S^1\vee S^1)\cong F(a,b),\qquad ab\ne ba.
$$

## Try a word

Lowercase `a` and `b` denote the two forward loops. Uppercase `A` and
`B` go backwards. Each argument is a separate word. The program prints
`1` for the empty result.

```sh
./dev
out/jihoop check lib/libmath/topology/eightgroup.jhp
out/jihoop run examples/eight.jhp -- ab ba abBA abAB aBbAba
```

```text
ab -> ab
ba -> ba
abBA -> 1
abAB -> abAB
aBbAba -> ba
```

In `abBA` the middle pair cancels, leaving `aA`, which also cancels.
The commutator `abAB` has no adjacent inverse pair. Both words have
zero total winding in each circle.

Save any jihoop block below as `demo.jhp` and run `jihoop check demo.jhp`.
The test suite checks all of them.

## Words and the group law

[Spelling](../lib/libmath/algebra/word.jhp) is built from `blank` and `snoc`. The last
letter is immediately available. Pushing a letter pops the last one
if it is the inverse, and appends the new one otherwise.

A `Word` pairs a spelling with a proof of `Reduced`. At each step the
prefix must be reduced and pushing the last letter must keep it.
Decidable equality of spellings implies sethood by
[Hedberg's theorem](../lib/libmath/foundations/decidable.jhp). Hence any two proofs of
`Reduced` agree, and `wordExt` lifts equality of spellings to equality
of words.

```jihoop check
import "@libmath/algebra/freegroup.jhp" { generatorA }
import "@libmath/algebra/word.jhp" {
    NegB, PosA, PosB, Spelling, Word, blank, normalize, normalizeReduced, snoc, wordExt
}

def walk : Spelling { snoc(snoc(snoc(blank, PosA), PosB), NegB) }

theorem shortened : Path(Word, normalize(walk), generatorA) {
    wordExt(normalize(walk), generatorA, refl)
}

theorem alreadyReduced(x: Word) -> Path(Word, normalize(fst(x)), x) {
    normalizeReduced(fst(x), snd(x))
}
```

The spelling of `walk` reduces to `a` by computation. The two
reduction proofs come from different sequences of pushes.
`wordExt` uses `refl` on just the spelling.

Multiplication starts with the left word and pushes the letters of
the right word in order. Inversion reverses the order and flips each
letter. The key lemma `readRun` says that any action that undoes an
inverse pair gives the same result after reduction. Applying it to
pushing letters proves associativity. Applying it to multiplication
in any group proves that evaluating words preserves products.

## Reading and drawing paths

[FigureEight](../lib/libmath/topology/eight.jhp) has one point `crossing` and two loops
`loopA` and `loopB`. The family [EightCover](../lib/libmath/topology/eightcover.jhp)
has fiber `Word` at `crossing`. Along each loop, `ua` turns the
permutation that pushes its letter into a path of types. Transporting the empty word reads
a loop. Drawing a word traces its letters from left to right.

```jihoop check
import "@libmath/algebra/word.jhp" { NegB, PosA, Spelling, blank, snoc }
import "@libmath/foundations/cubical.jhp" { concat, sym }
import "@libmath/topology/eight.jhp" { EightLoops, crossing, loopA, loopB }
import "@libmath/topology/eightcover.jhp" { decodeEncodeEight, readLoop, traceWord }

def route : EightLoops { concat(loopA, crossing, sym(loopB)) }

theorem readRoute : Path(Spelling, fst(readLoop(route)),
    snoc(snoc(blank, PosA), NegB)) { refl }

theorem drawAgain(p: EightLoops) -> Path(EightLoops, traceWord(readLoop(p)), p) {
    decodeEncodeEight(crossing, p)
}
```

The two inverse laws cover arbitrary paths and words. For the first,
`decodeEight` works at every endpoint. The two loop cases use the fact
that drawing an inverse letter and then its forward letter cancels.
Shrinking a path towards its starting point proves `decodeEncodeEight`.
For the other direction, `followSpell` computes transport from any
starting word, then `normalizeReduced` fixes each reduced word.

This gives `eightLoopEquiv` before taking any truncation. The proof
extends to all endpoints in `eightBasedEquiv`. Every fiber is a set,
and lifting each decoded path contracts the total space of the cover
to the empty word at the crossing.

```jihoop check
import "@libmath/foundations/contractible.jhp" { IsContr }
import "@libmath/foundations/sets.jhp" { IsSet }
import "@libmath/topology/eight.jhp" { FigureEight }
import "@libmath/topology/eightcover.jhp" { EightCover, eightPathsSet, universalCoverContr }

theorem totalSpace : IsContr(Sigma(t: FigureEight, EightCover(t))) {
    universalCoverContr
}

theorem allPathSpaces(x: FigureEight, y: FigureEight)
    -> IsSet(Path(FigureEight, x, y)) { eightPathsSet(x, y) }
```

## From loops to the fundamental group

The [general definition](../lib/libmath/topology/fundamental.jhp) takes the set truncation
of the loop space. Here `eightLoopsSet` lets us forget that truncation.
The proof `readLoopConcat` identifies path concatenation with word
multiplication. Group univalence then gives `eightGroupPath`.

```jihoop check
import "@libmath/algebra/freegroup.jhp" { freeGroup }
import "@libmath/algebra/group.jhp" { mul }
import "@libmath/algebra/hom.jhp" { GroupIso }
import "@libmath/algebra/word.jhp" { Word }
import "@libmath/foundations/decidable.jhp" { Decidable }
import "@libmath/foundations/empty.jhp" { Empty }
import "@libmath/topology/eight.jhp" { EightLoops, FigureEight, crossing }
import "@libmath/topology/eightgroup.jhp" {
    EightPi1, classA, classB, decideEightLoop, eightGroup, eightOrderMatters, eightPi1Iso
}
import "@libmath/topology/fundamental.jhp" { Pi1, fundamentalGroup }

def result : GroupIso(Pi1(FigureEight, crossing), Word,
    fundamentalGroup(FigureEight, crossing), freeGroup) { eightPi1Iso }

theorem noExchange
    : Path(EightPi1, mul(eightGroup, classA, classB), mul(eightGroup, classB, classA)) -> Empty {
    eightOrderMatters
}

theorem sameTrip(p: EightLoops) -> Decidable(Path(EightLoops, p, refl(crossing))) {
    decideEightLoop(p, refl)
}
```

The decision procedure compares reduced spellings. A positive answer
carries a path, and a negative answer carries a function from any
proposed path to `Empty`. On closed inputs, use `verdictTrue` or
`verdictFalse` with `refl` to extract that evidence when the test
computes. `decideEightClass` works on arbitrary classes as well.

## Two generators and no relations

For **any** group G, evaluation at the two loop classes gives an
equivalence Hom(π₁(S¹ ∨ S¹), G) ≃ G × G. The inverse extends a pair
by evaluating words. Its inverse laws include the proof that
multiplication is preserved. The same statement for reduced words
alone is [freeUniversal](../lib/libmath/algebra/freegroup.jhp).

```jihoop check
import "@libmath/algebra/freegroup.jhp" { freeGroup, generatorA, generatorB, mulWord }
import "@libmath/algebra/group.jhp" { Group, mul }
import "@libmath/algebra/grouphom.jhp" { GroupHom }
import "@libmath/algebra/word.jhp" { Word }
import "@libmath/foundations/product.jhp" { Prod }
import "@libmath/topology/eightgroup.jhp" {
    EightPi1, classA, classB, eightGroup, eightHom, eightUniversal
}

def allMaps[A: Type](G: Group(A))
    -> Equiv(GroupHom(EightPi1, A, eightGroup, G), Prod(A, A)) {
    eightUniversal(G)
}

def swap : GroupHom(EightPi1, Word, eightGroup, freeGroup) {
    eightHom(freeGroup, generatorB, generatorA)
}

theorem swapped : Path(Word, fst(swap)(mul(eightGroup, classA, classB)),
    mulWord(generatorB, generatorA)) { refl }
```

## Gluing two actual circles

[Wedge](../lib/libmath/topology/wedge.jhp) uses the pushout of two basepoint inclusions
from `One` to `Circle`. Collapsing the joining path gives the
two-loop presentation. In the other direction, `slideRight` moves
the basepoint of the right loop along that path. The two homotopies
fix the chosen left basepoint, so they also induce inverse maps on
fundamental groups.

```jihoop check
import "@libmath/algebra/freegroup.jhp" { freeGroup, generatorB }
import "@libmath/algebra/hom.jhp" { GroupIso }
import "@libmath/algebra/word.jhp" { Word }
import "@libmath/topology/eight.jhp" { FigureEight }
import "@libmath/topology/fundamental.jhp" { Pi1, fundamentalGroup, loopClass }
import "@libmath/topology/wedge.jhp" {
    Wedge, wedgeB, wedgeBase, wedgeEquiv, wedgeGeneratorB, wedgePi1Iso
}

def sameSpace : Equiv(Wedge, FigureEight) { wedgeEquiv }

def wedgeResult : GroupIso(Pi1(Wedge, wedgeBase), Word,
    fundamentalGroup(Wedge, wedgeBase), freeGroup) { wedgePi1Iso }

theorem rightGenerator : Path(Word,
    fst(fst(wedgeResult))(loopClass(Wedge, wedgeBase, wedgeB)), generatorB) {
    wedgeGeneratorB
}
```

## Filling the square

[attachSquare](../lib/libmath/topology/abelianization.jhp) sends the two loops to the
longitude and latitude of the torus. The torus square makes them
commute. The induced map `eightDegrees` records their signed winding
numbers and sends the commutator to zero. `countLetters` identifies
these degrees with the sum of the signed letters for every class.

```jihoop check
import "@libmath/algebra/group.jhp" { AbelianGroup, unit }
import "@libmath/algebra/grouphom.jhp" { GroupHom }
import "@libmath/foundations/empty.jhp" { Empty }
import "@libmath/topology/abelianization.jhp" {
    attachSquare, eightAbelianization, filledCommutator
}
import "@libmath/topology/eight.jhp" { FigureEight, crossing }
import "@libmath/topology/eightgroup.jhp" {
    EightPi1, eightCommutator, eightCommutatorNontrivial, eightGroup
}
import "@libmath/topology/fundamental.jhp" { loopClass, mapLoop }
import "@libmath/topology/torus.jhp" { origin }
import "@libmath/topology/torusgroup.jhp" { Lattice, TorusLoops, latticeGroup }

theorem beforeFilling
    : Path(EightPi1, loopClass(FigureEight, crossing, eightCommutator), unit(eightGroup)) -> Empty {
    eightCommutatorNontrivial
}

theorem afterFilling
    : Path(TorusLoops, mapLoop(attachSquare, crossing, eightCommutator), refl(origin)) {
    filledCommutator
}

def factor[A: Type](D: AbelianGroup(A))
    -> Equiv(GroupHom(Lattice, A, latticeGroup, fst(D)),
             GroupHom(EightPi1, A, eightGroup, fst(D))) {
    eightAbelianization(D)
}
```

Precomposition with `eightDegrees` is an equivalence for every abelian
target. To factor a homomorphism, lift the pair of integers to a power
of the first generator followed by a power of the second. This gives a
section on the underlying sets. A north step followed by an east step
lifts to `ba` if we lift the steps separately. Lifting their sum gives
`ab`. Thus `liftIsNotHom` shows that this section fails to preserve
multiplication. In the abelian target, `swapMiddle` exchanges the
middle factors so the resulting map preserves multiplication.
Agreement at both generators proves the factorization, and
`degreesLift` proves uniqueness.

## What is checked

[stackCorrect](../lib/libmath/topology/wordstack.jhp) proves that folding the finite
two-letter cancellation table gives the same spelling as `normalize`.
The [example](../examples/eight.jhp) calls this table from a native byte
stack. Its parsing, memory accesses and machine code are tested
separately. [The tests](../tests/eightgroup.jhps) compare the executable
with repeated deletion of inverse pairs and check generated path
expressions, inverses, decisions and both torus coordinates.

`./dev test --agda` checks independent Cubical Agda transcriptions of
[the free group](../tests/CheckFreeGroup.agda),
[the cover and fundamental group](../tests/CheckEight.agda),
[the pushout](../tests/CheckWedge.agda) and
[abelianization](../tests/CheckAbelianization.agda).
These check the mathematics. The jihoop kernel and compiler remain
unverified.
