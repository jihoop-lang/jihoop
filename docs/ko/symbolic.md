# 정수 프로그램의 기호 검증

매개변수와 반환값이 모두 `i64`인 `verified fn`은 최적화 전에 기호 검증을
거칩니다. 컴파일러가 분기마다 입력에 대한 조건을 기록하며 실행 경로를
따라갑니다. 사전조건을 만족하는 부호 있는 64비트 정수 전체가 검증 대상입니다.
외부 솔버는 필요 없습니다.

함수에 계약을 적으면 그 구현을 검증합니다. 입력 모듈 전체를 검사하려면
`--verified`, 가져온 모듈까지 검사하려면 `--certified`를 사용하세요.
명령별 검증 범위와 실행 파일 재검사가 필요한 경우는 [안전성 안내](safety.md)를
참고하세요.

`requires 0 <= n < 10`은 `requires 0 <= n && n < 10`으로 풀어 쓸 수 있습니다.
`ensures 1 <= result <= 10`처럼 결과에도 범위를 지정할 수 있습니다.
부호가 있는 정수와 없는 정수의 계약에서 같은 표기를 씁니다.

## 계약과 구현에서 같은 범위 쓰기

산술 계약에서는 같은 파일이나 모듈에 선언한 `const`를 사용할 수 있습니다.
일반 코드와 같은 공개 범위 규칙이 적용됩니다. 매개변수와 반복문 불변식의
지역 변수, 한정사의 인덱스는 같은 이름의 상수보다 우선합니다.

```jihoop check
const PAGE: i64 = 4096
const END = 16 * PAGE

fn fits(base: i64, bytes: i64) -> bool
    ensures result == (0 <= base < END && 0 <= bytes && base + bytes <= END)
= 0 <= base < END && 0 <= bytes && bytes <= END - base

fn page(n: u64) -> u64
    ensures result == n / (PAGE as u64)
= n >> 12
```

부호 있는 정수식에는 `i64` 상수를 쓸 수 있습니다. 비트 벡터 식에서는
선언하거나 추론한 부호 없는 정수의 폭과 불리언 타입을 그대로 유지합니다.
`i64` 상수를 함께 쓰려면 `PAGE as u64`처럼 명시적으로 변환하세요.
컴파일러는 계약에서만 쓰는 상수도 초기화 식과 그 의존성을 검사한 다음 값을
사용합니다. 증명서에는 타입이 정해진 리터럴이 들어가므로 경계값을 바꾸면
검증할 Core도 달라집니다.

## 부호 있는 정수에 대한 술어 검증하기

부호 있는 정수 검증기는 입력이 하나 이상인 함수의 `bool` 반환값을
지원합니다. 입력에는 `i64` 값과 [고정 길이 배열, 구조체, 빌린 셀과
슬라이스](memory.md)를 쓸 수 있습니다. 참일 때와 거짓일 때를 모두 설명하는
사후조건을 적어 보세요. 슬라이스를 바꾸는 함수는 호출 후 원소의 값도 명시할
수 있습니다. 호출자는 반환값을 무시해도 두 분기의 쓰기 효과를 모두 고려합니다.

```jihoop run
verified fn positive(n: i64) -> bool
    ensures result == (n > 0)
= n > 0

verified fn clamp(n: i64) -> i64
    ensures result >= 0
= if positive(n) { n } else { 0 }

theorem threshold(n: Int64) -> positive(n) == (n >= 1) by contract

println(positive(0), clamp(-3), clamp(4))
```

실행 결과는 `false 0 4`입니다. `clamp`를 검증할 때 `positive(n)`이 참인
분기에서는 `n > 0`을, 거짓인 분기에서는 `n <= 0`을 알 수 있습니다.
술어의 사후조건을 `ensures true`로 바꾸면 어떤 입력에서도 두 결과가
모두 가능해져 `threshold`와 `clamp`의 사후조건을 증명할 수 없습니다. 술어에
`requires`가 있으면 호출하는 쪽에서 먼저 그 조건을 증명해야 합니다.

