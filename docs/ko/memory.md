# 배열과 메모리 검증

`verified fn`의 [기호 검증](symbolic.md)은 고정 길이 `[N]i64` 배열을 값으로 받고
반환할 수 있습니다. 원소마다 독립적인 정수 기호를 사용하므로 사전조건을 만족하는
모든 `i64` 입력을 다룹니다. 외부 SMT 솔버는 필요 없습니다.

## 부호 있는 정수로 구성한 구조체

구조체 필드에는 `i64`, 고정 길이 `i64` 배열, 같은 조건을 만족하는 다른
구조체를 쓸 수 있습니다. 계약에서 `result` 뒤나 `old` 안에도 필드 이름을
씁니다. 다음 예제는 구간의 끝을 바꿀 때 시작점이 유지됨을 증명합니다.

```jihoop check
struct Span { lo: i64, hi: i64 }

fn fits(s: Span, x: i64) -> bool
    ensures result == (s.lo <= x < s.hi)
    = s.lo <= x < s.hi

fn extend(s: *Span, end: i64)
    requires owns(s)
    requires s.hi <= end
    ensures s.lo == old(s.lo) && s.hi == end
{
    s.hi = end
}
```

부호 있는 정수 모델은 연속된 1~32개 워드로 이루어진 구조체를 다룹니다.
공용체, 패딩, C 구조체, 포인터 필드는 지원하지 않습니다. 값으로 전달한
구조체는 논리 모델에서 필드 선언 순서대로 배치합니다. 예를 들어 `Span`은
`[2]Int64`에 대응합니다. 이 모델에서 별도로 내보내는 VC와 큐비컬 증명은
값으로 전달한 구조체를 다룹니다. 빌린 구조체에는 컴파일러의 공간 검사를
적용합니다.

## 인덱스와 진입 시점의 값

[examples/verified_arrays.jhp](../../examples/verified_arrays.jhp)

```jihoop check
verified fn replace(a: [3]i64, i: i64, x: i64) -> [3]i64
    ghost first = a[0]
    requires 0 <= i && i < 3
    ensures (i != 0 || result[0] == x) && (i == 0 || result[0] == first)
    ensures (i != 1 || result[1] == x) && (i == 1 || result[1] == old(a[1]))
    ensures (i != 2 || result[2] == x) && (i == 2 || result[2] == old(a[2]))
{
    var copy = a
    copy[i] = x
    copy
}

verified fn get(a: [3]i64, i: i64) -> i64
    requires 0 <= i && i < 3
    ensures at_index(a, i, result)
{
    a[i]
}
```

읽기와 쓰기 모두 먼저 `0 <= i`와 `i < N`을 증명합니다. 그다음 가능한 위치마다
경로를 나눠 해당 원소만 읽거나 갱신합니다. 위에서 `i < 3`을 `i <= 3`으로
바꾸면 배열 끝을 벗어날 수 있어 검증에 실패합니다.

계약에서 `a[0]`처럼 직접 쓰는 첨자는 범위 안의 정수 리터럴이나
[양화사](symbolic.md)로 묶은 첨자여야 합니다.
`at_index(a, i, x)`는 `i`가 유효하고 그 위치의 값이 `x`라는 뜻입니다.
`old`는 함수 진입 시점의 값을 참조합니다. `requires` 앞의 `ghost`는 진입 시점의
식에 이름을 붙입니다. 실행 코드에서는 이 이름을 쓸 수 없습니다.

### 행 전체 읽기와 갱신

고정 길이 `i64` 배열이나 `i64` 워드로 이루어진 레코드를 지역 배열의 원소로
써도 같은 방식으로 첨자를 검사합니다. 아래 함수는 한 행을 바꾸고 다른 행을
돌려줍니다. 돌려준 행의 두 값이 모두 원래대로 남아 있음을 증명합니다.

```jihoop check
verified fn keep(i: i64, x: i64) -> [2]i64
    requires 0 <= i && i < 2
    ensures result[0] == 1 - i && result[1] == 11
{
    var rows = [[0, 11], [1, 11]]
    rows[i] = [i, x]
    rows[1 - i]
}
```

마지막 식을 `rows[i]`로 바꾸면 반례가 나옵니다. `[0, ..rows[i], 0]`처럼
행을 펼칠 때도 같은 방법으로 읽기를 검증합니다.

## 정렬과 순열

