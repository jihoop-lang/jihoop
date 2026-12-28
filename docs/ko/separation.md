# 분리 논리와 독립 검증기

`.jsl`에는 힙에 대한 명제와 증명 단계를 함께 씁니다. `jihoop prove`가 공간
자원을 찾아 증명서를 만들면 `jproof`가 기록된 선택을 하나씩 검사합니다.
두 도구 모두 외부 SMT 솔버가 필요 없습니다. 저장소 루트에서 실행하세요.

```sh
out/jihoop build jproof --offline
out/jihoop prove examples/separation.jsl -o out/logic.jpc
out/jproof out/logic.jpc
out/jproof out/logic.jpc examples/separation.jsl
```

두 번째 검증 명령에 원본을 넘기면 주석과 공백을 제외한 선언과 증명 단계도
일치하는지 확인합니다. 원본 없이 실행하면 증명서 안에 들어 있는 명제를 검사합니다.
검증기는 컴파일러를 호출하거나 Core 코드를 불러오지 않습니다. 두 도구는
[분리 논리 규칙](../../proof/separation.jhp)을 공유합니다.

## 귀납 증명 작성하기

[전체 예제](../../examples/separation.jsl)는 두 리스트 표현의 관계, 프레임 규칙,
세 자식이 있는 트리 해제와 두 셀 교환을 증명합니다.

```jsl
// A value and a tail pointer per node. The base case owns no memory.
predicate Chain {
    empty = nil;
    link = cell(_, Chain);
}
predicate List {
    stop = nil;
    more = cell(_, List);
}
predicate Rose {
    leaf = cell(_);
    fork = cell(_, Rose, Rose, Rose);
}

lemma convert(x) requires Chain(x) ensures List(x) {
    unfold Chain(x) {
        case empty() { fold List(x) by stop(); }
        case link(v, t) {
            induct convert(t);
            fold List(x) by more(v, t);
        }
    }
}

lemma framed(x, p, v)
    requires cell(p, v) ** Chain(x)
    ensures List(x) ** cell(p, v)
{
    apply convert(x);
}

proc dispose(x) requires Rose(x) ensures emp {
    unfold Rose(x) {
        case leaf(v) { free cell(x, v); }
        case fork(v, a, b, c) {
            free cell(x, v, a, b, c);
            induct dispose(a);
            induct dispose(b);
            induct dispose(c);
        }
    }
}

proc swap(p, q, a, b)
    requires cell(p, a) ** cell(q, b)
    ensures cell(p, b) ** cell(q, a)
{
    read cell(p, a);
    alloc tmp = cell(a);
    write cell(p, a) as cell(p, b);
    read cell(tmp, a);
    write cell(q, b) as cell(q, a);
    free cell(tmp, a);
}
```

- `emp`는 빈 힙, `nil(x)`는 빈 힙과 널 주소, `cell(x, a, b)`는 주소 `x`에
  값 `a`와 `b`가 있는 레코드 하나의 독점 소유권입니다. `**`는 힙을 겹치지
  않는 부분으로 나눕니다. 필드 `_`는 그 값이 가리키는 자원의 소유권을 요구하지 않습니다.
- `predicate`는 최소 고정점입니다. 각 생성자는 `nil` 또는 `cell(...)`로
  정의합니다. 필드에는 앞서 선언한 술어나 자기 자신을 쓸 수 있습니다.
  자기 자신을 참조하지 않는 기저 생성자가 하나 이상 필요합니다.
- `unfold`는 선언 순서대로 모든 경우를 증명합니다. 필드 이름은 각 경우에 새로
  도입합니다. 각 분기가 사후조건 전체를 증명하므로 `unfold`가 블록의 마지막
  단계입니다. `fold ... by ...`는 해당 레코드와 자식 자원을 소비합니다.
- `lemma`는 힙을 그대로 두고 명제의 함의를 보입니다. `apply`는 이미 증명된
  규칙의 사전조건만 소비하고 나머지를 보존합니다. `induct`는 현재 규칙을
  첫 사전조건의 엄격한 하위 구조에 적용합니다. 다시 접거나 호출로 바뀐 자원에는
  이 귀납 가정을 쓸 수 없습니다.
