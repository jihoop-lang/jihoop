# Nested recursion

A recursive field can store children inside another inductive type. The result of induction then has the same container shape.

## The default fold

```jihoop check
hit List(A: Type) {
    nil: List(A)
    cons(x: A, xs: List(A)): List(A)
}

def foldRight[A: Type](xs: List(A), B: Type, op: A -> B -> B, start: B) -> B {
    match xs { nil => start, cons(x, _) with (rest) => op(x, rest) }
}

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
type independent of that element and in the universe of the mapped parameter. A plain case split without
induction hypotheses needs no traversal.

## Prove a round trip for every tree

In [the tree example](../examples/nested_induction.jhp), `flip` changes
every Boolean label. To prove that flipping twice returns the original
tree, give a result family for the tree and another for the list of
children. At `cons` the two induction hypotheses are a path of trees
and a path of forests.

The last two proofs, `flipAlong` and `forestAlong`, rewrite the input
of a traversal. For `p: Path(List(Tree), xs, ys)` the goal
`Path(List(Tree), flipForest(xs), flipForest(ys))` follows by
`rw <- p; refl`. The checker reconstructs the list methods and the
tree methods separately. Even for `List(List(Tree))` it remembers
which list the traversal starts from.

Check all five proofs and their expected types with these commands.

```sh
out/jihoop check --cubical-proof out/tree.jcube examples/nested_induction.jhp
out/jihoop check --cubical-goals out/tree.jgoals examples/nested_induction.jhp
out/jproof out/tree.jcube out/tree.jgoals
```

The [standalone checker](../proof/cubical/nested.jhp) recovers the
recursive fields from the generic declarations. It distinguishes two
occurrences of the same container even when specialization makes their
arguments equal. It also follows container constructors on the faces of
a higher inductive type. [Try changing the tree proof](https://jihoop-lang.github.io/jihoop/?example=nested_induction#playground)
by exchanging `head(i)` and `tail(i)`.

## Choose a forest by a branch

A node can supply a whole list of children at each key. In the `node`
method below, `go` has type `Bool -> Forest(Rose)`. Its value at `b` is
the image of the original forest at `b`. The same simultaneous fold
also starts from a forest.

```jihoop check
hit Forest(A: Type) {
    empty: Forest(A)
    add(x: A, xs: Forest(A)): Forest(A)
}
hit Rose {
    leaf(b: Bool): Rose
    node(kids: Bool -> Forest(Rose)): Rose
}

def toggle(t: Rose) -> Rose {
    match t {
        leaf(b) => leaf(!b)
        node(_) with (go) => node(go)
    }
}
def toggleList(xs: Forest(Rose)) -> Forest(Rose) {
    match xs return { Rose(_) => Rose } {
        leaf(b) => leaf(!b)
        node(_) with (go) => node(go)
    }
}
```

In the [round trip](../tests/nested_branches.jhp), the hypothesis becomes
a function returning a path, so `go(b, i)` recovers the forest for branch
`b` at dimension `i`. A branch argument may also pick a container index,
as in `(b: Bool) -> Slot(Tr, b)`. The container parameters must stay fixed.

The [container can itself branch](../tests/mixed_branches.jhp). In
`Bin(A)`, fields of types `Bool -> A` and `Bool -> Bin(A)` are mapped
pointwise. The first gives an element hypothesis at each key and the
second gives a container hypothesis. Generating faces can use both.

## Store the branches in a list

In [a list of branch functions](../examples/branch_lists.jhp), a node
has type `List(Bool -> Tree(A))` for its children. The default fold maps
the list and then the two branches of each element. The theorem `unfold`
computes this action on a nonempty list at any universe level.

The proof of `identity` has two hypotheses in the `cons` method.
For each Boolean `b`, `point(b)` proves the identity law on that
subtree. The second hypothesis `rest` is a path for the whole tail.
At dimension `i` the new head is `fn b => point(b, i)` and the new
tail is `rest(i)`. [Choose the opposite branch](https://jihoop-lang.github.io/jihoop/?example=branch_lists#playground)
to see the mismatch on the first face.

The inputs of a stored function may depend on earlier inputs.
In [the indexed example](../tests/stored_indices.jhp), `hold` stores
`(b: Bool) -> Key(b) -> Branch(b)` and the hypothesis at `b` takes
a key of type `Key(b)`. Each input type must be independent of the
recursive families. `List(Tree -> Tree)` fails this check. A function
can also [return another container](../tests/stored_depth.jhp) and
[occur in a higher boundary](../tests/stored_faces.jhp).

## Nested function calls

There is a second use of nested recursion. In the Ackermann equation
`A(m+1,n+1) = A(m,A(m+1,n))`, the result of one recursive call is
the input of another. The outer natural number induction below builds
the function for an entire row. The inner induction iterates the
previous row, starting at its value on one.

```jihoop check
hit Nat { zero: Nat, suc(n: Nat): Nat }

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

## Scope and checking

- The [checker](../compiler/cubical/nested.jhp) examines normalized
  constructor types before substituting the container's parameters.
  Each parameter carrying recursion has type `Type.{u}` at some level `u` and can appear as
  a whole field, as the result of a [branch function](w-types.md), or as a
  uniform parameter of a recursive container call. All branch domains must
  be independent of the mapped parameters and fields. A field such as `A -> Bool` in `Consumer(A)` rules out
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
  recursive inputs. [tests/rose.jhp](https://github.com/jihoop-lang/libmath/blob/main/tests/rose.jhp) checks an example
  where one endpoint adds a child to a list. It also exercises
  transport, indexed children and two different mutual result types.
- This is structural recursion on constructor fields. Recursive calls
  to a `def` by name and nonuniform recursion such as `T(List(A))`
  inside `T(A)` remain outside the fragment.

See [rose trees in libmath](https://jihoop-lang.github.io/libmath/docs/nested/) for custom return clauses and dependent induction.
