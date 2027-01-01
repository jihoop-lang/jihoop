# Writing proofs with tactics

[한국어](tactics.ko.md) · [Language guide](language.md) · [Induction](induction.md) · [Ring proofs](ring.md)

A tactic builds an expression for the current goal. The checker verifies the
expression, including every argument, path boundary and termination condition.
An unfinished proof prevents compilation.

Start with the [digital line example](../examples/tactics.jhl). It models a
pin with three possible levels and proves that decoding an encoded signal
recovers the input for either polarity. The first command checks and
counts the proofs. The second runs the program and prints the three
transitions below.

```sh
out/jihoop prove examples/tactics.jhl
out/jihoop run examples/tactics.jhl
```

```text
Low -> High -> Low
High -> Low -> High
Floating -> Floating -> Floating
```

## Work from the goal

`Path(A, x, y)` asks for a path from `x` to `y` in `A`. If an endpoint
determines the type, `Path(x, y)` suffices. In the following proof, `symm`
reverses the goal and `assumption` finds a local term of the required type.

```jhl
theorem reverse[A: Type](x: A, y: A, p: Path(A, x, y)): Path(A, y, x) by {
    symm
    assumption
}
```

Replace `assumption` with `?` to inspect the local bindings and focused goal.
Here the goal is `⊢ Path(A, x, y)`. A question mark is always an error
unless `refine` fills it with a supplied proof.

Separate steps with a newline or `;`. For a single step, `by simp`,
`by aesop`, `by assumption`, `by rfl`, `by constructor` and `by decide` are
available. A declaration or binding named `simp`, `aesop`, `assumption`,
`rfl` or `constructor` keeps its meaning outside the braces. Use
`by { simp }` to request the tactic explicitly.

## Focus one argument at a time

A block `{ ... }` supplies one argument. Each block has its own scope.
If only one proof remains, continue in the surrounding block.

```jhl
theorem joinPaths[A: Type](x: A, y: A, z: A, p: Path(A, x, y), q: Path(A, z, y)):
    Path(A, x, z) by {
    trans y
    { exact p }
    { symm; exact q }
}

theorem repeatValue[A: Type](): A -> Sigma(y: A, Path(A, y, y)) by {
    intro x
    refine (?, ?)
    { exact x }
    { rfl }
}
```

The second field of the pair is checked after the first field is substituted.
The same rule lets a proof block construct executable data. In the example,
`fst(checkedRead(true, High))` computes `High`.

| Step | Effect |
| --- | --- |
| `intro x y` | Introduce arguments of a function goal. |
| `have h = e` | Check a local definition and infer its type. |
| `have h : T by { ... }` | Check a local proof against `T`. The spellings `= e` and `:= e` also work. |
| `change T` | Require `T` to be definitionally equal to the current goal before continuing. |
| `exact e` | Check `e` against the goal. |
| `assumption` | Use a local term whose type converts to the goal. |
| `apply f(x) { ... } { ... }` | Append two arguments to `f(x)`. Jihoop still infers [implicit arguments](implicit.md). |
| `refine e` | Fill the `?` positions in `e` from left to right, including under binders. |
| `exists x` | Supply the first field of a `Sigma` and prove the second. |
| `constructor` | Supply fields of a `Sigma`, record or ordinary single-constructor data type in order. |
| `cases b { ... } { ... }` | Prove the `true` branch first, then the `false` branch. `cases b` followed by a single script uses it in both. |
| `induction t` | Check the following script in each supported constructor branch with its induction hypotheses. |

A type written after `have` or `change` may use `x == y` for `Path(x, y)`.
In an ordinary value expression, `==` continues to compute Boolean equality.

## Work with paths

| Step | Effect |
| --- | --- |
| `refl` or `rfl` | Close a fixed path whose endpoints are definitionally equal. |
| `symm` | Reverse a `Path` or a dependent `PathP`, including its family. |
| `trans y { ... } { ... }` | Prove a fixed path in two steps through `y`. The checker validates the resulting `hcomp` box. |
| `funext x` | Reduce a path between functions to equality at `x`. Dependent functions are supported. |
| `rw [p, <- q]` | Rewrite along `p`, then backwards along `q`. Each step builds a transport and requires a matching occurrence. A final `rw` tries `refl`. |
| `decide` | Try reflexivity and up to eight Boolean splits per branch. A concrete failure reports a counterexample. |
| `ring R` | Use the ring proof library in scope for `R`. The resulting proof is checked. |

## Supply your own lemmas

`simp` starts with conversion, follows local paths in either direction
and can combine them under a shared function or constructor. Add proofs
or generic lemmas with `simp [p, law]`. Use `simp only [law]` to exclude
other local path rules. Every explicit hint is checked, including unused
ones. A generic lemma must return a fixed `Path` and its remaining
parameters must be inferable from the endpoints. Supply other arguments
explicitly, as in `simp only [law(x, evidence)]`.

```jhl
theorem cancelTwice[A: Type](f: A -> A, g: A -> A,
                              law: Pi(t: A, Path(A, f(g(t)), t)), x: A):
    Path(A, f(g(f(g(x)))), x) by {
    simp only [law]
}
```

`aesop` searches for a proof using local terms and optional hints. It can
introduce functions, specialize dependent implications, use projections,
construct pairs and single constructors, eliminate empty data, simplify
paths and transport an existing fact once. `aesop only [f, g]` starts
with just the listed terms. Arguments introduced during search remain
available.

```jhl
theorem compose[A: Type, B: Type, C: Type](f: A -> B, g: B -> C): A -> C by {
    aesop only [f, g]
}
```

Search is bounded and incomplete. Each hint list accepts at most 32 terms.
For each endpoint pair, `simp` tracks up to 24 visited terms and spends at
most 512 search steps. `aesop` follows up to ten goals on one branch and
shares a work budget across branches. If search stops, supply a midpoint
with `trans`, choose an argument with `apply` or isolate a fact with `have`.

Run `out/jihoop prove tests/tactics.jhl` to check
[more examples](../tests/tactics.jhl). Run `out/jihoop test tactics`
to include scripts that must fail with a specific diagnostic. The
[tactic dispatcher](../compiler/tactics.jhl) links to the implementation of each step.