술어의 사후조건에는 `result`, `!result`, `&&`, `||`, `==`, `!=`를 쓸 수
있습니다. 불리언 등식의 양변은 모두 술어여야 합니다. 비교식을 등식의
한쪽에 쓸 때는 `(n > 0)`처럼 괄호로 묶습니다. 일반 코드에서 반환값의
타입은 `bool`이고 증명에서는 [`Bool`](kernel.md#부호-있는-정수-계약을-정리로-사용하기)입니다.
쓰기 가능한 슬라이스 하나를 받는 함수의 논리 모델은 반환값과 호출 후의
슬라이스를 쌍으로 묶습니다. 반환값은 `fst(int_model(f)(n,a))`로, 호출 후
`i`번째 원소는 `snd(int_model(f)(n,a))(i)`로 읽습니다.
[술어 예제](../../examples/verified_predicates.jhp)에서는 검증 함수의
`comptime` 콜백과 `std.slice.count`에 `positive`를 넘깁니다.

## 제네릭 함수 검증하기

매개변수마다 타입을 씁니다. `comptime`으로 타입 매개변수를 선언하면
계약이 있는 함수에서도 쓸 수 있습니다. 다음 예제에서 부호 있는 정수,
유한 타입, 비트 벡터에 대한 검증은 각각 독립적으로 이루어집니다.

```jihoop run
verified fn keep(comptime T: type, n: T) -> T
    ensures result == n
= n

theorem kept(n: Int64) -> keep[Int64](n) == n by contract
theorem keptBool(n: Bool) -> Path(Bool, keep[Bool](n), n) { certificate(keep[Bool])(n) }
theorem keptByte(n: UInt8) -> Path(Bool, bv_model(keep[UInt8])(n) == n, true) { certificate(keep[UInt8])(n) }

println(keep(42), keep(true))
```

증명이 필요한 템플릿을 호출이나 증명에서 한 번도 구체화하지 않으면
거부합니다(`JH1046`).
각 인스턴스를 따로 검증합니다. 시그니처를 지원하지 않거나 사전조건을
증명할 수 없으면 빌드가 중단됩니다. 증명에서는 길이, 타입, 이름이 있는
`comptime` 콜백을 선언 순서대로 대괄호 안에 씁니다.
`bv_model(keep[UInt8])`은 8비트 인스턴스를 가리킵니다.
타입이 같아도 콜백이 바뀌면 본문을 따로 검증합니다.

`comptime` 매개변수가 모두 길이인 함수를 증명에서 직접 호출하면
고정 길이 `i64` 배열 인자에서 길이를 추론할 수 있습니다.
[유한 인덱스 예제](../../examples/finite_lookup.jhp)의 `xs: [4]i64`에 대해
`get(xs, i)`와 `get[4](xs, i)`는 실행 코드의 `get([14, 28, 42, 56], 2)`와
같은 인스턴스를 선택합니다. 인덱스는 `Fin(4)`에 맞는지 검사합니다.
더 작은 양의 상수를 상한으로 둔 인덱스도 쓸 수 있습니다.
증명과 실행 코드에서 같은 길이 방정식을 풉니다. 예를 들어
`[2 * N + 1]i64`에 원소가 다섯 개라면 `N = 2`입니다.

`[2][3]i64` 인자 하나로 `[H][W]i64`의 두 길이를 모두 추론합니다.
`[[1, 2, 3], [4, 5, 6]]` 같은 중첩 리터럴도 마찬가지입니다. 차원마다
길이 식을 따로 쓸 수 있습니다. `[H + 1][2 * W]i64`에 `[3][4]i64`를
넘기면 `H = 2`, `W = 2`가 됩니다.

증명에서 각 행의 원소를 차례로 나열할 수도 있습니다.
`[H][3]i64`의 원소가 여섯 개이면 `H = 2`입니다. `[H][W]i64`라면
두 번째 인자 `[W]i64`에서 한 행의 길이를 알아낼 수 있습니다. 같은
길이가 반복될 때도 전체 원소 수가 정확히 맞아야 합니다. `[N][N]i64`에
원소가 아홉 개라면 `N = 3`이고 여덟 개라면 오류입니다.

가능한 길이가 여럿이면 양의 정수로 직접 지정하세요. 예를 들어 원소가
여섯 개라는 사실만으로는 2행 3열과 3행 2열을 구분할 수 없습니다.
함수 자체를 가리킬 때도 `int_spec(get[4])`, `int_model(get[4])`,
`certificate(get[4])`처럼 인스턴스를 직접 지정합니다.

[verified_specializations.jhp](../../examples/verified_specializations.jhp)에서
콜백을 지정하는 방법과 세 가지 타입의 증명을 볼 수 있습니다.

## 슬라이스 파이프라인 검증하기

```jihoop run
import std.slice { count }

fn above(xs: []i64, limit: i64) -> i64
    ensures 0 <= result <= xs.len
{
    xs |> count(fn x => x > limit)
}

println(above([2, 3, 3, 5], 2))
```

결과는 `3`입니다. 검증하는 정수 함수에서 읽기 전용 `[]i64`와
`comptime fn(i64) -> bool`을 받아 `i64`를 반환하는 템플릿을 호출한다고
가정합시다. 템플릿에 계약이 없으면 검사기는 결과가 0 이상이고 입력 길이
이하라는 명제를 세우고 검증합니다. 단순 순회에서는 누적값이 지금까지
방문한 원소 수 이하인지도 검사합니다. 이름이 같은 함수라도 증명에 실패하면
컴파일을 중단합니다. `--explain`으로 추론한 범위를 보고 `--vc-proof`로
호출자와 순회의 증명을 함께 내보낼 수 있습니다.

검사기는 구체화한 스칼라 콜백의 본문을 분기와 조기 반환까지 포함해 호출
위치에 펼칩니다. 캡처한 `i64`는 각각 별도 입력이 되고, 호출 시점의 값이
복사됩니다. 계약을 선언한 콜백은 따로 검증하며 호출자가 사전조건을
증명합니다. 펼칠 콜백에 검사하지 않은 효과나 반복문이 있거나 주소를
캡처하면 거부합니다. 일반 함수에서 `std.slice.count`를 부를 때는
기존처럼 부수 효과가 있는 콜백도 쓸 수 있습니다.

[예제](../../examples/verified_count.jhp)에서 두 경곗값을 캡처하는 경우와
빈 슬라이스, 중복 원소도 확인할 수 있습니다. 호출자에게 `requires sorted(xs)`와
슬라이스 원소를 한정하는 사후조건이 있으면 어떤 원소를 셌는지도 추론합니다.
원소를 상수나 캡처한 경곗값과 `<`, `<=`, `>`, `>=`로 직접 비교할 수 있습니다.
`x > k`이면 `xs.len - result`부터 끝까지 조건을 만족하고 `x <= k`이면
처음부터 `result` 직전까지 만족합니다. 둘 다 빈 구간을 허용합니다.
[이진 탐색과 비교하는 예제](../../examples/count_equivalence.jhp)는 이렇게 구한
경계를 이용해 기존 증명을 새 구현으로 옮깁니다. 다른 술어에는 개수의 범위를
추론합니다.

## 콜백의 계산 결과를 계약에 쓰기

```jihoop run
pure fn clamp(x: i64) -> i64 = if x < 0 { 0 } else { x }

verified fn apply(n: i64, comptime step: fn(i64) -> i64) -> i64
    ensures result == step(n)
= step(n)

theorem nonnegative(n: Int64) -> 0 <= apply[clamp](n) by contract

println(apply(-3, clamp))
```

부호 있는 정수 계약에서는 `requires`, `ensures`, `invariant`와 그 안의
슬라이스 한정자에서 `comptime` 콜백을 호출할 수 있습니다. 인자는
`i64`, 결과는 `i64` 또는 `bool`입니다. 검사기는 선택된 본문의 비교,
덧셈, 뺄셈, 곱셈, 분기와 단락 평가를 산술식과 논리식으로 옮깁니다.
콜백 식 안에 메모리 접근, 반복문, 다른 함수 호출이 있으면 거부합니다.

계약에서 콜백을 쓰면 콜백의 사전조건과 실제 실행 경로의 중간 계산에서
오버플로가 없다는 조건도 생깁니다. `requires`에 쓰면 호출자가,
`ensures`에 쓰면 구현이 이 조건을 증명합니다. 가령 `(x + 1) - 1`도
`x`가 부호 있는 정수의 최댓값보다 작아야 합니다.
[예제](../../examples/contract_callbacks.jhp)에서 경곗값을 캡처한
경우와 그 호출자에 대한 정리를 볼 수 있습니다.

## 검증된 컬렉션 연산 사용하기

```jihoop run
import std.verified.functional.filter { filter }
import std.verified.functional.find { find }

let xs = [1, 3, 3, 4, 5]
let k = 3
var out = [0, 0, 0, 0, 0]
let n = xs |> filter(out[..], fn x => x > k)
println(n, out)
println(xs |> find(fn x => x > k))
```

실행 결과는 `2 [4, 5, 0, 0, 0]`과 `3`입니다. 이 모듈들은 `i64` 슬라이스를
다룹니다. 출력 저장 공간은 호출자가 준비하며 입력과 겹치지 않음을
증명해야 합니다. 각 계약은 다음 성질을 보장합니다.

| 연산 | 보장하는 성질 |
| --- | --- |
| `map` | 입력과 출력 길이가 같고 각 출력값이 해당 입력값에 콜백을 적용한 결과와 같습니다. 호출자가 모든 입력에서 콜백이 정의됨을 증명합니다. |
| `filter` | 조건에 맞는 원소를 중복 횟수와 순서까지 보존해 복사합니다. 쓴 개수를 반환하며 나머지 공간은 그대로입니다. |
| `find` | 조건을 만족하는 첫 인덱스입니다. 없으면 입력 길이를 반환합니다. |
| `count` | 조건에 맞는 원소마다 정확히 1을 더합니다. 결과는 0 이상 입력 길이 이하입니다. |
| `count_suffix` | 정렬된 입력에서 경계 앞의 모든 원소는 조건을 만족하지 않고 경계부터는 모두 만족합니다. 이 성질을 증명할 수 없는 조건은 거부합니다. |
| `fold` | 초깃값에서 출발해 왼쪽부터 각 원소에 누적 함수를 한 번씩 적용합니다. 빈 슬라이스에서는 초깃값을 반환합니다. |
| `fold_invariant` | 왼쪽부터 입력마다 누적 함수를 한 번씩 적용하고 누적값에 주어진 조건을 유지합니다. |

### 순회의 각 단계 검증하기

아래 사후조건은 각각 반복문 하나의 전체 순회를 기술합니다.
`while i < xs.len infer` 바로 다음에 대응하는 불변식을 적습니다.
인덱스와 누적값은 서로 다른 `i64` 지역 변수로 선언합니다.

| 사후조건 | 반복문 불변식 |
| --- | --- |
| `ensures counted(xs, test)` | `invariant counted(i, total)` |
| `ensures filtered(xs, dst, test)` | `invariant filtered(i, kept)` |
| `ensures folded(xs, initial, step)` | `invariant folded(i, acc)` |

컴파일러는 초깃값, 현재 위치에서 읽은 값, 각 분기의 갱신과 최종 반환을
검사합니다. 필터는 조건을 만족할 때에만 현재 입력을 다음 출력 위치에
그대로 써야 합니다. 왼쪽 접기는 `initial`부터 시작해 각 원소에
`step(acc, xs[i])`를 적용한 누적값을 반환해야 합니다. 콜백은
`comptime` 매개변수로 받으며 매 단계에서 정의되어야 합니다.
`fold`와 `fold_invariant` 모두 [순회 증명서](kernel.md)를 제공합니다.
다음 단계의 안전성을 증명하거나 호출자에게 결과의 성질을 보장하기 위해
누적값에 관한 조건이 필요하다면 `fold_invariant`를 쓰세요.

`0 <= kept <= i` 같은 일반 불변식도 함께 쓸 수 있습니다. 일반 호출자는
명시한 산술 조건과 원소별 사후조건을 이용할 수 있습니다.
[컬렉션 예제](../../examples/verified_collections.jhp)는 출력 슬라이스를
재사용하고 캡처한 하한을 보존하며 왼쪽으로 접습니다.
`--vc-proof`로 내보내면 실제 Core를 따라 순회를 독립적으로 검사할 수 있습니다.

### 두 번의 map을 한 번으로 합쳐도 됨을 증명하기

[map 합성 예제](../../examples/verified_map_fusion.jhp)는 부호 있는 정수의
범위를 0부터 100까지로 제한합니다. `twoPass`는 먼저 음수를 0으로 바꿔
임시 슬라이스에 저장하고, 두 번째 순회에서 100보다 큰 값을 100으로
바꿉니다. `onePass`는 한 번의 `map`에서 두 조건을 모두 검사하므로
임시 슬라이스가 필요 없습니다. 두 구현 모두 슬라이스의 길이가 같고
저장 공간이 서로 겹치지 않아야 합니다.

`composed`는 `contract at [i]`로 범위 안의 임의 위치에서 세 가지
`map` 특수화를 비교합니다. `sameAt`은 두 실행 함수가 출력 슬라이스의
초깃값이 달라도 같은 값을 쓰는지 확인합니다. `fusion`은 출력 전체를
`Fin(n) -> Int64` 함수로 보고 두 함수 사이의 경로를 증명합니다.
`reuse`는 이 경로를 따라 증명이나 데이터를 옮깁니다. 호출자가 임시
슬라이스도 읽는다면 그 내용에 대해서는 별도의 증명이 필요합니다.

```sh
out/jihoop run examples/verified_map_fusion.jhp
out/jihoop test verified_map_fusion/replay
```

## 여섯 장의 표 값 검증하기

한 장에 7인 표를 한 번에 한 장에서 여섯 장까지 살 수 있습니다.
총액이 42를 넘을 수 있을까요? `requires`에 검사할 주문 범위를,
`ensures`에 총액이 만족해야 할 조건을 씁니다. `=`로 시작하는 줄에서
실제 값을 계산합니다.

```jihoop run
verified fn price(count: i64) -> i64
    requires 1 <= count <= 6
    ensures 7 <= result <= 42
= count * 7

theorem fullHouse: price(6) == 42 by refl

println(price(1), price(6))
```

실행하면 `7 42`가 나옵니다. `count * 7`을 `count * 8`로 바꿔 다시
실행해 보세요. 컴파일러가 상한을 넘는 지점을 가리키고
`price(count = 6)`에서 `result = 48`이 나온다는 반례를 보여 줍니다.
정리는 여섯 장을 산 경우를,
계약은 허용한 범위의 모든 주문을 검사합니다.

본문을 `{ count * 7 }`로 써도 같은 코드와 증명서가 나옵니다.

## 일반 코드에서 사전조건 증명하기

Jihoop은 일반 함수나 상수 식에서 검증 함수를 호출할 때도 최적화 전에
인자를 검사합니다. 위 예제에서 `price(4)`는 통과합니다. `price(7)`을
호출하거나 범위를 모르는 `i64` 값 `n`을 그대로 `price(n)`에 넘기면
`could not prove precondition of price` 오류가 납니다. 허용 범위를
벗어난 입력을 어떻게 처리할지 호출하는 쪽에서 정하세요.

```jihoop run
verified fn price(count: i64) -> i64
    requires 1 <= count <= 6
    ensures 7 <= result <= 42
= count * 7

fn quote(n: i64) -> i64 = if 1 <= n <= 6 { price(n) } else { 0 }

println(quote(4), quote(7))
```

실행하면 `28 0`이 나옵니다. 첫 번째 분기에서만 `price`를 호출합니다.
컴파일러는 중간에 반환하는 분기와 한 칸씩 증가하는 단순한 반복문의
카운터도 추적합니다. 포인터를 통해 값이 바뀔 수 있으면 이전에 확인한
조건을 더 이상 사용하지 않습니다. 또 `n >= 0`을 확인해도 `n`이 최댓값이면
`n + 1`이 음수로 돌아갑니다. 이때는 상한도 확인하세요. `requires`를 써도
실행 시 검사하는 코드는 추가되지 않습니다.

슬라이스의 원소를 알거나 검증된 정렬 함수가 정렬을 마쳤다면 컴파일러가
정렬 여부를 확인할 수 있습니다. 단순한 반복문에서 `2 * i`처럼 오버플로
없이 감소하지 않는 식으로 처음부터 차례대로 채워도 됩니다. 외부에서
받은 데이터라면 탐색 전에 순서를 직접 확인하세요.

```jihoop run
import std.verified.bounds { is_sorted, lower_bound }

fn insertion_point(a: []i64, key: i64) -> i64 {
    if !is_sorted(a) { return -1 }
    lower_bound(a, key)
}

let a = [1, 2, 2, 5]
let b = [2, 1]
println(insertion_point(a[..], 2), insertion_point(b[..], 2))
```

결과는 `1 -1`입니다. 직접 호출한 `is_sorted`는 이웃한 두 원소의 값이
같아도 통과합니다. 컴파일러는 이 함수 본문에서 실제로 이웃한 원소를
비교하는지 검사합니다. 불리언 결과를 저장해 두어도 다른 포인터를 통해
슬라이스가 바뀔 수 있으면 이전 검사 결과를 근거로 쓸 수 없습니다.

원소별 조건인 `requires forall(...)`을 증명할 때는 지역 배열에 저장된
값을 사용하거나 슬라이스의 임의의 인덱스를 놓고 추론합니다. 예를 들어
`std.verified.update.add_scalar`는 모든 원소의 덧셈 결과가 `i64` 범위에
들어야 합니다. `9223372036854775807`이 든 슬라이스에 1을 더하면 호출
지점에서 오류가 납니다. 검증된 함수의 사후조건이 갱신한 원솟값을
등식으로 알려 주면 다음 호출을 검사할 때 그 값을 쓸 수 있습니다.

분석은 보수적입니다. 메모리 변경이나 반복문 불변식, 복잡한 부호 없는
정수 식을 추적하지 못하면 올바른 호출도 거부할 수 있습니다. 호출을 감싼
함수에 분기 조건을 명시하거나 호출하는 함수에도 계약과 불변식을 적어
검증하세요. 함수 포인터 타입과 C 콜백에는 사전조건을 담을 수 없으므로
모든 입력을 처리할 수 있는 함수를 넘기세요. 컴파일러는 일반 코드의
호출 지점을 내부에서 검사합니다. 별도로 내보내는 `--proof` 파일의
범위는 기존과 같이 검증 선언입니다.

## 부호 없는 정수 검증

반환 타입이 부호 없는 정수이거나, 반환 타입이 불리언이면서 부호 없는 정수
입력이 하나 이상인 검증 함수에는 고정 폭 비트벡터를 씁니다. 입력은 `u8`,
`u16`, `u32`, `u64`, `bool`입니다. 계약식의 산술 연산마다 피연산자 폭을
벗어나는 비트를 버립니다. 1바이트 값에 1을 더하는 함수는 입력이 255일 때도
`result == x + 1`을 만족합니다. `result > x`를 주장하면 `inc(255)`의
결과가 0이라는 반례가 나옵니다. 오버플로가 없음을 보이려면 입력을 제한하거나
덧셈 전에 피연산자를 더 넓은 타입으로 바꾸세요.

이 함수들은 포인터도 인자로 받을 수 있습니다. 본문에서는 포인터를 복사하거나
`==`, `!=`로 비교하고, 검증된 다른 함수의 포인터 인자로 전달할 수 있습니다.
검사기는 JBV 그래프의 각 `ptr` 입력에 0을 포함한 모든 64비트 값을 허용합니다.
주소가 유효하거나 정렬되어 있다거나 서로 다르다고 가정하지 않습니다. 포인터
연산, 형 변환, 메모리 접근, 계약식이나 큐비컬 비트벡터 모델에서의 포인터
사용은 지원하지 않습니다. [UEFI 진입점](targets.md#x86-64-uefi)은 이 범위
안에서 펌웨어가 넘기는 모든 인자 쌍에 대해 상태 코드를 반환합니다.

```jihoop check
verified fn inc(x: u8) -> u8
    requires x < 255
    ensures result > x
    ensures (result as u16) == (x as u16) + 1
{
    x + 1
}

verified fn highBit(x: u64) -> bool
    ensures result == (x >= 0x8000_0000_0000_0000u64)
{
    (x >> 63) == 1
}
```

`+`, `-`, `*`, `/`, `%`, `&`, `|`, `^`, `<<`, `>>`, 비교와 불리언 연산,
부호 없는 정수 사이의 형 변환을 지원합니다. 시프트 횟수를 제외하면 두 피연산자의
폭이 같아야 합니다. 접미사가 없는 수는 상대 피연산자의 폭을 따르며, 양쪽이
모두 접미사 없는 수이거나 시프트 횟수이면 64비트를 씁니다. 접미사로 폭을
고정할 수도 있습니다. 시프트 횟수는 하위 6비트로 정하며 부호 없는 정수의
오른쪽 시프트는 상위 비트를 0으로 채웁니다. `old(x)`와 `x` 모두 함수에
들어올 때의 인자입니다. 명세에서도 0으로 나누지 않게 조건을 붙이세요.
불리언 연산에는 단락 평가를 적용합니다. 사전조건을 만족하는 입력이 적어도
하나 있어야 합니다.

[비트벡터 예제](../../examples/verified_bits.jhp)에서는 두 바이트를 합치고,
임의 횟수의 회전을 되돌리고, 올림 비트를 잃지 않고 평균을 구합니다. 포화
덧셈에서는 호출하는 함수의 사전조건도 검사합니다.

```sh
out/jihoop build jproof --offline
out/jihoop check --bv-proof out/words.jbv examples/verified_bits.jhp
out/jproof out/words.jbv
out/jihoop run -O3 examples/verified_bits.jhp
```

검증할 비트벡터 함수에는 256바이트 이하의 ASCII 이름을 붙입니다.
일반 검사에서도 이 함수를 JBV 형식으로 재검사합니다. 매개변수와 지역
변수에는 한글 등 유니코드 이름을 쓸 수 있습니다.

`JBV 1` 파일에는 폭과 타입이 있는 조건식, 최적화 전 Core가 들어갑니다.
`jproof`는 이 그래프에서 축소 순서 이진 결정 다이어그램을 재구성합니다.
사전조건을 만족하는 모든 입력에 대해 분기와 반환값의 폭, 직접 호출의 전제
조건을 확인합니다. 검토한 `.jbv`를 두 번째 인자로 주면 프로그램이 바이트
단위로 일치하는지도 확인합니다. 파일 하나만 검사하면 그 안에 담긴 계약의
성립을 확인합니다.

## 최적화된 비트벡터 프로그램 검사하기

`-O3`를 주면 컴파일러는 원본 `JBV 1` 그래프와 최적화된 본문을 `JBV 2`
파일에 함께 기록합니다. 두 번째 표는 원본의 인자 폭, 반환 타입, 계약을
그대로 씁니다. 호출이 모두 인라인된 함수와 진입점이 없는 라이브러리의
함수도 포함합니다.

```sh
out/jihoop check -O3 --bv-proof out/fast.jbv examples/verified_bits.jhp
out/jproof out/fast.jbv out/words.jbv
```

`jproof`는 함수마다 같은 기호 입력으로 두 그래프를 실행합니다. 원본의
사전조건을 만족하는 모든 입력에서 실행 오류 없이 같은 값이 반환되는지
확인합니다. `ensures true`를 써도 반환값이 정확히 일치해야 합니다. 차이가
있으면 인자와 최적화 후의 값, 원래 값을 보여 줍니다. 검토한 `JBV 1` 파일을
두 번째 인자로 주면 원본을 바이트 단위로 대조합니다. `JBV 2`를 주면 두
그래프를 모두 대조합니다. 파일을 하나만 주면 그 안의 두 그래프를 검사합니다.
이 검사의 대상은 해당 Core 변환입니다. 소스를 Core로 옮기는 과정과 기계어
생성, 사전조건을 벗어난 입력은 범위 밖입니다.

앞으로 가는 분기와 검증된 비트벡터 함수의 직접 호출을 지원합니다. 인자 수는
16개, 한 그래프의 함수는 128개, 함수당 슬롯은 4,096개까지 허용합니다.
각 함수의 검사에서 결정 노드 524,288개나 작업량 또는 메모리 한도에 도달하면
중단합니다. 폭이 큰 두 변수를 곱하거나 나눌 때 한도에 도달할 수 있습니다.
검사를 끝내지 못하면 증명을 받아들이지 않습니다.

## 최댓값 명세 작성하기

```jihoop check
verified fn maximum(a: i64, b: i64) -> i64
    ensures result >= a
    ensures result >= b
    ensures result == a || result == b
{
    if a > b { a } else { b }
}
```

앞의 두 조건은 반환값이 두 인자보다 크거나 같다는 뜻입니다. 마지막 조건은
반환값이 두 인자 중 하나임을 보장합니다. 첫 분기에서는 `a > b`를 가정하고
`result`에 `a`를 대입합니다. 다른 분기에서는 `a <= b`를 가정하고 `b`를
대입합니다. 비교 방향을 바꿔 어떤 조건에서 증명이 실패하는지 확인해 보세요.

## 산술 연산의 안전성 증명하기

```jihoop check
verified fn next(x: i64) -> i64
    requires x < 9223372036854775807
    ensures result == x + 1
    ensures result > x
{
    x + 1
}
```

`requires`를 지우면 `possible i64 overflow`가 나옵니다. 계약의 식은 수학적
정수로 해석합니다. 최적화 전 Core에서 실행되는 덧셈, 뺄셈, 곱셈은 각각 부호
있는 64비트 범위에 들어야 합니다. `x + 1 - 1`의 중간 결과도 검사합니다.
일반 정수 연산은 [언어 안내서](language.md)에 설명한 대로 피연산자 폭에서
값이 순환합니다.

`requires`는 생략하거나 여러 번 쓸 수 있습니다. 그 뒤에 `ensures`를 한 번 이상
씁니다. 반복한 조건은 모두 만족해야 합니다. 사후조건의 `result`는 반환값입니다.
접미사 없는 정수 리터럴, 매개변수, 괄호, `+`, `-`, `*`를
사용할 수 있습니다. 비교식(`==`, `!=`, `<`, `<=`, `>`, `>=`)과 `true`, `false`를
`!`, `&&`, `||`로 조합합니다.

검증된 정수 함수끼리 직접 호출할 수 있습니다. 호출자는 호출 지점에서 상대
함수의 사전조건을 증명해야 합니다. 그 뒤에는 반환값을 새 기호로 두고 상대
함수의 사후조건을 사용할 수 있습니다. [advance 예제](../../examples/integers_verified.jhp)에서는
`maximum`의 결과를 `next`에 넘깁니다. [일반 함수](#일반-코드에서-사전조건-증명하기)에서
호출할 때도 컴파일 시점에 사전조건을 증명해야 합니다.

## 부호 있는 나눗셈

검증하는 `i64` 함수 본문에서 양수와 음수 모두에 `/`와 `%`를 쓸 수 있고
제수가 변수여도 됩니다. 각 연산 전에 `d != 0`을 증명하고
`x == -9223372036854775808 && d == -1`인 경우도 배제해야 합니다.
사전조건이나 분기로 두 조건을 보일 수 있습니다. 나머지만 구할 때도
두 조건이 모두 필요합니다.

몫은 0을 향해 버립니다. 예를 들어 `-17 / 5`는 `-3`이고 `-17 % 5`는
`-2`입니다. 두 연산의 피연산자가 같으면 몫 `q`와 나머지 `r`을 공유하고
`x == q*d + r`이 성립합니다. 나머지의 절댓값은 제수의 절댓값보다 작고
0이 아닌 나머지의 부호는 피제수와 같습니다. 계약에는 이 관계를 수학적
정수식으로 적습니다. 다음 함수는 나머지가 음수일 때 몫에서 1을 빼서
바닥함수의 값을 구합니다.

```jihoop check
verified fn cell(x: i64, width: i64) -> i64
    requires width > 0
    ensures result * width <= x && x < (result + 1) * width
{
    let r = x % width
    let q = x / width
    if r < 0 { return q - 1 }
    q
}
```

[나눗셈 예제](../../examples/verified_division.jhp)에서는 몫과 나머지를
함께 반환하고, 피제수에 값을 더하지 않고 필요한 블록 수를 구합니다.
양수를 2 이상의 밑으로 거듭 나누는 반복문이 종료한다는 사실도 증명합니다.
`cover` 정리는 `certificate`와 `omega`로 블록 전체가 입력을 담을 수
있음을 보입니다. 이 정리의 수학적 곱은 워드의 최댓값을 넘을 수 있습니다.

## 십진수로 썼다가 다시 읽기

[십진수 모델](../../proof/theorems/decimal_words.jhp)은 `std.bytes.IntBuffer`의
24바이트를 한 바이트당 한 워드로 표현합니다. 23번 칸에 널 문자를 쓰고
최대 19자리의 숫자를 뒤에서부터 채웁니다. 입력이 음수이면 앞에 빼기
기호를 씁니다. 계산 중인 값을 항상 0 이하로 유지하면 `i64` 최솟값의
부호를 바꾸지 않고도 변환할 수 있습니다. 다시 읽을 때에는 첫 자릿수를
마지막으로 남은 값과 대조한 뒤 최대 18자리를 더 읽습니다.

`decimalRoundTrip`은 읽은 값이 모든 입력에서 원래 값과 같음을 보입니다.
`fitsStorage`에 따르면 첫 바이트는 3번부터 22번 사이에 있습니다.
실패할 때 반환하는 위치 0이 배제되므로 자릿수 범위, 불필요한 앞자리
0, 널 문자 검사도 모두 통과합니다. 검증기는 이미 아는 배열 위치는
직접 검사합니다. 분기 조건이 이전 부등식 하나와 모순되면 변수를
소거하기 전에 두 부등식만으로 반증을 재검사합니다.

`jihoop test decimal_proof`로 내보낸 Core에 대해 검증 조건을 다시
검사할 수 있습니다. [Jihoop 검사](../../testing/decimal.jhp)는 그 모델과
[실제 변환 함수](../../lib/std/bytes.jhp)를 Linux x86-64와 AArch64,
macOS, Windows, Wasm에서 `-O0`과 `-O3`로 비교합니다. 초기화,
반복 사이에 유지되는 값이 임의일 때의 한 자리 처리, 반복을 계속하거나
종료하는 분기, 쓰기 위치와 값, 반환 주소를 검사합니다. 모델에서 다시
읽을 때의 성공·실패 분기도 모두 추적합니다. 바이트 쓰기와의 대응은 이
테스트에 의존하며, 대상의 주소 범위에 들어가는 유효하고 쓰기 가능한
`IntBuffer`가 필요합니다. 커널 정리의 대상은 워드 모델입니다. 네이티브
테스트는 양쪽 극값과 표현 가능한 모든 10의 거듭제곱 주변에서 결과를
비교합니다.

## 하위 비트로 부호 있는 키의 인덱스 구하기

검증하는 `i64` 함수 본문에서 `&`의 한쪽 피연산자가 `2^n − 1` 꼴의
상수이고 `0 ≤ n ≤ 26`이면 마스크를 사용할 수 있습니다. `x = 2^n q + r`이고
`0 ≤ r < 2^n`이면 결과는 `r`입니다. 음수에도 적용되어 `-1 & 3`은
3입니다. [네 슬롯 맵](../../lib/std/verified/hashmap.jhp)은 이 규칙으로
처음 선택한 버킷의 범위와 슬롯 4에서 0으로 돌아가는 동작을 증명합니다.

```jihoop check
verified fn low(x: i64, q: i64, r: i64) -> i64
    requires x == 4 * q + r && 0 <= r && r < 4
    ensures result == r
{
    x & 3
}
```

계약은 산술식으로 씁니다. 0이 아닌 마스크를 기호 값에 적용하면 정수
변수가 하나 더 필요합니다. 작은 부등식 계에서 처음 소거한 순서가 정수
조건을 놓치면, 0이 아닌 계수가 모두 1이나 −1인 변수를 먼저 소거해 다시
시도할 수 있습니다. 두 경우 모두 같은 내림 규칙으로 증명서를 검사합니다.

## 등식으로 정수의 범위 좁히기

검증 함수와 `omega` 모두 선형 등식을 이용해 다른 부등식의 경계를
좁힐 수 있습니다. `x`와 `y`가 음이 아니고 `3*x + 5*y == 7`이라고
가정해 봅시다. 이 등식을 `y >= 0`에 더하면 `3*x + 6*y >= 7`입니다.
왼쪽은 3의 배수이므로 적어도 9입니다. 여기서 원래 등식을 빼면
`y >= 2`를 얻습니다. 그러면 `3*x + 5*y == 7`일 수 없습니다.

```jihoop check
theorem gap(x: MathInt, y: MathInt, h: Path(Bool, x >= 0 && y >= 0, true))
    -> Path(Bool, 3*x + 5*y != 7, true) by {
    omega
}
```

[교차 배치 예제](../../examples/verified_interleave.jhp)는 같은 규칙으로
여덟 칸을 다섯 칸씩 건너뛰며 순회하는 경우를 다룹니다. 부호 있는 정수
`tick`마다 `tick == 5 * lane + 8 * offset`과 `0 <= lane && lane < 8`을
만족하는 `lane`과 `offset`은 유일합니다. 등식은 수학적 정수로
해석합니다. `scheduled`는 주어진 두 값을 `locate`의 출력과 비교하므로
검사 도중 오버플로가 나지 않습니다. `jihoop test integer_congruence/interleave`로
정리를 확인하고 산술 증명서와 Core 증명서를 독립적으로 재검사할 수 있습니다.

## 주문 수량에 딱 맞는 묶음 찾기

5개, 7개, 13개짜리 묶음으로 11개를 만들 수 있을까요? 음이 아닌 정수
`x`, `y`, `z`가 `5*x + 7*y + 13*z == 11`을 만족한다고 가정하고
`s = 2*x + 3*y + 5*z`로 둡니다. 원래 등식에 3을 곱하면
`7*s + x + 4*z == 33`이므로 정수 `s`는 4 이하입니다. 5를 곱하면
`13*s - x - 4*y == 55`이므로 `s`는 5 이상입니다. 두 조건을 동시에
만족하는 정수는 없습니다.

```jihoop check
theorem noEleven(x: MathInt, y: MathInt, z: MathInt,
    h: Path(Bool, x >= 0 && y >= 0 && z >= 0, true))
    -> Path(Bool, 5 * x + 7 * y + 13 * z != 11, true) by {
    omega
}
```

[묶음 예제](../../examples/verified_pack.jhp)는 수량을 5로 나눈 나머지로
조합을 구합니다. `sound`는 성공했을 때 반환한 묶음으로 주문 수량을
정확히 맞춘다고 증명합니다. `complete`는 묶음 개수가 음이 아닌 수학적
정수인 조합이 **하나라도** 있으면 함수가 성공한다고 증명합니다.
`certificate(pack)`과 정수로 좁힌 두 경계를 이용하면 8개부터 9개까지
한 구간 전체가 불가능하다는 것도 보일 수 있습니다. 나머지 두 정리는
16개가 불가능하고 17개 이상의 모든 부호 있는 입력에 해가 있음을
보입니다. `jihoop test integer_gaps/pack`으로 예제를 실행하고 선형
증명, Core 검증 조건, 큐비컬 정리 여섯 개를 독립적으로 재검사해 보세요.

이번에는 7개, 11개, 13개짜리 묶음으로 23개를 만들어 봅시다. 이 경우
검사기는 서로 다른 두 상한을 결합합니다. 원래 등식에 2를 곱하고 7로
나누어 내리면 `2*x + 3*y + 3*z <= 6`을 얻습니다. 6을 곱하고 13으로
나누면 `3*x + 5*y + 6*z <= 10`입니다. 첫 부등식에 둘째 부등식의 두 배를
더하면 `8*x + 13*y + 15*z <= 26`입니다. 그런데 이 합의 7배는
`8*23 + 3*y + z`이므로 합은 27 이상이어야 합니다.

```jihoop check
theorem noTwentyThree(x: MathInt, y: MathInt, z: MathInt,
    h: Path(Bool, x >= 0 && y >= 0 && z >= 0, true))
    -> Path(Bool, 7 * x + 11 * y + 13 * z != 23, true) by {
    omega
}
```

`jihoop test integer_gaps/paired`로 계약과 정리에 사용한 세 번의 정수
내림을 재검사할 수 있습니다. 이 검사에서는 원점을 옮기거나 부호 있는
정수의 양 끝값을 써도 같은 결론이 나오는지 확인합니다. 31개, 47개,
61개짜리 묶음으로 565개를 만들 수 없다는 사실도 증명합니다.

재고가 한정된 경우도 살펴봅시다. 2개짜리가 한 묶음, 3개짜리가 두 묶음
남았습니다. `z`를 임의의 정수로 두어도 `2*x + 3*y + 5*z == 9`라면
`5*(x + y + 2*z) == 18 + x - y`여야 합니다. 우변은 16 이상 19 이하인데
이 구간에 5의 배수가 없습니다.

```jihoop check
theorem stockLimit(x: MathInt, y: MathInt, z: MathInt,
    h: Path(Bool, x >= 0 && x <= 1 && y >= 0 && y <= 2, true))
    -> Path(Bool, 2 * x + 3 * y + 5 * z != 9, true) by {
    omega
}
```

`x`의 상한을 2로 늘리면 `(2, 0, 1)`로 주문 수량을 맞출 수 있습니다.
`jihoop test integer_gaps/bounded gap_errors/more_stock`으로 증명과
반례를 확인해 보세요.

한 번의 내림으로 얻은 범위를 다음 계산에 쓸 수도 있습니다. 59개짜리는
열 묶음, 5개짜리와 80개짜리는 일곱 묶음씩 있을 때 714개를 주문했다고
합시다. 주문 수량이 맞는다고 가정하고 등식 양변에 `-11`을 곱하면
`4*y + 5*z`를 59로 나눈 나머지가 52입니다. `5*z <= 35`이므로
5개짜리가 적어도 다섯 묶음 필요합니다. 이번에는 처음 등식에 14를 곱합니다.
`11*y - z`를 59로 나눈 나머지가 25여야 합니다. 그런데 `5 <= y <= 7`이면
이 식의 값은 48 이상 77 이하입니다. 나머지가 25인 가장 가까운 두 수는
25와 84로, 둘 다 이 범위를 벗어납니다.

```jihoop check
theorem limited(x: MathInt, y: MathInt, z: MathInt,
    h: Path(Bool, 0 <= x && x <= 10 && 0 <= y && y <= 7 && 0 <= z && z <= 7, true))
    -> Path(Bool, 59 * x + 5 * y + 80 * z != 714, true) by {
    omega
}
```

5개짜리를 여덟 묶음까지 쓸 수 있으면 `(6, 8, 4)`로 주문을 맞출 수 있습니다.
`jihoop test integer_gaps/narrowing gap_errors/eighth`로 두 경우를 확인해 보세요.
`integer-gaps/stock`은 두 가지 재고 조건에서 690개부터 749개까지의 주문을
모두 검사하고 가능한 조합을 직접 열거한 결과와 대조합니다.

## 곱셈 전에 곱의 범위 증명하기

수학적 정수로 계산한 곱 자체에 조건을 걸 수 있습니다. 다음 사전조건은
`(-9223372036854775808, 1)`을 허용하고 같은 수에 `-1`을 곱하는 경우를
제외합니다. 검증기는 곱셈 명령에서 실제 결과가 부호 있는 정수의 양쪽
경계 안에 들어오는지 증명합니다.

```jihoop check
verified fn multiply(x: i64, y: i64) -> i64
    requires -9223372036854775808 <= x * y && x * y <= 9223372036854775807
    ensures result == y * x
{
    x * y
}
```

대신 두 인수의 범위를 지정해도 됩니다. 제곱이라면
`-3037000499 <= x && x <= 3037000499`로 충분합니다. 검증기는 두 구간의
양 끝값에서 나오는 네 가지 곱과 제곱이 음수가 아니라는 성질을 사용합니다.
한쪽 경계를 넘는 곱이 있으면 그쪽의 추정 범위를 버립니다.
[네제곱 예제](../../examples/verified_products.jhp)처럼 앞서 구한 곱의 범위를
다음 곱셈에서 활용할 수도 있습니다.

같은 실행 경로에서 두 인수를 정리한 선형식이 순서와 무관하게 일치하면
곱에 같은 기호를 씁니다. 새 기호는 경로별 개수 제한에 포함됩니다. 각 경로에서
인수에 직접 대응하는 부등식으로 범위를 구합니다. 한 인수만 1만큼 바뀌면
`x*(y+1) == x*y+x` 또는 뺄셈에 해당하는 식으로 두 곱을 연결합니다.
더 일반적인 분배법칙이나 인수 사이의 상관관계는 증명하지 못할 수 있습니다. 구간
증명이 실패해도 구체적인 반례를 제시하지 않습니다. 부호 있는 모델의 인자가
모두 정해지면 커널의 `MathInt` 연산으로 사전조건과 결과를 검사합니다.

## 재귀 호출의 종료 증명

재귀 함수의 마지막 `ensures` 뒤에 `decreases`를 적습니다. 다음 함수의
재귀 호출은 매번 더 작은 음이 아닌 입력을 받습니다. 사후조건은 입력을
2로 나눈 몫을 지정합니다.

```jihoop check
verified fn half(n: i64) -> i64
    requires n >= 0
    ensures 2 * result <= n && n < 2 * result + 2
    decreases n
{
    if n < 2 { 0 } else { 1 + half(n - 2) }
}
```

검증기는 호출 대상의 사전조건과 종료 척도의 엄격한 감소를 증명한 뒤
사후조건을 사용합니다. 재귀의 종료 척도는 함수 진입 시점의 인자를
참조하므로 반환값이나 지역 변수를 쓸 수 없습니다.

함수와 반복문 모두 최대 32개 정수식으로 사전식 순서를 지정할 수 있습니다.
`decreases blocks, left`이면 재귀 호출을 하는 쪽의 두 성분이 모두 음수가
아니어야 합니다. `blocks`가 감소하거나, `blocks`가 그대로인 채 `left`가
감소해야 합니다. 먼저 감소한 성분 뒤의 값은 다시 커져도 됩니다.
반복문의 시작으로 돌아가는 경로도 같은 방식으로 비교합니다. 종료 척도는
수학적 정수로 계산합니다.

상호 재귀하는 검증 대상 정수 함수들은 각각 성분 개수가 같은 종료 척도를
선언합니다. 컴파일러는 Core의 호출 관계에서 상호 재귀 그룹을 찾습니다.
그룹 안에서는 호출할 때마다 척도가 감소해야 합니다. 호출자의 척도는 함수
진입 시점의 인자로 계산합니다. 호출 대상은 인자의 타입이나 위치가 다르더라도
자신이 선언한 식에 실제로 받은 인자를 대입합니다. 그룹 전체를 검증해야
각 함수의 증명서를 사용할 수 있습니다.

[절반의 내림과 올림](../../examples/verified_halves.jhp)에서 `half(n)`의
척도는 `n, 1`입니다. `round_half(0, n)`을 호출하면 척도는 `n, 0`이 되어
`n`이 같아도 두 번째 성분이 감소합니다. 다시 `half`를 호출할 때는 `n`이
감소하므로 두 번째 성분은 1로 돌아갈 수 있습니다. 두 정리는 음이 아닌
입력에 대해 절반을 내린 값과 올린 값의 합이 원래 입력과 같고, 내림 결과가
기계 정수 나눗셈과 같음을 증명합니다.

```sh
out/jihoop run -O3 examples/verified_halves.jhp
out/jihoop check --explain --vc-proof out/halves.jvc examples/verified_halves.jhp
out/jihoop check --vc-core out/halves.jvir examples/verified_halves.jhp
out/jproof out/halves.jvc out/halves.jvir
out/jihoop check --cubical-proof out/halves.jcube examples/verified_halves.jhp
out/jihoop check --cubical-goals out/halves.jgoals examples/verified_halves.jhp
out/jproof out/halves.jcube out/halves.jgoals
```

`out/jihoop check --explain examples/verified_recursion.jhp`를 실행해 보세요.
[바이트 수 예제](../../examples/verified_recursion.jhp)는 재귀와 반복 구현을
검사하고, 작은 입력은 반사성으로 계산하며 큰 입력에는 증명서를 사용합니다.
종료 증명은 실제 스택 공간까지 보장하지 않습니다. 논리에서 부호 있는
모델의 계산 깊이가 128을 넘으면 해당 호출을 더 줄이지 않습니다. 유한 태그
투영은 모든 행을 계산해야 합니다.

## 증명 실패 이해하기

브라우저에서 [오버플로 예제](https://jihoop-lang.github.io/jihoop/?example=verified_increment#playground)를
열고 **전제 조건 지우기**를 눌러 다시 검사하세요. 오류가 난 줄로 이동한 뒤
조건을 복원해 보세요. 원본 예제에서는 증명서를 내려받아 편집기와 별도로
`jproof verified_increment.jpc`로 산술 증명서를 검사할 수 있습니다.

위의 `next`에서 사전조건을 지워 보세요. 부호 있는 정수 범위를 벗어나게 하는
입력과 이를 제외하는 조건의 예가 표시됩니다.

```text
counterexample: next(x = 9223372036854775807)
to exclude this case, consider requires x < 9223372036854775807
```

호출자가 지킬 수 있는 조건인지 먼저 확인하세요. 본문에서 경계값을 따로
처리해도 됩니다. `jihoop check --explain FILE.jhp`를 실행하면 실패한 기호
경로에서 마지막으로 거친 분기를 최대 24개까지 보여 줍니다. 성공하면
검증된 정수 함수마다 산술 인증서 수와 각 반복문에서 귀납법을 사용했는지
반복 횟수의 상한을 사용했는지 알려 줍니다.

스칼라와 고정 배열 인자에 대해서는 소거 과정에서 얻은 범위로 정수 후보를
구하고, 실패한 조건의 부정을 포함해 원래 경로의 모든 부등식을 검사합니다.
사후조건을 어기는 입력이 확인되면 그때 반환할 정수나 배열도 계산해
보여 줍니다. 이때 오류가 있는 프로그램을 실행하지 않습니다.
작은 값과 양 끝값으로 반례를 찾지 못하면 변수가 8개 이하이고 부등식이
24개 이하인 경로에서 등식을 이용해 다시 시도합니다. 예를 들어 함수
`f`에서 음이 아닌 입력에 대해 `47*x + 53*y + 61*z != 281`을 증명하려
한다고 합시다. `x = 0`에서 반례가 되려면 `53*y`를 61로 나눈 나머지가
281을 61로 나눈 나머지와 같아야 합니다. 검사기는 `y = 3`을 시도해서
`counterexample: f(x = 0, y = 3, z = 2)`를 찾습니다. 전체 작업량 한도
안에서 각 구간의 0 양쪽으로 최대 64개씩 후보를 시도합니다.

한 변수의 범위가 훨씬 넓으면 그 변수의 값을 마지막에 등식에서 구할 수도
있습니다. `x`는 0부터 128까지, `y`와 `z`는 각각 0부터 13까지라고 합시다.
`-x + 129*y - 127*z != 1077`의 반례를 찾으려면 `y = 9`, `z = 0`을
대입해 `x = 84`를 얻을 수 있습니다. 이 마지막 시도에서는 나머지 변수의
조합을 최대 4,096개 검사합니다. 해가 정수가 아니거나 `i64` 범위를 벗어나면
버리고, 남은 후보로 경로의 모든 조건을 다시 검사합니다.
`jihoop test counterexamples/wide_first`로 이 진단을 확인할 수 있습니다.

이 진단용 탐색은 검증 실패를 성공으로 바꿀 수 없습니다.
귀납법으로 가정한 반복 상태, 추상 메모리에서 읽은 값, 함수 계약만으로
추론한 호출 결과가 실제로는 나타나지 않을 수도 있습니다. 이런 경우와 정수
후보를 찾지 못한 경우에는 `no concrete counterexample established`라고
표시합니다.

## 귀납법으로 반복문 검증하기

```jihoop check
verified fn count(n: i64) -> i64
    requires n >= 0
    ensures result == n
{
    var i = 0
    while i < n
        invariant 0 <= i && i <= n
        decreases n - i
    {
        i += 1
    }
    i
}
```

1. `n >= 0`이므로 초기값 `0`이 불변식을 만족합니다.
2. 임의의 반복을 검사할 때는 반복문이 변경하는 각 정수 슬롯에 새 기호를
   부여한 뒤 불변식을 가정합니다. `i < n`이면 `i + 1 <= n`이므로 덧셈이
   안전하고 불변식도 유지됩니다.
3. 본문에 진입할 때 수학적 정수로 계산한 감소 척도 `n - i`가 0 이상이어야 합니다.
   반복문 처음으로 돌아가는 모든 경로에서 이 값이 엄격히 작아져야 합니다.
   `continue`에도 같은 규칙이 적용됩니다.
4. 반복 조건이 거짓이면 `i >= n`입니다. 불변식 `i <= n`과 결합하면 반환값이
   `n`임을 알 수 있습니다. `break`로 빠져나가면 그 경로에서 확보한 조건을
   유지합니다. `return`에 도달하면 즉시 사후조건을 검사합니다.

`for`나 `fold`는 슬라이스를 순회하기 전에 주소와 길이를 저장합니다.
본문에서 지역 변수에 다른 슬라이스를 대입해도 처음 저장한 입력은
그대로입니다. 반복을 귀납적으로 검증할 때 검사기는 반복문에서 다시 대입할
수 있는 지역 뷰의 주소를 반복 시작점에서 지웁니다. 본문에서 새 뷰에
접근하려면 그 지점에 도달하는 모든 경로에서 먼저 값을 대입하세요.
다시 대입하지 않은 복사본은 계속 쓸 수 있습니다.

[반복 횟수 상한](memory.md)을 검증할 수도 있습니다.
[verified_span.jhp](../../examples/verified_span.jhp)는 한 반복문에서 구간의
양 끝을 함께 갱신합니다. `unroll N`의 상한은 배열 길이마다 따로 계산합니다.
`rows[0].items.len`처럼 필드에 든 고정 배열의 길이도 쓸 수 있습니다.
슬라이스 길이는 입력에 따라 달라지므로 고정 상한으로 쓸 수 없습니다.

숫자 없이 `unroll`만 쓰면 상한을 추론합니다. 이 반복문은 값이 `n` 이상이
될 때까지 3씩 더합니다.

```jihoop check
verified fn step(n: i64) -> i64
    requires 0 <= n <= 12
    ensures n <= result <= n + 2
{
    var i = 0
    loop unroll {
        if i >= n { break i }
        i += 3
    }
}
```

`jihoop check --explain`을 실행하면 상한이 5로 나옵니다. `n = 12`일 때
3을 네 번 더한 뒤 결과를 반환하러 한 번 더 진입합니다. 검증기는 반복문마다
탐색한 경로 중 가장 많은 진입 횟수를 기록합니다. 한 번도 실행되지 않는
반복문에는 상한 1을 쓰고 65번째 진입이 가능하면 거부합니다. 증명 검사기는
`unroll 5`를 적었을 때와 똑같이 이 상한을 확인합니다. 직접 적은 상한은
고정되므로 이 예제에서 `unroll 4`는 검증에 실패합니다.

귀납 조건을 직접 적을 때는 `invariant`가 하나 이상, 그 뒤에 `decreases`가
하나 필요합니다. 두 식에서 현재 범위의 `i64` 지역 변수를 참조할 수 있습니다.
중첩된 반복문은 각각 감소 척도를 가집니다.
[transfer 예제](../../examples/verified_loops.jhp)에서는 불변식 두 개로 값을 옮겨도
합이 보존됨을 증명합니다.

### 카운터를 `for`에 맡기기

부호 있는 정수 반복문을 검증할 때는 증명하고 싶은 관계를 적으세요.
이 예제에서는 `total`이 지금까지 반복한 횟수와 같다고 적었습니다.

```jihoop check
verified fn count(n: i64) -> i64
    requires n >= 0
    ensures result == n
{
    var total = 0
    for i in 0..n invariant total == i { total += 1 }
    total
}
```

검증기는 `for i in start..stop`에서 처음 저장한 양 끝값으로
`i == start || (start < i && i <= stop)`과 감소 척도 `stop - i`를
제안합니다. 첫 번째 조건이 있어 `start > stop`인 빈 범위도 처리합니다.
`invariant`를 쓰면 불변식이 추가되고 `decreases`를 쓰면 제안한 척도를
대체합니다. 검증기는 `continue`로 카운터가 증가하는 경로를 포함해
모든 조건을 검사합니다. `unroll`로 반복 횟수의 상한을 검증할 수도 있습니다.
증명이 필요하지만 별도 계약을 쓰지 않은 함수에서 작은 리터럴 범위나 고정 배열을
순회하면 컴파일러가 최대 64회까지 반복 횟수를 제안하고 검증합니다.
직접 쓴 `invariant`나 `unroll`은 그대로 검사합니다.

슬라이스 매개변수 `a`에 대한 `for i in 0..a.len`은 아래에 나오는
`while i < a.len infer`와 같은 방식으로 범위와 앞 구간의 조건을 추론합니다.

`for i in start..=last`의 감소 척도는 `last - i`입니다. `i == last`일 때는
본문 끝에 도달하거나 `continue`를 만나면 1을 더하지 않고 반복을 끝냅니다.
`for i, x in a`에서는 불변식에 인덱스 `i`를 쓸 수 있습니다. 원소 `x`는
범위를 검사한 뒤에 읽으므로 본문에서만 쓸 수 있습니다.

## 카운터 범위 추론과 지역 술어 정의

`out/jihoop check --explain examples/verified_counter.jhp`로
[카운터 예제](../../examples/verified_counter.jhp)를 확인하세요.
`while i < n infer`는 `invariant i <= n`과 `decreases n - i`를 제안합니다.
`i > n`이면 두 값의 역할이 바뀝니다. 양쪽에는 현재 범위의 i64 이름,
배열이나 슬라이스의 길이 또는 음이 아닌 정수 리터럴을 씁니다. `infer` 뒤에 불변식을 추가하거나
`decreases`를 직접 지정할 수 있습니다. 검증기는 초기 조건, 불변식 보존,
종료성을 모두 검사합니다. 예를 들어 매번 2씩 증가하면 경계를 넘을 수 있어
종료하는 반복문도 추론에 실패할 수 있습니다.

검증기는 `while i < a.len infer`에서 `0 <= i && i <= a.len`과
`decreases a.len - i`를 제안합니다. 같은 슬라이스 길이를 상한으로 삼는
`forall(j, 0, a.len, P)` 사후조건을 완료한 앞 구간 `[0, i)`에도 적용해 봅니다.
`P`가 쓰기 가능한 슬라이스의 진입 시점 원소를 참조하면 뒤 구간
`[i, a.len)`이 원래 값을 보존한다는 조건도 제안합니다.
`out/jihoop check --explain examples/verified_swap.jhp`로 두 조건을 확인하세요.
[슬라이스 라이브러리](../../lib/std/verified/slices.jhp)의 복사, 덧셈, 교환 함수가
이 추론을 사용합니다.

```jihoop check
verified fn positions(a: [var]i64)
    ensures forall(j, 0, a.len, a[j] == j)
{
    var i = 0
    while i < a.len infer {
        a[i] = i
        i += 1
    }
}
```

제자리 덧셈에서는 원소를 읽을 때마다 입력의 범위 조건이 필요합니다.
진입 시점의 원소별 조건에 등장하는 모든 쓰기 가능한 입력이 뒤 구간에서
원래 값을 유지한다면 `infer`는 그 조건을 현재 뒤 구간에도 제안합니다.
반복문에 진입할 때와 다시 반복할 때마다 이 조건을 증명해야 합니다.
예를 들어 `a[i] += 1`의 오버플로를 피하려면
`a[i] < 9223372036854775807`을 사용합니다.

```jihoop check
verified fn increment(a: [var]i64)
    requires forall(j, 0, a.len, a[j] < 9223372036854775807)
    ensures forall(j, 0, a.len, a[j] == old(a[j]) + 1)
{
    var i = 0
    while i < a.len infer {
        a[i] += 1
        i += 1
    }
}
```

[제자리 갱신 라이브러리](../../lib/std/verified/update.jhp)는 쓰기 가능한
`i64` 슬라이스를 다룹니다. `fill(dst[lo..hi], value)`는 해당 구간의 모든
원소를 지정한 값으로 바꾸고 구간 밖의 원소는 그대로 둡니다.
`add_scalar(dst, delta)`는 모든 원소에 같은 값을 더합니다.
`add_assign(dst, src)`는 길이가 같고 겹치지 않는 슬라이스를 더합니다.
두 덧셈은 각 위치의 합이 표현 범위 안에 있으면 사용할 수 있습니다.
[비교 예제](../../examples/verified_update.jhp)는
사전조건 하나로 모든 유효한 위치에서 `add_assign`과 `add`의 결과가 같음을
증명합니다. 실행 시에는 부호 있는 정수의 양 끝값과 빈 슬라이스도 검사합니다.

```sh
out/jihoop run -O3 examples/verified_update.jhp
out/jihoop check --explain lib/std/verified/update.jhp
out/jihoop check --cubical-proof out/update.jcube examples/verified_update.jhp
out/jihoop check --cubical-goals out/update.jgoals examples/verified_update.jhp
out/jproof out/update.jcube out/update.jgoals
```

`result`에 의존하거나 고정 길이 배열 검색을 쓰는 식은 앞 구간 추론에서
제외하고 반환 시 검사합니다. 구간 불변식을 직접 지정하려면 `infer` 뒤에
`invariant`를 적으세요. 카운터 범위와 종료 척도는 계속 추론합니다.
추론한 모든 조건은 독립 검증용 Core 그래프에도 들어갑니다.

첫 계약 절 앞에서 `ghost within(x, limit): Prop = 0 <= x && x <= limit`으로
지역 술어를 정의하면 사후조건에 `within(result, n)`, 반복문에 `within(i, n)`을
쓸 수 있습니다. 매개변수는 수학적 정수 1~8개입니다. 본문에는 매개변수,
리터럴, `i64` 상수, 앞서 정의한 템플릿, 일반 계약 연산자를 쓸 수 있습니다. 검증할 때 인자를 대입하므로
실행 시 호출 비용이 없습니다. 선택 사항인 `int`와 `Prop`은 각각 정수식과
명제인지 검사합니다. `ghost target: int = n`처럼 매개변수가 없으면 기존과
같이 사전조건과 사후조건에서 진입 시점의 식을 가리킵니다.

## 고정 배열 비교하기

[배열 뒤집기 예제](../../examples/learn/reverse.jhp)에서는 원하는 결과를
순서대로 적습니다. 부호 있는 정수 계약에 `ensures result == [a[2], a[1], a[0]]`을
쓰면 검사기가 등식 세 개를 증명합니다. 마지막 인덱스만 `1`로 바꿔 보세요.
검사기는 반례로 입력과 실제로 뒤집은 결과를 함께 보여 줄 수 있습니다.

양쪽의 타입이 같아야 합니다. 고정 배열, `i64`로 구성된 레코드,
`items[i].values`처럼 값을 꺼내는 식을 서로 비교할 수 있습니다.
대괄호 안에는 타입이 같은 정수식이나 행, 레코드를 나열할 수 있습니다.
`a != b`는 적어도 한 쌍의 원소가 다르다는 뜻입니다. `requires`,
`ensures`, `invariant`에 쓸 수 있습니다. 사후 조건에서 `old(a)`는
함수를 호출할 때의 입력 배열 전체입니다. 슬라이스 안의 구간을 비교하려면
인덱스에 `forall`을 쓰세요.

다음 예제는 두 행의 순서를 바꿉니다. 한 행의 길이는 호출할 때 추론합니다.

```jihoop run
verified fn swap(comptime W: i64, rows: [2][W]i64) -> [2][W]i64
    ensures result == [rows[1], rows[0]]
= [rows[1], rows[0]]

let swapped = swap([[1, 2, 3], [4, 5, 6]])
println(swapped[0])
```

출력은 `[4, 5, 6]`입니다. 행별로 확인하려면
`ensures forall(i, 0, rows.len, result[i] == old(rows[1 - i]))`를 씁니다.
각 차원의 길이가 같아야 하므로 `[2][3]i64`와 `[6]i64`는 비교할 수 없습니다.
레코드는 같은 선언과 타입 인자를 가져야 하며 비교하는 모든 필드에 접근할 수
있어야 합니다. 비교하는 값 하나에는 `i64`가 최대 32개까지 들어갈 수 있습니다.

계약의 배열 리터럴에서도 `..`로 고정 배열을 펼칠 수 있습니다.
[배열 나누기 예제](../../examples/verified_split.jhp)에서는 `[2 * N]i64`를
길이가 `N`인 두 행으로 나눕니다. `ensures [..result[0], ..result[1]] == xs`는
두 행을 다시 이어서 입력의 각 원소와 비교합니다. 한 번에 한 차원만
펼치므로 `[..result]`에는 여전히 행 두 개가 들어 있습니다.

### 행이나 배열 필드 검사하기

계약에서도 본문과 같은 방식으로 `i64` 고정 배열을 선택할 수 있습니다.
아래 함수는 두 번째 행을 오름차순으로 정렬해 돌려줍니다.

```jihoop run
verified fn order_pair(rows: [2][2]i64) -> [2]i64
    ensures sorted(result)
    ensures permutation(result, old(rows[1]))
{
    let [a, b] = rows[1]
    if a <= b { [a, b] } else { [b, a] }
}

println(order_pair([[1, 2], [42, 7]]))
```

출력은 `[7, 42]`입니다. `permutation`은 선택한 행에서 각 값이 몇 번
나왔는지 확인합니다. 작은 수만 두 번 담으면 `sorted`는 통과해도
`permutation`에서 실패합니다.

레코드에는 `sorted(batch.items)`, `at_index(result.items, i, value)`,
`search_result(old(batch.items), key, result)`처럼 씁니다. 인덱스는 선택한
배열 안에서 0부터 셉니다. 모든 행을 검사하려면
`forall(i, 0, rows.len, sorted(rows[i]))`를 쓰세요.

`Fin` 인자로 실행 중에 행을 고를 수도 있습니다. 아래 예제의 첫 번째 행은
정렬되어 있지 않습니다. `i`가 가리키는 행만 정렬되어 있으면 되므로
출력은 `42`입니다.

```jihoop run
verified fn last(rows: [2][3]i64, i: Fin(2)) -> i64
    requires sorted(rows[i])
    ensures at_index(rows[i], 2, result)
    ensures rows[i][0] <= result
= rows[i][2]

println(last([[3, 2, 1], [20, 22, 42]], 1))
```

`search_result`에서도 같은 방식으로 행을 고릅니다. 다른 행에 같은 값이
있더라도 선택한 행에 없으면 검색 결과는 −1입니다. 사후조건에서는
`Fin` 반환값으로 행을 고를 수도 있습니다.

`permutation`에 `Fin` 인자를 쓰면 함수에 진입할 때의 행을 고릅니다.
이웃한 행에 같은 값이 있더라도 선택한 행에서 각 값이 나타난 횟수를
그대로 유지해야 합니다.

```jihoop run
fn reverse(rows: [2][3]i64, i: Fin(rows.len)) -> [3]i64
    ensures permutation(result, old(rows[i]))
= [rows[i][2], rows[i][1], rows[i][0]]

println(reverse([[1, 1, 2], [1, 2, 42]], 1))
```

출력은 `[42, 2, 1]`입니다. `old(cube[i][j])`처럼 여러 차원을 지정하거나
`old(groups[i].pairs[j])`처럼 필드를 거쳐 선택할 수도 있습니다.
[선택한 쌍 정렬 예제](../../examples/selected_pairs.jhp)는 정렬 조건과
순열 조건을 `Sigma` 결과에 함께 적고 그 결과에 관한 정리를 증명합니다.

## 고정 범위 양화사

[최댓값 예제](../../examples/verified_quantifiers.jhp)에서는 다음 두 조건을 함께
씁니다. 첫 번째는 반환값이 모든 원소 이상임을, 두 번째는 반환값이 실제
원소 중 하나임을 뜻합니다.

```jihoop check
verified fn max3(a: [3]i64) -> i64
    ensures forall(i, 0, a.len, result >= a[i])
    ensures exists(i, 0, a.len, result == a[i])
{
    var m = a[0]
    if m < a[1] { m = a[1] }
    if m < a[2] { m = a[2] }
    m
}
```

두 식 모두 하한 이상, 상한 미만의 정수를 본문에서 사용합니다. 양 끝점의
계산 결과는 0부터 32까지의 정수여야 합니다. 여기서 `a.len`은
상수 `3`입니다. 묶인 이름은 정수식이나 고정 배열의 첨자 식에 쓸 수
있습니다. 펼친 첨자는 모두 배열 범위 안에 있어야 합니다.
검증기는 각 본문을 논리곱 또는 논리합으로 연결합니다. 빈 범위에서는 첨자 0으로
한 번 타입을 확인하고 `forall`은 참, `exists`는 거짓으로 처리합니다.
중첩된 양화사는 서로 다른 이름을 사용하세요. 함수 계약 하나 또는 반복문 주석
한 묶음에서 중첩을 포함해 본문을 최대 256번 펼칩니다. 식 깊이와 탐색 한도도
그대로 적용됩니다.

각 끝점에는 리터럴, 추론한 길이, 고정 배열의 길이, 바깥 유한 범위의
인덱스를 `+`, `-`, `*`, `/`, `%`와 괄호로 조합해 쓸 수 있습니다. 예를 들어
`forall(i, 0, N - M, result[i] == xs[M + i])`는 길이가 `N + M`인
입력의 양쪽 끝에서 원소를 `M`개씩 덜어낸 결과를 확인합니다. 모든 중간
계산 결과가 `i64`에 들어가야 합니다.

모든 원소 쌍을 한 번씩만 비교하려면 안쪽 범위를 `i + 1`에서 시작하세요.
마지막 원소에서는 안쪽 범위가 비게 됩니다.

```jihoop run
verified fn first(xs: [3]i64) -> i64
    requires xs[0] <= xs[1] && xs[1] <= xs[2]
    ensures forall(i, 0, xs.len, forall(j, i + 1, xs.len, xs[i] <= xs[j]))
= xs[0]

println(first([20, 21, 22]))
```

`ghost bit(y): Prop = exists(i, 0, 2, y == i)`처럼 지역 술어에도 쓸 수 있습니다.

맨 앞에 원소 하나를 추가하는 함수를 검증해 봅시다. 입력의 `i`번째 원소를
출력에서 한 칸 뒤인 `i + 1`번째 원소와 비교합니다.

```jihoop run
verified fn prepend(comptime N: i64, xs: [N]i64, x: i64) -> [N + 1]i64
    ensures result[0] == x
    ensures forall(i, 0, N, result[i + 1] == xs[i])
= [x, ..xs]

println(prepend([20, 22], 10))
```

출력은 `[10, 20, 22]`입니다. 이 호출에서 `N`은 2이므로 `result[1]`과
`result[2]`를 각각 확인합니다. `i + 1`을 `i + 2`로 바꾸면 마지막 비교에서
`result[3]`을 가리켜 배열 범위를 벗어나므로 계약을 거부합니다.
[배열 이어 붙이기 검증](../../examples/verified_concat.jhp) 예제에서는
첫 배열의 길이로 두 번째 배열의 시작 위치를 구하고
`[..left, ..right]`의 두 부분을 각각 검사합니다.

고정 배열의 첨자 식에는 정수 리터럴, `N`처럼 추론한 길이, `xs.len` 같은
고정 배열의 길이, 유한 범위 양화사에 묶인 인덱스를 쓸 수 있습니다.
`+`, `-`, `*`, `/`, `%`와 괄호로 식을 만들며 중간 계산 결과도 `i64`에 들어가야 합니다.
예를 들어 `xs: [N]i64`의 마지막 원소는 `xs[N - 1]`입니다.
실행 중에 정하는 `i64` 위치에는 `at_index(xs, position, value)`를 쓰세요.
슬라이스 구간 양화사에서는 묶인 인덱스를 그대로 슬라이스 첨자에 씁니다.

열이 `W`개인 행렬을 한 줄로 펼쳤을 때 `k`번째 원소는 `a[k / W][k % W]`입니다.
[쌍 생성 예제](../../examples/verified_pairs.jhp)에서는 `i * (i - 1) / 2 + j`로
삼각형 모양의 범위에서 각 쌍의 위치를 구합니다. 고정 첨자와 유한 범위의
끝점에서 나눗셈은 소수 부분을 버리고, 0이 아닌 나머지는 나누어지는 수와
부호가 같습니다. 두 연산 모두 0으로 나누거나 `i64`의 최솟값을 `-1`로 나누면
오류를 냅니다. 일반 기호식에서는 `/`와 `%`를 쓸 수 없습니다.

### 행과 열로 행렬 검증하기

유한 범위 두 개를 중첩해 모든 칸에 대한 조건을 쓸 수 있습니다.
열이 `W`개인 행렬을 한 줄로 펼치면 `i`번째 행은 `i * W`에서 시작합니다.

```jihoop run
verified fn flatten(comptime H: i64, comptime W: i64, rows: [H][W]i64) -> [H * W]i64
    ensures forall(i, 0, H, forall(j, 0, W, result[i * W + j] == rows[i][j]))
= [for row in rows for x in row => x]

println(flatten([[1, 2, 3], [4, 5, 6]]))
```

결과는 `[1, 2, 3, 4, 5, 6]`입니다. 첨자마다 범위를 따로 검사합니다.
여기서 `rows[0][3]`은 다음 행이 있어도 첫 행의 열 범위를 벗어납니다.
`rows.len`은 행 개수인 2이고 `Fin(rows.len)`은 행 인덱스 타입입니다.
각 행의 길이 `rows[i].len`은 3입니다.
[전체 예제](../../examples/verified_flatten.jhp)에서는 이 길이를 안쪽
범위의 끝점과 펼친 배열의 첨자 `i * rows[i].len + j`에 씁니다.
`result[j][i]`와 `rows[i][j]`를 비교해 행렬의 전치도 검증합니다.

`items[i].grid[j][k]`처럼 필드와 첨자를 섞어 써도 됩니다.
`items[i].grid[j].len`으로 길이만 읽어도 필드 접근 권한과 두 첨자의
범위를 검사합니다.

### 유한 인덱스로 값 읽기

사전조건과 사후조건에서는 `Fin` 매개변수로 원소 하나나 행 전체를 고를
수 있습니다. [행렬 예제](../../examples/dependent_grid.jhp)는 사후조건과
함수 본문에서 같은 식을 씁니다.

```jihoop run
fn cell(comptime H: i64, comptime W: i64, rows: [H][W]i64,
    i: Fin(rows.len), j: Fin(rows[i].len)) -> i64
    ensures result == rows[i][j]
= rows[i][j]

theorem lookup(rows: [2][3]i64, i: Fin(2), j: Fin(3)) -> cell(rows, i, j) == rows[i][j] by contract

println(cell([[1, 2], [3, 42]], 1, 1))
```

결과는 `42`입니다. 첨자에는 `Fin` 이름을 그대로 쓰고, 선언한 상한은
해당 차원의 크기 이하여야 합니다. 예를 들어 `Fin(rows[i].len + 1)`이면
행의 끝을 벗어난 열도 고를 수 있어 검증기가 거부합니다. 다른 차원에는
고정 위치나 유한 범위 양화사의 인덱스를 함께 쓸 수 있습니다.
반환 타입이 `Fin`이면 사후조건에서 `ensures xs[result] == key`처럼
반환값을 첨자로 쓸 수도 있습니다. `old(...)`에서는 반환값을 쓸 수 없습니다.

배열이나 레코드 하나는 연속한 `i64` 32개 안에 들어가야 합니다. 정수 모델은
필드 선언 순서와 행 순서대로 값을 한 튜플에 담습니다. 정리에서 이차원
인덱스를 쓰려면 `[2][3]i64`를 그대로 쓰고, 입력을 한 줄로 펼치려면
`[6]Int64`를 쓰세요. `[2][3]i64`를 반환하는 함수도 행 단위로 읽습니다.
결과의 마지막 원소는 `f(xs)[1][2]`입니다.

### 두 행 빌리기

[행 교환 예제](../../examples/exchange_rows.jhp)에서는 행렬을 복사한
변수에 `swap(changed[0][..], changed[2][..])`을 호출합니다. 검증기는
두 슬라이스의 길이가 같고 서로 겹치지 않음을 확인합니다. 사후조건
`result == [rows[2], rows[1], rows[0]]`으로 가운데 행이 그대로임도
증명합니다.

검증하는 함수에서 고정 배열의 행을 빌릴 때는 리터럴 첨자를 쓰세요.
행렬은 매개변수이거나 함수의 가장 바깥 블록에서 선언한 지역 변수여야
합니다. 읽기 전용 슬라이스 매개변수에는 `rows[1]`을 바로 넘길 수 있습니다.
쓰기도 허용하려면 `var`로 선언하고 `[..]`을 명시하세요.

## 슬라이스 구간 양화사

검증한 [lower_bound](../../lib/std/verified/bounds.jhp)는 정렬된 슬라이스에서
키를 삽입할 수 있는 첫 위치를 찾습니다. 두 사후조건에 따라 키와 같은 값은
모두 오른쪽에 놓입니다. 반복문의 비교를 `<=`로 바꾸면 왼쪽 구간의 불변식을
유지할 수 없습니다. [하한 탐색 실습](https://jihoop-lang.github.io/jihoop/?example=lower_bound#playground)에서
직접 바꿔 보세요. 원본을 복원하면 [증명서와 기준 Core](separation.md)를 내려받을
수 있습니다. `jproof lower_bound.jvc lower_bound.jvir`로 두 파일을 검사하세요.

```jihoop check
import std.verified.bounds { lower_bound }

pub ghost before(x, key): Prop = x < key

verified fn cut(a: []i64, key: i64) -> i64
    requires sorted(a)
    ensures forall(i, 0, result, before(a[i], key))
    ensures forall(i, result, a.len, !before(a[i], key))
{
    lower_bound(a, key)
}

verified fn first(a: []i64) -> i64
    requires a.len > 0
    ensures exists(i, 0, a.len, a[i] == result) by 0
{
    a[0]
}
```

동적 양화사마다 `requires`, `invariant`, `ensures` 중 하나를 별도 절로 씁니다.
두 경계는 모두 `[0, a.len]`에 있어야 합니다. 위쪽 경계는 구간에서 제외하며
경계 순서가 뒤집힌 구간은 비어 있습니다. 인덱스는 산술식이나 `a[i]`의 직접
첨자로 쓸 수 있습니다. 검증기는 임의의 위치 하나를 정해 읽기, 쓰기, 호출을
거쳐 추적하므로 슬라이스 길이만큼 식을 펼칠 필요가 없습니다.
[호출 예제](../../examples/verified_lower_bound.jhp)에서는 읽기 전용 슬라이스의
첨자가 유효함을 확인한 뒤 그 위치에 계약을 다시 적용합니다.

여러 슬라이스를 비교할 때는 `forall(i, 0, dst.len, dst[i] == src[i])`처럼
모든 뷰에 같은 인덱스를 씁니다. 언급한 슬라이스마다 양쪽 경계가 길이 안에
있는지 확인합니다. [복사 예제](../../examples/verified_slices.jhp)에서
`requires disjoint(src, dst)`를 지우면 쓰기 권한과 다른 뷰의 분리를
확인할 수 없어 거부됩니다.

읽기 전용 입력을 각각 읽은 뒤에는 그 위치에도
`forall(i, 0, a.len, a[i] + b[i] <= limit)` 같은 관계를 적용할 수 있습니다.
`a[j + 0]`과 `b[j]`처럼 첨자를 정리하면 같은 선형식이 되어야 합니다.
[덧셈 예제](../../examples/verified_zip.jhp)는 각 합의 정확한 상한과 하한을
전제로 `std.verified.slices.add`를 사용합니다. 두 입력은 겹쳐도 되며
각각 출력과 분리되어야 합니다. 검증기와 `jproof`는 실행 경로마다
읽은 값을 따로 추적합니다.

`exists`의 `by`에는 양화사 바깥의 이름으로 인덱스를 지정합니다. 검증기는
인덱스가 구간에 속하고 그 위치에서 술어가 성립하는지 확인합니다.
`i == result`처럼 조건 없이 성립해야 하는 등식이 있으면 증인을 추론할 수
있습니다. 공용 `ghost`는 지역 템플릿과 같은 정수 매개변수를 받고 앞서 선언한
템플릿을 호출할 수 있습니다. `pub`으로 공개한 뒤 일반 모듈처럼 가져오면 됩니다.
실행 코드에는 남지 않습니다.

### 키가 나타나는 구간 찾기

[`std.verified.ranges`](../../lib/std/verified/ranges.jhp)는 `lower_bound`,
`upper_bound`, `equal_range`, `inclusive_range`를 제공합니다. 모두 정렬된 `[]i64`를
받습니다. 앞의 두 함수는 키와 같은 값들 바로 앞과 바로 뒤의 삽입 위치를
각각 돌려줍니다. `upper_bound`는 키와 직접 비교하므로
`9223372036854775807`도 검색할 수 있습니다.

`equal_range(a, key)`는 `0 <= lo <= hi <= a.len`을 만족하는 원소 두 개짜리
배열 `[lo, hi]`를 돌려줍니다. `lo` 앞의 값은 키보다 작고 `[lo, hi)` 안에서는
키와 같으며 `hi`부터는 키보다 큽니다. `[1, 2, 2, 4]`에서 `2`를 찾으면
`[1, 3]`, `3`을 찾으면 `[3, 3]`을 얻습니다. 두 위치의 차이가 일치하는
원소의 개수입니다. 이 개수가 양수이면 마지막 원소의 위치는 `hi - 1`입니다.

```jihoop check
import std.verified.ranges { equal_range }

verified fn last_match(a: []i64, key: i64) -> i64
    requires sorted(a)
    ensures search_result(a, key, result)
    ensures forall(i, 0, a.len, a[i] != key || i <= result)
{
    let r = equal_range(a, key)
    if r[0] == r[1] { -1 } else { r[1] - 1 }
}
```

두 번째 이진 탐색은 `a[lo..]`에서 수행합니다. 이 탐색의 결과는 상대
위치이므로 `equal_range`는 `lo`를 더해 `hi`를 구합니다.
[예제](../../examples/verified_ranges.jhp)는 두 경계가 전체 슬라이스를 두 번
검색한 결과와 같음을 증명합니다. 유효한 인덱스가 구간 안에 있을 필요충분조건이
해당 원소가 키와 같다는 것도 보입니다.
[실습](https://jihoop-lang.github.io/jihoop/?example=verified_ranges#playground)에서
구간이 비어 있지 않을 때 `r[0]`을 돌려주도록 바꿔 보세요. 그 위치의 값은
키와 같지만 뒤에 같은 값이 더 있으면 마지막 사후조건을 만족하지 못합니다.

### 한 번에 정렬하고 검색하기

[`sort_equal_range`](../../lib/std/verified/matches.jhp)는 정렬되지 않은
쓰기 가능 슬라이스를 받습니다. 제자리에서 정렬하고 바뀐 값에
`equal_range`와 같은 세 구간 조건을 보장합니다. `[3, 1, 3, 2]`에서
`3`을 찾으면 슬라이스가 `[1, 2, 3, 3]`으로 바뀌고 `[2, 4]`를 반환합니다.
빈 입력에는 `[0, 0]`을 반환합니다.

```jihoop check
import std.verified.matches { sort_equal_range }

verified fn count(a: [var]i64, key: i64) -> i64
    ensures 0 <= result && result <= a.len
{
    let r = sort_equal_range(a, key)
    r[1] - r[0]
}
```

구현에서는 `insertion_sort(a.data, a.len)` 다음에 `equal_range(a[..], key)`를
호출합니다. 첫 호출이 두 번째 호출에 필요한 정렬 조건을 증명합니다.
이 정렬 조건으로 접미 구간을 검색하거나 `a.len > 0`일 때 `a[0]`이
최솟값임을 증명할 수도 있습니다. [정렬 조건을 무효화하는 쓰기](separation.md)를
참고하세요.

### 원본 인덱스 찾기

원본을 유지하려면 `next_match(a, key, start)`를 `start = 0`부터
호출하세요. `[start, a.len)`에서 키가 처음 나타나는 인덱스를
반환하고, 키가 없으면 `a.len`을 반환합니다. `a.len`이 나오면
멈추세요. 키를 찾았다면 `next_start`로 그 다음 위치부터 검색을
재개합니다. 이렇게 하면 한 번 읽은 위치를 다시 읽지 않습니다.

```jihoop check
import std.verified.scan { next_match, next_start }

verified fn after(a: []i64, key: i64, i: i64) -> i64
    requires 0 <= i && i < a.len
    ensures i < result && result <= a.len
    ensures forall(j, i + 1, result, a[j] != key)
{
    next_match(a, key, next_start(i))
}
```

[`std.verified.scan`](../../lib/std/verified/scan.jhp)은 정렬 조건이
필요 없습니다. [커서 증명](structural.md)은 각 검색 결과가 같은
입력의 복사본에 `sort_equal_range`를 적용해 얻은 구간의 어느
위치와 대응하는지 보여 줍니다.

### 서로 다른 두 키로 검색하기

`inclusive_range(a, low, high)`는 `low <= high`를 요구합니다. **값**의 범위는
양 끝을 포함합니다. 반환하는 **위치**는 오른쪽 끝을 제외하는 구간입니다.
`[1, 2, 2, 4]`에서 `2`부터 `4`까지 찾으면 `[1, 4]`이고 `3`부터 `3`까지
찾으면 `[3, 3]`입니다. [예제](../../examples/verified_ranges.jhp)의 `between`
정리는 유효한 모든 인덱스에 대해 이 소속 조건을 증명합니다.

```jihoop check
import std.verified.ranges { lower_bound, upper_bound }

verified fn count_between(a: []i64, low: i64, high: i64) -> i64
    requires sorted(a)
    requires low <= high
    ensures 0 <= result && result <= a.len
{
    upper_bound(a, high) - lower_bound(a, low)
}
```

뺄셈 결과가 음수가 될 수 없는 이유를 살펴봅시다. 상한 위치 `u`가 하한
위치보다 앞선다고 가정하면 `u`는 유효한 인덱스입니다. 이 위치에서 두
계약을 적용하면 `a[u] > high`와 `a[u] < low`가 동시에 성립하므로 모순입니다.
검사기는 사후조건, 호출 전제조건, 반복문 불변식을 증명할 때 정수 하나를
반환한 호출의 결과에 전칭 조건을 적용할 수 있습니다. 이때 해당 인덱스가
범위 안에 있음을 증명해야 합니다. 두 호출은 같은 읽기 전용 입력을 관찰해야
합니다. 부분 슬라이스의 위치는 원래 입력의 좌표로 환산합니다. 쓰기 가능한
입력을 읽기 전용 뷰로 넘긴 경우에는 이 규칙을 적용하지 않습니다.
실행 시 추가로 원소를 읽지 않습니다. [독립 재검사](separation.md)도 참고하세요.

## 증명 확인하기

```sh
out/jihoop check --cubical-stats examples/verified_loops.jhp
out/jihoop run examples/integers_verified.jhp
```

`symbolic` 행은 검사한 선형 산술 증명서 수를 표시합니다. 큐비컬 행의
`replayed`는 별도로 전술 스크립트 재검사 횟수를 셉니다. 검증기는 각 목표를
부정하고 푸리에–모츠킨 소거법으로 모순을 찾습니다. 정수에서 `a > b`는
`a - b - 1 >= 0`과 같습니다. 부등식에 양의 정수 가중치를 곱하고 더해
새 부등식을 만듭니다. 모든 변수 계수에 공약수가 있으면 상수항을 그 배수로
내릴 수 있습니다. 변수를 소거한 뒤에도 같은 규칙을 적용합니다.
마지막 가중합에서 모든 변수의 계수가 0이고 상수항이 음수이면 모순입니다.

예를 들어 `x + y == 1`과 `x - y == 0`에서 `2*x - 1 >= 0`과
`1 - 2*x >= 0`을 얻습니다. 상수항을 2의 배수로 내리면 `2*x - 2 >= 0`과
`-2*x >= 0`이 됩니다. 더하면 `-2 >= 0`이라는 모순이 나옵니다.
[홀짝성 예제](../../examples/verified_rounding.jhp)는 이렇게 얻은 증명서를
모든 부호 있는 정수 입력에 관한 정리에서 재사용합니다.

변수를 없애는 순서에 따라 어떤 범위를 더 좁힐 수 있는지가 달라집니다.
`x <= 2`와 `x > 2*y`에서 `x`를 먼저 없애면 `2*y <= 1`입니다.
`y`가 정수이므로 `y <= 0`이고 따라서 `3*x + 4*y <= 6`입니다.
두 변수가 있는 작은 문제에서는 증명기가 두 순서를 모두 시도할 수 있습니다.
검사기는 어느 순서에서 얻은 증명서든 같은 규칙으로 검사합니다.

좁힌 범위를 다른 부등식에 다시 쓸 수도 있습니다. 예를 들어 `-2 <= y`이고
`6*x + 7*y <= 1`일 때 `7*x + 4*y <= 6`임을 보이려고
`7*x + 4*y >= 7`을 가정합니다. `x`를 없애면 `25*y <= -35`이므로
`y`는 `-2`입니다. 이 값을 대입하면 `6*x <= 15`와 `7*x >= 15`가
나옵니다. 두 조건을 모두 만족하는 정수는 없습니다.

```sh
out/jihoop check --vc-proof out/round.jvc examples/verified_rounding.jhp
out/jproof out/round.jvc
```

[재검사기](../../compiler/symbolic/reflect.jhp)는 커널의 불리언 분기 연산으로
가중합을 다시 계산하고 결과 식을 반사성으로 확인합니다. 소거 과정에서 계산한
계수는 재사용하지 않습니다. 비트 덧셈기의 폭은 허용되는 계수와 가중치 합을
담을 수 있게 정했습니다. 이 절차는 산술 증명서를 검사합니다. 소스에서 Core로의
변환, 기호 실행, 증명 목표 생성과 산술 검사를 커널 연산으로 표현하는 코드는
신뢰합니다. 정리에서 정수 스칼라 함수의 계약을 재사용할 때 사전조건을 만족하는
부호 있는 정수 입력에는 [`certificate(f)`](kernel.md#부호-있는-정수-계약을-정리로-사용하기)를,
유한 모델에는 [`certificate(f, T)`](kernel.md#정수-함수의-유한-모델)를 씁니다.
부호 있는 정수 증명서는 [Core 검증 조건](separation.md#core에서-검증-조건-재구성하기)의
재검사도 통과해야 합니다. 최적화와 기계어의 정확성은 검증 범위 밖입니다.

## 한도

- 선형 산술, 스칼라 복사, 분기, 반환, 주석을 단 반복문, 검증 함수의
  직접 호출과 종료 척도가 감소하는 자기 호출을 지원합니다. [이진 탐색](memory.md#슬라이스의-이진-탐색)처럼
  절댓값이 67,108,864 이하인 상수로 나누면 나머지를 선형식으로 다룹니다.
  제수가 변수이거나 더 큰 상수이면 기호 곱을 도입하고 부호와 크기에 따라
  경우를 나누어 가능한 결과를 보수적으로 근사합니다. 임의의 포인터 연산과
  미검증 함수 호출은 지원하지 않습니다.
- 변수 계수의 최대공약수를 이용해 상수항을 내립니다.
  예를 들어 `3 * x == 1`과 `6 * x - 15 * y == -1`의 모순을 증명합니다.
  변수가 8개 이하이고 부등식이 24개 이하일 때는 소거 단계마다 등식을
  최대 4개 이용해 범위를 좁히는 방법도 시도합니다.
  [묶음 예제의 탐색](../../compiler/symbolic/gap.jhp)은 방향이 반대인
  부등식을 최대 네 쌍 고릅니다. 각 변수를 경곗값으로부터의 거리로
  바꾼 뒤 상한에 쓰이는 서로 다른 계수 벡터를 최대 128개 시도합니다.
  그중 둘에 합이 128 이하인 양의 정수 가중치를 곱해서 더할 수 있습니다.
  [유한한 범위](../../compiler/symbolic/bounded_gap.jhp)가 주어지면
  2부터 128까지의 수를 골라 각 계수를 그 수의 배수로 맞춰 봅니다.
  계수를 조정할 때마다 해당 변수의 상한이나 하한을 사용합니다.
  변수가 네 개 이하인 등식에서 각 계수의 절댓값이 128 이하이고 각 변수의
  구간 폭이 128 미만이면 최대 네 번까지
  [범위를 좁힙니다](../../compiler/symbolic/narrow.jhp).
  식 전체의 범위보다 큰 수로 나눠 변수 하나의 범위를 구하는 방법도
  시도합니다. 재검사기는 새 상한과 하한을 각각 전제에서 다시 도출합니다.
  탐색은 불완전합니다. 예를 들어 음이 아닌 `x`, `y`, `z`에 대해
  `47*x + 53*y + 61*z == 539`가 불가능하다는 사실을 놓칠 수 있습니다.
  모순을 증명한 사전조건은 거부하지만 만족하는 입력의 존재까지 보장하지는
  않습니다. 검증 실패가 곧 반례의 존재를 뜻하지는 않습니다.
- 경로마다 매개변수, 반복문이 변경하는 슬롯, 호출 결과, 몫, 곱을 합쳐 독립된 정수
  기호를 최대 32개 도입할 수 있습니다. 탐색 작업량, 프레임 복사량, 식 깊이,
  계수와 증명 가중치에도 한도가 있습니다. 한도를 초과하면 검증에 실패합니다.
  [커널 작업 한도](compiler.md)도 적용됩니다.