- `proc`는 추상 힙 명령의 사전·사후조건을 검증합니다. `read`, `write`, `free`에는
  현재 레코드가 필요합니다. `write`는 주소와 필드 수를 유지해야 합니다.
  `alloc`은 새 이름을 도입합니다. `forget nil(x)`로 널 사실을 버릴 수 있습니다.
  반환 시 사후조건 밖의 자원이 남으면 실패합니다. `proc`의 명령은 증명 모델에서만
  실행되며 `.jhp` 함수와 자동으로 연결되지 않습니다.

## 검증된 표준 자료구조

[실행 예제](../../examples/verified_library.jhp)를 `out/jihoop run examples/verified_library.jhp`로
실행할 수 있습니다. `import std.verified`로 모듈을 선택하면 컴파일러가 각
`pub verified fn`의 본문을 검증합니다. 필요한 하위 모듈만 가져와도 됩니다.

```jihoop check
import std.verified as verified

verified fn swap_back(a: i64, b: i64) -> i64
    ensures result == a
{
    var x = a
    var y = b
    verified.cell.exchange(&x, &y)
    verified.cell.exchange(&x, &y)
}

fn main() -> i64 {
    var root = verified.tree.insert(null, 5)
    root = verified.tree.insert(root, 3)
    root = verified.tree.erase(root, 5)
    let found = verified.tree.contains(root, 3)
    verified.tree.drop_tree(root)
    if found == 1 && swap_back(7, 0) == 7 { 0 } else { 1 }
}
```

