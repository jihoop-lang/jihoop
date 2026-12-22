# 메모리 귀납 증명

[배열과 셀 검증](memory.md)을 확장해 실행 시 길이가 정해지는 배열과 재귀적
자료구조를 검증합니다. 다음 예제들은 외부 SMT 솔버 없이 검사할 수 있습니다.

## 임의 길이 버퍼

[examples/verified_buffer.jhp](../../examples/verified_buffer.jhp)

```jihoop check
import "@std/arena.jhp" { arena, alloc_array, release }

verified fn fill(a: *i64, n: i64, x: i64) -> i64
    requires buffer(a, n)
    ensures filled(a, n, x)
    ensures result == n
{
    var i = 0
    while i < n
        invariant 0 <= i && i <= n
        invariant filled(a, i, x)
        decreases n - i
    {
        a[i] = x
        i += 1
    }
    i
}

verified fn reset(a: *i64, n: i64) -> i64
    requires buffer(a, n)
    ensures filled(a, n, 0)
    ensures result == n
{
    fill(a, n, 0)
}
```

`buffer(a, n)`은 연속된 `i64` 원소 `n`개에 대한 독점 권한입니다.
길이는 음수가 아니며, 0이면 접근할 수 있는 원소가 없습니다. 호출자는 초기화된
저장 공간과 정렬 요건을 보장해야 합니다. 바이트 크기가 부호 있는 64비트 정수와
대상 주소 공간에 들어가야 합니다. 함수 하나에 버퍼 하나를 지정할 수 있습니다.

`filled(a, i, x)`는 `0 <= i <= n`이고 `[0, i)`의 모든 원소가 `x`라는
뜻입니다. 검증기는 임의의 음이 아닌 위치 `k`를 택합니다. 처음에는 빈 구간이라
조건이 성립합니다. `a[i] = x`에서 경계를 증명한 다음 `k == i`인 경우에만
관찰한 값을 바꿉니다. 따라서 다음 반복에는 `[0, i+1)` 전체가 조건을 만족합니다.
`n - i`가 매번 감소하고 종료 시 `i == n`이므로 모든 원소가 `x`입니다.
대입 값을 바꾸면 불변식 보존 단계가 실패합니다.

같은 시작 주소로 더 짧은 구간을 넘길 수 있습니다. `reset`은 `fill`의 사후조건을
사용합니다. 검증기는 짧은 호출 뒤의 나머지 구간이나 관찰 위치 밖의 반복된 읽기
사이의 관계를 잊을 수 있습니다. `filled`는 별도 `invariant` 또는 `ensures`
절로 씁니다. 버퍼 계약에서는 매개변수만 참조하는 `ghost` 정의를 쓸 수 있습니다.
진입 값 저장, 다른 셀 매개변수, 지역 주소 획득과 함께 쓸 수
없습니다. 이 증명에는 값 배열의 32원소 제한이 없습니다.

## 동적 셀

[examples/verified_heap.jhp](../../examples/verified_heap.jhp)

```jihoop check
import "@std/heap.jhp" { new_cell, free_cell }

verified fn exchange(p: *i64, q: *i64) -> i64
    requires owns(p) ** owns(q)
    ensures *p == old(*q) && *q == old(*p) && result == *p
{
    let x = *p
    *p = *q
    *q = x
    *p
}

verified fn choose(a: i64, b: i64) -> i64
    ensures result >= a && result >= b
    ensures result == a || result == b
{
    let p = new_cell(a)
    let q = new_cell(b)
    if *p < *q { exchange(p, q) }
    let answer = *p
    free_cell(q)
    free_cell(p)
    answer
}
```

`new_cell(x)`가 반환하면 `x`로 초기화된 새 셀을 소유합니다. `exchange`가
두 셀의 권한을 돌려주면 `free_cell`로 각 셀을 정확히 한 번 해제해야 합니다.
모든 별칭은 같은 할당을 가리킵니다. 같은 주소를 다시 할당해도 이전 별칭은
유효해지지 않습니다. 검증기는 해제 후 읽기와 쓰기, 이중 해제, 빌린 셀 해제,
반환 경로의 누수를 거부합니다.

## 리스트와 트리의 분리 논리

[examples/verified_shapes.jhp](../../examples/verified_shapes.jhp)