[examples/verified_sort.jhp](../../examples/verified_sort.jhp)

```jihoop check
// A four-wire sorting network with five compare-exchanges.
verified fn sort4(a: [4]i64) -> [4]i64
    ensures sorted(result)
    ensures permutation(result, old(a))
{
    var b = a
    if b[0] > b[1] { let t = b[0]; b[0] = b[1]; b[1] = t }
    if b[2] > b[3] { let t = b[2]; b[2] = b[3]; b[3] = t }
    if b[0] > b[2] { let t = b[0]; b[0] = b[2]; b[2] = t }
    if b[1] > b[3] { let t = b[1]; b[1] = b[3]; b[3] = t }
    if b[1] > b[2] { let t = b[1]; b[1] = b[2]; b[2] = t }
    b
}
```

`sorted`는 이웃한 모든 원소가 비내림차순임을 뜻합니다. 상수 배열을 반환해도
이 조건만은 만족할 수 있습니다. 별도 절 `ensures permutation(result, old(a))`는
각 반환 경로에서 출력 원소마다 같은 선형식인 입력 원소를 하나씩 찾아 한 번만
사용합니다. 따라서 중복 횟수도 보존됩니다. 이 방식은 같은 값임을 경로 조건으로만
알 수 있는 경우에는 실패할 수 있습니다. 호출자는 정렬 조건을 가져다 쓸 수 있지만
순열 증거는 정렬 함수 안에서만 검사합니다.

## 이진 탐색과 종료

[examples/verified_fixed_search.jhp](../../examples/verified_fixed_search.jhp)

```jihoop check
// Half-open search interval. Every input must exit within three rounds.
verified fn binary_search(a: [7]i64, key: i64) -> i64
    requires sorted(a)
    ensures search_result(a, key, result)
{
    var lo = 0
    var hi = 7
    while lo < hi unroll 3 {
        let mid = lo + (hi - lo) / 2
        let probe = a[mid]
        if probe == key { return mid }
        if probe < key { lo = mid + 1 } else { hi = mid }
    }
    -1
}

// The search contract proves that a nonnegative result is in bounds
// and that reading it gives the requested key.
verified fn find_or(a: [7]i64, key: i64, fallback: i64) -> i64
    requires sorted(a)
    ensures result == key || result == fallback
{
    let i = binary_search(a, key)
    if i < 0 { fallback } else { a[i] }
}
```

`search_result(a, key, i)`는 일치하는 위치를 반환하거나, 일치하는 원소가
하나도 없을 때에만 `-1`을 반환하도록 합니다. 중복된 키는 어느 위치든 허용합니다.
`find_or`는 이 계약으로 다시 읽는 위치의 안전성과 값을 증명합니다.

