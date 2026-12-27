# 구조적 증명

[메모리 귀납 증명](heap.md)의 리스트, 트리와 버퍼에 대해 값이 어떻게 변하는지
명세합니다. 아래 예제는 모두 외부 SMT 솔버 없이 검사할 수 있습니다.

## 사용자 정의 재귀 술어

[examples/verified_predicate.jhp](../../examples/verified_predicate.jhp)

```jihoop check
import "@std/heap.jhp" { ListNode, TreeNode, cons, fork_tree, free_list_node, free_tree_node }

verified fn clamp(p: *ListNode) -> i64
    predicate ByteList(xs) = node(xs, 0 <= value && value <= 255) ** ByteList(xs.next)
    requires list(p)
    ensures ByteList(p)
{
    if p == null { return 0 }
    if p.value < 0 { p.value = 0 }
    if p.value > 255 { p.value = 255 }
    clamp(p.next)
}

verified fn clear_negative(p: *TreeNode) -> i64
    predicate Natural(t) = node(t, value >= 0) ** Natural(t.left) ** Natural(t.right)
    requires tree(p)
    ensures Natural(p)
{
    if p == null { return 0 }
    if p.value < 0 { p.value = 0 }
    clear_negative(p.left)
    clear_negative(p.right)
}
```

함수 안에서 `predicate`로 재귀 술어 하나를 정의합니다. 빈 구조는 `emp()`입니다.
비어 있지 않으면 `node`가 루트 하나를 소유하고 `value`에 대한 정수 조건을
부과합니다. `**`로 분리된 나머지 부분은 직접 자식마다 같은 술어를 한 번씩
적용합니다. 표준 리스트는 `next`, 표준 트리는 `left`와 `right` 순서입니다.

`requires ByteList(p)`로 시작하면 널 검사 후 루트의 범위 조건을 사용할 수
있습니다. 예제의 `requires list(p)`는 범위에 대한 가정이 없습니다. 반환하려면
루트와 꼬리 모두 조건을 만족해야 합니다. 두 함수의 술어를 연결할 때는 이름과
무관하게 바인딩된 조건식의 구조가 같아야 합니다.

## 제자리 리스트 반전

[examples/verified_reverse.jhp](../../examples/verified_reverse.jhp)

```jihoop check
import "@std/heap.jhp" { ListNode, cons, free_list_node }

verified fn prepend_reverse(p: *ListNode, acc: *ListNode) -> *ListNode
    requires list(p) ** list(acc)
    ensures rev_append(result, p, acc)
{
    if p == null { return acc }
    let tail = p.next
    p.next = acc
    prepend_reverse(tail, p)
}

verified fn reverse(p: *ListNode) -> *ListNode
    requires list(p)
    ensures reversed(result, p)
{
    prepend_reverse(p, null)
}
```

`rev_append(result, p, acc)`는 진입 시점의 `p`를 뒤집은 뒤 `acc`를 이어 붙인
노드열을 뜻합니다. 두 입력의 소유권이 결과로 이동합니다. 빈 경우에는 누산기를
반환합니다. 머리 노드를 `x`, 꼬리를 `xs`라고 하면 `reverse(x :: xs) ++ acc`는
`reverse(xs) ++ (x :: acc)`입니다. 먼저 꼬리를 저장하고 머리의 링크만 바꿔서
이 등식을 구현합니다. `reversed`는 초기 누산기가 빈 경우입니다. 중복 값이 있어도
각 노드의 주소와 값이 함께 보존됩니다.

## 이진 탐색 트리

[examples/verified_bst.jhp](../../examples/verified_bst.jhp)

