# Your first program and proof

A traffic light should return to its starting color after three changes.
We'll run one transition, check that rule for every starting color, then
use the checked function in a program.

On the web, edit a block and choose **Run** or **Check**. The compiler
runs in your browser. Use Ctrl+Enter or Cmd+Enter to try a change and the
reset button to restore the example. Each block is a complete file.

## Change the light

What comes after red? Run this program, then change `tick(Red)` to
`tick(Amber)` on the last line.

```jihoop run
import "@std/io.jhp" { println }

type Light = Red | Green | Amber

def tick(x: Light) -> Light {
    match x { Red => Green, Green => Amber, Amber => Red }
}

fn name(x: Light) -> *u8 {
    match x { Red => "red", Green => "green", Amber => "amber" }
}

fn main() { println(name(tick(Red))) }
```

The original prints `green`. The edit prints `red`. The type `Light`
lists every possible value. Both matches cover all three cases. The
`fn` declarations handle output. We wrote `tick` with `def` so it can
also be evaluated while checking a proof.

## Check every starting color

Starting at `Red`, three calls to `tick` complete one cycle.

This trace covers one starting color. We want the following rule for
every light $x$.

$$
\forall x : \mathrm{Light},\qquad
\operatorname{tick}^{3}(x) = x
$$

In jihoop, `Path(Light, a, b)` expresses an equality between two lights.
The first expression below applies `tick` three times. The second is
the original light.

```jihoop check
type Light = Red | Green | Amber

def tick(x: Light) -> Light {
    match x { Red => Green, Green => Amber, Amber => Red }
}

theorem threeTicks : (x: Light) ->
    Path(Light, tick(tick(tick(x))), x) by {
    intro x
    cases x
    refl
}
```

Choose **Check**. There is no `main` here. The compiler checks the
theorem without running a program.

- `intro x` gives a name to the starting color.
- `cases x` checks the remaining steps for red, green and amber.
- `refl` succeeds when the two ends compute to the same value.

Try changing `Amber => Red` to `Amber => Green`. Starting at red now
gives red, green, amber, green. The compiler rejects the proof. Reset
the code and try removing just `refl` to see an unfinished goal.

## Run the checked transition

For a small finite domain, `decide` can check all the cases. This time
the program and the theorem use the very same `tick`.

```jihoop run
import "@std/io.jhp" { print, println }

type Light = Red | Green | Amber

def tick(x: Light) -> Light {
    match x { Red => Green, Green => Amber, Amber => Red }
}

theorem threeTicks : (x: Light) ->
    Path(Light, tick(tick(tick(x))), x) by { decide }

fn name(x: Light) -> *u8 {
    match x { Red => "red", Green => "green", Amber => "amber" }
}

fn main() {
    var x = Red
    print(name(x))
    var n = 0
    while n < 3 {
        x = tick(x)
        print(" -> ")
        print(name(x))
        n += 1
    }
    println("")
}
```

You'll see `red -> green -> amber -> red`. Change the initial value of
`x` and compare the first and last colors. If you change the loop bound
to two, the program still compiles. The theorem is about three calls to
`tick`. It makes no claim about how many calls the loop performs.

## Work locally

[Install jihoop on Linux](https://jihoop-lang.github.io/jihoop/#install) or
get a [macOS or Windows build](targets.md#macos-and-windows).
Save the final block as `light.jhp` in an empty directory.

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

## Where to go next

- Read the [language guide](language.md) for functions, patterns and memory.
- Try [proof tactics](tactics.md) to work with goals one step at a time.
- Explore [paths between types](cubical.md) to see how a proof can carry a computation.
- Open the [traffic light example](../examples/tactics.jhp) to check the
  three transitions with `decide`.