```jihoop check
import "@std/heap.jhp" { ListNode, TreeNode, cons, fork_tree, free_list_node, free_tree_node }

verified fn clear_list(p: *ListNode) -> i64
    requires list(p)
    ensures zeros(p)
    ensures result == 0
{
    if p == null { return 0 }
    p.value = 0
    clear_list(p.next)
}

verified fn drop_list(p: *ListNode) -> i64
    requires list(p)
    ensures emp()
    ensures result == 0
{
    if p == null { return 0 }
    let tail = p.next
    free_list_node(p)
    drop_list(tail)
}

verified fn clear_tree(p: *TreeNode) -> i64
    requires tree(p)
    ensures zeros(p)
    ensures result == 0
{
    if p == null { return 0 }
    clear_tree(p.left)
    p.value = 0
    clear_tree(p.right)
}

verified fn drop_tree(p: *TreeNode) -> i64
    requires tree(p)
    ensures emp()
    ensures result == 0
{
    if p == null { return 0 }
    drop_tree(p.left)
    drop_tree(p.right)
    free_tree_node(p)
    0
}

verified fn demo(x: i64) -> i64
    ensures result == 0
{
    let xs = cons(x, cons(1, null))
    let t = fork_tree(x, fork_tree(1, null, null), fork_tree(2, null, null))
    clear_list(xs)
    clear_tree(t)
    drop_list(xs)
    drop_tree(t)
}
```

`list(p)`와 `tree(p)`는 유한하고 순환이 없는 구조 전체를 소유합니다.
`null`인 경우 소유한 메모리가 없습니다. 비어 있지 않은 리스트는 루트 노드와
`list(p.next)`로 분리됩니다. 트리는 루트와 `tree(p.left)`, `tree(p.right)`로
분리됩니다. 각 부분은 서로 겹칠 수 없습니다. `cons`와 `fork_tree`는 자식의
소유권을 가져와 새 구조 하나를 만듭니다. 동일한 트리를 양쪽에 넣으면 실패합니다.

널 검사를 하면 검증기가 루트와 자식의 소유권을 구분합니다. 직접 자식에 대한
자기 호출에만 귀납 가정을 적용합니다. 왼쪽을 처리하는 동안 오른쪽은 그대로
유지됩니다. 링크는 읽기 전용이며 노드의 `value`는 변경할 수 있습니다.
재귀 계약은 표준 노드 포인터 하나를 받고 `i64`를 반환합니다.

- `ensures list(p)` 또는 `ensures tree(p)`는 원래 구조의 소유권을 돌려줍니다.
- `ensures zeros(p)`는 구조를 유지하며 모든 노드의 값이 0임을 추가로 증명합니다.
  `clear_tree`에서 오른쪽 재귀 호출을 생략하면 자식에 대한 증명이 실패합니다.
- `ensures emp()`는 넘겨받은 구조를 모두 소비합니다. `free_list_node`와
  `free_tree_node`는 해당 노드만 해제합니다. 부모를 먼저 해제하려면 `drop_list`처럼
  자식 포인터를 미리 저장해야 합니다.

## 한도와 신뢰 범위

[표준 힙 모듈](../../lib/std/heap.jhp)은 객체마다 별도의 페이지 매핑을 사용합니다. 일반 호출자는
유효한 입력, 소유권, 올바른 해제 함수를 직접 보장해야 합니다. 아레나의 객체를
이 모듈로 해제하면 안 됩니다. 할당 실패 시 프로그램이 중단됩니다.

[기호 검증](symbolic.md)의 작업량 한도와 경로당 독립 정수 32개 제한이 적용됩니다.
검증 경로 하나에서 셀 할당은 32회, 노드 생성은 28회까지 추적합니다. 입력 구조의
깊이에는 이 제한이 없습니다. 충분한 스택과 메모리를 가정합니다. 동적 할당과
해제를 포함한 반복문에는 `unroll`이 필요합니다. 공유 그래프와 상호 재귀는 지원하지 않습니다.
사용자 정의 재귀 술어, 소유권 이전, 리스트 링크 변경과 힙 증거 재검사는
[구조적 증명](structural.md)을 참고하세요.

검증 대상은 최적화 전 Core입니다. 커널이 산술 증거를 재검사합니다. 관찰 위치의
처리, 분리 논리 규칙, 소스 변환, 설치된 표준 힙 모듈과 운영체제의 메모리 동작을
신뢰합니다. 기계어의 정확성은 검증 범위 밖입니다.