```jihoop check
import "@std/heap.jhp" { TreeNode, fork_tree, free_tree_node }

verified fn join_ordered(p: *TreeNode, higher: *TreeNode) -> *TreeNode
    requires ordered_pair(p, higher)
    ensures joined(result, p, higher)
{
    if p == null { return higher }
    let right = join_ordered(p.right, higher)
    let t = fork_tree(p.value, p.left, right)
    free_tree_node(p)
    t
}

verified fn insert(p: *TreeNode, key: i64) -> *TreeNode
    requires bst(p)
    ensures inserted(result, p, key)
{
    if p == null { return fork_tree(key, null, null) }
    if key == p.value { return p }
    let t = if key < p.value {
        fork_tree(p.value, insert(p.left, key), p.right)
    } else {
        fork_tree(p.value, p.left, insert(p.right, key))
    }
    free_tree_node(p)
    t
}

verified fn erase(p: *TreeNode, key: i64) -> *TreeNode
    requires bst(p)
    ensures deleted(result, p, key)
{
    if p == null { return null }
    let t = if key == p.value {
        join_ordered(p.left, p.right)
    } else if key < p.value {
        fork_tree(p.value, erase(p.left, key), p.right)
    } else {
        fork_tree(p.value, p.left, erase(p.right, key))
    }
    free_tree_node(p)
    t
}
```

`bst(p)`는 왼쪽의 모든 키가 루트보다 작고 오른쪽의 모든 키가 더 큰 유한 트리의
독점 소유권입니다. `ordered_pair`는 서로 분리된 두 탐색 트리에서 첫 트리의 모든
키가 둘째 트리의 모든 키보다 작아야 합니다. `joined`는 두 중위 순회열을 연결합니다.

`inserted`는 키 하나와의 합집합, `deleted`는 키 하나를 뺀 차집합을 뜻합니다.
두 계약 모두 결과의 엄격한 정렬을 보장합니다. 중복 삽입이나 없는 키 삭제는 키
집합을 유지합니다. 키가 루트와 같을 때 삭제는 두 자식을 합칠 수 있습니다.
그 외에는 키가 속할 수 있는 쪽으로만 재귀 호출합니다. 예제는 변경 경로의 노드를
다시 만들고 기존 노드를 해제합니다. 호출자는 반환된 루트를 사용해야 합니다.

## 임의 길이 삽입 정렬

[examples/verified_insertion.jhp](../../examples/verified_insertion.jhp)

```jihoop check
import "@std/arena.jhp" { arena, alloc_array, release }

verified fn insertion_sort(a: *i64, n: i64) -> i64
    requires buffer(a, n)
    ensures sorted(a)
    ensures stable_permutation(a, old(a))
    ensures result == n
{
    var i = 0
    while i < n
        invariant prefix(a, i)
        invariant 0 <= i && i <= n
        decreases n - i
    {
        var j = i
        while j > 0
            invariant inserting(a, i, j)
            invariant 0 <= j && j <= i
            decreases j
        {
            let left = a[j - 1]
            let right = a[j]
            if left > right {
                a[j - 1] = right
                a[j] = left
            }
            j -= 1
        }
        i += 1
    }
    i
}
```

`prefix(a, i)`는 `[0, i)`가 정렬됐다는 뜻입니다. `inserting(a, i, j)`에서는
`[0, i]` 안의 이웃 중 `(j-1, j)`만 순서를 위반할 수 있습니다. 양옆이 모두
있다면 `a[j-1] <= a[j+1]`도 성립합니다. 매 단계는 그 두 원소를 순서대로
배치하고 `j`를 하나 줄입니다. `j == 0`이면 한 원소 더 긴 구간이 정렬됩니다.

한 단계에서 기존 두 값을 유지하거나 맞바꾸는지 검사하므로 중복 횟수도
보존됩니다. `a[j] = left`를 `a[j] = right`로 바꾸면 순열 검증이 실패합니다.
배열 길이를 나열하지 않습니다. 길이 0을 포함해 `buffer`가 허용하는 모든 길이에
대해 인덱스 범위, 정수 안전성, 두 반복문의 종료와 사후조건을 검사합니다.

### 삽입 정렬 독립 재검사

```sh
out/jihoop build jproof --offline
out/jihoop check --vc-core out/sort.jvir examples/verified_insertion.jhp
out/jihoop check --vc-proof out/sort.jvc examples/verified_insertion.jhp
out/jproof out/sort.jvc out/sort.jvir
out/jihoop test insertion-replay insertion-forged
```

