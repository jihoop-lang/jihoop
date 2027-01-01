# Collections in Jihoop Lambda

[한국어](README.ko.md) · [Modules](../../modules.md) · [Line counts](../../examples/collections.jhl)

These modules define persistent data structures and prove laws about them
in `.jhl`. You can keep an old queue or table and use it alongside a new
version. The [entry module](mod.jhl) exports the operations and proofs.
For a smaller import, take just the file you need.

## Count lines in first-seen order

From the repository root on Linux, build the driver and try the example.

```sh
out/jihoop build jhl --offline -O3
out/jhl check lambda/lib/data/mod.jhl
printf 'zinc\ncopper\nzinc\n' | out/jhl run lambda/examples/collections.jhl
printf 'zinc\ncopper\nzinc\n' | out/jhl run lambda/examples/collections.jhl -- --once
printf 'zinc\ncopper\nzinc\n' | out/jhl run lambda/examples/collections.jhl -- --repeated
```

The first command with input prints the count, a tab and the original line.

```text
2	zinc
1	copper
```

`--once` keeps only copper and `--repeated` keeps only zinc. The example
accepts LF and CRLF, counts blank lines and includes a final line without
a newline. Keys compare byte for byte, including any spaces or zero bytes.

The table stores a running count. A new key also enters a FIFO queue.
After reading stdin, one right fold over the queue selects keys and
formats rows. The program joins the output once. It retains the edit
history. On input with many distinct lines, repeated searches can take
quadratic time.

## Import a collection

Save this example as `out/total.jhl`. Run
`out/jhl run --package data lambda/lib/data out/total.jhl` to print `42`.

```jhl
import "@data/mod.jhl" as d

def values(): d.Seq(U64) = d.Cons(U64, 20, d.single(22))

theorem twice(): Path(d.Seq(U64), d.reverse(d.reverse(values())), values()) =
    d.reverseTwice(values())

def main(): Bytes =
    let sum = d.foldLeft(values(), 0, λ n: U64 => λ x: U64 => n + x) in
    if sum == 42 then "42\n" else "unexpected sum\n"
```

`Cons` takes its element type explicitly. Functions such as `single`,
`reverse` and `foldLeft` infer it. You can also supply types in brackets,
as in `d.map[U64, Bool](values(), λ n: U64 => n > 20)`.

| Source | Operations and checked properties |
| --- | --- |
| [Option](option.jhl) | `None(A)` and `Some(A, x)`, `getOr`, `mapOption` and `andThen`. Mapping the identity preserves the result. |
| [Seq](sequence.jhl) · [laws](sequence_laws.jhl) | `first` and `find` return options. `append`, `reverse`, `map`, `filter`, `foldLeft` and `foldRight` operate on inductive sequences. Proofs include map composition, filter over append, folding by batches and reversing twice. `toList` converts to the native `List[A]`. |
| [Queue](queue.jhl) · [laws](queue_laws.jhl) | `queue(A)` starts empty. `enqueue` and `enqueueAll` add to the rear. `contents` returns removal order. `peek` and `dequeue` return options. |
| [Table](table.jhl) · [laws](table_laws.jhl) | `Blank(A)` starts empty. `put`, `remove` and `alter` record an edit. `lookup` reads the latest edit for a byte key. `undo` restores the previous table. |

## Follow one queue step

This definition returns the oldest item, or a fallback on an empty queue.
The second projection `snd(item)` is the remaining queue. The theorem
checks that putting the returned item before those remaining contents
recovers the original sequence.

```jhl
import "@data/mod.jhl" { Queue, Seq, None, Some, dequeue, contents, restore, dequeueOrder }

def oldest(q: Queue(Bytes)): Bytes =
    match dequeue(q) with None => "empty", Some(item) => fst(item) end

theorem fifo(A: Type, q: Queue(A)):
    Path(Seq(A), restore(dequeue(q)), contents(q)) = dequeueOrder(q)
```

The queue stores a front in removal order and a rear in reverse order.
Enqueue takes constant time. Dequeue reverses the rear only when the
front is empty. Following the returned queues gives amortized constant
time per step. Repeating a lookup on the same old queue can repeat that
reversal. The table uses constant time for `put`, `remove` and `undo`.
Lookup walks back to the latest edit for a key, or to the start.

When you need a single result from the queue, `foldQueueRight(q, seed, step)`
avoids constructing `contents(q)`. It walks the rear in storage order and
reverses just the front. Both folds use tail recursion. The line counter
only enqueues keys, so its front is empty. The theorem `foldQueueOrder`
proves that the result equals `foldRight(contents(q), seed, step)` for
every queue and step function, even when the order matters.

On very long sequences, prefer `foldLeft` for a running total. The
direct definitions of `map`, `filter`, `foldRight` and `toList` can use a
native stack frame per element. The proof `foldRightViaReverse` shows
how to preserve right-fold order with `reverse` and `foldLeft`.

Run `out/jihoop test --offline -O3 lambda_collections` to exercise the
library and example. The rejection cases include claiming that a FIFO
returns the newest item first, and using the unequal-key theorem on
two identical keys.