| 모듈 | 연산과 호출 조건 |
| --- | --- |
| [list](../../lib/std/verified/list.jhp) | `push`는 머리 노드를 추가합니다. `pop`은 머리만 해제하고 꼬리를 반환합니다. 빈 리스트에서는 `null`을 반환합니다. `reverse`는 기존 노드를 뒤집습니다. `prepend_reverse`의 두 입력은 분리돼야 합니다. `clear_list`는 값을 0으로 만들고 `drop_list`는 전체를 해제합니다. |
| [tree](../../lib/std/verified/tree.jhp) | 엄격한 BST에서 `insert`와 `erase`는 갱신된 루트를 반환합니다. `contains`는 트리를 빌려 1 또는 0을 반환합니다. `join_ordered`는 두 트리의 모든 키가 순서대로 분리돼야 합니다. `drop_tree`는 전체를 해제합니다. 일반 트리용 `clear_tree`는 값을 0으로 만들므로 여러 노드의 엄격한 정렬이 깨집니다. |
| [buffer](../../lib/std/verified/buffer.jhp) | `fill`, `reset`, `insertion_sort`에는 길이가 음수가 아닌 유효한 연속 버퍼의 독점 권한이 필요합니다. |
| [interval](../../lib/std/verified/interval.jhp) | 검증한 중간값 계산으로 부호 있는 정수 구간에서 [양방향 귀납법](kernel.md#부호-있는-정수-구간에서의-귀납법)을 증명합니다. |
| [matches](../../lib/std/verified/matches.jhp) | `sort_equal_range`는 쓰기 가능 슬라이스를 제자리에서 정렬하고 주어진 키가 있는 구간을 찾습니다. |
| [functional](../../lib/std/verified/functional.jhp) | 구체화한 콜백으로 `i64` 슬라이스를 변환하고 검색하고 누적합니다. |
| [scan](../../lib/std/verified/scan.jhp) | `next_match`는 읽기 전용 슬라이스의 접미 구간을 검색합니다. `next_start`는 키를 찾은 위치의 다음 인덱스를 구합니다. |
| [stability](../../lib/std/verified/stability.jhp) | [안정 정렬의 유일성](structural.md#안정-정렬에서-위치가-유일한-이유)으로 중복된 키를 포함한 모든 값과 순열의 양방향 위치가 일치함을 보입니다. |
| [agreement](../../lib/std/verified/agreement.jhp) | [한 번에 호출한 결과와 따로 호출한 결과](structural.md#한-번에-호출한-결과와-따로-호출한-결과-비교)를 양쪽 경계와 모든 유효한 위치에서 비교합니다. |
| [transport](../../lib/std/verified/transport.jhp) | 두 구현의 결과를 잇는 경로로 [증명과 범위가 있는 인덱스를 재사용](kernel.md#함수-구현을-바꾼-뒤-증명-재사용하기)합니다. |
| [locations](../../lib/std/verified/locations.jhp) | [커서 정리](structural.md)는 원본 검색 결과를 안정 순열 및 두 이진 탐색의 경계와 연결합니다. |
| [cell](../../lib/std/verified/cell.jhp) | `exchange`는 서로 다른 두 쓰기 가능한 셀을 교환하고 첫 번째 셀의 새 값을 반환합니다. |

### 일반 함수에서 노드의 수명

`cons`와 `fork_tree`는 각각 [힙 노드](../../lib/std/heap.jhp) 하나를 할당합니다.
함수가 반환하는 모든 경로에서 노드를 해제하거나 소유권을 넘겨야 합니다.
`free_list_node`와 `free_tree_node`는 지정한 노드만 해제하므로 자식은 남습니다.
아래 예제에서 `reverse`는 두 노드를 그대로 두고 연결 방향만 바꿉니다.
새 머리 노드를 해제한 뒤에도 원래 머리 노드를 가리키던 포인터를 쓸 수 있습니다.

```jihoop check
import std.heap { cons, free_list_node }
import std.verified.list { reverse, drop_list }

fn main() -> i64 {
    let last = cons(7, null)
    let first = cons(3, last)
    let root = reverse(first)
    let ok = root == last && root.next == first
    free_list_node(root)
    drop_list(first)
    if ok { 0 } else { 1 }
}
```

컴파일러는 추적할 수 있는 연결을 따라가며 순환이나 자손 노드의 공유를 검사합니다.
구조 전체를 해제하면 각 노드를 가리키는 다른 포인터도 무효가 됩니다.
BST 갱신 중에는 노드가 교체될 수 있으므로 반환된 루트를 사용하세요.
컴파일 시점에 키 값을 알면 갱신 후에도 키의 정렬 순서를 추적할 수 있습니다.
사용자 정의 재귀 술어는 각 노드의 값이나 앞선 호출의 일치하는 사후조건으로
검사합니다.

일반 함수가 반환한 자료구조의 연결 관계를 호출 지점에서 알 수 없는 경우가 있습니다.
이때는 반환된 루트를 사용하고 `drop_tree`나 `drop_list`로 전체를 해제하세요.
개별 노드를 해제하려면 해당 노드의 할당을 따로 추적할 수 있어야 합니다.

일반 함수에서는 지역 할당과 호출 지점에서 파악할 수 있는 연결과 효과를 분석합니다.
연결 관계나 키 순서를 증명할 수 없으면 컴파일을 거부할 수 있습니다.
반복 횟수에 제한 없이 그래프를 만드는 루프의 불변식은 추론하지 않습니다.
분석 범위 밖의 호출자는 선언된 술어를 만족하는, 서로 분리된 유효한 입력을
제공해야 합니다. 일반 함수의 수명 검사는 컴파일할 때 수행하며 독립적으로
재검사하는 [구조적 증명](structural.md)에 경로를 추가하지 않습니다.

## Core에서 검증 조건 재구성하기

`--vc-proof`로 프로그램과 각 실행 경로에 대한 증거를 함께 내보냅니다.
[하한 탐색 예제](../../examples/verified_lower_bound.jhp)에는 가져온 탐색
함수와 호출 함수 두 개가 들어 있습니다. 각 호출 함수는 탐색 결과로 나뉜
두 구간 중 한쪽의 성질을 이용해 배열에서 읽은 값의 범위를 증명합니다.

```sh
out/jihoop build jproof --offline
out/jihoop check --vc-core out/bounds.jvir examples/verified_lower_bound.jhp
out/jihoop check --vc-proof out/bounds.jvc examples/verified_lower_bound.jhp
out/jproof out/bounds.jvc out/bounds.jvir
```

`--vc-core`는 일반 소스 검사가 끝나면 추가 산술 증거를 요청하지 않고 그래프
구조를 확인합니다. 검증하려는 프로그램을 신뢰할 수 있는 환경에서 빌드하고 `.jvir`를 보관하세요.
인자 두 개를 주면 `jproof`가 타깃 포인터 크기, 함수 목록, 계약, 명령과 반복문
주석이 정확히 일치하는지 확인합니다. `out/bounds.jvc`만 주면 그 파일에 들어
있는 프로그램을 검사합니다. 누군가 다른 올바른 프로그램으로 바꾸거나 계약을
약화한 경우 별도로 확보한 `.jvir`와 비교하면 알아낼 수 있습니다.

`--vc-core`와 `--vc-proof`로 내보내는 함수에는 256바이트 이하의 ASCII
이름을 붙입니다. 인자와 지역 변수에는 한글 등 유니코드 이름을 쓸 수 있습니다.

`JVC 1` 파일은 `end-core`까지 검증 대상 Core를 담습니다. 검증기는 나열된
함수를 모두 기호 실행합니다. 일반 호출의 대상은 앞서 선언된 함수입니다.
`decreases` 줄이 있는 함수는 진입 인자를 기준으로 종료 척도가 감소함을
증명한 뒤 자신을 호출할 수도 있습니다.

[검증 모듈](modules.md)에서 `fn idle() {}`처럼 `()`를 반환하는 프로시저는
함수 헤더에 결과 슬롯 수를 0으로 기록합니다. 버퍼가 없다면 헤더 바로
다음 줄에 `unit`을 명시해야 합니다. 이 표시로 검사기는 결과가 누락된
경우를 구별합니다. `()`를 반환할 때는 슬롯을 읽지 않으므로 빈 프레임에서도
`return 0 0`을 쓸 수 있습니다.

[상호 재귀](../../examples/verified_halves.jhp)에서 `mutual 2`는 바로 뒤에
나오는 두 함수를 한 그룹으로 묶습니다. 뒤에 선언된 함수는 같은 그룹 안에서만
호출할 수 있습니다. 검사기는 기호 실행을 시작하기 전에 실제 호출 대상의
선언에 맞춰 입력 슬롯과 결과 슬롯을 확인합니다. 각 함수는 성분 개수가 같은
척도를 선언해야 합니다. 그룹 안에서는 앞에 선언된 함수를 부르는 경우를
포함해 호출할 때마다 감소를 증명해야 합니다. `lex` 뒤에는 함수나 반복문의
사전식 척도에 쓰인 성분 개수가 옵니다. 출발점의
각 값이 음수가 아님을 증명하고, 앞 성분이 같은 경우 현재 성분이 증가하지
않는지 확인합니다. 앞 성분이 모두 같으면 마지막 성분은 엄격히 감소해야 합니다.

검증기는 분기별 가정을 재구성하고 부호 있는 정수 연산과 접근 범위,
호출 사전조건과 반환 시 사후조건을 검사합니다. 반복문은
먼저 불변식의 초기 성립을 확인합니다. 변경될 수 있는 값을 모두 잊은 뒤 다시
반복할 때 불변식이 보존되고 음수가 아닌 종료 척도가 감소하는지 증명합니다.
슬라이스는 임의의 인덱스 하나를 추적합니다. 읽기에 사용한 바이트 오프셋이
검사된 인덱스의 8배인지도 증명해야 합니다. 계약의 `old(a[i])`는 함수 진입
시점의 값입니다. 사전조건에서는 `a[i]`와 같고 반복문 불변식과 사후조건에서는
쓰기나 호출이 있어도 진입 시점의 값을 유지합니다. 호출되는 함수마다 자체 진입
시점의 값을 사용합니다.

[삽입 정렬](structural.md)에서 `sorted_permutation s`는 슬롯 `s`에 있는 유일한
쓰기 가능 버퍼를 가리킵니다. 반복문 표지 `prefix i`와 `inserting i j`는
정렬된 구간 끝과 커서가 들어 있는 슬롯을 나타냅니다. 재검사에서는 이웃한
두 원소를 직접 추적합니다. 이 방식에서는 호출, 반복문 펼치기와 임의의
버퍼 표본을 사용하는 식을 허용하지 않습니다. `stable_permutation s`
표지가 있으면 교환할 때마다 원래 왼쪽 키가 오른쪽 키보다 컸다는
`stable_swap` 증명도 필요합니다. 일반 `sorted_permutation s` 표지에서는
같은 키끼리의 교환도 허용합니다.

컴파일러와 `jproof`는 검증한 정렬 함수 호출 뒤의 [검색](symbolic.md)에서
경로별로 정렬 조건을 추적합니다. 정렬 호출의 실제 인자가 원래 버퍼의
시작점 0부터 끝까지 덮어야 합니다. 두 끝점은 아핀 식으로 비교합니다.
앞부분이나 시작점이 다른 부분 뷰를 정렬하면 전체 버퍼가 정렬되었다고
판단할 수 없습니다. 별칭으로 값을 쓰거나 그 버퍼에 쓰기 권한을 주고
다른 함수를 호출하면 해당 정렬 조건을 잊습니다. 쓰기가 가능한 반복문의
시작점에서는 모든 가변 버퍼의 정렬 조건을 잊습니다.

`stable_call s` 표지는 [래퍼](../../lib/std/verified/matches.jhp)에서도
이 증명을 유지합니다. 쓰기 가능 버퍼가 하나여야 하며 직접 쓰기를
허용하지 않습니다. 쓰기 권한을 주는 호출마다 버퍼 전체에 검증된
안정 삽입 정렬을 실행해야 합니다. 모든 반환 경로에서 정렬 완료를
확인합니다. 읽기 전용 호출과 일반 사후조건은 갱신한 슬라이스를 참조할 수
있습니다. 독립 검사기는 해당 경로에서 검증한 안정 순열을 합성해 위치
대응의 존재를 확인합니다.

[슬라이스가 여러 개인 함수](../../examples/verified_slices.jhp)는 각 뷰의
기준 슬롯, 길이 슬롯, 쓰기 권한과 정렬 가정을 각각의 `buffer` 행에 기록합니다.
쓰기 가능한 뷰는 다른 모든 뷰와 분리되어야 합니다. `cellat`과 `oldcellat`은
현재 값과 진입 시점의 값이 속한 버퍼의 기준 슬롯을 지정합니다. 검사기는
주소를 만들거나 호출할 때 원래 버퍼의 권한과 범위를 확인합니다.

[제자리 갱신](../../examples/verified_update.jhp)에서 검사기는 검증된 읽기
위치에 전칭 입력 조건을 적용합니다. 반복문 시작점에서는 현재 원소에 대해
증명한 불변식 절도 사용할 수 있습니다. 이 절의 스칼라 변수는 반복문
시작점의 값을 유지합니다. 절에 등장하는 모든 버퍼에서 같은 인덱스의 원소를
읽어야 합니다. 쓰거나 쓰기 권한을 주어 함수를 호출하면 쓰기 가능한 입력에
관한 이 사실들은 무효가 됩니다. 나중에 새 불변식을 적용하더라도 쓰기 전에
읽었던 값은 현재 원소로 사용할 수 없습니다.

[부분 슬라이스](../../examples/verified_windows.jhp)에서 `endpoint`는
길이와 같은 끝점도 허용합니다. `view`는 검사한 오프셋을 원래 시작점에
더합니다. 읽거나 쓰려면 길이보다 작은 인덱스를 확인한 `address`가 따로
필요합니다. 같은 버퍼에서 빌린 두 인자 중 하나라도 쓰기가 가능하면
`call_disjoint`로 겹치지 않음을 증명해야 합니다. 검사기는 실제 슬롯에서
두 구간을 다시 구하고, 쓰기 가능한 각 구간 밖의 원소는 보존합니다.
구간 안에서는 상대 인덱스로 바꿔 양화된 계약을 적용합니다.

[부호 있는 나눗셈](../../proof/vc/division.jhp)의 `div`와 `mod`는 모두
제수가 0이 아니며 몫이 워드 범위 안에 든다는 증명을 요구합니다. 검증기는
가능한 부호를 각각 검사하고 피연산자의 범위로부터 몫의 범위를 구합니다.
기호 곱을 쓰는 경우 `|x| < |d|`이면 몫이 0입니다. 나머지 경우에는
`|q|`와 `|d|`가 모두 1 이상이므로 `|q*d| >= |q| + |d| - 1`이 성립합니다.
경로마다 나머지를 `x - q*d`로 복원합니다. 두 피연산자의 식과 순서가 모두
일치할 때만 다음 연산에서 같은 몫과 나머지를 사용합니다.

부호 있는 `and` 명령에서는 실제 피연산자에서 하위 비트가 연속된 마스크를
확인합니다. 음수 입력을 포함해 몫을 새 정수로 두고 나머지의 양쪽 경계를
복원합니다. 32비트 주소에 쓰는 `narrow` 명령에는 별도의 포인터 규칙이
있습니다.

검증기는 증명할 조건마다 인수로부터 기호 곱을 재구성합니다. 복원한
부등식에서 경계를 읽고 [부호 있는 구간 연산](../../proof/interval.jhp)으로
양 끝값의 네 가지 곱을 확인합니다. 모든 계수를 비교해 두 인수가 같은지도
판정합니다. 증명 파일에서 임의의 구간을 주거나 곱을 제곱으로 지정할 수 없습니다.

`vc` 기록에는 일련번호, 함수 번호, 명령 위치, 조건 종류와 항 개수가 들어갑니다.
잎에 해당하는 항은 재구성한 가정을 0부터 시작하는 번호로 고르고 양의
가중치와 내림에 쓸 약수를 지정합니다. `cut w d n`은 이어지는 `n`개 항을
더하고 모든 변수 계수가 `d`로 나누어떨어지는지 검사합니다. 상수항을
`d`의 배수로 내린 다음 가중치 `w`를 곱합니다. 검사기는 모든 중간 합을
원래 가정에서 다시 계산합니다. 분기를 제외할 근거가 없으면 항 개수를 0으로 두고 그
분기를 따라갑니다. 필수 조건에는 반증이 필요합니다. 사후조건, 호출 전제조건,
반복문 불변식의 직접 질의에 항이 없다면 읽기 전용 슬라이스를 받은 호출이
반환한 정수 위치에서 다시 검사할 수 있습니다. 검사기가 Core에서 슬라이스와
오프셋을 찾고 `probe_lower`와 `probe_upper`를 확인한 다음 그 위치의
원소를 나타내는 새 변수를 도입합니다. 계약을 적용하고 남은 분기가 모두
닫혀야 합니다. 이 검사가 끝나면 임시 원소와 이에 의존하는 곱을 버립니다.
[두 키로 검색하는 예제](symbolic.md#서로-다른-두-키로-검색하기)를 참고하세요.
기록 하나를 지우고
끝의 개수까지 맞춰도 누락된 위치에서 거부됩니다.
[독립 검증기](../../proof/vc.jhp)는 컴파일러나 증명 탐색기를 실행하지 않습니다.

내보내기는 가져온 모듈까지 포함해 컴파일 대상의 모든 검증 함수를 다룹니다.
곱셈을 포함한 정수 계약, 직접 호출과 종료 척도를 쓰는 자기 호출, 고정 배열의 원소 선택과
순열, 함수당 원시 버퍼 하나 또는 슬라이스 여러 개를 지원합니다. 유한 열거형 계약, 개별 셀 소유권,
아레나 연산, 구조적 힙 증명처럼 지원하지 않는 계약이 있으면
내보내기가 중단됩니다. 증분 세션 밖에서 한 번에 출력 옵션 하나를 사용하세요.
함수 128개, 함수당 명령 8,192개, 경로당
독립 정수 32개, 질의 100,000개, 파일당 8 MiB 등의 한도가 있습니다.

검사 결과는 내보낸 최적화 전 Core에 적용됩니다. 소스에서 Core로 옮기는 과정과
검증 규칙을 신뢰하며 명시한 입력 및 메모리 조건이 성립해야 합니다. 소스의
진위와 생성한 실행 파일은 검사 범위 밖입니다. 실행 파일 검사는
[증명서를 포함한 명령](pcc.md)을 참고하세요.

## 정수 Core의 최적화 전후 비교하기

`-O3 --vc-proof`를 사용하면 실제 최적화 전후의 Core를 비교합니다.
[환불 예제](../../examples/verified_refund.jhp)에서는 두 인자 중 어느 쪽을
반환해도 사후 조건 `0 <= result`를 만족합니다. 하지만 환불하고 난 뒤의 잔액은
원래 잔액과 같아야 합니다. 이 예제에서는 조건이 붙은 호출을 인라인으로 바꾸고
세 번 반복하는 루프를 덧셈 한 번으로 줄이는 변환도 검사합니다.

```sh
out/jihoop build jproof --offline
out/jihoop check --vc-core out/refund.jvir examples/verified_refund.jhp
out/jihoop check -O3 --vc-proof out/refund.jvc examples/verified_refund.jhp
out/jproof out/refund.jvc out/refund.jvir
out/jihoop check -O3 --vc-core out/pair.jvir examples/verified_refund.jhp
out/jproof out/refund.jvc out/pair.jvir
```

첫 번째 재검사는 원본 프로그램과 계약이 기준 파일과 일치하는지 확인합니다.
두 번째는 최적화한 명령까지 대조합니다. 다른 사람이 만든 증명을 검사할 때는
기준 그래프를 따로 확보하세요. `JVC 2` 파일에는 `JVC 1` 그래프 전체와 원본과
같은 순서로 나열한 최적화된 함수 본문이 들어갑니다. 사전 조건은 원본 그래프에서만
읽습니다.

[검증기](../../proof/vc/translation.jhp)는 원본의 각 경로와 사후 조건을 확인합니다.
반환 가능한 경로마다 같은 기호 입력으로 새 프레임에서 최적화된 본문을 실행합니다.
결과를 버리는 연산까지 산술 안전성과 호출 사전 조건을 다시 검사합니다. 최적화된
본문이 반환할 때마다 각 워드가 원본보다 클 가능성과 작을 가능성을 모두 배제합니다.
`vc`와 `ovc`는 각각 원본과 최적화된 경로의 산술 증거를 기록합니다.
동등성을 확인하는 과정은 최적화 단계의 이름이나 변환 기록에 의존하지 않습니다.

이 모드에서는 순수 정수 함수의 분기, 크기가 고정된 반환값, `unroll`로 반복 횟수에
상한을 둔 루프, 앞서 확인한 함수 호출을 지원합니다. 검증기는 같은 인자로 호출한
순수 함수의 결과를 재사용할 수 있습니다. 계약이 약한 함수를 인라인으로 바꾸면
동등성 증명에 필요한 정보가 부족할 수 있습니다. 슬라이스, 동적 배열 접근,
귀납적 루프, 재귀는 지원하지 않습니다. 두 그래프에 기존 자원 한도를 함께 적용합니다.
`-O3`를 생략하면 기존 `JVC 1` 검사를 사용할 수 있습니다. 두 모드 모두 기계어는
검사 범위 밖입니다.

## 증명서와 신뢰 범위

```sh
out/jihoop check --proof out/collections.jpc examples/verified_library.jhp
out/jproof out/collections.jpc
out/jihoop check --heap-proof out/paths.jpc examples/verified_bst.jhp
out/jproof out/paths.jpc
out/jihoop check --proof out/arena.jpc examples/verified_arena.jhp
out/jproof out/arena.jpc
```

- `JSEP 1`은 정규화한 증명문, `uses`에 나열된 자원 선택 번호, 규칙 수를 담습니다.
  번호는 0부터 시작하고 소비한 자리에는 마지막 원소가 들어갑니다. 재검사 시에는
  해당 위치의 술어와 모든 인자가 일치해야 합니다.
- `JHEAP 1`은 비어 있지 않은 실행 경로별 소유권 기록입니다. `+`는 새 권한,
  `?`는 사용, `-`는 이전 또는 해제를 뜻합니다. 경로마다 식별자는 한 번만
  부여할 수 있고 마지막에 남은 권한이 없어야 합니다.
- `JPROOF 1`은 힙 기록과 선형 모순 증거를 함께 담습니다. `row w h l ...`는
  상수항이 `h * 2^32 + l`인 비음수 선형식과 양의 가중치 `w`를 나타냅니다.
  검증기는 모든 변수의 계수가 상쇄되고 가중합의 상수항이 음수인지 확인합니다.
  `round k w h l ...`은 원래 계수가 모두 `2^k`의 배수인지 검사한 뒤
  상수항을 그 배수로 내립니다. `k`는 1~26입니다. `roundby d w h l ...`은
  2부터 67108864까지의 공약수를 직접 지정합니다. 두 규칙 모두 부호를 포함한
  전체 상수항에 내림을 적용합니다. `cut w d`와 대응하는 `endcut`은 사이에
  있는 행의 합에 같은 내림 규칙을 적용하고 가중치 `w`를 곱합니다.
  두 형식 모두 빈 `cut`은 허용하지 않고 최대 32단계까지 중첩할 수 있습니다.
  이 기록을 포함한 파일은 새 `jproof`로 검사하세요.

[함수 안에서 관리하는 아레나](heap.md#함수-안에서-아레나-관리하기)가 포함되면
`JHEAP 2` 또는 `JPROOF 2`를 사용합니다. 한 경로에서 `A1`은 핸들 1을 열고
`H1`은 핸들 1이 유효한지 검사합니다.
`N3@1`은 할당 3을 핸들 1에 귀속시킵니다. `U3@1`은 그 할당의 사용을 검사합니다.
두 핸들이 모두 유효할 때 `T2@1`은 1의 모든 할당을 2로 옮깁니다. 그다음 사용은
`U3@2`로 기록해야 합니다. `X3@2`는 할당 3을 소비합니다. 같은 핸들의 할당을
모두 연달아 소비한 직후에 초기화(`R2`) 또는 해제(`D2`)를 기록합니다. 재검사 시
핸들에 남은 할당이 없어야 하며, 초기화한 핸들은 계속 유효합니다.
일반 토큰용 `?`와 `-`는 아레나 토큰에 쓸 수 없습니다.
동적 셀과 아레나 할당을 인자로 받는 검증된 `exchange` 호출은 두 사용을 모두
기록합니다. 예를 들어 셀은 `?4`로, 핸들 2의 할당은 `U3@2`로 기록합니다.

두 버전 모두 증명서 안의 의무만 재검사합니다. 소스와 Core에서 모든 경로를
빠짐없이 추출했는지, 메모리 내용의 모델과 귀납 규칙이 올바른지, 기계어가 정확한지는 독립
검증기의 보장 범위 밖입니다. 소스와의 대응을 확인하려면 같은 컴파일러와 타깃으로
다시 내보내 비교하세요. 증명서에는 전자서명이 없습니다.

파일당 최대 8 MiB입니다. 분리 논리에는 최대 32,000개 토큰, 공통 이름 255개
(내장 4개 포함), 동시에 64개 공간 자원, 레코드당 8개 필드, 규칙당 인자 9개,
중첩된 경우 분석 48단계의 한도가 있습니다.
