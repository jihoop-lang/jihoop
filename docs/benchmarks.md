# Compiler, verification and runtime benchmarks

## Editor requests, dispatch and safety checks

### Looking up public library names

`jihoop doc` reads declarations and sorts the public names once.
It can show a signature while another function body is unfinished.
`jihoop check` still checks the code.

The [benchmark](../bench/library_docs.jhp) times a new process for each
query against the same `lib/` and `docs/`. It checks every response against
the first, discards one warmup pair and alternates execution order.
The [21 pairs](../bench/results/checked-programs/library-docs-c66d8866.json) below
show median elapsed milliseconds and how often `c66d8866` was faster.
`get` lists possible modules for an ambiguous name.

| Argument to `doc` | `f9f0e04f` (ms) | `c66d8866` (ms) | Faster pairs |
| --- | ---: | ---: | ---: |
| `std.number.checked_div` | 162.621 | 37.733 | 21/21 |
| `std.slice` | 249.559 | 46.168 | 21/21 |
| `get` | 130.989 | 31.043 | 20/21 |
| `std` | 145.714 | 33.015 | 21/21 |

Both stage 1 compilers ran on CPU 2 of an AMD EPYC 9V74 on x86-64 Linux
on January 2, 2027. Run from `c66d8866` and adjust the CPU number if needed.

```sh
for rev in f9f0e04f c66d8866; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
old=out/perf/f9f0e04f/out/jihoop
new=out/perf/c66d8866/out/jihoop
"$new" build --offline -O3 bench/library_docs.jhp -o out/doc-times
out/doc-times "$old" --current "$new" --cpu 2 --repeats 21 --json out/doc-times.json
```

### Completing names through module aliases

The [completion benchmark](../bench/completion.jhp) starts an LSP server,
opens a CRLF file and asks for 256 completions of Korean identifiers.
The aliases refer to two modules with 256 exports each. The benchmark
checks the label, kind and UTF-16 replacement range of each reply after
timing the session. A private name shares the first prefix.

Two separate runs compare `4bea2967` with the [original compiler](../bench/results/checked-programs/completion-b0059652-4bea2967.json)
and with the [version immediately before cursor reuse](../bench/results/checked-programs/completion-4aa74e7f-4bea2967.json).
Each arrow shows the median session time in milliseconds before and after
the change. Wins count pairs where `4bea2967` finished sooner.

| Aliases | From `b0059652` | Wins | From `4aa74e7f` | Wins |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 26.033 → 15.962 | 21/21 | 28.964 → 18.507 | 19/21 |
| 8 | 43.975 → 21.340 | 21/21 | 24.213 → 17.201 | 20/21 |
| 128 | 218.821 → 20.928 | 21/21 | 34.766 → 23.571 | 21/21 |

[Sharing the list of public names](../bench/results/checked-programs/completion-d3a3e4ef.json)
helps most when many aliases refer to the same module. Reusing line starts
helps even with a single alias. The server saves at most one cursor state
per KiB and drops the states when the document text changes. These runs
keep the file open and unchanged for all 256 requests.

On 2 January 2027 both stage 1 compilers ran on CPU 2 of an AMD EPYC 9V74
on x86-64 Linux. Each comparison alternated order for 21 pairs after one
warmup pair. To repeat it from `4bea2967`, use an available CPU number.

```sh
for rev in b0059652 4aa74e7f 4bea2967; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
tested=out/perf/4bea2967/out/jihoop
"$tested" build --offline bench/completion.jhp -o out/completion
for prev in b0059652 4aa74e7f; do
  out/completion "out/perf/$prev/out/jihoop" --current "$tested" \
    --cpu 2 --repeats 21 --json "out/completion-$prev-4bea2967.json"
done
```

### Rechecking unchanged modules

The [recheck benchmark](../bench/rechecks.jhp) starts a new process for
each session. It times one initial check and 16 unchanged rechecks over
standard input, including startup and exit. It verifies the number of
modules checked and reused in every response.

The tables show median elapsed milliseconds and the number of pairs in
which the newer compiler finished sooner. Both runs compare `47fefc52`
with `eede8361`, which compares source bytes in groups and indexes large
sets of imports by path and file identity.

| Session | [First run](../bench/results/checked-programs/rechecks-eede8361-21.json) | Faster pairs | [Second run](../bench/results/checked-programs/rechecks-eede8361-51.json) | Faster pairs |
| --- | ---: | ---: | ---: | ---: |
| Two small modules | 1.338 → 1.528 | 6/21 | 1.422 → 1.424 | 24/51 |
| Same, with 2 MiB of comment text | 132.087 → 51.477 | 20/21 | 143.431 → 53.275 | 50/51 |
| Entry importing 300 files | 196.820 → 64.974 | 20/21 | 224.506 → 63.813 | 51/51 |

Small sessions were slower in the first run and nearly tied in the second.
Both larger inputs improved in both runs. An edit can change how many
modules are reusable, so these timings only apply to unchanged files.

### Checking the compiler source

The [single-check benchmark](../bench/names.jhp) starts a fresh
`check --offline` process for each sample. Both compilers read the same
`compiler/main.jhp` and standard library from `b0059652`.

| Compared with `b0059652` | Median time (ms) | Faster pairs |
| --- | ---: | ---: |
| [`c66d8866`](../bench/results/checked-programs/compiler-c66d8866.json) | 3418.469 → 3056.670 | 13/21 |
| [`a121b127`](../bench/results/checked-programs/compiler-a121b127.json) | 3584.823 → 3629.561 | 13/31 |

The median for `a121b127` was 1.2% higher than its baseline.
The baseline varied between runs. Compare timings within each row.
Both benchmarks used stage 1 binaries on CPU 2 of an AMD EPYC 9V74 on
x86-64 Linux on January 2, 2027. They discarded one warmup pair and
alternated execution order. Run from `a121b127` with an available CPU.

```sh
for rev in b0059652 47fefc52 eede8361 c66d8866 a121b127; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
current=out/perf/eede8361/out/jihoop
"$current" build --offline -O3 bench/rechecks.jhp -o out/recheck-bench
for n in 21 51; do
  out/recheck-bench out/perf/47fefc52/out/jihoop --current "$current" \
    --cpu 2 --repeats "$n" --json "out/rechecks-$n.json"
done
base=out/perf/b0059652
for rev in c66d8866 a121b127; do
  n=21
  if [ "$rev" = a121b127 ]; then n=31; fi
  out/perf/$rev/out/jihoop build --offline -O3 bench/names.jhp -o out/checks
  JIHOOP_LIB="$PWD/$base/lib" out/checks "$base/out/jihoop" \
    --current "out/perf/$rev/out/jihoop" --cpu 2 --repeats "$n" \
    --source "$base/compiler/main.jhp" --json "out/checks-$rev.json"
done
```

