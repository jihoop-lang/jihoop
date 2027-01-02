# Scripts in Jihoop

## Run a script

Save this program as `squares.jhp`. Its last line prints `20`. A file
with statements can start directly with an import or an expression.

```jihoop run
import std.slice { sum }

let squares = [for n in 1..=5 if n % 2 == 0 => n * n]
println(sum(squares))
```

```sh
jihoop squares.jhp
jihoop -e 'println(6 * 7)'
printf 'println(42)\n' | jihoop -
```

The native compiler checks each program and runs it. Both `-e` and `-c`
accept source text. `-` reads the program from standard input. When a
program reads data from that stream, put its source in a file instead.
The [word counter](../examples/script/top.jhp) reads words, folds Unicode
case and prints the most frequent ones first. Try it
[in the playground](https://jihoop-lang.github.io/jihoop/?example=script/top#playground)
or in a source checkout.

```sh
printf 'Code Jihoop code\n' | jihoop examples/script/top.jhp 1
```

This prints `code 2`. Change `1` to `2` to see both words. The counter uses
`std.text.casefold_nfc`, so `CAFÉ` and `café` count as the same word even
when the second spelling uses a separate accent.

## Process JSON and CSV

Use [json_get](../examples/script/json_get.jhp) to extract one value as
compact JSON. Pass a [JSON Pointer](api.md#select-and-print-a-json-value)
and an optional file name. The default input is stdin. This prints
`{"name":"Mina","paid":false}`.

```sh
printf '{"orders":[{"name":"Mina","paid":false}]}\n' | jihoop examples/script/json_get.jhp /orders/0
```

Use `''` to compact the whole document. A selected `null` prints `null`.
An invalid document, missing value, malformed path or ambiguous name
produces a diagnostic on standard error and exits with status 1.

The [invoice report](../examples/script/invoices.jhp) reads a JSON array,
skips paid orders and uses [prices.jhp](../examples/script/prices.jhp)
to calculate postage. Pass a file name, use `-` for standard input or
omit the argument to try the sample. The first command prints `Pat 54`.

```sh
printf '[{"customer":"Pat","amount":49}]\n' | jihoop examples/script/invoices.jhp -
printf 'product,quantity,price\nbook,3,200\npen,2,100\n' | jihoop examples/script/sales.jhp --top 1 --json -
jihoop examples/script/sales.jhp --csv --top 1
```

The [city averages example](../examples/script/averages.jhp) takes a file,
`-` or the built-in sample in the same way. Each city has an array of
readings. It skips `null` and reports `null` for a city without a number.
Invalid readings stop the report before it writes anything to stdout.
This command prints `{"Seoul":19.75,"Jeju":null}`.

```sh
printf '{"Seoul":[18.5,null,2.1e1],"Jeju":[]}\n' | jihoop examples/script/averages.jhp -
```

The [sales report](../examples/script/sales.jhp) adds up sales by product.
It accepts multiple CSV files with `product`, `quantity` and `price` columns.
An initial UTF-8 BOM is allowed. Quote a product name containing a comma
or newline and double any quotes inside. Syntax errors include the input
name and record number, with the header counted as record 1.
`--top` limits the rows displayed. The total in text and JSON includes
every product. For input to another tool, `--csv` prints a `product,amount`
header and the selected rows in descending order of sales. Amounts are
integers. This format omits the total and cannot be combined with `--json`.
If an order amount, product total or grand total exceeds the signed
64-bit range, the script stops before printing any prices.

The [JSON Lines example](../examples/script/jsonl.jhp) reads one record per
line and sends diagnostics to standard error, so another command can read
the JSON result from standard output. It skips rows with repeated
`quantity` fields, negative quantities or a sum that would overflow,
then continues with the next line.
For a syntax error it points to the line and column of the first bad
token. The averages, invoices and test timing examples also name the
input file or `stdin`. Columns count Unicode scalars from one.

The JSON Lines and [word frequency](../examples/script/top.jhp) examples
stream input up to 16 MiB per line. JSON Lines skips longer records and
reports their line numbers. Word frequency stops on an overlong line and
keeps a count for each distinct word. Sales accepts up to 16 MiB per
CSV record, including quoted newlines. Invoices, averages and `json_get` read up to
16 MiB per file or input stream. See [the library reference](api.md) for
`std.input.next_line`, `std.csv`, `std.json` and `std.counter`.
Run `jihoop test --offline script_examples` in the
source checkout to check the example outputs.

The [test timing example](../examples/script/slowest.jhp) reads up to
16 MiB from a [test report](testing.md#save-test-results) or standard
input. It prints the test ID, elapsed nanoseconds and status for each
of the longest runs. Ties keep their execution order. Cases with no
timing are skipped. In a source checkout try

```sh
jihoop test --offline --report-json timings.json script_examples
jihoop examples/script/slowest.jhp timings.json 3
```

To inspect every field of the first recorded case, run
`jihoop examples/script/json_get.jhp /cases/0 timings.json`.

## Pass arguments to another program

Save this as `check.jhp`. Each file name stays a single argument even
when it contains spaces. `std.task.jihoop` calls the compiler that started
the script and stops if a check fails.

```text
#!/usr/bin/env jihoop
import std.arena { release }
import std.task { context, jihoop }

fn main(argc: i64, argv: **u8) {
    let ctx = context(argc, argv)
    defer release(ctx.mem)
    for path in ctx.args {
        jihoop(ctx, ["check", "--offline", path])
    }
}
```

```sh
jihoop check.jhp squares.jhp
jihoop run --offline check.jhp -- squares.jhp
```

In the first form every argument after `check.jhp` belongs to the script,
including flags and a literal `--`. Use the second form for compiler
options. On Unix the optional first line also lets you run `chmod +x
check.jhp` and then `./check.jhp squares.jhp`.

This script creates its own context, so it releases `ctx.mem` when
`main` returns. In a [build target, CI job or test](tasks.md), Jihoop
generates the caller that creates and releases the supplied context.

For another executable, `run(ctx, ["git", "status", "--short"])` sends its
output to your terminal. `output` returns a record with `code`, `stdout`
and `stderr`. `feed` also supplies the child's standard input. These
functions take an array of arguments. No shell expands the words.

## Move a Jihoop Script program

Files for the former `jihoop-script` interpreter used `.jhps`. Port their
logic to `.jhp` and check the result with `jihoop check`. Renaming a file
alone cannot convert dynamic values, an implicit `args` variable or the
old native bridge.

| Old idiom | Jihoop equivalent |
| --- | --- |
| Implicit arguments | Read `ctx.args` in `main` and arrange `defer release(ctx.mem)` as above |
| A pipeline that filters numbers | A comprehension such as the squares example |
| Word counting and case folding | `std.counter` and `std.text.casefold` |
| Native bridge call | Import the function from a `.jhp` module |
| Running external tools | `std.task` with one element per argument |

Compare the [ported examples](../examples/script/) with your program.
Use [build and CI jobs](tasks.md) for recurring commands, [tests](testing.md)
for expected results and [project declarations](project.md) for dependencies.