`unroll k`는 `1`부터 `64`까지의 상한을 받습니다. 정수 리터럴, 모듈의 `i64`
상수, 길이 매개변수, 고정 배열의 길이로 식을 쓸 수 있습니다. 덧셈, 뺄셈,
곱셈, 나눗셈, 나머지 연산의 오류는 컴파일할 때 검사합니다.
[최솟값과 최댓값 예제](../../examples/verified_span.jhp)의 `xs: [N]i64`에서
`unroll N`과 `unroll xs.len`은 같은 상한을 줍니다. `for`의 조건에 걸려
본문을 건너뛴 원소도 횟수에 포함됩니다. 마지막 반복 뒤에도 조건이
참일 수 있으면 검증에 실패합니다. 위에서 상한을 2로 줄여 확인할 수 있습니다.
실행 코드는 그대로 반복합니다. 두 피연산자가 현재 경로의 상수이면 검증기가
안전 조건을 확인한 뒤 [부호 있는 나눗셈](symbolic.md#부호-있는-나눗셈)을
직접 계산합니다.

숫자를 생략하고 `unroll`만 쓰면 검증기가 도달 가능한 경로에서
[상한을 추론합니다](symbolic.md). `jihoop check --explain`으로 상한을 확인하세요.
더 긴 반복문에는 불변식과 감소 척도를 쓰세요.

## 슬라이스의 이진 탐색

[이진 탐색 예제](https://jihoop-lang.github.io/jihoop/?example=binary_search#playground)를
열고 **lo = mid로 바꾸기**를 누르세요. 원소가 하나 남았을 때 구간이 줄어들지
않을 수 있습니다. 강조된 `decreases`를 눌러 실패한 조건을 확인하고 갱신식을
복원해 다시 검사해 보세요.

[표준 라이브러리의 탐색 함수](../../lib/std/verified/search.jhp)는 길이가
0인 경우를 포함해 유효한 임의 길이의 읽기 전용 [슬라이스](language.md#슬라이스)를
받습니다. 사전조건 `sorted(a)`는 중복 키를 허용합니다. 반복할 때마다
구간이 줄어들므로 반복 횟수의 상한을 지정할 필요가 없습니다.

```jihoop check
// Any matching index is allowed when a key occurs more than once.
pub verified fn binary_search(a: []i64, key: i64) -> i64
    requires sorted(a)
    ensures search_result(a, key, result)
{
    var lo = 0
    var hi = a.len
    while lo < hi
        invariant 0 <= lo && lo <= hi && hi <= a.len
        invariant search_range(a, key, lo, hi)
        decreases hi - lo
    {
        let mid = lo + (hi - lo) / 2
        let probe = a[mid]
        if probe == key { return mid }
        if probe < key { lo = mid + 1 } else { hi = mid }
    }
    -1
}
```

임의의 음이 아닌 위치 `k`에 대해 `search_range(a, key, lo, hi)`는
`k < a.len`이고 `a[k] == key`이면 `lo <= k < hi`임을 뜻합니다.
검사기는 `k`가 중간 위치의 앞, 같은 위치, 뒤에 있는 경우와 슬라이스
밖에 있는 경우를 나눕니다. 두 위치가 유효할 때만 정렬 순서로 원소를
비교합니다. 어느 쪽을 버려도 일치하는 키를 잃지 않음을 이렇게 증명합니다.
`requires sorted(a)`를 지우면 이 증명이 실패합니다.

여기서는 `hi - lo`가 음수가 아니므로 검증기가 피제수가 음수인 경로를 제외하고
`0 <= hi - lo - 2*q < 2`를 만족하는 몫 `q`를 도입합니다. 본문의 뺄셈,
덧셈, 바이트 오프셋과 접근 범위를 검사합니다. 커널은 선형 부등식의 모순을
재검사합니다. 나눗셈, 정렬 순서, 임의 위치의 해석은 기호 검사기를 신뢰합니다.

각 `[]i64` 또는 `[var]i64` 매개변수는 표시된 길이만큼 초기화된
유효한 [버퍼](heap.md)를 빌립니다.
별도 절 `requires sorted(a)`는 읽기 전용 슬라이스에만 쓸 수 있습니다.
`search_range`와 `search_result`는 각각 부정하지 않은 독립된 절로 씁니다.
같은 함수에 고정 배열도 있으면 해당 배열의 정렬과 검색 조건에는 고정 길이
규칙을 적용합니다. 삽입 정렬 귀납법은 이웃한 두 원소를 추적하므로 같은
버퍼 안에서 임의의 검색 위치를 함께 추적할 수 없습니다.
검증된 호출자는 읽기 전용 버퍼에서 반환된 위치에 키가 있다는 사실을
다시 쓸 수 있습니다. 일반 호출자는 정렬 순서와 저장 공간의 유효성을
보장하고 동시에 다른 곳에서 내용을 바꾸지 않도록 해야 합니다.

```sh
out/jihoop check --proof out/search.jpc examples/verified_search.jhp
out/jproof out/search.jpc
out/jihoop run -O3 examples/verified_search.jhp
```

[예제](../../examples/verified_search.jhp)에는 검증된 호출자와 중복 키, 빈 구간,
아레나에 할당한 원소 4097개의 시험이 있습니다. 산술 증명을 독립적으로
확인할 검사기는 `out/jihoop build jproof --offline`로 빌드합니다.

## 슬라이스 사이에서 복사하기

`import std.verified.slices { copy }`로 [검증한 복사 함수](../../lib/std/verified/slices.jhp)를
가져올 수 있습니다. 반환값 없이 함수에 진입했을 때의 원본 값으로
대상 슬라이스의 각 원소를 명세합니다. 양화된 불변식은 `0 <= i`이고
접두 구간의 길이가 양쪽 슬라이스의 길이 이하라는 사실도 보장합니다.

```jihoop check
verified fn copy(dst: [var]i64, src: []i64)
    requires dst.len == src.len
    requires disjoint(dst, src)
    ensures forall(i, 0, dst.len, dst[i] == old(src[i]))
{
    var i = 0
    while i < dst.len
        invariant forall(j, 0, i, dst[j] == src[j])
        decreases dst.len - i
    {
        dst[i] = src[i]
        i += 1
    }
}
```

쓰기 가능한 슬라이스가 포함된 각 쌍에는 `requires disjoint(a, b)`를
별도 절로 적습니다. 두 구간이 차지하는 메모리는 겹치면 안 됩니다.
읽기 전용 슬라이스끼리는 겹쳐도 됩니다. 검증된 호출자는 서로 다른 버퍼를
넘기거나 한 버퍼 안에서 두 구간이 겹치지 않음을 증명할 수 있습니다.
일반 호출자는 유효한 뷰를 넘기고 직접 모든 사전조건을 지켜야 합니다.
실행 중 별도의 중첩 검사는 없습니다.

## 한 슬라이스에서 겹치지 않는 구간 빌리기

[이 예제](../../examples/verified_windows.jhp)는 뒤쪽 절반을 앞쪽 절반에
복사합니다. 대상 인덱스 `k`에 쓸 원소는 원래 슬라이스의 `n + k`에 있습니다.
원본 구간의 모든 원소가 `x`라면 복사 후 전체 구간의 원소도 모두 `x`입니다.
이 증명은 `n == 0`인 경우도 포함합니다.

```jihoop check
import std.verified.slices { copy }

verified fn duplicate(a: [var]i64, n: i64, x: i64)
    requires n >= 0 && a.len == 2 * n
    requires forall(k, n, a.len, a[k] == x)
    ensures forall(k, 0, a.len, a[k] == x)
{
    copy(a[..n], a[n..])
}
```

검증기는 각 `a[lo..hi]`에 대해 `0 <= lo <= hi <= a.len`을 확인합니다.
빈 구간은 어디에도 겹치지 않습니다. 비어 있지 않은 두 구간의 끝과 시작은
맞닿아도 됩니다. 원본을 `a[..n]`으로 바꾸면 분리 조건 증명이 실패합니다.
쓰기 가능한 원본의 진입 시점 조건은 쓰기가 일어날 수 있는 첫 지점까지
인덱스를 옮겨 적용할 수 있습니다. 원본을 바꿀 수 있는 반복문도 이 조건을
무효화합니다.

검증기는 모든 슬라이스에서 같은 임의의 인덱스를 추적합니다. 버퍼별로
함수 진입 시점의 값과 현재 값을 구분합니다. 쓰기는 해당 뷰에서 추적 중인
인덱스에만 영향을 줍니다. 반복문 귀납 단계에서는 바뀔 가능성이 있는 모든
버퍼의 값을 잊습니다. 검증 함수 호출은 쓰기 권한을 빌린 구간의 값만
갱신하고 그 밖의 원소는 보존합니다. 원시 포인터로 빌린 버퍼와 삽입 정렬의
전용 귀납 규칙은 여전히 버퍼 하나만 지원합니다.

양화된 반복문 불변식에서 `old(a[j])`는 함수 진입 시점의 원소를 뜻합니다.
반복문 앞에서 쓴 값도 변경으로 봅니다. 제자리에서 원소를 맞바꾸는
[`swap`](../../lib/std/verified/slices.jhp)은 교환한 앞 구간과 그대로인
뒤 구간을 따로 추적합니다.

```jihoop check
verified fn exchange(a: [var]i64, b: [var]i64)
    requires disjoint(a, b)
    requires a.len == b.len
    ensures forall(j, 0, a.len, a[j] == old(b[j]) && b[j] == old(a[j]))
{
    var i = 0
    while i < a.len
        invariant forall(j, 0, i, a[j] == old(b[j]) && b[j] == old(a[j]))
        invariant forall(j, i, a.len, a[j] == old(a[j]) && b[j] == old(b[j]))
        decreases a.len - i
    {
        let temp = a[i]
        a[i] = b[i]
        b[i] = temp
        i += 1
    }
}
```

뒤 구간의 조건을 빼면 다음에 교환할 값을 알 수 없습니다.
[두 번 교환하는 예제](../../examples/verified_swap.jhp)는 모든 원소가
원래 값으로 돌아옴을 증명합니다. 호출마다 진입 시점의 값을 따로 추적하며
실행할 때는 임시 변수 하나만 씁니다.

[실행 예제](../../examples/verified_slices.jhp)는 부분 구간을 복사하고,
서로 겹치는 두 읽기 전용 슬라이스에서 위치별 최댓값을 구합니다.

```sh
out/jihoop run -O3 examples/verified_slices.jhp
out/jihoop check --vc-core out/slices.jvir examples/verified_slices.jhp
out/jihoop check --vc-proof out/slices.jvc examples/verified_slices.jhp
out/jproof out/slices.jvc out/slices.jvir
```

## 셀 소유권과 분리 논리

[examples/verified_cells.jhp](../../examples/verified_cells.jhp)

```jihoop check
verified fn swap_cells(p: *i64, q: *i64) -> i64
    ghost before = *p
    requires owns(p) ** owns(q)
    ensures *p == old(*q)
    ensures *q == before
    ensures result == *p
{
    let t = *p
    *p = *q
    *q = t
    *p
}

// The third cell stays in the caller's frame.
verified fn framed_swap(p: *i64, q: *i64, r: *i64) -> i64
    requires owns(p) ** owns(q) ** reads(r)
    ensures *p == old(*q) && *q == old(*p)
    ensures *r == old(*r) && result == old(*r)
{
    swap_cells(p, q)
    *r
}

verified fn demo(a: i64, b: i64) -> i64
    ensures result == b
{
    var x = a
    var y = b
    var saved = 42
    framed_swap(&x, &y, &saved)
    x
}
```

`ghost` 다음, 일반 사전조건 앞에 공간 사전조건을 한 번 씁니다. 각 `*i64`
매개변수는 호출 동안 유효하고 정렬 요건을 지키며 초기화된 셀 하나를 가리켜야
합니다. `owns`는 읽기와 쓰기를, `reads`는 읽기만 허용합니다. `**`로 연결한
셀들은 읽기 전용이라도 서로 겹칠 수 없습니다.

검증된 호출자는 매개변수로 받은 셀이나 함수 최상위 블록의 `var x: i64`에서
`&x`로 얻은 셀을 넘깁니다. 같은 셀의 별칭 둘을 `swap_cells`에 넘기면 거부합니다.
호출 후 권한은 돌아옵니다. 쓰기 가능한 셀만 새 기호로 바꾸고 사후조건으로 값을
제약합니다. 프레임 규칙에 따라 넘기지 않은 `r`은 그대로입니다.

구조체 포인터의 `owns`와 `reads`는 모든 필드에 적용합니다. 서로 다른
필드를 각각 빌려줄 수 있습니다. `&s`와 `&s.hi`는 저장 공간이 겹치므로
같은 분리 조건으로 빌려줄 수 없습니다. 구조체 전체에 쓰기 권한을 주면
모든 필드의 이전 값을 잊습니다. 유지할 필드는 사후조건에 명시하세요.

함수 최상위 블록의 고정 길이 배열에서 슬라이스를 만들어 전달할 수
있습니다. 같은 배열의 서로 겹치지 않는 구간도 가능합니다. 검증기는 두
끝점의 범위를 증명한 뒤 배열 안에서 가능한 인덱스를 모두 확인합니다.
쓰기 가능한 슬라이스에는 가변 배열이나 소유한 배열 필드가 필요합니다.
호출 후에는 쓰기를 허용한 구간의 워드만 갱신합니다. 빌린 뷰로 지역 변수를
바꾸는 반복문에는 `unroll`을 사용하세요.

## 보장 범위

- 일반 함수에서 호출할 때는 호출자가 모든 사전조건을 지켜야 합니다. 런타임에
  권한을 검사하지 않습니다. 소유한 노드의 반환은 [구조적 증명](structural.md)에서
  지원합니다. 임의의 주소 계산은 지원하지 않습니다. 스칼라 셀을 변경하는 반복문에는 `unroll`을 사용하세요.
  버퍼 반복문, 할당과 해제, 재귀 술어는 [메모리 귀납 증명](heap.md)을 참고하세요.
- 값으로 전달하는 배열은 최대 32개 원소, 경로당 독립 기호는 최대 32개입니다. 호출 결과와 갱신된
  셀도 포함합니다. 경로가 많으면 작업량 한도에 먼저 도달할 수 있습니다.
- 최적화 전 Core를 검증합니다. 산술 모순 증거는 커널로 재검사하며, 소스 변환,
  경로 분할, 순열 대응과 셀 권한 검사는 컴파일러를 신뢰합니다. 기계어의
  정확성은 보장 범위 밖입니다.
