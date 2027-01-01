# Native runtime vectors

Build the compiler with `./bootstrap/stage1` and run the following block
from the repository root in a POSIX shell. It checks 163,953 cases and
the kernel's term cost accounting. A new temporary directory under
`out/` keeps the inputs and outputs available for inspection.

저장소 루트에서 `./bootstrap/stage1`으로 컴파일러를 빌드한 뒤 아래 명령을
POSIX 셸에서 실행하세요. 163,953개 입력과 커널의 항 비용 계산을 검사합니다.
입력과 결과는 `out/` 아래 새로 만든 임시 디렉터리에 남습니다.

```sh
(
    set -eu
    work=$(mktemp -d out/runtime.XXXXXX)
    echo "Runtime files in $work"
    out/jihoop build -o "$work/vectors" tests/runtime/vectors.jhl
    for name in words memory width product; do
        out/jihoop build -o "$work/$name" "tests/fixtures/$name.jhl"
    done

    check_vectors() {
        size=$1
        shift
        echo "Checking $*"
        "$work/vectors" input "$@" > "$work/input"
        "$work/vectors" expected "$@" > "$work/expected"
        "$work/$1" < "$work/input" > "$work/actual" 2> "$work/errors"
        test ! -s "$work/errors"
        test "$(wc -c < "$work/actual")" -eq "$size"
        cmp "$work/expected" "$work/actual"
    }
    check_vectors "$((8804 * 79))" words
    check_vectors "$((4888 * 197))" memory
    n=1
    while [ "$n" -le 64 ]; do
        check_vectors "$((1952 * 107))" width "$n"
        n=$((n + 1))
    done

    for b in 1 2 3 4 5 6 7 8 9 10; do
        echo "Checking product in base $b"
        page=0
        while [ "$((page * 1024))" -lt "$((b * b * b * b))" ]; do
            "$work/vectors" input product "$b" "$page" > "$work/product-input"
            "$work/product" < "$work/product-input" > "$work/messages" 2>&1
            test ! -s "$work/messages"
            page=$((page + 1))
        done
    done

    checker=$(printf '%s\n' compiler/*.jhl | grep -Ev '/(a64|armboard|driver|entry|heap_|json|lower|mac|main|pc|stack_budget|tool|win|x64)')
    out/jihoop build -o "$work/charges" -- $checker tests/fixtures/charges.jhl
    "$work/charges" > "$work/messages" 2>&1
    test ! -s "$work/messages"
    echo "All runtime vectors and kernel checks passed"
)
```

[The generator](vectors.jhl) uses only Jihoop primitives. Run it with
`input` to generate a batch, then with `expected` to generate the reference
bytes from the same fixed edge cases and seeds. The comparison stops
at the first mismatch. For byte number B from `cmp` and row size S, the
zero-based case is `(B - 1) / S` and its byte offset is `(B - 1) % S`.

[생성기](vectors.jhl)는 Jihoop 기본 연산만 사용합니다. `input`으로 입력을,
`expected`로 같은 경계값과 고정 시드에 대한 기준 출력을 만듭니다. 첫 번째
불일치에서 검사를 멈춥니다. `cmp`가 보고한 바이트 번호가 B이고 한 행의
길이가 S이면 0부터 세어 `(B - 1) / S`번째 입력의 `(B - 1) % S`번째
바이트에서 실패한 것입니다.

| Fixture | Cases | Bytes per result | Reference calculation |
| --- | ---: | ---: | --- |
| [words](../fixtures/words.jhl) | 8,804 | 79 | Single-bit partial products and rotations, explicit carry and borrow tests, bit counts |
| [memory](../fixtures/memory.jhl) | 4,888 | 197 | Byte-by-byte reads, writes and overlapping copies, including offsets near 2⁶⁴ |
| [width](../fixtures/width.jhl) | 64 × 1,952 | 107 | Modular arithmetic, repeated shifts, sign propagation and width conversion |
| [product](../fixtures/product.jhl) | 25,333 | Exit status | Every pair of two-digit numbers in each radix 1 through 10 |

The product probe checks its own output against division and remainder.
Each page covers up to 1,024 consecutive input pairs. Status 1 means a
wrong result and 2 means an invalid request. [Charges](../fixtures/charges.jhl)
uses the compiler front end directly and supplies its own entry point.
Statuses 1 through 4 identify cost accounting, substitution, fresh-name
selection and free-variable counting respectively.

곱셈 검사는 한 번에 최대 1,024쌍씩 몫과 나머지를 직접 비교합니다.
종료 상태 1은 계산 오류, 2는 잘못된 요청입니다.
[커널 검사](../fixtures/charges.jhl)는 컴파일러 프런트엔드를 직접 재사용하고
자체 진입점을 제공합니다. 종료 상태 1부터 4까지는 차례대로 비용 계산,
치환, 새 이름 선택, 자유 변수의 사용 횟수 계산 오류입니다.
