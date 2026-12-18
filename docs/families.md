# Mutual and indexed higher inductive types

A family can have a different type at each index. A mutual block lets
several families refer to each other. The two features work together.
In [grove.jhp](../lib/libmath/data/grove.jhp), a tree contains a forest, a forest can
contain trees, and both types track the number of nodes.

Build the compiler and run the examples from the repository root.

```sh
./dev
out/jihoop check lib/libmath/families.jhp
out/jihoop run examples/grove.jhp
out/jihoop run examples/sheets.jhp
```

The grove prints `mixed`, `mixed`, `green`. Exchanging two leaves
preserves the color check. Repainting the tree makes it green.
The double cover prints `red`, `blue`, `red` after zero, one and two
turns. Add `-- blue` to start on the other sheet.

Each snippet below can be saved separately in `demo.jhp` and checked
with `jihoop check demo.jhp`.

## Parameters and indices

```jihoop check
import "@libmath/data/nat.jhp" { Nat, suc, zero }

hit Vec(A: Type) : Nat -> Type {
    nil: Vec(A, zero)
    cons(n: Nat, x: A, xs: Vec(A, n)): Vec(A, suc(n))
}

def size[A: Type, n: Nat](xs: Vec(A, n)) -> Nat {
    match xs { nil => zero, cons(_, _, _) with (k) => suc(k) }
}

theorem lengthLaw[A: Type, n: Nat](xs: Vec(A, n)) -> Path(Nat, size(xs), n) {
    match xs return { Vec(m, v) => Path(Nat, size(v), m) } {
        nil => refl
        cons(_, _, _) with (ih) => path i => suc(ih(i))
    }
}
```

The parameters in parentheses are uniform. Each constructor takes them
as leading arguments, as in `nil(Bool)`. The arguments after the colon
are indices. The constructor chooses its result indices. Here `cons`
takes the tail length as an ordinary field and returns a vector whose
length is one greater.

A `return` clause describes the result type of the match, also called its
*motive*. Bind the indices first, then a value at those indices.
The parameter `A` is already in scope. At `nil` the checker substitutes
`zero` and `nil(A)`. At `cons` the induction hypothesis `ih` proves the
law for the tail. Applying `suc` to that path gives the required law for
the entire vector.

For a single family, the checker can infer a dependent motive from the
expected type when the subject and its indices are distinct variables.
Generalizing the indices must preserve the parameters and the types of
other local hypotheses. Use `return` for more complicated cases. The
[vector library](../lib/libmath/data/vector.jhp) contains both forms, including a
`vecHead` operation whose argument must have length `suc(n)`.

## Simultaneous induction

```jihoop check
mutual {
    hit Left {
        start: Left
        toLeft(x: Right): Left
        leftEdge: Path(Left, start, toLeft(end))
    }
    hit Right {
        end: Right
        toRight(x: Left): Right
        rightEdge: Path(Right, end, toRight(start))
    }
}

def copy(x: Left) -> Left {
    match x return { Left(_) => Left, Right(_) => Right } {
        start => start
        toLeft(_) with (r) => toLeft(r)
        leftEdge(i) => leftEdge(i)
        end => end
        toRight(_) with (l) => toRight(l)
        rightEdge(i) => rightEdge(i)
    }
}

theorem copyEdge : Path(Path(Left, start, toLeft(end)), path i => copy(leftEdge(i)), leftEdge) {
    refl
}
```

The checker registers both type formers before checking the constructors.
Each edge needs a point declared in the other type. The checker visits
these dependencies first and rejects cycles between constructor
signatures. Recursion through the type formers is allowed.

A simultaneous match covers every constructor in the group. Give one
motive per type, or omit the return clause for a common constant result.
The order of clauses and methods is arbitrary. The hypotheses after
`with` correspond to recursive fields in field order. For example,
`toLeft` receives the result for a `Right`. Every method for a path or
higher cell must agree with the methods of its boundary on all faces.

## Combining the features

The [tree and forest family](../lib/libmath/data/grove.jhp) has a root loop and a
path exchanging adjacent trees of equal size. The result of the match
below is a tree at the original size. The recursive hypothesis for its
children is a forest at the smaller size.

```jihoop check
import "@libmath/data/grove.jhp" { Forest, Tree, bare, grow, node, swapTrees, twist }
import "@libmath/data/nat.jhp" { Nat }

def invert[n: Nat](t: Tree(Bool, n)) -> Tree(Bool, n) {
    match t return { Tree(k, _) => Tree(Bool, k), Forest(k, _) => Forest(Bool, k) } {
        node(k, a, _) with (xs) => node(Bool, k, !a, xs)
        twist(k, a, _, i) with (xs) => twist(Bool, k, !a, xs, i)
        bare => bare(Bool)
        grow(k, m, _, _) with (x, xs) => grow(Bool, k, m, x, xs)
        swapTrees(k, m, _, _, _, i) with (u, v, xs) => swapTrees(Bool, k, m, u, v, xs, i)
    }
}
```

