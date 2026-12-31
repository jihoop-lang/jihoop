# Your first program and proof

What will this line print? On the web, choose **Run** or press Ctrl+Enter
or Cmd+Enter. The compiler runs in your browser.

```jihoop run
println(6 * 7)
```

Once you see `42`, change `*` to `+` and try again. `println` evaluates
the expression in parentheses and prints the answer on its own line.
Each example is independent. Reset restores the original code.

## Change the light

What comes after red? Run the example, then change `tick(Red)` to
`tick(Amber)` on the last line.

```jihoop run
type Light = Red | Green | Amber

def tick(x) = match x {
    Red => Green,
    Green => Amber,
    Amber => Red
}

println(tick(Red))
```

The original prints `Green`. The edit prints `Red`.

- `type Light` lists the three possible colors.
- `tick` takes one color and returns the next. In `match`, find the input
  on the left and follow the arrow to the result.
- The colors tell Jihoop that `x` is a `Light`. You can also write
  `def tick(x: Light)` to name the input type yourself.
- We used `def` so the checker can also evaluate `tick` inside proofs.

## Check every starting color

From red we pass through green and amber, then return to red.
Does this work for every starting color $x$?

$$
\forall x : \mathrm{Light},\qquad
\operatorname{tick}^{3}(x) = x
$$

In a theorem, `a == b` states that the two values are equal. The left side applies
`tick` three times. The right side is the starting color. Choose **Check**.
Here `by decide` checks all three possible starting colors. The kernel
sees the same claim as `Path(a, b)`, the general form you can use in
[other proofs](cubical.md).

```jihoop check
type Light = Red | Green | Amber

def tick(x) = match x {
    Red => Green,
    Green => Amber,
    Amber => Red
}

theorem threeTicks(x) -> tick(tick(tick(x))) == x by decide
```

Two experiments show what the checker does.

1. Change `Amber => Red` to `Amber => Green`. The checker gives a
   counterexample, `x : Light = Amber`. From amber you end up at green
   after three changes. Look for `left = Green, right = Amber`.
2. Reset and replace `by decide` with `by ?`. The question mark shows
   the goal you still need to prove. Try the suggested `decide` to finish.

## Run the checked transition

Now check the theorem and run `tick` in the same file. `var` names a
value you can change. The range `0..3` contains 0, 1 and 2, so the two
lines inside `for` run three times.

```jihoop run
type Light = Red | Green | Amber

def tick(x) = match x {
    Red => Green,
    Green => Amber,
    Amber => Red
}

theorem threeTicks(x) -> tick(tick(tick(x))) == x by decide

var light = Red
print(light)
for i in 0..3 {
    light = tick(light)
    print(" ->", light)
}
println()
```

You'll see `Red -> Green -> Amber -> Red`. Try `var light = Green`.
The first and last colors still match. Now shorten `0..3` to `0..2`.
The colors differ and the proof still passes. The theorem guarantees
the result of three calls to `tick`. The loop controls how many calls
you actually make.

## Work locally

For this source version, [build on Linux](bootstrap.md) and try
`out/jihoop learn` for interactive practice. The commands below assume
`jihoop` is on `PATH`. Use `out/jihoop` in a checkout.
Save [the last example](../examples/learn/light.jhp) as `light.jhp`
in an empty directory.

```sh
jihoop check light.jhp
jihoop run light.jhp
jihoop build light.jhp -o light
./light
```

The first command checks the source. The next compiles and runs it.
The last two build and run a native executable on Linux or macOS.
On Windows, use `jihoop build light.jhp -o light.exe` and `.\light.exe`
in PowerShell. You can read this
lesson offline with `jihoop doc start`.

For a second project, try `jihoop init --checked hello`, then
`jihoop -C hello ci --offline`. Read `hello/src/main.jihoop` to see the
console effect in the type of `main`. The [checked guide](checked.md)
shows how to give each action just the effects it needs.

## Where to go next

To share the [playground in English](https://jihoop-lang.github.io/jihoop/?lang=en#playground),
put `?lang=en` before the anchor. Use `?lang=ko` for Korean. These links
override your saved language for one visit. Otherwise the page uses your
saved choice, then your browser language.

- [Add your own numbers](https://jihoop-lang.github.io/jihoop/?example=learn/total#playground).
  Enter `12`, `14` and `16` on separate lines, run the program and check
  the total. What changes when you insert a blank line before `16`?
- Read the [language guide](language.md) for functions, patterns and memory.
- Try [proof tactics](tactics.md) to work with goals one step at a time.
- Explore [paths between types](cubical.md) to see how a proof can carry a computation.
- Open the [traffic light example](../examples/tactics.jhp) to check the
  three transitions with `decide`.