검증할 프로그램을 신뢰할 수 있는 환경에서 빌드해 [Core 사본](separation.md)을
보관하세요. 가져온 정렬 함수도 파일에 들어갑니다. `jproof`는 빈 접두 구간과
초기 커서 `j == i`, 두 반복문의 불변식과 종료 척도, 한 칸씩 이동하는 과정,
모든 반환 경로에서 전체 구간의 정렬이 끝났는지를 확인합니다.

독립 검사기는 각 경로의 실제 바이트 오프셋과 비교, 읽기, 쓰기를 실행
순서대로 따라가며 이웃한 두 워드의 값을 추적합니다. 갱신 후 두 값은
순서에 맞아야 하며 원래 두 원소를 유지하거나 교환해야 합니다.
비교할 쌍 `B C`와 양옆을 `A B C D`라 두면 기존 불변식에서 `A <= B`,
`C <= D`, `B <= D`를 얻습니다. 검사기는 새 오른쪽 값이 `A` 이상이고
`D` 이하인지 확인합니다. 이웃이 없는 경계에서는 부호 있는 워드의
최솟값과 최댓값으로 빈자리를 채울 수 있습니다. 이 지역 조건으로 새 연결과
뒤쪽 구간의 순서를 증명한 뒤 해당 단계의 가정을 버립니다.

### 정리에서 정렬된 결과 사용하기

`int_model(insertion_sort)(a, n)`은 반환한 길이와 갱신된 조회 함수의 쌍입니다.
삽입 정렬의 `int_spec`은 세 증명을 묶은 타입을 반환합니다.
`certificate(insertion_sort)`에 초기 조회 함수 `a`와 길이 `n`, 길이가 허용
범위 안에 있다는 증명을 전달합니다.

```jihoop check
import std.verified.buffer { insertion_sort }

theorem sortedResult(a: Int64 -> Int64, n: Int64, ok: int_requires(insertion_sort)(a, n))
    -> int_spec(insertion_sort)(a, n, int_model(insertion_sort)(a, n)) {
    certificate(insertion_sort)(a, n, ok)
}

theorem firstTwo(a: Int64 -> Int64)
    -> Path(Bool, snd(int_model(insertion_sort)(a, 2))(0)
        <= snd(int_model(insertion_sort)(a, 2))(1), true) {
    fst(snd(sortedResult(a, 2, refl)))(0, 1, refl)
}
```

`c = sortedResult(a, n, ok)`라 두면 다음과 같이 각 증명을 꺼낼 수 있습니다.

- `fst(c)`는 일반 반환값에 관한 사후조건을 증명합니다.
- `h`가 `0 <= i && i <= j && j < n`의 증명일 때 `fst(snd(c))(i, j, h)`는
  정렬 후 `i`번째 값이 `j`번째 값 이하임을 증명합니다.
- `p = snd(snd(c))`에서 두 인덱스 함수를 얻습니다. `fst(p)`는 정렬 전 위치를
  정렬 후 위치에 대응시키며 `fst(snd(p))`는 반대 방향으로 대응시킵니다.
  `snd(snd(p))`에는 양방향 모두에서 대응 위치가 범위 안에 있고, 반대 함수를
  적용하면 원래 위치로 돌아오며, 대응하는 두 값이 같다는 증명이 있습니다.

두 함수는 계산되지 않는 불투명한 항입니다. 버퍼 안에서 순열을 이루므로
값이 같아도 서로 다른 두 위치가 하나로 합쳐질 수 없습니다. 일반 증명서는
같은 키의 상대 순서와 `[0, n)` 밖의 값을 보장하지 않습니다.
[실행 예제](../../examples/verified_insertion.jhp)에서는 `calc`로 단사성을 보이고,
`omega`로 첫 번째 출력값이 모든 입력값 이하임을 보입니다. `jproof`는 내장된
JVC를 먼저 재검사하고 나서 증명서의 타입을 재구성합니다.

