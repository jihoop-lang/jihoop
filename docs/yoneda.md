# Categories and the Yoneda lemma

A natural transformation from `Hom(−, a)` to a presheaf `P` is determined
by what it does to the identity of `a`. The [Yoneda lemma](../lib/libmath/category/yoneda.jhp)
gives an equivalence

$$
\operatorname{Nat}(\operatorname{Hom}(-,a),P)
\simeq P(a).
$$

The forward map evaluates a transformation $\alpha$ at $\mathrm{id}_a$.
The inverse takes $u\in P(a)$ and sends each arrow $f:x\to a$ to
$P(f)(u)$. Try [changing the wiring](https://jihoop-lang.github.io/jihoop/?example=yoneda#playground)
and watch the two lamps change places.

Check the proof and run the [two-lamp example](../examples/yoneda.jhp)
from the repository root.

```sh
./dev
out/jihoop check lib/libmath/category/yoneda.jhp
out/jihoop run examples/yoneda.jhp
```

```text
identity    on   off
swap        off  on
both left   on   on
both right  off  off
```

There are two sockets. A wiring assigns each lamp to a socket.
The program saves the two states seen with the identity wiring, then
uses the inverse of the equivalence to compute all four rows.

Each jihoop snippet below stands alone. Save one as `demo.jhp`
and run `jihoop check demo.jhp`.

## Arrows and restriction

[Category.{o, h}(O)](../lib/libmath/category/category.jhp) describes a category with
`O` in `Type.{o}` and hom-sets in `Type.{h}`. Write `Category(O)` when
both levels are zero. The object type can have higher
paths, and there is no requirement that isomorphisms correspond to paths
of objects. In the terminology of homotopy type theory this is a
precategory.

For `f : x → y` and `g : y → z`, `compose(C, x, y, z, f, g)` means
`g ∘ f`. The paths `idThen`, `thenId` and `catAssoc` express the category
laws in that order of arguments. [Functor](../lib/libmath/category/functor.jhp) packages
an object map, an arrow map and proofs that identities and composition
are preserved. `Functor.{a, u, b, v}` takes the two levels of the source,
then those of the target. `FunctorOn` fixes the object map first.

A [presheaf](../lib/libmath/category/presheaf.jhp) assigns a set `sections(C, P, x)`
to each object. The third level in `Presheaf.{o, h, v}(C)` specifies the
universe of those sets. An arrow `f : x → y` acts backwards by restriction.
Writing this operation as `P(f)`, we have `P(g ∘ f) = P(f) ∘ P(g)`.
For the representable presheaf `Y(a) = Hom(−, a)`, restriction takes
`h : y → a` to `h ∘ f : x → a`.

`setValued` presents a presheaf as a functor from `opCategory(C)` to
`allSets`. `fromSetFunctor` recovers the pointwise laws by applying each
path of functions to a section. `asTransformation` and `asNatTrans` do
the same for natural transformations. The inverse laws in
`presheafEquiv` and `natTransEquiv` all hold by computation.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, compose }
import "@libmath/category/presheaf.jhp" { restrict }
import "@libmath/category/yoneda.jhp" { representable }

theorem precompose[O: Type](C: Category(O), x: O, y: O, a: O,
    f: Hom(C, x, y), h: Hom(C, y, a))
    -> Path(Hom(C, x, a), restrict(C, representable(C, a), x, y, f, h),
        compose(C, x, y, a, f, h)) { refl }
```

## Recovering every component

For a transformation $t$ and a section $u$, the two maps are

$$
\begin{aligned}
\operatorname{eval}(t) &= t_a(\mathrm{id}_a),\\
\operatorname{lift}(u)_x(f) &= P(f)(u).
\end{aligned}
$$

A value `t : NatTrans(C, Y(a), P)` pairs the component functions
`fst(t)` with a naturality proof `snd(t)`. The forward map
`yonedaEval` returns `tₐ(idₐ)`. For a section `u : P(a)`, the inverse
`yonedaLift` sends `f : x → a` to `P(f)(u)`. Its naturality follows
from the composition law for restriction.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, catId }
import "@libmath/category/presheaf.jhp" { NatTrans, Presheaf, restrict, sections }
import "@libmath/category/yoneda.jhp" { representable, yoneda, yonedaEta }

theorem classify[O: Type](C: Category(O), a: O, P: Presheaf(C))
    -> Equiv(NatTrans(C, representable(C, a), P), sections(C, P, a)) {
    yoneda(C, a, P)
}

theorem recover[O: Type](C: Category(O), a: O, P: Presheaf(C),
    t: NatTrans(C, representable(C, a), P), x: O, f: Hom(C, x, a))
    -> Path(sections(C, P, x), restrict(C, P, x, a, f, fst(t)(a, catId(C, a))), fst(t)(x, f)) {
    path i => fst(yonedaEta(C, a, P, t, i))(x, f)
}
```

- `yonedaBeta` restricts a section along the identity and applies `restrictId`.
- `yonedaEta` uses naturality at `f` and `idₐ` to obtain
  `P(f)(tₐ(idₐ)) = tₓ(idₐ ∘ f) = tₓ(f)`. The lemma `natExt` turns
  these equalities into a path between the complete transformations.
  The proof fields agree because paths in each set of sections form
  a proposition.