The [executable](../examples/grove.jhp) checks all the labels. Its
`swapTrees` method uses a path proving that the order of the two boolean
tests does not change the result.

## Moving an index along a path

The [double cover](../lib/libmath/topology/sheets.jhp) declares `Sheet : Circle -> Type`.
Its points `red` and `blue` lie over `base`. Its path `rise` has type
`PathP(path i => Sheet(loop(i)), red, blue)`. The other path `fall`
also lies over `loop`, with the endpoints exchanged.

```jihoop check
import "@libmath/foundations/cubical.jhp" { sym }
import "@libmath/topology/circle.jhp" { base, loop }
import "@libmath/topology/sheets.jhp" { Sheet, blue, dye, red, undyeDye }

def lap(z: Sheet(base)) -> Sheet(base) {
    transport(path i => Sheet(loop(i)), z)
}

theorem observed : Path(Bool, dye(lap(red)), false) { refl }
theorem lifted : Path(Sheet(base), lap(red), blue) { sym(undyeDye(lap(red))) }
```

The function `dye` maps into the family obtained by applying `ua` to
boolean negation. In this example the observable bit computes directly.
The path between the points of `Sheet` uses the inverse law. The library
proves `sheetEquiv(x) : Equiv(Sheet(x), Color(x))` over every point of
the circle.

Another example is the [indexed identity type](../lib/libmath/foundations/identity.jhp).
Its constructor `same(A, x)` lives at index `x`. Induction proves that
`Id(A, x, y)` is equivalent to `Path(A, x, y)`. The [loop application](../lib/libmath/topology/idloops.jhp)
identifies `Id(Circle, base, base)` with the integers. An equality of
`pathToId(loop)` and `same(Circle, base)` would equate one turn with
zero. The theorem `idDistinct` derives an element of any small type
from such an equality.

## Computation and scope

- Every member of a mutual group has the same parameter types in the
  same order. Names can differ. Index types may differ between members.
  Write dependent indices as `(x: A) -> Path(A, x, x) -> Type`. Each
  index type and each constructor field must be small.
- Direct recursive fields can use any member at the original parameters.
  Their indices can refer to earlier nonrecursive fields. Result indices
  can also vary with cell dimensions. An [inductive-inductive block](inductive.md)
  can also index a family by an earlier member of the block. See
  [nested recursion](nested.md) for recursive fields under user-defined
  containers. A group can contain up to 128 types and 128 total
  constructors, subject to the [checker limits](cubical.md#scope-and-trust).
- A match checks all methods, including at a fixed index. It does not
  discard cases by unifying indices. In particular, fixing both endpoints
  of `Id` cannot justify an induction that identifies every loop with
  `same`. The [motive checker](../compiler/cubical/motive.jhp) keeps
  repeated indices and parameters fixed during inference.
- An [index coercion](../compiler/cubical/index.jhp) retains the line of
  indices. Induction on it transports the result along the corresponding
  line of motives. If index types are independent of the parameters,
  the checker can move the parameters first and then replay the index
  line. For dependent index types it fills a square for each index over
  the earlier ones. The computation uses ideas from
  [Cavallo and Harper, sections 3.3 and 4](https://www.cs.cmu.edu/~rwh/papers/higher/paper.pdf#page=14).
  This implementation uses the project's De Morgan interval and
  composition rules. Some transports and formal boxes remain symbolic.

## Independent check

[CheckFamilies.agda](../tests/CheckFamilies.agda) manually transcribes
the mutual tree and forest maps and their identity laws, the double
cover equivalence and the identity and loop arguments. It uses only
built-in modules and the two earlier translations. Check it with Agda
2.8.0 and the file's `--safe --cubical` options.

```sh
mkdir -p out/agda
cp tests/CheckUa.agda tests/CheckHit.agda tests/CheckFamilies.agda out/agda/
(cd out/agda && agda --no-libraries --ignore-interfaces CheckFamilies.agda)
```

The two checkers can have different computation rules. For example,
jihoop checks `turnColor(z)` by `refl`. In Agda 2.8.0 the transport stays
open for a variable `z`. The translation proves the two point cases
and uses the inverse law for the general result. These checks give
independent evidence for the mathematics. Neither the translation
nor the jihoop checker has a formal correctness proof.