### Compiler and editor at `4030b9d1`

On 2 January 2027 we compared two stage 1 compilers on x86-64 Linux,
pinned to CPU 2 of an AMD EPYC 9V74. We discarded one warmup pair,
then alternated which version went first. The table shows the median
of each column and how often `4030b9d1` finished sooner within a pair.

The [compiler check](../bench/results/checked-programs/compiler-4030b9d1.json)
times the entire `check --offline` process over the same `f7860135`
source tree and standard library. The [editor runs](../bench/results/checked-programs/editor-4030b9d1.json)
include server startup, opening a file, processing the requests and
reading the replies. Each navigation case checks 1,024 replies.

| Input | Pairs | `f7860135` (ms) | `4030b9d1` (ms) | Faster pairs |
| --- | ---: | ---: | ---: | ---: |
| Compiler source | 11 | 5,700.190 | 2,611.031 | 11/11 |
| One edit | 7 | 25.022 | 25.080 | 5/7 |
| 257 edits in one batch | 7 | 44.345 | 25.198 | 7/7 |
| 2,049 edits in one batch | 7 | 1,287.587 | 53.710 | 7/7 |
| 12,001 edits in one batch | 7 | 33,379.716 | 152.705 | 7/7 |
| Go to definition, 64 uses | 7 | 27.440 | 26.210 | 4/7 |
| Go to definition, 65,536 uses | 7 | 693.150 | 288.157 | 7/7 |
| Go to definition, 8,192 uses on one line | 7 | 813.756 | 76.067 | 7/7 |

A single edit took about 25 ms with either build. The 12,001-edit
case renames one Korean identifier throughout a file with CRLF line
endings, in a single request. The size of the batch matters.

To reproduce, run these commands from the `4030b9d1` checkout. Choose
an available CPU on your machine.

```sh
for rev in f7860135 4030b9d1; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
old=out/perf/f7860135/out/jihoop
tested=out/perf/4030b9d1/out/jihoop
"$tested" build --offline bench/editor.jhp -o out/editor-current
"$tested" build --offline bench/names.jhp -o out/check-current
out/editor-current "$old" --current "$tested" --cpu 2 --repeats 7 \
  --json out/editor-4030b9d1.json
JIHOOP_LIB="$PWD/out/perf/f7860135/lib" out/check-current "$old" --current "$tested" \
  --cpu 2 --repeats 11 --source out/perf/f7860135/compiler/main.jhp --json out/compiler-4030b9d1.json
```

### Earlier measurements

**Checking Jihoop itself** used the same `f7860135` compiler source
and standard library for both builds. The [nine-trial median](../bench/results/checked-programs/compiler-cpu2.json)
for `check --offline` fell from 6.378 s at `f7860135` to 4.243 s at
`2f5000ba`, which also includes the lifetime index. This command does
not emit a binary.

These are whole-process medians on x86-64 Linux, pinned to CPU 2 of
an AMD EPYC 9V74 on 1–2 January 2027. We discarded a warmup pair and
alternated which stage 1 build went first. The links give every sample.
Each row measures one workload. In particular, the editor rows include
starting the server, checking the file, exchanging messages and reading
the replies.

| Input | Trials | `f7860135` (ms) | `627c50a0` (ms) |
| --- | ---: | ---: | ---: |
| [One batch of 257 edits](../bench/results/checked-programs/editor-cpu2.json) | 7 | 48.805 | 30.466 |
| [One batch of 12,001 edits](../bench/results/checked-programs/editor-cpu2.json) | 7 | 37,699.153 | 212.493 |
| [Go to definition, 64 uses](../bench/results/checked-programs/editor-cpu2.json) | 7 | 35.142 | 41.688 |
| [Go to definition, 65,536 uses](../bench/results/checked-programs/editor-cpu2.json) | 7 | 765.809 | 385.254 |
| [Go to definition, 8,192 uses on one line](../bench/results/checked-programs/editor-cpu2.json) | 7 | 993.977 | 80.508 |
| [Dense `match`, 16 keys](../bench/results/checked-programs/match-cpu2.json) | 9 | 7.531 | 3.040 |
| [Dense `match`, 1,024 keys](../bench/results/checked-programs/match-cpu2.json) | 9 | 537.302 | 3.597 |
| [Check 700 branch joins](../bench/results/checked-programs/range-cpu2.json) | 9 | 102.299 | 14.975 |

The [editor benchmark](../bench/editor.jhp) applies a rename to a file
with Korean names and CRLF line endings. The navigation runs check
1,024 replies each. The smallest navigation case got slower.
The [dispatch benchmark](../bench/match.jhp) runs 1,048,576 queries,
including misses, and checks the sum. With 1,024 keys the `-O3` executable
shrank from 20,838 to 1,844 bytes. Compilation time is excluded.

A separate [nine-trial check](../bench/results/checked-programs/reads-cpu2.json)
of 300 repeated length checks, indexed reads and writes took 96.956 ms
at `627c50a0` and 14.957 ms at `fba3dee2`. A write clears the remembered
length, so it need not travel to every later branch.

For [JSON lookups](../bench/json.jhp) we compared two APIs in the
same `627c50a0` build. Both read 8,192 records in shuffled order. On
one large array, repeated `json.at` took 131.510 ms. Collecting an index
once with `json.collect` and using it took 0.900 ms. With 1,024 arrays of
eight records, repeated lookup won, 0.212 ms to 0.264 ms. These
[seven-trial medians](../bench/results/checked-programs/json-cpu2.txt)
include index allocation and exclude decoding.

### Follow-up with generic type and editor changes

We repeated the comparison against `f7860135` on the same CPU.
The [schema generator](../bench/specializations.jhp) creates 4,096
distinct column types and requests each specialization twice. Both
compiled programs printed `16781312`. Only checking was timed.

| Input | Trials | `f7860135` (ms) | `5ea31054` (ms) |
| --- | ---: | ---: | ---: |
| [Compiler source at `f7860135`](../bench/results/checked-programs/compiler-5ea31054.json) | 9 | 6,124.948 | 3,952.850 |
| [4,096 column types](../bench/results/checked-programs/schema-5ea31054.json) | 9 | 1,433.335 | 354.051 |
| [One batch of 12,001 edits](../bench/results/checked-programs/editor-5ea31054.json) | 7 | 36,280.087 | 175.947 |
| [Go to definition, 64 uses](../bench/results/checked-programs/editor-5ea31054.json) | 7 | 29.758 | 32.116 |
| [Go to definition, 65,536 uses](../bench/results/checked-programs/editor-5ea31054.json) | 7 | 671.787 | 328.575 |
| [Go to definition, 8,192 uses on one line](../bench/results/checked-programs/editor-5ea31054.json) | 7 | 902.664 | 92.984 |