```sh
out/jihoop check --cubical-proof out/sort.jcube examples/verified_insertion.jhp
out/jihoop check --cubical-goals out/sort.jgoals examples/verified_insertion.jhp
out/jproof out/sort.jcube out/sort.jgoals
```

### 같은 키의 상대 순서 보존하기

`ensures sorted(a)` 다음에 `ensures stable_permutation(a, old(a))`를 쓰면
정렬의 안정성까지 검증합니다. 이웃한 두 원소를 바꿀 때 상대 순서가
뒤집힐 수 있는 것은 그 둘뿐입니다. 컴파일러와 `jproof`는 두 원소를
교환하는 경로마다 교환 직전의 왼쪽 값이 오른쪽 값보다 엄격히 컸다는
증명을 요구합니다. 따라서 키가 같은 두 원소는 서로를 앞지를 수 없습니다.

`left > right`를 `left >= right`로 바꿔 보세요. 정렬 결과의 값은 같지만
같은 키끼리 교환하는 경로에서 안정성 검증이 실패합니다.
일반 `ensures permutation(a, old(a))` 조건은 이 구현도 허용합니다.

[표준 삽입 정렬](../../lib/std/verified/buffer.jhp)에서
`certificate(insertion_sort, stable)`은 종속쌍을 반환합니다. 첫째 성분은
기존의 `certificate(insertion_sort)`입니다. 둘째 성분은 같은 키를 가진
입력 위치에 **바로 그 증명의 순방향 함수**를 적용한 결과도 엄격히
증가함을 보입니다. 대응하는 명세는 `int_spec(insertion_sort, stable)`입니다.
두 형태 모두 같은 `ireceipt` 증명 하나를 사용합니다.

```jihoop check
import std.verified.buffer { insertion_sort }

theorem complete(a: Int64 -> Int64, n: Int64, ok: int_requires(insertion_sort)(a, n))
    -> int_spec(insertion_sort, stable)(a, n, int_model(insertion_sort)(a, n)) {
    certificate(insertion_sort, stable)(a, n, ok)
}

def image(a: Int64 -> Int64, n: Int64, ok: int_requires(insertion_sort)(a, n)) -> Int64 -> Int64 {
    fst(snd(snd(certificate(insertion_sort)(a, n, ok))))
}

theorem ties(a: Int64 -> Int64, n: Int64, ok: int_requires(insertion_sort)(a, n), i: Int64, j: Int64,
    h: Path(Bool, 0 <= i && i < j && j < n && a(i) == a(j), true))
    -> Path(Bool, image(a, n, ok)(i) < image(a, n, ok)(j), true) {
    snd(certificate(insertion_sort, stable)(a, n, ok))(i, j, h)
}
```

[전체 예제](../../tests/stable.jhp)는 첫째 성분이 기존 증명과 일치함을
`refl`로 증명합니다. 크기가 2이고 두 키가 같은 배열에서는 `omega`와
위치의 범위 조건으로 원래 두 원소가 각각 `0`번과 `1`번 자리에 남아 있음을
보입니다.

```sh
out/jihoop check --cubical-proof out/stable.jcube tests/stable.jhp
out/jihoop check --cubical-goals out/stable.jgoals tests/stable.jhp
out/jproof out/stable.jcube out/stable.jgoals
out/jihoop test stability stability-errors stability-forged
```

### 안정 정렬에서 위치가 유일한 이유

[`std.verified.stability`](../../lib/std/verified/stability.jhp)로 반환 타입이
다른 두 함수가 같은 입력을 어떻게 정렬하는지 비교할 수 있습니다.
`stableView(certificate(insertion_sort, stable)(a, n, ok))`는 정렬 순서,
순열, 같은 키의 순서를 보존한다는 증명을 모읍니다. 결과 타입은
`Stable(n, a, b)`이며 `b`는 정렬 후의 조회 함수입니다.

