# Nested recursion

Each node of a rose tree has a label and a list of children. The list
is an ordinary [user-defined type](../lib/libmath/data/list.jhp). Changing the tree
label type also changes the element type of its child lists.

```sh
./dev
out/jihoop check lib/libmath/data/rose.jhp
out/jihoop run examples/rose.jhp
out/jihoop run examples/rose.jhp -- odd
```

The [example](../examples/rose.jhp) counts true labels modulo two.
The root of `exampleTree` has two children, labeled `true` and `false`.
Only the second has a child of its own, labeled `bit`.

```diagram tree
true
  true
  false
    bit
```

Without arguments, `bit` is false and two labels are true. Passing `odd`
makes `bit` true, bringing the count to three. Painting all four nodes
true gives even parity either way.

Each snippet below can be checked separately as `demo.jhp` with
`jihoop check demo.jhp`.

## The default fold

```jihoop check
import "@libmath/data/list.jhp" { List, foldRight, nil }

hit Tree(A: Type) {
    node(label: A, children: List(Tree(A))): Tree(A)
}

def allGreen(t: Tree(Bool)) -> Bool {
    match t {
        node(b, _) with (answers) =>
            if b { foldRight(answers, Bool, fn x => fn y => if x { y } else { false }, true) }
            else { false }
    }
}

theorem leafColor : Path(Bool, allGreen(node(Bool, true, nil(Tree(Bool)))), true) {
    refl
}
```

Here `answers` has type `List(Bool)`. Each entry is the result of
`allGreen` on the child in that position. A leaf gets the empty list.
For a field of type `List(List(Tree(A)))`, the corresponding hypothesis
has type `List(List(Bool))`. The checker builds the traversal from the
container constructors. It can also keep indices, turning
`Vec(Tree(A), n)` into `Vec(Bool, n)`.

The default applies when the result at each mapped element is a known
small type independent of that element. A plain case split without
induction hypotheses needs no traversal.

## Starting from either type

```jihoop check
import "@libmath/data/list.jhp" { List, cons, nil }
import "@libmath/data/nat.jhp" { Nat, plusNat, suc, zero }
import "@libmath/data/rose.jhp" { Rose, rose, roseLeaf }

def forestSize[A: Type](xs: List(Rose(A))) -> Nat {
    match xs return { Rose(_) => Nat, List(_) => Nat } {
        rose(_, _) with (n) => suc(n)
        nil => zero
        cons(_, _) with (x, y) => plusNat(x, y)
    }
}

theorem sizePair(x: Bool, y: Bool) -> Path(Nat,
    forestSize(cons(Rose(Bool), roseLeaf(x), cons(Rose(Bool), roseLeaf(y), nil(Rose(Bool))))),
    suc(suc(zero))) { refl }
```

The `Rose` clause selects nested induction even though the subject is
a list. The `List` clause asks for a single total for the entire forest.
Supply one method for each list constructor. The two hypotheses of
`cons` are the size of its head and the total size of its tail.
Leaving out the `List` clause and its methods requests the default
traversal, returning the list of sizes.

## Dependent induction

[roseMap](../lib/libmath/data/rose.jhp) maps a function over a tree. Its companion
`rosesMap` starts the same induction on a list. To prove that mapping
the identity fixes every tree, state the law for both types.

```jihoop check
import "@libmath/data/list.jhp" { List, cons, nil }
import "@libmath/data/rose.jhp" { Rose, rose, roseMap, rosesMap }

theorem mapId[A: Type](t: Rose(A)) -> Path(Rose(A), roseMap(t, A, fn x => x), t) {
    match t return {
        Rose(r) => Path(Rose(A), roseMap(r, A, fn x => x), r)
        List(xs) => Path(List(Rose(A)), rosesMap(xs, A, fn x => x), xs)
    } {
        rose(x, _) with (p) => path i => rose(A, x, p(i))
        nil => refl
        cons(_, _) with (p, q) => path i => cons(Rose(A), p(i), q(i))
    }
}
```

At a node, `p` is a path from the mapped list of children back to the
original list. Applying the constructor along that path gives the
result. The two paths at `cons` recover the head and the tail together.

## Nested function calls

There is a second use of nested recursion. In the Ackermann equation
`A(m+1,n+1) = A(m,A(m+1,n))`, the result of one recursive call is
the input of another. The outer natural number induction below builds
the function for an entire row. The inner induction iterates the
previous row, starting at its value on one.

```jihoop check
import "@libmath/data/nat.jhp" { Nat, suc, zero }

def ack(m: Nat) -> Nat -> Nat {
    match m {
        zero => fn n => suc(n)
        suc(_) with (prev) => fn n => match n {
            zero => prev(suc(zero))
            suc(_) with (result) => prev(result)
        }
    }
}

theorem step(m: Nat, n: Nat) -> Path(Nat, ack(suc(m), suc(n)), ack(m, ack(suc(m), n))) {
    refl
}
```

[ackermann.jhp](../lib/libmath/data/ackermann.jhp) proves the three defining equations
and closed formulas through `A(3,n) + 3 = 2^(n+3)`. The theorem holds
for arbitrary `n`. Computing a specific unary numeral still consumes
space. The checker reduces `A(3,4)` to 125, while `A(3,5)` would exceed
its [normal form depth limit](cubical.md#scope-and-trust).

## Scope and checking

- The [checker](../compiler/cubical/nested.jhp) examines normalized
  constructor types before substituting the container's parameters.
  Each parameter carrying recursion has type `Type` and can appear as
  a whole field, or as a uniform parameter of a recursive container
  call. A field such as `A -> Bool` in `Consumer(A)` rules out
  `Consumer(Tree)`. Later fields and indices cannot depend on a mapped
  element. Parameters of the container can use outer parameters.
  Its indices can also use earlier nonrecursive constructor fields.
- Containers are separate, single-family, point-only inductive types
  with ordinary recursion. They can be indexed, have more than one
  mapped parameter and be nested repeatedly. Each distinct container
  application gets its own induction methods, up to 128 per group.
  A custom return clause identifies a container by name, so it requires
  a unique application of that container in the group.
- The outer type may be mutual or higher inductive. Its recursive
  occurrences use the group's original parameters. A generating face
  can build a nested argument from its container constructors and
  recursive inputs. [tests/rose.jhp](../tests/rose.jhp) checks an example
  where one endpoint adds a child to a list. It also exercises
  transport, indexed children and two different mutual result types.
- This is structural recursion on constructor fields. Recursive calls
  to a `def` by name and nonuniform recursion such as `T(List(A))`
  inside `T(A)` remain outside the fragment.

[CheckRose.agda](../tests/CheckRose.agda) transcribes the identity and
composition proofs and the example with a path constructor.
[CheckAckermann.agda](../tests/CheckAckermann.agda) checks all three
equations and the first three nonzero rows. Run both with
[`./dev test --agda`](bootstrap.md#independent-mathematical-checks).
These independent checks leave the implementation of the jihoop
checker in the trusted base.