Each navigation row sends 1,024 requests. The smallest file still took
longer in this run. Compare values within a row since the baseline
moved between runs.

To reproduce, use the benchmark sources at `5ea31054` and select a CPU
available to your process. Add `--quick` to the editor command to skip
the largest files.

```sh
for rev in f7860135 627c50a0 fba3dee2 2f5000ba 5ea31054; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
old=out/perf/f7860135/out/jihoop
mid=out/perf/627c50a0/out/jihoop
new=out/perf/fba3dee2/out/jihoop
indexed=out/perf/2f5000ba/out/jihoop
"$indexed" build --offline bench/names.jhp -o out/bench-check
JIHOOP_LIB="$PWD/out/perf/f7860135/lib" out/bench-check "$old" --current "$indexed" \
  --cpu 2 --repeats 9 --source out/perf/f7860135/compiler/main.jhp --json out/compiler.json
"$mid" bench/editor.jhp -- "$old" --current "$mid" --cpu 2 --repeats 7 --json out/editor.json
"$mid" bench/match.jhp -- "$old" --current "$mid" --cpu 2 --repeats 9 --json out/match.json
"$new" run --offline bench/range_joins.jhp -- 700 >out/range-700.jhp
"$new" run --offline bench/range_joins.jhp -- --reads 300 >out/reads-300.jhp
"$mid" bench/names.jhp -- "$old" --current "$mid" --cpu 2 --repeats 9 \
  --source out/range-700.jhp --json out/range.json
"$new" bench/names.jhp -- "$mid" --current "$new" --cpu 2 --repeats 9 \
  --source out/reads-300.jhp --json out/reads.json
"$mid" build --offline -O3 bench/json.jhp -o out/bench-json
taskset -c 2 out/bench-json

late=out/perf/5ea31054/out/jihoop
"$late" build --offline bench/names.jhp -o out/bench-check-column
"$late" run --offline bench/specializations.jhp >out/perf/specializations4096.jhp
JIHOOP_LIB="$PWD/out/perf/f7860135/lib" out/bench-check-column "$old" --current "$late" \
  --cpu 2 --repeats 9 --source out/perf/f7860135/compiler/main.jhp --json out/compiler-late.json
out/bench-check-column "$old" --current "$late" --cpu 2 --repeats 9 \
  --source out/perf/specializations4096.jhp --json out/schema-late.json
"$late" bench/editor.jhp -- "$old" --current "$late" --cpu 2 --repeats 7 --json out/editor-late.json
```

### Propagating bounds through calls