같은 `n`과 `a`에 대한 두 증명 `c`와 `e`가 있을 때 `0 <= i && i < n`의
증명 `live`가 있으면 다음 세 가지를 비교할 수 있습니다.

| 보조정리 | 두 정렬에서 일치하는 값 |
| --- | --- |
| `rankUnique(c, e, i, live)` | 원래 `i`번 원소가 옮겨 간 위치 |
| `originUnique(c, e, i, live)` | 정렬 후 `i`번 원소의 원래 위치 |
| `sortedUnique(c, e, i, live)` | 정렬 후 `i`번 위치에 저장된 값 |

두 원소의 앞뒤가 바뀌려면 양쪽 출력이 모두 정렬되어 있으므로 키가 같아야
합니다. 이때 안정성에 의해 원래 순서가 유지됩니다. 따라서
`rank(e)(origin(c)(i))`는 `i`에 대해 엄격히 증가합니다.
[구간 귀납법](kernel.md#부호-있는-정수-구간에서의-귀납법)으로 이 위치가 `i` 이상임을 보이고
`c`와 `e`를 바꾸면 반대쪽 부등식도 얻습니다.

이미 정렬된 입력에서 `unchanged`는 항등 순열을 만듭니다. 키가 중복되어도
각 위치는 그대로입니다. 특히 `sortedOrder(c)`가 첫 번째 출력의 정렬 순서를
증명하므로 안정 정렬을 한 번 더 해도 모든 위치가 유지됩니다.

```jihoop check
import std.verified.stability { Stable, Ordered, rank, rankUnique, unchanged }

theorem fixed(n: Int64, a: Int64 -> Int64, b: Int64 -> Int64,
    c: Stable(n, a, b), order: Ordered(n, a), i: Int64,
    live: Path(Bool, 0 <= i && i < n, true)) -> Path(Int64, rank(c)(i), i) {
    rankUnique(c, unchanged(n, a, order), i, live)
}
```

### 정렬 전후의 중복 위치 대응

[실행 예제](../../examples/verified_matches.jhp)는 순서가 뒤섞인 쓰기 가능
슬라이스에 [`sort_equal_range`](../../lib/std/verified/matches.jhp)를
호출합니다. `[3, 1, 3, 2]`에서 키 `3`을 찾으면 정렬 전 위치 `0`, `2`와
반환 구간 안의 위치 `2`, `3`이 일대일로 대응합니다. 위의 안정성 증명까지
적용하면 `0`의 대응 위치가 `2`의 대응 위치보다 앞선다는 것도 알 수 있습니다.

임의의 초기 조회 함수 `a`와 유효한 길이 `n`, 부호 있는 정수 `key`를
생각해 봅시다. `ready`는 `insertion_sort`의 출력에서 `equal_range`에
필요한 정렬 조건을 도출합니다. 이 출력에 검색 모델을 적용해 얻은 구간을
`[lo, hi)`라 두면 `correspondence`는 두 위치 타입의 동치를 증명합니다.

| 정렬 전 | 정렬 후 |
| --- | --- |
| `0 <= i && i < n && a(i) == key` | `lo <= j && j < hi` |

`intoRange`는 키가 있던 위치마다 정렬 후 위치를 찾습니다. `fromRange`는
검색 결과의 경계 조건으로 구간 안의 모든 위치에 대응하는 원래 위치가 있음을
보입니다. 양쪽 모두 반대 함수를 적용하면 출발한 인덱스로 돌아온다는
증명을 제공합니다. 두 타입이 모두 비어 있어도 성립합니다.

[`std.verified.positions`](../../lib/std/verified/positions.jhp)의
`Positions(P)`는 인덱스와 `P(i)`가 참이라는 증명의 쌍입니다.
`Maps(P, Q, f, g)`는 선택된 인덱스에서 `f(i)`가 `Q`를 만족한다는 증명과
`g(f(i))`에서 `i`로 가는 경로를 요구합니다. `positionEquiv`는 양방향
증명으로 쌍 전체의 역함수 법칙을 보입니다. 불리언 증명의 유일성은
경로 귀납법으로 증명합니다. 예제의 `reindex`는 `Glue`를 이용해 동치에서
타입 사이의 경로를 만들고, `moved`는 이 경로를 따른 운반이 같은
순방향 함수를 적용함을 보입니다.

래퍼와 개별 함수의 모델을 구분해야 합니다. `composed`는 두 모델의
합성이 `int_spec(sort_equal_range)`를 만족함을 보입니다. `partition`은
래퍼 자신의 증명서를 사용해 갱신된 슬라이스의 인덱스를 분류합니다.
래퍼 모델은 불투명합니다. 여기서 `correspondence`는 두 모델의 합성에 관한
정리입니다. [아래 비교](#한-번에-호출한-결과와-따로-호출한-결과-비교)에서는
관찰한 값이 같음을 경로로 증명합니다. 실행 함수는 슬라이스를
갱신하고 구간만 반환합니다. 순열을 나타내는 두 함수는 증명 항이며,
독립 재검사는 증명서에 담긴 Core를 검사합니다.

래퍼 자체의 안정 순열도 증명할 수 있습니다. `ensures sorted(a)` 다음에
`ensures stable_permutation(a, old(a)) by call`을 쓰면 모든 쓰기를
[검증된 전체 버퍼 정렬](separation.md)에 위임합니다. 따라서 다른 검증
함수에서도 정렬 결과를 사용할 수 있습니다. 갱신한 각 값의 원래 위치를
찾으려면 래퍼의 강화된 증명서를 직접 사용하세요.

```jihoop check
import std.verified.matches { sort_equal_range }

theorem complete(n: Int64, a: Int64 -> Int64, key: Int64, ok: int_requires(sort_equal_range)(n, a, key))
    -> int_spec(sort_equal_range, stable)(n, a, key, int_model(sort_equal_range)(n, a, key)) {
    certificate(sort_equal_range, stable)(n, a, key, ok)
}
```

`c = complete(n, a, key, ok)`일 때 일반 증명서는 `fst(fst(c))`입니다.
`snd(fst(c))`에는 정렬 증명과 두 순열 함수가 있고 `snd(c)`는 같은 순열의
안정성을 증명합니다. 구간을 관찰하는 모든 위치에 동일한 두 함수가
적용됩니다. [재검사 예제](../../tests/delegated_sort.jhp)는 이 투영이
기존 인터페이스와 일치함도 확인합니다.

[플레이그라운드](https://jihoop-lang.github.io/jihoop/?example=verified_matches#playground)에서
끝점까지 포함해 보세요. `hi`가 `n`일 수 있으므로 역방향 증명에서 인덱스가
유효한 범위 안에 있다는 조건을 증명할 수 없습니다.

```sh
out/jihoop run examples/verified_matches.jhp
out/jihoop check --cubical-proof out/matches.jcube examples/verified_matches.jhp
out/jihoop check --cubical-goals out/matches.jgoals examples/verified_matches.jhp
out/jproof out/matches.jcube out/matches.jgoals
out/jihoop test matches match-errors match-replay
```

## 한 번에 호출한 결과와 따로 호출한 결과 비교

[`std.verified.agreement`](../../lib/std/verified/agreement.jhp)는
`sort_equal_range`를 호출한 결과와 `insertion_sort` 다음에 `equal_range`를
호출한 결과가 관찰 가능한 범위에서 같음을 증명합니다. 두 프로그램의 검증된
계약을 사용합니다. 유효한 모든 길이에 적용되며 빈 슬라이스, 찾는 키가 없는
경우, 같은 키가 여러 개인 경우도 포함합니다.

- `sameRank`와 `sameOrigin`은 각각 정방향과 역방향의 위치가 일치함을 보입니다.
- `sameOutput`은 정렬된 값이 일치함을 보입니다. 세 정리 모두
  `0 <= i && i < n`의 증명이 필요합니다. 슬라이스 밖에서는 조회 함수의
  값이 명세에 정해져 있지 않습니다.
- `sameRange`는 양쪽이 반환하는 두 경계의 쌍이 같음을 보입니다. 먼저 한쪽
  출력에 대한 구간 분할 증명을 다른 쪽으로 옮깁니다. 각 분할 조건을 상대편
  경계에 적용하면 양방향 부등식을 얻습니다. 경계가 `n`과 같을 때도 그 위치의
  원소를 읽을 필요가 없습니다.

경로에서 하한을 꺼내 두 구간의 시작 위치를 비교할 수 있습니다.

```jihoop check
import std.verified.agreement { inserted, sameRange }
import std.verified.buffer { insertion_sort }
import std.verified.locations { span }
import std.verified.ranges { equal_range }

theorem start(n: Int64, a: Int64 -> Int64, key: Int64, ok: int_requires(insertion_sort)(a, n))
    -> Path(Int64, fst(span(n, a, key)), fst(int_model(equal_range)(n, inserted(n, a), key))) {
    path t => fst(sameRange(n, a, key, ok)(t))
}
```

[실행 예제](../../examples/verified_agreement.jhp)의 `agreement`는 네 경로를
하나로 묶습니다. `matches`는 양쪽 반환 구간에 속하는 위치 타입 사이의
경로입니다. 위치를 이 경로를 따라 수송해도 인덱스가 그대로라는 사실을
`sameIndex`에서 `refl`로 확인합니다. `sameSource`는 같은 키가 여러 개라도
수송한 위치가 원본에서 같은 원소를 가리킨다고 증명합니다.

[실습](https://jihoop-lang.github.io/jihoop/?example=verified_agreement#playground)에서
`[3, 1, 3, 2]`에 키 `3`을 검색하면 두 방식 모두 `1 2 3 3`과 `[2, 4)`를
얻습니다. 따로 검색할 때만 키를 0으로 고정해 보세요. 두 검색 결과가 다를 수
있어 경로의 끝점 `i1`에서 증명이 실패합니다.

```sh
out/jihoop run examples/verified_agreement.jhp
out/jihoop check --cubical-proof out/agreement.jcube examples/verified_agreement.jhp
out/jihoop check --cubical-goals out/agreement.jgoals examples/verified_agreement.jhp
out/jproof out/agreement.jcube out/agreement.jgoals
out/jihoop test sort-agreement agreement-errors agreement-replay
```

## 정렬 전 원본 위치 열거

[예제](../../examples/verified_locations.jhp)에서
`[7, 42, 7, 9, -4, 7, -4]`의 복사본을 정렬하면 `7` 세 개가
`[2, 5)`에 놓입니다. 원본을 왼쪽부터 훑으면 `0 2 5`가 출력됩니다.
정렬된 구간의 각 위치에는 원본의 어느 인덱스가 대응할까요?

| 정렬 후 위치 | 2 | 3 | 4 |
| --- | --- | --- | --- |
| 원본 인덱스 | 0 | 2 | 5 |

[`std.verified.locations`](../../lib/std/verified/locations.jhp)는
`certificate(sort_equal_range, stable)`을 직접 사용합니다. `occurrences`는
래퍼 자체가 반환한 구간 `[lo, hi)`와 원본에서 키가 있는 모든 위치가
`originalIndex`와 `sortedIndex`로 일대일 대응함을 증명합니다. 역함수
법칙에 따라 같은 인덱스가 두 번 나오지 않고, 안정성에 따라 순서가 뒤집히지
않습니다. 이로부터 `increasing`은 원본 인덱스가 엄격하게 증가함을
보입니다. `endpoints`는 래퍼가 갱신한 슬라이스에 `lower_bound`와
`upper_bound`를 적용하면 각각 `lo`와 `hi`가 나옴을 증명합니다.

`Cursor`는 다음에 읽을 정렬 후 위치 `j`와 원본의 검색 시작점 `start`를
연결합니다. 구간 안에서 `j`보다 앞선 위치들의 원본 인덱스는 모두
`start`보다 작습니다. `j < hi`이면 `j`의 원본 인덱스는 `start` 이상입니다.

| 정리 | 보장 |
| --- | --- |
| `begin` | 빈 구간도 `(lo, 0)`에서 시작할 수 있습니다. |
| `current` | `j < hi`이면 `next_match`가 `originalIndex(j)`를 반환합니다. |
| `step` | `i`에서 키를 찾은 후 `(j + 1, i + 1)`로 이동해도 커서 조건이 유지됩니다. |
| `finish` | `j == hi`이면 다음 검색이 원본 길이를 반환합니다. |

첫 두 정리를 조합하면 비어 있지 않은 구간의 첫 위치를 찾을 수 있습니다.

```jihoop check
import std.verified.matches { sort_equal_range }
import std.verified.locations { span, originalIndex, next_match, begin, current }

theorem first(n: Int64, a: Int64 -> Int64, key: Int64, ok: int_requires(sort_equal_range)(n, a, key),
    one: Path(Bool, fst(span(n, a, key)) < snd(span(n, a, key)), true))
    -> Path(Int64, int_model(next_match)(n, a, key, 0), originalIndex(n, a, key, ok)(fst(span(n, a, key)))) {
    current(n, a, key, ok, fst(span(n, a, key)), 0, begin(n, a, key, ok), one)
}
```

[검색 함수](../../lib/std/verified/scan.jhp)는 정렬 없이 실행할 수 있습니다.
두 결과의 대응은 검증된 함수들의 부호 있는 정수 모델에서 증명합니다.
순열 함수는 실행 전에 지워집니다. 예제의 `main`은 원본을 보존하고
복사본을 정렬하는 일반 호출자입니다.
[플레이그라운드](https://jihoop-lang.github.io/jihoop/?example=verified_locations#playground)에서
첫 번째 키를 찾은 자리부터 다시 검색해 보세요. 두 번째 위치에 관한
증명이 실패합니다.

```sh
out/jihoop run examples/verified_locations.jhp
out/jihoop check --lib --cubical-proof out/loc.jcube lib/std/verified/locations.jhp
out/jihoop check --lib --cubical-goals out/loc.jgoals lib/std/verified/locations.jhp
out/jproof out/loc.jcube out/loc.jgoals
out/jihoop test locations scan-errors location-errors location-replay
```

## 커널 재검사와 한계

```sh
out/jihoop check --cubical-stats examples/verified_bst.jhp
```

- `heap certificates`는 경로별 소유권 기록을 재검사한 횟수입니다. 커널의
  불리언 소거와 경로 동등성 검사로 새 자원의 고유성, 사용 시점의 유효성,
  소유권 이전과 미반환 자원 유무를 검사합니다.
- 탐색 트리는 임의의 조회 키를 루트 및 변경 키와 비교한 순서별로 나눕니다.
  자식의 원소 포함 여부를 불리언으로 두고, 갱신 후의 포함 관계와 좌우 경계를
  커널에서 확인합니다. 정렬에서는 임의의 기준값을 넘는지 여부로 네 이웃 값을
  표현해 16가지 경우에서 불변식 보존을 재검사합니다.
- 검증기는 최적화 전 Core에서 실제 분기와 메모리 접근을 따라갑니다. 소스 변환,
  경로와 증거의 연결, 귀납 규칙 및 표준 힙 구현은 신뢰합니다. 구조적 힙 증명은
  재사용 가능한 `certificate(f)` 항을 생성하지 않습니다. 일반 호출자는 사전조건을 지켜야 하고
  실행에 충분한 메모리와 스택이 필요합니다.
- 포인터 반환은 [스택 연산](separation.md)을 포함한 구조 연산과 보조 함수에 한정됩니다. 삽입 정렬은
  위의 이중 반복문과 이웃 비교·교환을 지원하며 내부 함수 호출은 허용하지 않습니다.
  다른 정렬 알고리즘, 임의의 힙 술어 문법, 공유 그래프와 상호 재귀는 범위 밖입니다.