The equivalence itself is natural in both arguments.
`yonedaNaturalObject` identifies restriction along `f : a → b` with
precomposition by `Y(f)`. `yonedaNaturalPresheaf` shows that applying
a transformation `P → Q` commutes with evaluation. The inverse satisfies
the corresponding equations in `yonedaLiftNaturalObject` and
`yonedaLiftNaturalPresheaf`. For the covariant form, use
`yoneda(opCategory(C), a, P)` with `P : Presheaf(opCategory(C))`.

## Why naturality matters

In the example, the category has one object and all functions
`Bool → Bool` as arrows. The transformation sends a wiring `h` to
`neg ∘ h`. Changing it to `h ∘ neg` gives the same answer at the
identity. The constant left wiring separates the two choices.
Here is a proof that the second rule cannot be natural.

```jihoop check
import "@libmath/category/category.jhp" { Category, catId, setCategory }
import "@libmath/category/presheaf.jhp" { Components, Naturality, Presheaf }
import "@libmath/category/yoneda.jhp" { representable }
import "@libmath/foundations/decidable.jhp" { boolApart }
import "@libmath/foundations/empty.jhp" { Empty }
import "@libmath/foundations/sets.jhp" { boolSet }
import "@libmath/foundations/unit.jhp" { One, star }

def C : Category(One) { setCategory[One](fn x => Bool, fn x => boolSet) }
def Y : Presheaf(C) { representable(C, star) }
def wrong : Components(C, Y, Y) { fn x => fn h => fn b => h(!b) }

theorem impossible(p: Naturality(C, Y, Y, wrong)) -> Empty {
    boolApart(true, path i => p(star, star, fn b => false, catId(C, star), i, false))
}
```

## The Yoneda embedding

For `P = Y(b)`, the inverse map sends an arrow `g : a → b` to
postcomposition by `g`. The resulting equivalence `yonedaHom` and the
functor `yonedaEmbedding` share this arrow map. `yonedaFullyFaithful`
proves it has both inverse laws at every pair of objects.

`presheafCategory` takes a family of presheaves and admits all natural
transformations between them. `yonedaEmbedding` uses the family indexed
by `a ↦ Y(a)`. The same action on arrows gives `yonedaFunctor` into
`allPresheaves`, whose objects are the presheaves themselves. For a
small category the latter has objects in `Type1` and arrows in `Type`.

```jihoop check
import "@libmath/category/category.jhp" { Category }
import "@libmath/category/functor.jhp" { FullyFaithful }
import "@libmath/category/presheaf.jhp" { Presheaf, allPresheaves }
import "@libmath/category/yoneda.jhp" { yonedaFunctor, yonedaFunctorFullyFaithful }

theorem embedding[O: Type](C: Category(O))
    -> FullyFaithful.{0, 0, 1, 0}[O, Presheaf(C)](C, allPresheaves(C), yonedaFunctor(C)) {
    yonedaFunctorFullyFaithful(C)
}
```

More generally, `yoneda(C, a, P)` takes a presheaf with values in the
same universe as the hom-sets. See the [example for sections](geometry.md#from-basic-opens-to-a-sheaf)
where all three levels are one.

For example, take the [group category](../lib/libmath/category/groupcategory.jhp) on the
integers and the additive group of the field of two elements. Signed
parity gives a natural transformation between their representables.

```jihoop check
import "@libmath/algebra/f2.jhp" { f2Add }
import "@libmath/algebra/group.jhp" { Group }
import "@libmath/algebra/intgroup.jhp" { integerGroup }
import "@libmath/algebra/parity.jhp" { oddInt, parityHom }
import "@libmath/category/category.jhp" { Category }
import "@libmath/category/groupcategory.jhp" { groupCategory }
import "@libmath/category/presheaf.jhp" { NatTrans }
import "@libmath/category/yoneda.jhp" { representable, yonedaEval, yonedaHom }
import "@libmath/data/integer.jhp" { Int }

type Index = Z | Bit
def A(x: Index) -> Type { match x { Z => Int, Bit => Bool } }
def G(x: Index) -> Group(A(x)) { match x { Z => integerGroup, Bit => fst(f2Add) } }
def C : Category(Index) { groupCategory(A, G) }

def reduce : NatTrans(C, representable(C, Z), representable(C, Bit)) {
    fst(yonedaHom(C, Z, Bit))(parityHom)
}

theorem readBack(z: Int) -> Path(Bool, fst(yonedaEval(C, Z, representable(C, Bit), reduce))(z),
    oddInt(z)) { refl }
```

The [jihoop tests](../tests/yoneda.jhp) also restrict predicates along
this homomorphism. [CheckYoneda.agda](../tests/CheckYoneda.agda) proves
the two inverse laws, naturality and full faithfulness independently
in safe Cubical Agda. See [independent checks](bootstrap.md#independent-mathematical-checks)
for the command and the limits of this comparison.