On 2 January 2027 we checked the compiler and library from `f7860135`
on the same CPU. Visiting callees first lets callers use a proven result
in the same pass. A [second pass in reverse order](optimization.md#bounds-checks)
can carry a narrower argument through many helpers.

In [15 pairs](../bench/results/checked-programs/calls-992074ef.tsv)
we compared stage 1 builds immediately before and after the scheduling
change. We discarded pair zero and alternated the execution order.
Both rows show medians from `check --offline --timings`. The total
includes range analysis and excludes process startup and shutdown.

| Phase | `f405eb61` (ms) | `992074ef` (ms) | Faster pairs |
| --- | ---: | ---: | ---: |
| Range analysis | 1,677.789 | 1,129.013 | 15/15 |
| All check phases | 3,127.550 | 2,642.984 | 14/15 |

A separate [11-pair comparison](../bench/results/checked-programs/compiler-992074ef.json)
timed the entire `check --offline` process. It includes all changes from
`f7860135` to `992074ef`. Median time went from 5,849.924 ms to
2,607.332 ms for this input.

To reproduce both measurements, run these commands from `992074ef` on
Linux, changing CPU 2 if needed.

```sh
for rev in f7860135 f405eb61 992074ef; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
checked=out/perf/f7860135/compiler/main.jhp
final=out/perf/992074ef/out/jihoop
"$final" build --offline bench/names.jhp -o out/bench-check-final
(
  export JIHOOP_LIB="$PWD/out/perf/f7860135/lib"
  for pair in $(seq 0 15); do
    order="f405eb61 992074ef"
    if [ $((pair % 2)) -eq 1 ]; then order="992074ef f405eb61"; fi
    for rev in $order; do
      taskset -c 2 "out/perf/$rev/out/jihoop" check --timings --offline "$checked" \
        2>"out/$rev-$pair.log" || exit 1
    done
  done
  out/bench-check-final out/perf/f7860135/out/jihoop --current "$final" \
    --cpu 2 --repeats 11 --source "$checked" --json out/compiler-992074ef.json
)
```

## Text search and JSON processing

We built both versions of each benchmark with the same stage 1 compiler
and sources from `fd473cae`, changing only the library. On 2 January 2027
we pinned each process to CPU 4 of an AMD EPYC 9V74 on x86-64 Linux.
Each cell gives the median of 15 process results. Each process discarded
one warmup and reported the median of 11 timed batches for text or nine
for JSON. Compilation and process startup are excluded.

The [text benchmark](../bench/text.jhp) scans one input per batch in the
rows below. The [full samples](../bench/results/checked-programs/text-fd473cae.tsv)
also cover repeated short searches. Searching for 96 consecutive `z` bytes
in a log with no `z` lets the search skip 96 bytes at a time. The near-match
on repeated `a` bytes requires more comparisons.

| Operation | Bytes | `5a8c543d` (µs) | `fd473cae` (µs) |
| --- | ---: | ---: | ---: |
| Walk 512 CRLF lines | 656,384 | 449.252 | 129.735 |
| Count `서울` | 656,384 | 2,862.047 | 1,030.303 |
| Split on `::` and visit each field | 163,840 | 665.567 | 436.473 |
| Search for absent `FAIL` | 656,384 | 1,157.594 | 218.127 |
| Search for 96 consecutive `z` bytes | 656,384 | 1,407.909 | 9.955 |
| Search for a near-match | 524,288 | 1,091.174 | 983.342 |

Each arrow in the [JSON benchmark](../bench/json_codec.jhp) compares one
batch at `226b7415` with the same batch at `7c26943e`. Times include arena
resets and both passes of `json.encode`. The JSON-RPC cases exercise only
the codec. Encoding
`hover` took longer in [14 of 15 pairs](../bench/results/checked-programs/json-codec-7c26943e.tsv).
The `records` encoding median also rose, with seven slower pairs.

| Case | Bytes per document | Documents | Decode (ms) | Encode (ms) |
| --- | ---: | ---: | ---: | ---: |
| `tiny` | 9 | 49,152 | 14.375 → 12.096 | 5.361 → 5.341 |
| `hover` | 155 | 12,288 | 16.026 → 13.995 | 13.859 → 16.171 |
| `didOpen` | 73,885 | 16 | 6.844 → 5.611 | 9.333 → 7.494 |
| `depth64` | 129 | 3,072 | 8.825 → 6.302 | 6.047 → 5.974 |
| `records` | 28,166 | 48 | 14.852 → 12.208 | 10.682 → 10.817 |
| `ascii` | 65,538 | 32 | 6.195 → 3.605 | 9.117 → 7.097 |
| `unicode` | 65,534 | 24 | 9.695 → 3.337 | 21.467 → 6.590 |
| `escapes` | 65,538 | 16 | 9.577 → 8.273 | 8.735 → 6.515 |

To reproduce, start at `fd473cae` and choose an available CPU. For each
benchmark, run the two `taskset` commands once to warm up. Then run 15
pairs, starting with `after` on even-numbered pairs.

```sh
./bootstrap/stage1
git archive --prefix=out/scan/5a8c543d/ 5a8c543d lib | tar -xf -
git archive --prefix=out/scan/226b7415/ 226b7415 lib | tar -xf -
git archive --prefix=out/scan/7c26943e/ 7c26943e lib | tar -xf -
JIHOOP_LIB="$PWD/out/scan/5a8c543d/lib" out/jihoop build --offline -O3 bench/text.jhp -o out/scan/text-before
JIHOOP_LIB="$PWD/lib" out/jihoop build --offline -O3 bench/text.jhp -o out/scan/text-after
JIHOOP_LIB="$PWD/out/scan/226b7415/lib" out/jihoop build --offline -O3 bench/json_codec.jhp -o out/scan/json-before
JIHOOP_LIB="$PWD/out/scan/7c26943e/lib" out/jihoop build --offline -O3 bench/json_codec.jhp -o out/scan/json-after
taskset -c 4 out/scan/text-before
taskset -c 4 out/scan/text-after
taskset -c 4 out/scan/json-before
taskset -c 4 out/scan/json-after
```

### JSON field names

After the `hover` regression we changed the encoder to write an ordinary
field name, both quotes and the colon in one buffer reservation. We reran
[all eight cases](../bench/results/checked-programs/json-codec-d4b2a17e.tsv)
with the stage 1 compiler and benchmark from `38e0de6e` on the same CPU.
The table compares libraries within this run. The input sizes and the
15-pair procedure above are unchanged.

| Encoding | `fd473cae` (ms) | `d4b2a17e` (ms) | Faster pairs |
| --- | ---: | ---: | ---: |
| `hover` | 11.137 | 8.341 | 14/15 |
| `records` | 7.480 | 4.835 | 15/15 |
| `tiny` | 3.867 | 3.982 | 7/15 |
| `ascii` | 5.231 | 5.582 | 7/15 |

The largest gains came from objects with several fields. The one-field
object and standalone ASCII string had higher medians. In a separate
17-pair test of a string mixing Korean, emoji, escaped quotes and line
breaks, encoding took about 4–5% longer with either function order.
To repeat the table, use the JSON commands above at `38e0de6e` and
substitute `fd473cae` and `d4b2a17e` for the two library revisions.

### Scanning and encoding JSON strings

The scanner checks runs of plain ASCII eight bytes at a time. For a
top-level string that needs no escaping, the encoder copies the validated
bytes directly. The [codec benchmark](../bench/json_codec.jhp) reports
the median time for a whole batch. Each arrow compares the libraries
at `8d2ac3b5` and `05420465`, in that order.

| Case | Bytes per document | Documents | Decode (ms) | Encode (ms) |
| --- | ---: | ---: | ---: | ---: |
| `tiny` | 9 | 49,152 | 11.547 → 11.593 | 4.925 → 4.952 |
| `hover` | 155 | 12,288 | 13.804 → 12.462 | 11.509 → 9.752 |
| `didOpen` | 73,885 | 16 | 6.051 → 5.127 | 7.877 → 6.190 |
| `depth64` | 129 | 3,072 | 6.220 → 5.070 | 5.563 → 5.740 |
| `records` | 28,166 | 48 | 11.686 → 11.461 | 6.457 → 4.765 |
| `ascii` | 65,538 | 32 | 4.385 → 1.419 | 8.641 → 1.137 |
| `unicode` | 65,534 | 24 | 2.811 → 2.161 | 5.578 → 2.604 |
| `escapes` | 65,538 | 16 | 7.952 → 6.411 | 5.455 → 4.286 |

In [all 15 pairs](../bench/results/checked-programs/json-codec-05420465.tsv),
`ascii` decoded faster and both `ascii` and `unicode` encoded faster.
The `unicode` string repeats `ä서울🌒`. Encoding `records` improved in only
8 pairs. The two inputs without strings had mixed results. Both medians for
`tiny` rose about 0.5%, and encoding `depth64` took 3.2% longer.

We ran on x86-64 Linux on 2 January 2027, pinned to CPU 4 of an AMD
EPYC 9V74. To reproduce the same binaries, use the commands below.
Choose an available CPU, discard the first pair and run 15 more pairs,
starting with `after` on even-numbered pairs. Each process discards
one warmup and takes the median of nine trials per case. The table
shows the median of those 15 results for each version.

```sh
mkdir -p out
dir=$(mktemp -d out/json-codec.XXXXXXXX)
git archive 8d2ac3b5 bootstrap compiler lib proof bench/json_codec.jhp | tar -xf - -C "$dir"
(cd "$dir" && ./bootstrap/stage1 && out/jihoop build --offline -O3 bench/json_codec.jhp -o before)
git archive 05420465 lib | tar -xf - -C "$dir"
(cd "$dir" && out/jihoop build --offline -O3 bench/json_codec.jhp -o after)
taskset -c 4 "$dir/before"
taskset -c 4 "$dir/after"
```

### Repeated JSON object lookups

The [field benchmark](../bench/json_fields.jhp) reads 8,192 fields in
shuffled order and checks the weighted sum. Each object has distinct keys.
`json.field` can stop at the first match. Both `json.unique_field` and
`json.lookup` require the name to occur exactly once. For eight fields per
object, the first-match scan was fastest. With 128 or more in this run,
building one index per object and looking up all its fields took less time.

| Fields per object | Objects | `field` (ms) | `unique_field` (ms) | `index_fields` + `lookup` (ms) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 1,024 | 0.415 | 1.070 | 0.858 |
| 128 | 64 | 6.035 | 14.345 | 2.131 |
| 1,024 | 8 | 39.467 | 97.679 | 2.826 |
| 8,192 | 1 | 390.157 | 862.329 | 5.360 |

These [nine-trial medians](../bench/results/checked-programs/json-fields-cpu4.txt)
include allocating and sorting the index. They exclude decoding and preparing
the query strings. We ran on x86-64 Linux on 2 January 2027, pinned to CPU 4
of an AMD EPYC 9V74. We discarded one warmup and rotated the order of the
three methods. Use an available CPU on your machine.

```sh
out/jihoop build --offline -O3 bench/json_fields.jhp -o out/json-fields
taskset -c 4 out/json-fields
```

## Moving overlapping byte ranges

[This benchmark](../bench/move.jhp) shifts a byte range one place to
the right with `std.bytes.move_within`, as when inserting a character.
After timing each batch it checks every byte. The table compares
`36250a0a` with `4579dcce`. Each cell gives the elapsed time for all
calls in one batch, in milliseconds.

| Bytes per move | Calls | `-O0` (ms) | `-O3` (ms) |
| ---: | ---: | ---: | ---: |
| 1 | 127,101 | 1.726 → 1.055 | 0.830 → 0.578 |
| 7 | 107,547 | 2.959 → 2.873 | 1.112 → 1.070 |
| 8 | 104,858 | 2.937 → 1.697 | 1.176 → 0.827 |
| 9 | 102,301 | 3.277 → 1.803 | 1.185 → 0.787 |
| 32 | 65,537 | 5.221 → 1.381 | 1.679 → 0.629 |
| 63 | 44,151 | 5.995 → 1.784 | 2.025 → 0.628 |
| 256 | 14,564 | 7.755 → 1.150 | 2.506 → 0.355 |
| 1,024 | 3,972 | 8.503 → 0.949 | 2.571 → 0.302 |
| 65,536 | 64 | 8.057 → 1.070 | 2.594 → 0.288 |
| 1,048,576 | 4 | 7.927 → 1.043 | 2.619 → 0.286 |

The [first implementation](../bench/results/checked-programs/move-8d60f683.tsv)
added overhead for short moves. The revised code checks both offsets against
the same limit and copies one byte directly. The difference was small for
seven bytes, with 17 of 21 faster pairs at `-O3`. At the tested sizes of
32 bytes and above, the new code finished sooner in [all 21 pairs](../bench/results/checked-programs/move-4579dcce.tsv)
at both optimization levels. These results cover right shifts by one byte.

On 2 January 2027 we used CPU 2 of an AMD EPYC 9V74 on x86-64 Linux.
To repeat the comparison, build both programs from `4579dcce` as below.
Use the first run for warmup, then alternate the order of the two binaries
for 21 pairs per level. Each program reports a median of seven timed
batches after a warmup batch. The table shows the median of the 21 reports.

```sh
./bootstrap/stage1
dir=$(mktemp -d out/move.XXXXXXXX)
for rev in 36250a0a 4579dcce; do
  mkdir "$dir/$rev"
  git archive "$rev" lib | tar -xf - -C "$dir/$rev"
  for opt in -O0 -O3; do
    JIHOOP_LIB="$PWD/$dir/$rev/lib" out/jihoop build --offline "$opt" bench/move.jhp -o "$dir/$rev/move$opt"
    taskset -c 2 "$dir/$rev/move$opt"
  done
done
```

## Check time in the development compiler

Both compilers checked the same inputs with `check --offline`. The two
projects use release sources, including Jem's locked dependencies.
The last two inputs are generated programs with unusually many names
in one scope. The table gives median elapsed times for the whole process.

| Source | Trials | v0.22.1 (ms) | `0dcbf3d8` (ms) | Time ratio |
| --- | ---: | ---: | ---: | ---: |
| [Jihoop v0.22.1](../bench/results/integrated/compiler-cpu2.json) | 21 | 3,829.834 | 1,848.699 | 2.07× |
| [Jem v0.7.0](../bench/results/integrated/jem-cpu2.json) | 15 | 2,747.029 | 991.140 | 2.77× |
| [20,000 record fields](../bench/results/integrated/names-cpu2.json) | 7 | 38,065.086 | 317.987 | 119.71× |
| [20,000 local variables](../bench/results/integrated/names-cpu2.json) | 7 | 13,749.034 | 228.976 | 60.05× |

The source links in the table give every sample. The runs used the
stage 1 builds, CPU and warmup procedure in [Name lookup](#name-lookup).
To repeat the comparison, run those commands at `0dcbf3d8`. For Jem,
prepare [Jem v0.7.0](#closing-a-window-in-jem) and use the same baseline.

```sh
out/jihoop bench/names.jhp -- out/perf/v0.22.1/out/jihoop --cpu 2 --repeats 15 \
    --source ../jem-release/src/main.jhp --json out/combined-jem.json
```

The following sections isolate individual changes at different revisions.
Each ratio applies only to the two builds and input in its row.

## Name lookup

Indexing large sets of names reduced the median time for
`check --offline` on [Jihoop 0.22.1's compiler](https://github.com/jihoop-lang/jihoop/tree/v0.22.1/compiler)
from 3.35 s to 2.12 s. The [21 trials](../bench/results/name-lookup/compiler-cpu2.json)
compare stage 1 binaries built from `v0.22.1` and `298a90d2`. Both check the
same release source. Small scopes keep their linear lists. Starting at
32 names, the compiler also indexes declarations by spelling.

The [benchmark](../bench/names.jhp) also generates a record or a list of
locals and adds up every value. It runs each generated program with both
compilers and checks the sum before timing. The largest speedups here
apply to unusually wide generated code. With only 16 names the differences
are smaller than the variation between trials.

| Names | v0.22.1 (ms) | Indexed (ms) | Time ratio |
| --- | ---: | ---: | ---: |
| 16 fields | 16.220 | 15.577 | 1.04× |
| 16 locals | 16.242 | 16.571 | 0.98× |
| 1,000 fields | 93.896 | 23.108 | 4.06× |
| 1,000 locals | 46.485 | 24.698 | 1.88× |
| 5,000 fields | 2,005.535 | 65.621 | 30.56× |
| 5,000 locals | 796.881 | 58.888 | 13.53× |
| 20,000 fields | 37,412.353 | 306.592 | 122.03× |
| 20,000 locals | 13,336.900 | 225.216 | 59.22× |

These are whole-process medians from [seven trials per input](../bench/results/name-lookup/names-cpu2.json).
Both experiments discarded one warmup pair and alternated which compiler
ran first. They ran on 28 December 2026 on x86-64 Linux, pinned to CPU 2
of an AMD EPYC 9V74. The JSON files include compiler hashes and the
individual samples in nanoseconds.

To reproduce with the current checkout, use an allowed CPU number or omit
`--cpu 2`. Add `--quick` to the first benchmark for just 16 and 1,000 names.
The second command accepts any entry file both compilers can check.

```sh
./bootstrap/stage1
prev=out/perf/v0.22.1
mkdir -p "$prev"
git archive v0.22.1 bootstrap compiler lib proof | tar -xf - -C "$prev"
(cd "$prev" && ./bootstrap/stage1)
out/jihoop bench/names.jhp -- "$prev/out/jihoop" --cpu 2 --repeats 7 --json out/names.json
out/jihoop bench/names.jhp -- "$prev/out/jihoop" --cpu 2 --repeats 21 \
    --source "$prev/compiler/main.jhp" --json out/compiler.json
```

## Lifetime checks at control-flow joins

When two paths meet, the compiler checks which pointers and resources
are still live. Tracking the slots that held a value avoids scanning a
whole function's temporaries at each join. The compiler still compares
the contents of the candidate states before treating them as equal.

Both builds in this experiment already include the name index. These
are independent measurements of `check --offline` with the setup above.

| Input | Trials | `0d07c812` (ms) | `fdc7ee4c` (ms) | Time ratio |
| --- | ---: | ---: | ---: | ---: |
| [Compiler source at v0.22.1](../bench/results/lifetime-paths/compiler-cpu2.json) | 11 | 2,066.478 | 1,648.452 | 1.25× |
| [20,000 successive branches](../bench/results/lifetime-paths/branches-cpu2.json) | 7 | 56,712.054 | 387.894 | 146.21× |

The [generated function](../bench/branches.jhp) has many temporary values
and very few that survive each branch. Running the program prints
`42 165 20041` for a miss, an early match and the last match. To repeat
the experiment, keep the release source and stage 1 build from above.

```sh
indexed=out/perf/indexed
mkdir -p "$indexed"
git archive 0d07c812 bootstrap compiler lib proof | tar -xf - -C "$indexed"
(cd "$indexed" && ./bootstrap/stage1)
out/jihoop bench/branches.jhp >out/branches.jhp
out/jihoop bench/names.jhp -- "$indexed/out/jihoop" --cpu 2 --repeats 7 \
    --source out/branches.jhp --json out/branches.json
out/jihoop bench/names.jhp -- "$indexed/out/jihoop" --cpu 2 --repeats 11 \
    --source out/perf/v0.22.1/compiler/main.jhp --json out/lifetimes.json
```

## Closing a window in Jem

The [Jem 0.7.0 editor](https://github.com/jihoop-lang/jem/tree/v0.7.0)
uses a window with hundreds of pointer fields. Closing it clears a whole
record. The lifetime checker used to look for old field values by scanning
the newly written fields over and over. It now skips offsets outside the
range just written and clears old fields in one pass. Large records also
have an offset index for finding pointers in values passed by copy.

The median time to check Jem's entry file and its locked dependencies
fell from 2,424.831 ms at `fdc7ee4c` to 995.169 ms at `17e710bc` (2.44×).
The [15 trials](../bench/results/lifetime-paths/jem-cpu2.json) used the
same CPU and timing method as above. They exclude fetching packages,
generating executables and running the editor.

Use a checkout of Jem at `v0.7.0` in `../jem-release` and the stage 1
compiler from above. Add `--offline` to `fetch` if the cache is populated.

```sh
previous=out/perf/joins
mkdir -p "$previous"
git archive fdc7ee4c bootstrap compiler lib proof | tar -xf - -C "$previous"
(cd "$previous" && ./bootstrap/stage1)
out/jihoop -C ../jem-release fetch --locked
out/jihoop bench/names.jhp -- "$previous/out/jihoop" --cpu 2 --repeats 15 \
    --source ../jem-release/src/main.jhp --json out/jem.json
```

## Binary search in 0.12.0

The [workload](../bench/search.jhp) fills a slice with 65,536 even numbers
and looks up 262,144 keys, half present and half absent. Each key occurs
twice. The sum of all returned indices, including `-1` for misses, must be
4,294,770,688. We compiled the [library function](../lib/std/verified/search.jhp)
twice, removing only its verification annotations for the control.
**The two optimized executables matched byte for byte.** The
`search-replay/erasure` test also checks this on AArch64 and WASI.

On 22 December 2026 we ran the [benchmark](../bench/verification.jhp)
on x86-64 Linux, pinned to CPU 4 of an AMD Ryzen 5 7600. The table gives
whole-process medians from [24 trials](../bench/results/0.12.0/search-cpu4.json)
after two warmups. Trial order alternated. Both checks include the driver
and its imports. Export includes checking. Replay checks just the 303
linear proofs in the 32,731-byte certificate.

| Operation | Median |
| --- | ---: |
| Check the control | 3.690 ms |
| Check the verified program | 28.034 ms |
| Check and export with `--proof` | 28.962 ms |
| Replay with `jproof` | 1.007 ms |
| Run the optimized control | 12.678 ms |
| Run the optimized verified program | 12.643 ms |

The two runtime figures measure the same machine code. Their small
difference illustrates run-to-run variation. The executable retains
ordinary slice checks. Callers must still supply sorted input.

On x86-64 Linux, choose an allowed CPU or omit `--cpu` for automatic
selection. Run these commands from the repository root with `taskset`
and `sha256sum` on your path.

```sh
./bootstrap/stage1
out/jihoop build jproof
out/jihoop bench/verification.jhp -- --cpu 4 --repeats 24 --json out/search.json
```

## Comparing 0.7.0 with optimized C

On 18 December 2026 we ran 17 integer workloads on one AMD Ryzen 5 7600
under x86-64 Linux. On CPU 4 with `-O3 -march=native`, GCC took over 1.03
times as long as jihoop 0.7.0 on 14 workloads. Three controls were within 3% of
parity. The largest ratios come from doing less work when the optimizer
can prove that the result is unchanged.

[Comparing just the two jihoop builds](#effect-of-libjihoop), the sum of
the native medians grew by 0.14% on CPU 4. [Linux calls](#linux-runtime)
took less time with optimization and more with the default build.
[Compiling a fixed source tree](#compiler-performance) with `build -O3`
also took longer.

## Reading the tables

Times are median milliseconds for the complete process. Lower is faster.
The last column divides the two native times before rounding. A value
above 1 favors jihoop. We treat ratios within 3% of 1 as close. This
reporting convention makes no claim of statistical significance.

- GCC is 16.2.1. Previous is [65e0576](https://github.com/jihoop-lang/jihoop/commit/65e05764f79e12310dedc63ef0d3362e5ee3139a), the last revision before
  libjihoop. Its version string is 0.6.0. The `v0.6.0` release also produced
  byte-identical benchmark programs for both suites at both settings.
- Native means `-O3 -march=native`. The `-O3` column uses portable x86-64.
  Each compiler uses its own library and the same benchmark source.
  The [optimization notes](optimization.md) explain the transformations.

## Original kernels

Compare the [jihoop](../bench/kernels.jhp) and [C](../bench/kernels.c)
implementations or inspect the [24 rounds](../bench/results/0.7.0/kernels-cpu4.json).

| Workload | Input | GCC native | Previous native | 0.7.0 `-O3` | 0.7.0 native | GCC / 0.7.0 native |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `lcg` | 70,000,000 | 55.149 | 0.211 | 0.175 | 0.171 | 322.032× |
| `mix` | 40,000,000 | 55.142 | 0.230 | 0.176 | 0.172 | 320.368× |
| `gcd` | 1,000,000 | 32.840 | 17.326 | 17.349 | 17.493 | 1.877× |
| `fib` | 38 | 33.948 | 0.179 | 0.171 | 0.170 | 199.883× |
| `dot` | 60,000 | 25.146 | 0.327 | 0.320 | 0.322 | 78.000× |
| `bytes` | 65,536 | 145.413 | 0.357 | 0.282 | 0.281 | 516.963× |
| `stream` | 70,000,000 | 56.341 | 3.754 | 20.877 | 3.702 | 15.219× |

- `lcg` returns only a generator's final state. `mix` returns the result
  of repeated shifts, masks and XORs. The optimizer composes the updates
  algebraically. For recursive Fibonacci, `fib`, it computes each term once.
  The optimized times for these three are dominated by process startup.
- `stream` consumes all 70 million states from the same generator as
  `lcg` and XORs them together. On this CPU, the generated code advances
  32 interleaved sequences using AVX-512. This case measures throughput
  even when every state is needed.
- `gcd` sums a million greatest common divisors. Positive arguments
  permit a binary GCD algorithm.
- `dot` and `bytes` change one element per round before reducing a
  4,096-element i64 dot product or a 32 KiB byte sum. After the initial
  scan, jihoop can update the sum from the changed contribution.

## Additional measurements

The [jihoop](../bench/throughput.jhp) and [C](../bench/throughput.c)
sources include controls for repeating inputs. Both programs start
their three buffers on 64-byte boundaries. See the [individual samples
and checksums](../bench/results/0.7.0/throughput-cpu4.json).

| Workload | Input | GCC native | Previous native | 0.7.0 `-O3` | 0.7.0 native | GCC / 0.7.0 native |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `dotwin` | 60,000 | 24.797 | 3.731 | 8.303 | 3.726 | 6.655× |
| `dotonce` | 8,192 | 3.837 | 3.724 | 8.303 | 3.730 | 1.029× |
| `bytewin` | 32,768 | 73.401 | 6.625 | 9.756 | 6.353 | 11.553× |
| `above` | 32,768 | 15.384 | 13.634 | 49.233 | 14.153 | 1.087× |
| `axpy` | 50,000 | 20.381 | 0.406 | 0.401 | 0.399 | 51.070× |
| `axpyshift` | 50,000 | 20.945 | 20.718 | 49.620 | 20.743 | 1.010× |
| `fnv` | 40,000,000 | 31.862 | 0.430 | 0.419 | 0.416 | 76.669× |
| `fnvshift` | 40,000,000 | 31.929 | 31.699 | 31.677 | 31.660 | 1.008× |
| `divmod` | 15,000,000 | 55.449 | 33.175 | 32.681 | 32.663 | 1.698× |
| `search` | 1,000,000 | 52.162 | 20.001 | 19.991 | 19.954 | 2.614× |

- `dotwin` and `dotonce` run exactly the same code. The offset of each
  4,096-word dot product is `(37 * i + seed) & 8191`. The longer run can
  reuse a period. The shorter run visits each offset once. The native
  times are close between compilers on this second input.
- `bytewin` sums moving 32 KiB windows. `above` counts signed values
  above a changing threshold in an array of 8,192 words. Neither input
  completes a full period.
- `axpy` updates 4,096 words per round with `x[i] += y[i] * scale`.
  The scale depends on the current array contents. After the first
  update, disjoint vectors let jihoop combine the remaining scales
  and account for pending changes when reading the next scale.
  `axpyshift` keeps the alignment but changes the source vector on
  every round. The two compilers are close on this control.
- `fnv` hashes a repeating 64 KiB byte buffer by XOR and multiplication.
  A runtime check permits skipping equivalent periods. `fnvshift` changes
  the starting offset on each lap, preventing this reuse. Like `dotonce`,
  this control showed a small jihoop lead within the 3% margin.
- `divmod` uses both the signed quotient and remainder by 37 in a
  recurrence. `search` performs a million lower-bound searches on 16,384
  sorted words.

## Procedure

[The runner](../bench/run.jhp) builds the four binaries once, pins itself
and its children to one logical CPU, and passes the case number, input
size and seed at runtime. It checks inputs of size 0, 3 and 17, warms up
each binary on the measured input, then checks the exact signed 64-bit
output on every timed run. The C programs use unsigned arithmetic for
wrapping operations. Timing includes startup, allocation, initialization,
computation and printing. Compilation is timed separately below.

The tables use CPU 4, seed 424242 and GCC 16.2.1 (Red Hat
16.2.1-3). This host supports AVX2 and AVX-512F/BW/DQ. The order rotates
over 24 rounds, giving each variant six turns in each position. JSON
reports include build flags, SHA-256 hashes and all samples in nanoseconds.

On CPU 2 with seed 20261216, 12 rounds of the
[original kernels](../bench/results/0.7.0/kernels-cpu2.json) and
[additional measurements](../bench/results/0.7.0/throughput-cpu2.json)
put `dotonce` at 1.033×, just above the cutoff. The other 16 classifications
held. Changing both CPU and input prevents isolating the cause of this
small difference. No AArch64 or Wasm timings were collected.

## Effect of libjihoop

The [paired trials](../bench/results/0.7.0/) alternate the previous and
current binaries in AB, BA order after two warmup pairs. GCC still checks
the output before timing. Each row sums the 17 medians in milliseconds,
so longer workloads carry more weight. Change is current time divided
by previous time, minus one. Positive values mean more time.

| Flags | CPU | Seed | Trials | Previous (ms) | 0.7.0 (ms) | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `-O3 -march=native` | 4 | 424242 | 48 | 155.384 | 155.595 | +0.136% |
| `-O3 -march=native` | 2 | 20261216 | 24 | 156.563 | 156.639 | +0.049% |
| `-O3` | 4 | 424242 | 24 | 248.843 | 248.922 | +0.032% |
| `-O3` | 2 | 20261216 | 12 | 247.686 | 247.696 | +0.004% |

All 17 native medians changed by less than 2% on each CPU. Sub-millisecond
cases are sensitive to process startup and scheduling. The four-way
comparison above has a different run order and its own samples.

## Linux runtime

[The runtime benchmark](../bench/runtime.jhp) uses the library functions
`os_id`, `os_write`, `os_map` and `os_unmap`. The two runs used
[24 pairs on CPU 4](../bench/results/0.7.0/runtime-cpu4.json) and
[12 pairs on CPU 2](../bench/results/0.7.0/runtime-cpu2.json).
Times are medians per operation. Native uses `-O3 -march=native`.

| Build | Operation | Unit | CPU 4 before | CPU 4 after | Change | CPU 2 before | CPU 2 after | Change |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `native` | process | µs | 81.37 | 81.53 | +0.19% | 69.71 | 67.37 | -3.36% |
| `native` | `getpid` | ns | 229.05 | 214.76 | -6.24% | 234.17 | 218.73 | -6.59% |
| `native` | write 1 byte | ns | 272.61 | 259.27 | -4.89% | 277.36 | 264.58 | -4.61% |
| `native` | map and unmap 4 KiB | ns | 1,886.67 | 1,852.32 | -1.82% | 1,937.05 | 1,903.55 | -1.73% |
| `-O0` | process | µs | 66.62 | 67.24 | +0.92% | 70.17 | 71.20 | +1.47% |
| `-O0` | `getpid` | ns | 230.01 | 246.79 | +7.29% | 235.44 | 252.06 | +7.06% |
| `-O0` | write 1 byte | ns | 277.15 | 294.83 | +6.38% | 280.70 | 297.21 | +5.88% |
| `-O0` | map and unmap 4 KiB | ns | 1,896.73 | 1,933.16 | +1.92% | 1,958.76 | 1,994.96 | +1.85% |

- The process row averages 64 launches of an empty `main` per sample,
  including `posix_spawn` and `waitpid`. It cannot isolate `_start`.
  The executable ELF segment of this program at portable `-O3` shrank from
  30 to 16 bytes on x86-64 and from 28 to 20 bytes on AArch64.
- Each sample checks 500,000 process IDs or single-byte writes to
  `/dev/null`, or maps and unmaps 4 KiB 16,384 times. These figures
  include the loop and process overhead. They say little about disk I/O.
- At `-O3 -march=native` the compiler inlines the system call into the
  loop. The default build makes an extra call to `__jihoop_syscall6`.
  The change in cost for `getpid` and `write` reverses sign between builds.

## Compiler performance

[The compiler benchmark](../bench/selfhost.jhp) builds each compiler
with `-O3 -march=native` and verifies a byte-identical self-build.
Each pair processes the same source and library from the earlier revision.
The first three rows compare releases on the [v0.6.0 tree](../bench/results/0.7.0/selfhost-v0.6.0-cpu4.json).
The last three use the [tree immediately before libjihoop](../bench/results/0.7.0/selfhost-cpu4.json).
The runner alternates order after one warmup. Median times on CPU 4
cover 24 trials and exclude output verification.

| Baseline and input | Command | Previous (ms) | 0.7.0 (ms) | CPU 4 change | CPU 2 change | Output bytes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `v0.6.0` | `check` | 22.678 | 23.234 | +2.45% | +1.12% | — |
| `v0.6.0` | `build` | 31.445 | 31.691 | +0.78% | +1.47% | 1,284,236 → 1,282,746 |
| `v0.6.0` | `build -O3` | 43.857 | 45.171 | +3.00% | +4.46% | 293,856 → 292,668 |
| `65e0576` | `check` | 24.067 | 25.365 | +5.39% | -1.15% | — |
| `65e0576` | `build` | 33.234 | 33.970 | +2.22% | +1.00% | 1,379,864 → 1,378,374 |
| `65e0576` | `build -O3` | 46.777 | 48.368 | +3.40% | +4.62% | 315,650 → 314,474 |

On CPU 2, 12 trials also showed longer `build -O3` times for
[the release comparison](../bench/results/0.7.0/selfhost-v0.6.0-cpu2.json) and
[the runtime comparison](../bench/results/0.7.0/selfhost-cpu2.json).
The optimized compilers themselves occupied 292,668 bytes at v0.6.0,
314,474 at `65e0576` and 328,305 at 0.7.0. These sizes include their
own sources' changes. The output column above uses fixed inputs.

## Reproduce

Use a checkout with Git history, `taskset`, `sha256sum` and GCC on x86-64 Linux.
For the historical results above, follow the
[v0.7.0 instructions](https://github.com/jihoop-lang/jihoop/blob/v0.7.0/docs/benchmarks.md#reproduce).
The [raw reports](../bench/results/0.7.0/) include all samples.
[Earlier measurements](../bench/results/) remain available.

To compare the current tree with v0.26.0, build each compiler with its own
library. Copy the current workloads into the temporary tree so both
compilers see the same loop conditions. The runner rejects different
workloads before timing. The [batch helper](../bench/batch.jhp) measures
both revisions in one run. Replace CPU 4 with an allowed logical CPU.

```sh
./bootstrap/stage1
prev=$(mktemp -d out/bench-0.26.0.XXXXXXXX)
git archive v0.26.0 compiler lib bootstrap proof project.jhp | tar -xf - -C "$prev"
(cd "$prev" && ./bootstrap/stage1)
mkdir "$prev/bench"
cp bench/kernels.jhp bench/throughput.jhp "$prev/bench/"
for suite in kernels throughput; do
    out/jihoop bench/run.jhp -- --baseline-root "$prev" --suite "$suite" \
        --cpu 4 --repeats 24 --seed 424242 --json "out/$suite.json"
    out/jihoop bench/run.jhp -- --baseline-root "$prev" --suite "$suite" \
        --cpu 4 --repeats 48 --seed 424242 --pair native --json "out/$suite-native.json"
    out/jihoop bench/run.jhp -- --baseline-root "$prev" --suite "$suite" \
        --cpu 4 --repeats 24 --seed 424242 --pair O3 --json "out/$suite-O3.json"
done
out/jihoop bench/runtime.jhp -- "$prev" --cpu 4 --repeats 24 --json out/runtime.json
out/jihoop bench/selfhost.jhp -- "$prev" --cpu 4 --repeats 24 --json out/selfhost.json
```

For CPU 2 use `--cpu 2`, halve all repeat counts and use seed 20261216
for `bench/run.jhp`. Use distinct output names to keep both sets. To try
just the current compiler, run `out/jihoop bench/run.jhp -- --quick` or add
`--suite throughput`. Quick runs use smaller inputs. Without a baseline, the
default `-O0` build takes the place of the earlier compiler. Add
`--only fib stream` to select workloads or `--help` to list options.
