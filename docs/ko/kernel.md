# jihoop 커널 문법

`.jhp` 한 파일 안에 프로그램과 증명을 함께 쓸 수 있습니다. `fn`은 실행할 함수를
정의하고, `def`와 `theorem`은 커널이 타입을 검사할 항을 정의합니다.
[언어 문법](language.md)에서 쓰는 불 값, 유한한 레코드와 합 타입은 양쪽에서 공유합니다.

## 첫 번째 증명 검사하기

스위치를 두 번 누르면 처음 상태로 돌아올까요? 브라우저에서 **검사**를 누르거나
아래 두 줄을 `proof.jhp`로 저장한 뒤 `jihoop check proof.jhp`를 실행하세요.
증명만 있는 파일에는 `main`이 필요 없습니다.

```jihoop check
def flip(b: Bool) -> Bool { !b }
theorem undo(b: Bool) -> Path(flip(flip(b)), b) by decide
```

`!`는 `true`와 `false`를 서로 바꿉니다. `Path(flip(flip(b)), b)`는
“두 번 바꾸면 처음 값 `b`와 같다”라고 읽습니다. 컴파일러가 두 끝점의 타입이
불리언임을 알아냅니다. 타입까지 쓰면 `Path(Bool, flip(flip(b)), b)`입니다.

`by decide`는 가능한 두 입력을 모두 검사합니다. `flip(flip(b))`를
`flip(b)`로 바꿔 다시 검사하면 오류 메시지에 `left = false, right = true`가
나옵니다. 다음 줄의 `b : Bool = true`가 입력입니다. `true`에서 시작해 한 번만
뒤집으니 `false`가 됐네요. 한 번 더 뒤집도록 고치고 다시 검사해 보세요.

## 값과 증명을 함께 돌려주기

같은 증명을 단계별로 풀어 쓰고, 계산 결과와 증명을 한 쌍으로 돌려주는 함수를
만들어 봅시다. 이 페이지의 예제는 각각 따로 검사할 수 있습니다.

```jihoop check
def flip(b: Bool) -> Bool { !b }

theorem undo(b: Bool) -> Path(Bool, flip(flip(b)), b) by {
    cases b
    refl
}

def checked(b: Bool) -> Sigma(y: Bool, Path(Bool, flip(y), b)) {
    (flip(b), undo(b))
}

theorem example : Path(Bool, fst(checked(true)), false) { refl }
```

`checked(true)`는 결과와 그 결과에 대한 증명을 한 쌍으로 돌려줍니다.
`fst`로 결과를 꺼냅니다. 마지막 줄의 `false`를 `true`로 바꾸면 두 끝점이
서로 달라 `refl`이 실패합니다. `undo`의 `cases b`는 두 입력에 대한 목표를
만들고 `refl`은 각 목표의 양 끝을 계산해서 비교합니다.

## 선언과 항

| 문법 | 용도 |
| --- | --- |
| `def f(x: A) -> B { t }` | 결과 타입 `B`에 맞게 본문을 검사합니다. `B`에서 `x`를 쓸 수 있습니다. |
| `theorem h : T by { ... }` | [전술](tactics.md)로 타입 `T`의 항을 만듭니다. 중괄호에 직접 항을 써도 됩니다. |
| `opaque h : T { t }` | 본문을 검사한 뒤 다른 식을 계산할 때는 펼치지 않습니다. |
| `[A: Type]`, `.{u}` | 암묵적 인자와 [우주 매개변수](cubical.md#우주-매개변수)를 선언합니다. |
| `Sigma(x: A, B)` | 두 번째 필드의 타입이 첫 번째 값에 의존하는 쌍입니다. |
| `(A, B, C)`, `(a, b, c)`, `p.1` | 튜플 타입과 값을 만들고 두 번째 필드를 읽습니다. |
| `Path(x, y)`, `Path(A, x, y)` | 같은 타입 안의 경로입니다. 끝점에서 타입을 추론하거나 `A`를 직접 씁니다. |
| `PathP(p, x, y)` | `p`를 따라 타입이 변하는 [의존 경로](cubical.md#항-작성하기)입니다. |
| `hit`, `mutual` | [생성자와 경계](hit.md)를 선언하거나 [여러 타입족](families.md)을 함께 정의합니다. |

왼쪽과 오른쪽 어느 끝점에서든 타입을 얻을 수 있습니다. `n`이 `UInt8`이면
`Path(0, n)`과 `Path(n, 0)` 모두 숫자 `0`을 한 바이트로 검사합니다. 두 끝점만으로
타입과 우주를 알아낼 수 없다면 `Path(Bool -> Bool, fn x => x, fn y => y)`처럼
타입을 직접 쓰세요. 목표에는 경로의 타입까지 표시되므로 추론 결과를 확인할 수 있습니다.

## 증명에서 튜플 사용하기

괄호 안에 원소를 두 개 이상 씁니다. 필드 번호는 0부터 시작하며 괄호를 묶은
방식을 따릅니다. `(a, b, c)`의 `.1`은 `b`이고, `(a, (b, c))`의 `.1`은
안쪽 쌍 전체입니다.

```jihoop check
def turn(p: (Int64, Bool, Int64)) -> (Int64, Bool, Int64) {
    (p.2, p.1, p.0)
}
theorem twice(p: (Int64, Bool, Int64)) -> turn(turn(p)) == p by refl
theorem inner(p: (Bool, (Int64, Bool))) -> p.1.0 == fst(snd(p)) by refl
theorem packed(p: Sigma(A: Type, A)) -> p.1 == snd(p) by refl
```

모든 원소가 타입이면 기본적으로 튜플 타입으로 해석합니다. 두 타입을 값으로
저장할 때는 `Sigma(A: Type, Type)`처럼 원하는 타입을 지정하세요. 튜플 타입은
오른쪽으로 중첩된 `Sigma` 쌍으로 풀이됩니다. 직접 쓴 `Sigma`의 필드는 두
번째 값이 쌍이어도 `.0`과 `.1` 두 개입니다. `p: Sigma(A: Type, A)`라면
`p.1`의 타입은 `p.0`입니다.

구체적인 `def`는 중첩된 튜플이나 고정 정수 배열을 담은 튜플도 인자로 받고
반환할 수 있습니다. 번호가 붙는 필드는 모두 실행할 때 표현할 수 있어야 합니다.
실행 시 지울 증명은 `Sigma`의 두 번째 필드에 넣으세요.
[세 채널 순환 예제](../../examples/proof_tuples.jhp)는 같은 정의를 정리와
검증된 함수에서 함께 씁니다.

## 유한한 레코드와 생성자 사용하기

실행 코드에서 쓰는 레코드 리터럴, 필드 접근과 생성자 패턴을 정의에서도 그대로
씁니다. 아래의 `Option(Flags)`에는 값이 없다는 뜻의 `None` 하나와 두 불 값의
조합에 따라 만들어지는 `Some` 네 개가 있어 총 다섯 가지 값이 가능합니다.

```jihoop check
import std.option { Option, Some, None }

struct Flags { left: bool, right: bool }

def swap(x: Flags) -> Flags { Flags { left: x.right, right: x.left } }
def update(x: Option(Flags)) -> Option(Flags) {
    match x { None => None, Some(p) => Some(swap(p)) }
}
theorem back(x: Option(Flags)) -> update(update(x)) == x by decide
```

반환 타입을 보면 `None`이 어느 타입의 값인지 알 수 있습니다. `Ok(b) == result`처럼
등식에서는 양쪽 어느 끝점에서든 타입을 얻을 수 있습니다. 생성자만 보고 타입
인자를 모두 알 수 없을 때는 `Option(Flags).None`이나
`Result(Bool, Flags).Ok(true)`처럼 타입을 적으세요. 패턴에서는 생성자의
필드를 차례로 바인딩합니다. 읽지 않는 필드 자리에 `_`를 써도 됩니다.

불 값, 공개 필드를 가진 일반 레코드와 태그가 붙은 합 타입으로 만든 구체적인
비재귀 타입을 사용하세요. 검사기는 타입마다 가능한 값을 최대 128개까지
열거합니다. 곱 하나에 필드는 최대 64개, 값 하나의 실행 시 크기는 최대
64워드입니다. 포인터나 비공개 필드가 있거나 필드가 겹치면 열거할 수 없습니다.
커널과 내보낸 증명에서는 값 하나를 유한 타입의 생성자 하나로 나타냅니다.
실행 코드에서 호출할 때는 원래 레코드와 합 타입의 메모리 배치를 씁니다.
선택한 생성자의 필드만 논리 값에 반영합니다.

## 함수에서 증명 사용하기

`fn`에서 커널이 검사한 `def`를 호출하고 반환값의 성질도 명시할 수 있습니다.
아래 함수는 비어 있지 않은 배열에서 요청한 인덱스가 범위를 벗어나면 가까운
끝으로 옮깁니다.

```jihoop run
def nonnegative(x: Int64) -> Int64 { if x < 0 { 0 } else { x } }

fn clamp(n: i64, x: i64) -> Sigma(i: i64, 0 <= i < n)
    requires n > 0
= if x < n { nonnegative(x) } else { n - 1 }

theorem bounded(n: Int64, x: Int64, h: n > 0) -> Fin(n) { clamp(n, x, h) }

println(clamp(2, -5), clamp(2, 100))
```

결과는 `0 1`입니다. 일반 코드에서는 컴파일러가 `n > 0`을 증명합니다.
실행할 때는 정수 두 개를 넘기고 정수 하나를 돌려받습니다. 증명 안에서는
`clamp(n, x, h)`에 전제조건의 증거를 넘기고 한 쌍을 받습니다. `fst`로
인덱스를 꺼내고 `snd`로 범위 증명을 꺼냅니다. 커널에서 `Fin(n)`은
`Sigma(i: Int64, 0 <= i < n)`을 줄여 쓴 것입니다.
[전체 예제](../../examples/dependent_results.jhp)에서는 이 인덱스를 `def`에
넘깁니다. 실행 중에 길이가 정해지는 슬라이스에는
[호출할 때 인덱스 검사하기](safety.md#호출할-때-인덱스-검사하기)를 참고하세요.

`Fin(n)` 매개변수에는 증명 안에서 쌍을 그대로 넘깁니다.
[인덱스 뒤집기 예제](../../examples/dependent_indices.jhp)의 함수는
`i: Fin(n)`을 받아 다시 `Fin(n)`을 돌려주므로 결과를 두 번째 호출에 바로
넘길 수 있습니다. `omega`와 `by contract`는 `snd(i)`를 가정으로 쓸 수
있습니다. 일반 코드에서 같은 인자는 `i64` 하나입니다.

[유한 인덱스 예제](../../examples/finite_lookup.jhp)에서는 함수와 정리가
같은 `Fin` 첨자로 고정 배열을 읽습니다. 정리에서는 `xs`의 길이로
인스턴스를 추론합니다. `get[4](xs, i)`라고 직접 써도 증명 목표가 같습니다.
`by contract`는 가능한 인덱스마다
정리에서 고른 원소가 함수의 증명서가 보장하는 원소와 같은지 확인합니다.

```jihoop check
fn get(comptime N: i64, xs: [N]i64, i: Fin(xs.len)) -> i64 ensures result == xs[i] = xs[i]
theorem read(xs: [4]i64, i: Fin(4)) -> get(xs, i) == xs[i] by contract
theorem third(xs: [4]i64) -> get(xs, 2) == xs[2] by contract
theorem prefix(xs: [4]i64, i: Fin(2)) -> get(xs, i) == xs[i] by contract
```

여기서 `2`는 `Fin(4)`에 맞는지 확인한 뒤 `(2, refl)`과 같은 쌍과 증명으로
바뀝니다. 반환값에도 `def second: Fin(3) { 1 }`처럼 쓸 수 있습니다.
상한을 상수로 계산할 수 있고 숫자가 그 범위에 들어야 합니다. 인덱스가
일반 정수이거나 상한이 아직 정해지지 않았다면 `h: 0 <= i < n`을 증명해서
`(i, h)`를 넘기세요.

`prefix`에서 `get`이 받는 타입은 `Fin(4)`입니다. 컴파일러는 값 `fst(i)`를
그대로 쓰고 `snd(i)`를 가정으로 삼아 `omega`로 더 넓은 범위를 증명합니다.
두 상한이 모두 양의 상수라면 인자와 반환값에 이 규칙을 쓸 수 있습니다.
새 증명도 검사를 거치며 신뢰 요약에 표시됩니다. 범위를 좁히려면 직접
증명을 제공해야 합니다.

`fn`의 반환 타입 `Sigma(y: T, P)`에서 이름 `y`는 `P` 안에서만 쓸 수 있습니다.
본문은 `T` 값을 반환하며 컴파일러는 그 값이 `P`를 만족하는지 증명합니다.
입력의 전제조건은 반환 타입 뒤에 적습니다. `P`가 사후조건이므로 `ensures`는
따로 쓰지 않습니다. 호출하는 곳이 없어도 함수는 검증합니다.

- 정수, 고정 길이 `i64` 배열, 부호 없는 정수에는 각 검증기의 계약 문법으로
  조건을 적습니다. 불리언 조건은 `Path(Bool, P, true)`를 줄여 쓴 것이며
  이 경로를 직접 적어도 됩니다.
- 고정 배열에 `Sigma(ys: [3]i64, sorted(ys) && permutation(xs, ys))`를
  쓰면 각 정수가 입력과 출력에 같은 횟수만큼 나타나는지도 검사합니다.
  `permutation`은 단독으로 쓰거나 `&&`로 다른 조건과 연결하세요.
  [정렬 예제](../../examples/dependent_sort.jhp)에서 `snd(sort3(xs))(z)`는
  임의의 정수 `z`에 대해 두 조건을 함께 증명합니다.
- 유한한 값으로 이루어진 함수에서는 `Path(Bool, y, !x)`처럼 두 유한한
  값 사이의 경로도 쓸 수 있습니다.
- 정수나 고정 배열을 다루는 함수는 증명 안에서 이름으로 호출할 수 있습니다.
  `int_model(f)`와 `bv_model(f)`는 값만 주고 `certificate(f)`는 기존
  증명서를 줍니다. 슬라이스에는 [스냅샷 모델](#배열과-슬라이스-증명서)을 씁니다.
- `def`에서는 `Sigma`의 두 성분을 직접 작성합니다. 두 번째 성분이 경로나 경로를 반환하는 함수라면
  실행할 때는 첫 번째 성분만 돌려줍니다.
  [원소 두 개 정렬하기](../../examples/cubical_runtime.jhp)에서는 순서와
  원소 보존을 증명하고 일반 배열을 반환합니다. 실행할 수 있는 연산은
  [적용 범위와 신뢰](cubical.md#적용-범위와-신뢰)를 참고하세요.

[큐비컬 문법](cubical.md)은 차원, 운반, 합성, 붙이기를 다룹니다. 귀납법을
공부할 때는 [중첩 재귀](nested.md)와 [귀납적 귀납 타입](inductive.md)으로
이어가세요. [libmath](https://jihoop-lang.github.io/libmath/docs/ko/)는
이 문법으로 작성한 수학 라이브러리입니다.

## 유한한 정의와 구현 비교하기

`i64` 계약과 반복문 불변식은 [정수 프로그램의 기호 검증](symbolic.md)을 참고하세요.

`verified fn`으로 실행 함수가 투명한 `def` 명세와 일치하는지 확인합니다.
매개변수의 타입과 순서, 반환 타입이 일치해야 합니다. 불리언은 함수에서
`bool`, 명세에서 `Bool`로 씁니다.

```jihoop check
def invert(x: Bool) -> Bool { !x }

verified fn flip(x: bool) -> bool implements invert {
    if x { false } else { true }
}
```

첫 번째 분기의 값을 `true`로 바꾸면
`counterexample: flip(true) expected false, got true`라는 반례가 나옵니다.
`jihoop check --cubical-stats examples/verified.jhp`로
[신호등과 불리언 예제](../../examples/verified.jhp)의 두 검증 결과를 확인하세요.
빌드할 때도 최적화 전에 호출되지 않는 함수까지 검사합니다.

[검증한 옵션 예제](../../examples/verified_option.jhp)는 `Option(Flags)`와
`Result(Flags, Fault)`를 사용합니다. 먼저 `Flags`에서 `Flags`로 가는 임의의
함수에 대해 `map_option`이 항등함수와 합성을 보존함을 증명합니다. 이어서
`map_flags`에서 `std.option`의 `x |> map(swap_flags)`를 호출합니다.
컴파일러는 `None`을 포함한 다섯 입력에 대해 이 특수화를 검사합니다.
`std.result.map_ok`에 두 필드를 맞바꾸는 인라인 콜백을 넘겨도
오류 값이 보존됨을 확인합니다.

유한 타입을 검증하는 함수에서 결과 타입을 명시한 일반 고차 함수 템플릿을
부를 수 있습니다. 검사기는 별도의 인스턴스를 만들어 콜백을 검사하고 Core를
실행해 모든 입력의 결과표를 구합니다. 일반 코드에서 이미 호출한 인스턴스는
이 결과표에 쓰지 않습니다. 도달할 수 있는 각 호출 지점에서 대상 함수의
사전조건이 성립해야 합니다.

[콜백 예제](../../examples/finite_callbacks.jhp)는 레코드 하나와 선택적
레코드 하나를 캡처합니다. 입력 조합 `3 × 4 × 5 = 60`개를 모두 검사해
`None`과 `Some(None)`을 구별합니다. 캡처한 값도 명시적 매개변수와 함께
입력 조합 65,536개 제한에 포함됩니다. 유한 콜백에는 주소를 캡처하거나
부수 효과가 있는 연산을 쓸 수 없습니다.

```sh
out/jihoop run examples/verified_option.jhp
out/jihoop check --trust-summary --cubical-proof out/option.jcube examples/verified_option.jhp
out/jihoop check --cubical-goals out/option.jgoals examples/verified_option.jhp
out/jihoop build jproof
out/jproof out/option.jcube out/option.jgoals
```

앞의 세 정리는 커널 규칙만 사용하고 뒤의 세 정리는 `finite`에 의존합니다.
독립 검사기는 증명에 담긴 유한 모델을 받아 여섯 증명을 목표와 대조해
다시 검사합니다. 원래 실행 함수를 직접 실행하지는 않습니다.

## 계약 작성과 증명 재사용

별도 정의를 지정하는 대신 선택 사항인 `requires` 한 개와 필수인 `ensures` 한 개를
쓸 수 있습니다. 사후조건에서 `result`는 반환값을 가리킵니다. 조건은 큐비컬
식으로 작성합니다. 연산자 우선순위는 높은 순서대로 불리언 부정 `!`, 유한한 값의
비교 `==`와 `!=`, 논리곱 `&&`, 논리합 `||`입니다.

```jihoop check
verified fn keep(b: bool, x: bool) -> bool
    requires b
    ensures result == x
{
    if b { x } else { false }
}

theorem kept(b: Bool, x: Bool) ->
    Path(Bool, if b { keep(b, x) } else { x }, x) {
    certificate(keep)(b, x)
}
```

증명에서 `keep`은 함수 본문의 유한 모델을 가리킵니다. `ensures L == R`의
증명 항은 각 입력에 대해 `Path(T, L, R)`를 증명합니다. 사전조건 `P`가 있으면
왼쪽 끝점은 `if P { L } else { R }`가 됩니다. 불리언 조건의 오른쪽 끝점은
`true`입니다. `implements spec`에서는 모델과 명세에 같은 입력을 적용한 값이
두 끝점입니다. 인자가 없는 함수의 증명 항은 `certificate(f)`로 바로 사용합니다.

[신호등 예제](../../examples/contracts.jhp)에서는 호출하는 검증 함수가 분기문으로
호출 대상의 사전조건을 충족합니다. 컴파일러는 호출자의 사전조건을 만족하는 입력으로
실행되는 각 Core 직접 호출을 검사합니다. 일반 함수에서 호출할 때는 인자 값과
주변 분기에서 사전조건을 증명합니다. 예를 들어 레코드 `p`를 넘기기 전에
`p.left`를 검사하면 이 필드에 대한 불리언 사전조건을 충족할 수 있습니다.
레코드를 수정하면 검사 결과가 무효가 될 수 있습니다.
모델은 사전조건에서 제외된 입력도 모두 계산합니다. 모든 입력을
제외하는 사전조건이나 순환 의존성이 있으면 검증에 실패합니다.

## 부호 있는 정수 계약을 정리로 사용하기

증명에서 `i64`와 `Int64`는 같은 부호 있는 64비트 정수 타입입니다.
기본 정수나 고정 배열을 다루는 검증 함수는 증명에서도 프로그램과 같은 방식으로 호출합니다.
`next(n)`은 `int_model(next)(n)`을, 인자가 없는 `f()`는 `int_model(f)`를
뜻합니다. 슬라이스나 버퍼를 쓰는 함수는 논리 모델의 입력이 달라서
`int_model`을 명시합니다. [`Fin`이나 `Sigma`를 쓸 때](#함수에서-증명-사용하기)는
함수 이름으로 호출하면 쌍이 유지되고 `int_model`을 쓰면 값만 주고받습니다.
[부호 있는 정수 증명서 예제](../../examples/signed_certificate.jhp)에는 두 수의
최댓값을 구하는 함수와 사전조건이 있는 후속자 함수가 나옵니다.

```jihoop check
verified fn next(n: i64) -> i64
    requires n < 9223372036854775807
    ensures result == n + 1
= n + 1

theorem successor(n: i64, safe: n < 9223372036854775807) -> next(n) == n + 1 by aesop
theorem negative: next(-2) == -1 by refl
```

첫 정리에서 `aesop`을 `?`로 바꾸면 검증한 계약을 적용해 보라는
제안이 나옵니다. 가정 `safe`가 계약의 사전조건을 보장합니다.
`safe`를 지우면 증명을 완성할 수 없습니다.

`next(n)`의 타입은 `Int64`이고 `n + 1`의 타입은 `MathInt`입니다.
정리에서 `==`로 이 두 타입을 비교하면 비교 결과가 참임을 증명합니다.
여기서 목표는 `Path(Bool, int_model(next)(n) == n + 1, true)`입니다.
`by aesop` 대신 `{ certificate(next)(n, safe) }`를 써도 같은 증명서가
나옵니다. `Path`를 직접 쓰면 두 끝점의 타입이 같아야 합니다.

입력 `x`와 반환값 후보 `y`에 대해 `int_requires(f)(x)`는 사전조건을,
`int_spec(f)(x, y)`는 사후조건을 불리언 식으로 나타냅니다. 입력이 여러 개면
순서대로 나열합니다. 사전조건이 있으면 `certificate(f)`의 마지막 인자에
사전조건의 증명을 넘깁니다. 결론은
`Path(Bool, int_spec(f)(x, int_model(f)(x)), true)`입니다. 두 술어 모두
펼칠 수 있어 정리에서 비교식을 직접 써도 됩니다. 사전조건이 없는 증명서에는
입력만 넘깁니다. 입력이 없는 모델은 값입니다.

[정수 술어](../../examples/verified_predicates.jhp)는 증명에서 `Bool`을
돌려줍니다. `positive(n)`의 사후조건이 `ensures result == (n > 0)`이면
`certificate(positive)(n)`은
`Path(Bool, positive(n) == (n > 0), true)`를 증명합니다.
`Path(Bool, positive(n), n >= 1)`은 `by contract`로 바로 증명할 수
있습니다. 가정 `h: positive(n)`이 있을 때는
`omega [certificate(positive)(n)]`으로 `n > 0`을 증명할 수 있습니다.
증명서를 주지 않으면 산술 전술은 계산되지 않은 호출의 참과 거짓을 모두
고려합니다.

리터럴의 기본 타입은 `Int64`입니다. `int_value(x)`로 값을 `MathInt`에
포함시킬 수 있습니다. `+`, `-`, `*` 연산은 이 변환을 거쳐 수학적 정수를
돌려줍니다. 비교 연산에는 두 타입을 모두 쓸 수 있습니다. 정규화할 때 30비트
단위로 최대 64개까지 계산하며 범위를 넘으면 오류가 납니다. 사전조건을
벗어난 호출이나 Core 평가 작업량이 32,768을 넘는 닫힌 호출은 식으로 남습니다.
검증기는 평가와 별개로 반복문 불변식과 종료성을 검사합니다.

부호 있는 정수 증명서는 검증된 선언 하나에 연결된 원시 증명 항입니다.
기호 검증 후 해당 함수와 그 함수가 호출하는 함수들의 [Core 검증 조건](separation.md)을
재구성해 다시 검사합니다. 재검사에 성공해야 증명 항을 만들며 사용할 때마다
해당 선언의 정확한 타입과 대조합니다. Core와 계약의 변환, 재검사 규칙, 닫힌
Core 평가를 신뢰합니다. 슬라이스나 버퍼에 의존하는 호출은 식으로 남겨
둡니다. 증명에 필요한 등식은 계약에서 얻습니다.

## 부호 있는 정수 구간에서의 귀납법

[`std.verified.interval`](../../lib/std/verified/interval.jhp)을 가져오면 닫힌
구간의 모든 부호 있는 정수에 대해 귀납법을 쓸 수 있습니다. 타입족
`P: Int64 -> Type.{u}`에 대해 `intervalInduction`에 `lo <= hi`의 증명,
`P(lo)`의 값, 그리고 `lo <= i && j == i + 1 && j <= hi`일 때마다
`P(i)`에서 `P(j)`로 가는 한 단계를 넘기면 `P(hi)`의 값을 얻습니다.
`intervalDescent`는 같은 이웃 인덱스를 써서 반대 방향으로 내려갑니다.

엄격히 증가하는 함수에서 처음에 함숫값이 입력 이상이면 한 칸 움직여도
그 성질이 유지됩니다.

```jihoop check
import std.verified.interval { intervalInduction }

theorem climb(f: Int64 -> Int64, lo: Int64, hi: Int64,
    valid: Path(Bool, lo <= hi, true), base: Path(Bool, lo <= f(lo), true),
    next: (i: Int64) -> (j: Int64) -> Path(Bool, lo <= i && j == i + 1 && j <= hi, true)
        -> Path(Bool, f(i) < f(j), true))
    -> Path(Bool, hi <= f(hi), true) by {
    apply intervalInduction(fn i => Path(Bool, i <= f(i), true), lo, hi, valid, base)
    intro i j edge ih
    omega only [edge, ih, next(i, j, edge)]
}
```

[부호 있는 정수 전체](../../examples/verified_interval.jhp)에서는 최솟값이
첫 경계를 제공합니다. 최댓값에서 내려가면 반대쪽 부등식도 얻습니다.
따라서 `Int64`에서 자기 자신으로 가는 엄격히 증가하는 함수는 모든 값을
그대로 둡니다. [실습](https://jihoop-lang.github.io/jihoop/?example=verified_interval#playground)에서
이웃한 함숫값이 같아도 되도록 바꿔 보세요. 상수 함수도 전제를 만족하므로
귀납 단계를 증명할 수 없습니다.

두 귀납 원리는 `i <= j`일 때 수학적 평균을 내림한 값을 구하는
`midpoint(i, j)`로 증명합니다. 두 극값의 중간값은 −1입니다. 거리가
`d` 이하인 경우를 증명했다면 중간값에서 구간을 나눠 `2*d`까지 다룰 수
있습니다. 이 배율 2를 여섯 번 거듭 제곱하면 `2^64`가 되어 부호 있는
두 정수 사이의 최대 거리까지 포함합니다. 검사기는 이 합성 보조정리의
본문을 검증한 뒤 봉인합니다. `out/jihoop test interval-induction`으로
중간값 계산의 Core와 큐비컬 증명을 재검사할 수 있습니다.

## 배열과 슬라이스 증명서

[회전 예제](../../examples/verified_rotation.jhp)는 세 정수의 자리를 바꾸는
실행 코드의 계약을 씁니다. 세 번 반복하면 항등 함수가 됩니다. 여기서
얻은 역함수 증거로 동치를 만들면 원을 한 바퀴 도는 운반이 벡터를 한 번
회전시킵니다.

증명에서도 프로그램처럼 `[3]i64`를 씁니다. `[3]Int64`도 같은 타입입니다.
`[1, 2, 3]`과
`a[2]`도 그대로 쓸 수 있습니다. 증명에서는 부호 있는 정수 1개부터 32개까지
허용합니다. 인덱스에는 0부터 시작하는 정수 리터럴을 쓸 수 있습니다.
길이가 `n`인 고정 배열에서 인덱스가 변수라면 `i: Fin(n)`을 받아
`a[i]`로 읽으세요. 상한이 더 작은 양수여도 됩니다. 예를 들어 `i: Fin(2)`로
`[4]i64` 배열의 앞 두 원소 중 하나를 고를 수 있습니다. 증명에서
`fst(i)`만 넘기면 범위 정보가 사라집니다.
[배열 뒤집기](../../examples/learn/reverse.jhp)에서 같은 입력을 정리와
프로그램에 넣어 보세요.

다차원 배열은 각 차원에 맞는 인덱스로 읽습니다.

```jihoop check
def row(xs: [2][3]i64, i: Fin(2)) -> [3]i64 { xs[i] }
theorem corner() -> row([[1, 2, 3], [4, 5, 42]], 1)[2] == 42 by refl
theorem direct(xs: [2][3]i64, i: Fin(2), j: Fin(3)) ->
    row(xs, i)[j] == xs[i][j] by refl
```

모든 행의 모양이 같아야 하며 전체 원소 수는 32개까지입니다. 증명에서
위 배열은 행 순서로 펼친 `[6]Int64`와 같은 곱 타입입니다. 부호 있는 정수
함수의 모델에는 펼친 배열도 넘길 수 있습니다. 양쪽 모두 여러 차원을 명시하면
각 차원의 길이가 일치해야 합니다. [배열 예제](../../examples/proof_grid.jhp)에서는
정의를 직접 실행하고 두 행을 두 번 바꾸면 원래 배열이 된다는 사실도 증명합니다.

`[3]Int64`를 풀어 쓰면 `Sigma(x: Int64, Sigma(y: Int64, Int64))`이고,
`a[2]`는 `snd(snd(a))`입니다. 원소가 하나뿐인 `[x]`와 `x`는 같은 정수를
뜻합니다. `permutation(result, old(a))`가 있으면 `int_spec`과
`certificate`에 마지막 인자로 정수를 하나 더 넘깁니다. 사후조건은 그 값이
두 배열에서 등장하는 횟수를 비교합니다. 중복을 포함한 **모든** 값에서
성립해야 합니다. 고정 배열만 있으면 사전조건은 불리언입니다.
[세 원소를 정렬하는 두 방법](../../examples/sort_equivalence.jhp)에서는 두 구현의
결과가 같음을 증명합니다. 최솟값과 최댓값, 수학적 합이 중복을 포함한 세 원소를
모두 결정합니다. 합은 기계 정수 범위를 넘어도 되며 실행할 때 더하지 않습니다.

모든 인수가 구체적인 부호 있는 정수나 그 튜플이면 커널이 고정 배열을
주고받는 함수까지 계산합니다. 회전 예제의 `closedTurn`은 실제 정수 세
개를 운반한 결과를 `refl`로 확인합니다. [묶음 예제](../../examples/verified_pack.jhp)는
부호 있는 최댓값을 넣었을 때 반환한 세 값을 모두 계산합니다. 입력 튜플에서
원소 하나라도 모르면 [`by contract`](tactics.md#검증한-함수-다시-쓰기)를 써 보세요.

```jihoop check
verified fn flip(a: [2]i64) -> [2]i64
    ensures result == [a[1], a[0]]
    ensures permutation(result, old(a))
= [a[1], a[0]]

theorem computed: flip([4, -9]) == [-9, 4] by refl
theorem twice(a: [2]i64) -> flip(flip(a)) == a by contract
theorem first(a: [2]i64) -> flip(a)[0] == a[1] by {
    omega [certificate(flip)(a, 0)]
}
```

`computed`는 주어진 두 값으로 계산합니다. `twice`는 **어떤 두 값이든**
두 번 뒤집으면 제자리로 돌아온다는 사실을 증명합니다. `first`는 같은
증명서로 한 원소의 위치를 직접 확인하는 방법을 보여 줍니다. 마지막 인자
`0`은 순열 조건에서 개수를 셀 정수입니다. 필요한 등식은 첫 조건에 이미
들어 있습니다.

슬라이스 인자 하나를 길이 `n: Int64`와 스냅샷 `a: Int64 -> Int64`로
바꿉니다. 포인터 버퍼는 포인터 자리에 스냅샷을 쓰고 명시한 길이 인자를
유지합니다. `int_model`은 반환값이 있으면 그 값을 먼저 주고, 쓸 수 있는
인자마다 선언 순서대로 실행 후 스냅샷을 줍니다. 출력이 여러 개면 쌍을
오른쪽으로 결합합니다. [슬라이스 예제](../../examples/slice_certificates.jhp)에서
복사, 덧셈, 두 슬라이스의 교환을 확인할 수 있습니다.

```jihoop check
import std.verified.slices { copy }

theorem copied(n: Int64, dst: Int64 -> Int64, src: Int64 -> Int64,
    ok: int_requires(copy)(n, dst, n, src), i: Int64, safe: Path(Bool, 0 <= i && i < n, true))
    -> Path(Int64, int_model(copy)(n, dst, n, src, i), src(i)) by {
    let pos: Path(Bool, 0 <= i, true) = by { omega }
    omega [certificate(copy)(n, dst, n, src, ok, i, pos)]
}
```

슬라이스가 있으면 `int_requires(f)(...)`는 **타입**입니다. 이 타입의
증명을 입력 인자 뒤에 붙여 `certificate`에 넘깁니다. 첫 부분은 길이가
음수가 아니고 대상 플랫폼의 저장 한도를 넘지 않으며 양화하지 않은
사전조건을 만족한다는 증명입니다. 정렬된 슬라이스마다
`0 <= i && i <= j && j < n`이면 `a(i) <= a(j)`라는 증명도 필요합니다.
진입 조건에 양화한 인덱스가 있으면 계약의 전체 술어를 음수가 아닌 모든
인덱스에서 따로 증명합니다. 이 부분들도 오른쪽으로 결합한 쌍으로 묶습니다.
[이진 탐색과 선형 탐색](../../examples/search_equivalence.jhp)은 같은
정렬 가정을 사용해 두 삽입 위치가 같음을 증명합니다.
[일치 구간 예제](../../examples/verified_ranges.jhp)는 슬라이스를 검색해
두 워드 배열을 반환합니다. 모델의 타입은 `Sigma(lo: Int64, Int64)`입니다.
각 경계 후보에서 두 증명서를 적용해 얻은 경로들을 쌍의 경로로 합칩니다.

원소별 사후조건에는 `int_spec`의 끝에 `i`를 붙입니다. `certificate`에는
`i`와 `0 <= i`의 증명을 붙입니다. 결론에는 범위 검사가 남습니다. 예제의
`omega`는 `safe`의 상한을 사용해 원소의 등식을 얻습니다. 관찰 범위 밖의
값은 보장하지 않습니다.

스냅샷은 독립적인 논리적 내용을 나타냅니다. 겹치지 않는 저장 공간에
같은 내용이 있을 수 있습니다. 이 증명만으로는 실제 주소의 수명과 분리를
알 수 없습니다. 호출자가 [메모리 계약](memory.md)의 권한을 제공해야 합니다.
이 기능을 쓰려면 Core 검증 조건을 재검사할 수 있어야 합니다. 재귀 힙
술어에는 별도의 [구조적 증명](structural.md)을 사용합니다.

### 순회 증명서 사용하기

[순회 계약](symbolic.md#순회의-각-단계-검증하기)은 매 단계에서 누적값이
어떻게 달라지는지 검증합니다. `certificate(f)`는 기존처럼 원소별 조건과
산술 조건의 증명을 줍니다. `certificate(f, traversal)`는 그 증명과
전체 순회 기록을 쌍으로 줍니다. 같은 입력과 반환값에
`int_spec(f, traversal)`를 적용하면 이 쌍의 타입을 얻습니다.

`t = snd(certificate(count[positive], traversal)(n, a, ok))`라고 합시다.

* `fst(t)`는 `Int64 -> Int64` 함수입니다. `0 <= i <= n`일 때 위치
  `i`의 값은 앞의 `i`개 원소에서 조건을 만족한 개수입니다.
* `fst(snd(t))`는 개수가 0에서 시작해 반환값으로 끝난다는 증명입니다.
* `snd(snd(t))`는 `0 <= i`, `j == i + 1`, `j <= n`인 모든 인접한
  위치에서 콜백이 정의되고 개수가 어떻게 변하는지 증명합니다. 조건에
  맞으면 1이 늘고, 그렇지 않으면 그대로입니다.

필터에서는 마지막 성분이 쌍입니다. 추가 증명은 각 일치 원소가 이전까지의
개수에 해당하는 출력 위치에 저장되며 입력값과 같음을 보여 줍니다. 왼쪽
접기에서는 양 끝이 초깃값과 반환값이고, 누적값의 변화는 검증한 함수의
계산식으로 표현됩니다. 독립 검사기는 내장된 Core의 초기 상태, 메모리 접근,
각 분기의 갱신과 반환을 검사한 뒤 이 타입들을 재구성합니다.

[개수와 필터를 비교하는 예제](../../examples/count_filter.jhp)는
[`std.verified.traversal`](../../lib/std/verified/traversal.jhp)의 구간
귀납법으로 두 순회 기록을 모든 위치에서 비교합니다. 정렬되지 않은 입력에
같은 값이 여러 번 나와도 각각의 출력 위치를 알 수 있습니다.
[최댓값 예제](../../examples/fold_maximum.jhp)는 왼쪽 접기의 결과가 초깃값과
모든 입력 이상임을 증명합니다. `attained` 정리는 최댓값이 나오는 인덱스 또는
초깃값을 뜻하는 `-1`을 돌려줍니다. 마지막 정리는 초깃값이 음수가 아닐 때
`fold`와 `fold_invariant`를 비교합니다. 값이 같을 때 두 누적 함수가
서로 다른 쪽을 고르더라도 각 단계의 결과가 같으면 라이브러리 정리
`sameFold`로 최종 결과가 같음을 증명할 수 있습니다.

### 함수 구현을 바꾼 뒤 증명 재사용하기

정렬된 슬라이스에서 기준값보다 큰 원소가 몇 개인지 선형 순회로 센다고
합시다. 이진 탐색으로 조건을 만족하는 첫 위치를 구한 다음 전체 길이에서
빼도 됩니다. [개수 비교 예제](../../examples/count_equivalence.jhp)는
[두 위치에서 계약을 확인해](tactics.md#두-탐색-결과-비교하기) 중복 원소나
빈 슬라이스를 포함한 모든 정렬 입력에 대해 `same_count`를 증명합니다.

선형 순회는 `std.slice`의 `xs |> count(fn x => x > k)`를 호출합니다.
검사기는 조건을 만족하는 접미 구간을 추론한 뒤 라이브러리의 반복문이
이 계약을 지키는지 확인합니다. 내보낸 Core에는 정수 입력 `k`도
들어갑니다. 파이프라인의 `>`를 `>=`로 바꾸면 기준값과 같은 원소에서
계약을 위반합니다.

이전 구현이 센 개수를 `m`, 새 구현이 센 개수를 `n`이라고 합시다.
둘 사이의 경로를 [`std.verified.transport`](../../lib/std/verified/transport.jhp)에
넘기면 타입이 이전 개수에 의존하는 데이터나 증명을 재사용할 수 있습니다.

```jihoop check
import std.verified.transport { reindex, castFin, castFinValue }

theorem reuse(m: Int64, n: Int64, same: Path(Int64, m, n), P: Int64 -> Type, old: P(m))
    -> P(n) { reindex(same, P, old) }

theorem rank(m: Int64, n: Int64, same: Path(Int64, m, n), r: Fin(m))
    -> fst(castFin(same, r)) == fst(r) { castFinValue(same, r) }
```

`reindex(same, P, old)`는 `transport(path i => P(same(i)), old)`입니다.
순번을 나타내는 `Fin`에 `castFin`을 쓰면 범위 증명을 옮기면서 인덱스의
정숫값은 그대로 유지합니다. 개수가 0이면 처음부터 유효한 순번을 넘길 수
없습니다.

* `reindexApply(same, P, f)`는 `f(m)`을 옮긴 값이 의존 함수 `f`에
  `n`을 적용한 값과 같음을 보입니다.
* `reindexRoundTrip(same, P, old)`는 경로를 거슬러 돌아오면 원래 값을
  얻는다고 증명합니다.
* `reindexEquiv(same, P)`는 양방향 함수와 서로 역함수라는 증명을
  `Equiv(P(m), P(n))`으로 묶습니다.

예제에서 내보낸 여섯 정리를 예상한 목표와 대조해 재검사할 수 있습니다.

```sh
out/jihoop build jproof --offline
out/jihoop check --cubical-proof out/count.jcube examples/count_equivalence.jhp
out/jihoop check --cubical-goals out/count.jgoals examples/count_equivalence.jhp
out/jproof out/count.jcube out/count.jgoals
```

### 정렬된 결과와 같은 키의 순서

[삽입 정렬](structural.md#정리에서-정렬된-결과-사용하기)은 정렬된 스냅샷과
원래 위치의 순열을 제공합니다. [정렬 후 검색하는 함수](../../lib/std/verified/matches.jhp)에서는
`certificate(sort_equal_range, stable)`로 이 정보를 얻습니다. 다음 정리는
범위 안에서 `i <= j`인 두 위치를 골라 갱신된 슬라이스의 값을 비교합니다.

```jihoop check
import std.verified.matches { sort_equal_range }

theorem ordered(n: Int64, a: Int64 -> Int64, key: Int64,
    ok: int_requires(sort_equal_range)(n, a, key),
    i: Int64, j: Int64, live: Path(Bool, 0 <= i && i <= j && j < n, true))
    -> Path(Bool, snd(int_model(sort_equal_range)(n, a, key))(i)
        <= snd(int_model(sort_equal_range)(n, a, key))(j), true) {
    let c = certificate(sort_equal_range, stable)(n, a, key, ok)
    fst(snd(fst(c)))(i, j, live)
}
```

여기서 `fst(fst(c))`는 원소별 사후조건의 증명입니다. `snd(fst(c))`는
정렬 증명과 순열 및 역순열을 묶은 쌍입니다. `snd(c)`는 바로 그 순열이
키가 같은 입력의 상대 순서를 보존한다고 증명합니다.
[원래 위치 찾기 예제](../../examples/verified_locations.jhp)에서는
이 성질들로 입력을 순회한 결과와 함수가 반환한 구간을 연결합니다.
[비교 예제](../../examples/verified_agreement.jhp)에서는 `stableView(c)`와
[안정 정렬에서 위치의 유일성](structural.md#안정-정렬에서-위치가-유일한-이유)으로
서로 다른 두 모델의 인덱스와 값이 일치함을 증명합니다.

## 증명에 부호 없는 정수 쓰기

`u8`, `u16`, `u32`, `u64`는 서로 다른 이산 타입입니다.
각각 `UInt8`, `UInt16`, `UInt32`, `UInt64`로도 씁니다.
산술 연산을 할 때마다 폭을 벗어나는 비트를 버립니다. `0xffffu16`처럼
접미사로 폭을 고정하거나 기대하는 부호 없는 타입에서 폭을 추론하게 할 수
있습니다. 형 변환은 `x as u32`로 씁니다. 부호 있는 범위 안의 정수 리터럴
하나만 쓰고 접미사나 기대 타입이 없으면 기본값은 `Int64`입니다. 0으로 나누는
식의 값은 축약하지 않습니다. 검증 프로그램에서는 그런 나눗셈을 실행하지
않음을 증명해야 합니다.

`wrapped`에서는 안쪽 덧셈에도 기대 타입 `UInt8`이 적용되어 나눗셈 전에
`255 + 1`이 0이 됩니다. `widened`에서는 접미사 덕분에 마지막 형 변환
직전까지 16비트로 계산합니다.

```jihoop check
theorem wrapped : Path(UInt8, (255 + 1) / 2, 0) by refl
theorem widened : Path(UInt8, ((255u16 + 1) / 2) as u8, 128) by refl
```

시프트 횟수의 비트 수는 별도로 정합니다. `x << (1 + 2)`에서 `x`의 타입이
`UInt8`이어도 시프트 횟수의 기본 타입은 `UInt64`입니다.

[검증한 부호 없는 정수 함수](symbolic.md)가 일반 값을 반환하면 증명에서
`f(x)`는 `bv_model(f)(x)`를 뜻합니다. `Sigma`를 반환하면 `snd`로 증명도
꺼낼 수 있습니다. 불리언 사전조건은 `bv_requires(f)`입니다. `bv_spec(f)`는 입력 뒤에 결과
후보를 한 개 더 받아 사후조건을 검사합니다. `certificate(f)`는 입력과 함께
사전조건이 있을 때 그 조건에서 `true`까지의 경로를 받습니다.

```jihoop check
verified fn pred(x: u8) -> u8 requires x > 0 ensures result == x - 1 { x - 1 }

theorem law(x: u8, ok: Path(Bool, bv_requires(pred)(x), true))
    -> Path(Bool, bv_spec(pred)(x, bv_model(pred)(x)), true) {
    certificate(pred)(x, ok)
}

theorem restore(x: u8, ok: Path(Bool, x > 0, true))
    -> pred(x) + 1 == x by {
    bv_decide [certificate(pred)(x, ok)]
}
```

닫힌 호출은 사전조건을 검사한 뒤에만 축약합니다. 변수가 남은 호출에서
사후조건을 쓰려면 증명서가 필요합니다. [바이트 루프 예제](../../examples/bitvector_paths.jhp)는
두 증명서로 구현들이 서로 역함수임을 보입니다. Glue로 이 동치를 타입 우주의
루프로 만들면 255를 한 바퀴 운반한 결과가 0으로 계산됩니다. 독립 검사기는
`--bv-proof`로 내보낸 프로그램 계약을 확인합니다. 경로와 그 안의 계약 사용은
큐비컬 커널이 검사합니다.

## 정수 함수의 유한 모델

`jihoop check examples/verified_quantifiers.jhp`로
[비트 반전 정리](../../examples/verified_quantifiers.jhp)를 확인하세요.
`i64 -> i64` 타입의 검증 함수 `f`에 대해 값이 1~32개인 유한 타입 `T`를
선택합니다. 각 값은 0부터 시작하는 연속된 정수를 나타냅니다. 생성자는 선언
순서대로 나열하며 곱 타입에서는 첫 필드가 가장 빨리 바뀝니다. 예를 들어
`Option(Bool)`에서는 `None`, `Some(false)`, `Some(true)`가 각각 0, 1, 2를
나타냅니다. 컴파일러는 먼저 원래 기호 계약을 검증합니다.
모든 태그가 사전조건을 만족하고 Core 실행 결과가 같은 타입의 태그 범위에
들어와야 합니다. 검증된 정수 스칼라 함수를 직접 호출할 때는 태그 범위를
벗어난 중간값도 쓸 수 있습니다. 모든 호출이 평가 한도를 공유하며 각 호출에서
사전조건과 사후조건을 확인합니다.

- `int_model(f, T)`는 각 입력 태그를 실행 결과 태그에 대응시킵니다.
- `int_spec(f, T)(x, y)`는 입력 x와 반환값 후보 y에 대해 사후조건을 계산합니다.
- `certificate(f, T)(x)`는
  `Path(Bool, int_spec(f, T)(x, int_model(f, T)(x)), true)`를 증명합니다.

정수 스칼라 입력은 0~8개입니다. 타입 하나를 지정하면 모든 입력과 결과에
같은 타입을 사용합니다. 각 입력 타입을 순서대로 나열하고 마지막에 결과 타입을
지정할 수도 있습니다. [덧셈 예제](../../examples/verified_composition.jhp)의
`int_model(add_bits, Bool, Bool, Sum)`은 세 태그 중 하나를 돌려줍니다.
`int_spec`과 `certificate`에도 같은 타입들을 넘깁니다. 인자가 없는 모델은
값입니다. 결과를 포함한 태그 수의 곱은 32,768 이하여야 하며 그 전에
작업량 한도에 도달할 수도 있습니다.

커널은 유한한 표에 대한 `decide` 증명을 재검사합니다. Core 평가와 사후조건을
표로 변환하는 과정은 신뢰합니다. 정리의 범위는 선택한 태그에 한정됩니다.
정리에서 태그 하나만 언급해도 원래 함수에 대한 기호 검증은 모두 수행합니다.

## 한도와 신뢰 범위

아래 한도는 유한한 입력을 열거하는 검증에 적용됩니다.
[기호 검증기](symbolic.md)에는 별도 한도가 있습니다.

- 제네릭이 아닌 함수에 최대 64개의 매개변수를 쓸 수 있습니다. 불리언과
  [유한한 레코드와 합 타입](#유한한-레코드와-생성자-사용하기)을 지원합니다. 입력 조합은 1개부터
  65,536개까지 허용합니다. 인자가 없는 함수의 입력 조합은 1개입니다.
- Core 명령 중 상수, 슬롯 복사, 고정된 지역 필드 접근, 동등·부등 비교, 레이블, 분기, 반환과 검증 함수의
  직접 호출을 허용합니다. 실행되지 않는 분기에 있는 미검증 함수 호출과 포인터 연산도
  거부합니다. 함수당 모든 입력을 합쳐 Core 평가 비용의 상한은 100만 단위입니다.
  커널 작업량과 항 깊이에도 한도가 있으며 한도를 넘으면 컴파일을 멈춥니다.
- 커널은 Core 결과표를 패턴 매칭 식으로 검사하고 `decide`로 생성한 증명을
  전술 없이 다시 확인합니다. 증명 대상은 유한 모델입니다. Core 변환과 평가,
  호출 검사, 모델과 증명 목표를 만드는 코드의 정확성을 전제합니다. 최적화와
  기계어의 정확성은 범위에서 제외됩니다. 외부 솔버와 런타임 계약 검사는 필요 없습니다.

## 정리의 의존성 확인

```sh
out/jihoop check --trust-summary examples/verified_rotation.jhp
out/jihoop check --trust examples/verified_rotation.jhp
out/jihoop check --deny-trust integer --deny-trust finite examples/gluing.jhp
```

첫 명령에서 `period`의 결과는 `omega,integer,vc`입니다. 원을 따라 운반하면
같은 회전이 된다는 증명에는 `hit,glue`도 필요합니다. `--trust`를 쓰면 각 의존성의
소스 위치와 거기까지 가는 최단 경로를 볼 수 있습니다. 두 보고서는 표준 오류로
나옵니다. `--deny-trust`를 반복하면 가져온 모듈을 통해서라도 지정한 규칙 중
하나를 쓰는 정리가 있을 때 검사가 실패합니다. 진입 모듈 최상위에 `theorem`이
하나도 없을 때도 이 옵션은 실패합니다.

| 규칙 | 검사에 사용한 내용 |
| --- | --- |
| `opaque` | 본문을 검사한 뒤 봉인한 정의 |
| `hit` | 귀납 타입 선언과 같은 상호 귀납 묶음의 모든 선언 |
| `glue` | 여러 면을 접합하는 경우를 포함한 `Glue`, `glue`, `unglue` |
| `ring`, `linarith`, `omega`, `nlinarith` | 각 이름에 해당하는 산술 증명 규칙 |
| `finite` | 검증한 유한 Core 함수 |
| `bits` | 검증한 부호 없는 정수 프로그램과 그 모델 |
| `bv_decide` | 비트벡터 결정 절차를 사용한 증명 |
| `integer` | 검증한 정수 함수와 그 함수가 직접 호출하는 검증 함수 |
| `tags` | 정수 함수의 유한 모델 |
| `vc` | 검증 조건 재검사를 거친 부호 있는 정수 모델, 전제 조건, 명세 또는 인증서 |

각 진입 정리의 타입과 검사한 본문에서 시작해 정규화로 사라지기 전의 참조를
따라갑니다. 사용하지 않은 지역 바인딩과 모듈 인자, 전술이 만든 증명을 다시 검사할
때의 참조도 포함합니다. 탐색 중 버린 후보는 제외합니다. 정리가 참조하지 않는
선언도 타입 검사는 통과해야 합니다. `none`은 표에 있는 규칙이 필요 없었다는
뜻입니다. 보고서는 기본 타입 검사기와 축약 규칙, 컴파일러를 신뢰합니다. 지원하는
정규형을 별도로 재검사하려면 아래 독립 검사기를 사용하세요.

## 독립적인 큐비컬 증명 재검사

진입 모듈의 정리를 내보내 독립 실행 파일 `jproof`로 검사할 수 있습니다. 아래
명령은 [경로 귀납법 예제](../../examples/path_induction.jhp)의 증명 6개를
다시 검사합니다.

```sh
out/jihoop build jproof --offline
out/jihoop check --cubical-proof out/paths.jcube examples/path_induction.jhp
out/jihoop check --cubical-goals out/paths.jgoals examples/path_induction.jhp
out/jproof out/paths.jcube out/paths.jgoals
out/jproof out/paths.jcube --show
```

큐비컬 이름은 [유니코드 철자](language.md)를 그대로 유지합니다. 내보내는
정리, 불투명 선언, 타입, 생성자의 이름은 각각 UTF-8로 256바이트 이하여야
합니다. 예상 목표에도 같은 철자가 기록됩니다. [검증 조건](separation.md)이나
[비트벡터](symbolic.md) 프로그램을 포함할 때는 해당 형식의 함수 이름에
ASCII를 사용하세요.

`JCUBE 1`에는 각 정리의 이름과 우주 매개변수 개수, 정규화한 타입과 증명이
들어갑니다. 투명한 의존 정의는 펼쳐 둡니다. [검사기](../../proof/cubical.jhp)는
변수 범위, 치환, 우주 레벨의 최댓값, 의존 함수와 쌍, 유한 분기, 경로,
차원 식과 합성을 재구성합니다. 각 경로의 양 끝점을 대조하고 모든 옆면의
시작점과 밑면이 일치하는지, 겹치는 면에서 경로 전체가 같은지 검사합니다.
유한한 레코드와 합 타입마다 `enum` 표에 가능한 값을 최대 128개까지 기록합니다.
예를 들어 `Option(Bool)`의 항목은 `None_0`, `Some_false_1`, `Some_true_2`입니다.
원소 수가 같은 두 타입도 서로 구분합니다. 표의 이름이 충돌하면 내보내지
않습니다. [Glue 시스템](../../examples/gluing.jhp)은 각 면의 타입과 공통 타입을
바탕으로 양쪽 역함수 법칙의 타입을 재구성해 검사합니다. 각 면에서 순방향 함수의
결괏값을 확인하고 겹치는 면에서 동치와 값이 같은지 대조합니다. Jihoop 컴파일러 모듈을 불러오거나 전술을 실행하지 않습니다.

유한 분기로 함수, 쌍, 경로를 고를 수 있습니다. 예를 들어
`fst(choose[Sigma(x: Bool, Bool)](b, (true, false), (false, true)))`를
검사하려면 분기의 결과 타입이 필요합니다. 이때 `as sigma bool bool case ...`
형태로 타입을 함께 기록할 수 있습니다. 검사기는 주석이 타입인지 확인하고
분석 대상이 이미 정해져 있어도 양쪽 분기를 모두 그 타입으로 검사합니다.

`opaque`에 의존하면 두 파일 모두 `sealed`에 이름과 우주 매개변수 개수,
닫힌 타입, 정규화한 본문을 기록합니다. 검사기는 본문을 검증한 뒤 `ref`
번호를 부여합니다. 이후에는 번호와 우주 인자로만 사용하므로 본문이
펼쳐지지 않습니다. 다른 모듈의 정의는 본문이 같아도 서로 다른 번호를
받습니다. 한 모듈족의 인스턴스들은 번호를 공유하고 모듈 인자를 명시해
구분합니다. 파일마다 최대 1,024개를 봉인할 수 있습니다.
깊이 제한 192는 각 타입과 본문에 따로 적용합니다. 예를 들어 봉인한
함수 200개가 차례로 앞 함수를 호출할 수 있습니다. 한 본문 안에서
호출을 200번 중첩하면 여전히 제한을 넘습니다. 고차 귀납 타입족과
각 생성자의 타입도 따로 검사합니다.

불투명성은 계산을 제한합니다. **내보낸 파일에는 본문이 들어갑니다.**
이런 의존성을 거부하려면 `--deny-trust opaque`를 쓰세요.
[증명 검색 예제](../../examples/proof_search.jhp)의 함수를 확인하는 방법입니다.

```sh
out/jihoop check --cubical-proof out/search.jcube examples/proof_search.jhp
out/jihoop check --cubical-goals out/search.jgoals examples/proof_search.jhp
out/jproof out/search.jcube --show
out/jproof out/search.jcube out/search.jgoals
```

치환한 뒤 합성의 타입이 드러나면 `jproof`가 직접 계산합니다. 의존 함수는
인자를 거꾸로 채우고 의존쌍은 첫 성분을 채운 경로 전체로 둘째 성분의
타입을 정합니다. 경로의 양 끝점은 두 옆면을 추가로 제공합니다.
`out/jihoop test cube-kan`은 원래 명제를 그대로 두고 증명을 펼치지 않은 상자
하나로 바꿔 이 계산을 [컴파일러의 정규형](../../tests/kan_replay.jhp)과 대조합니다.

타입들의 상자는 밑면 `A`와 `A`에서 출발하는 옆면 `E(j)`로 이루어집니다.
검사기는 각 옆면과 사영할 값이 상자에 속하는지 확인합니다. `cap`은 이 값을
`A`로 내립니다. 활성화된 면에서는 `E` 전체를 따라 거꾸로 운반하고 옆면이
없으면 입력값을 돌려줍니다. 움직이는 상자를 가로지르려면 시작점과 지정된
옆면을 내리고 밑면에서 합성한 뒤 도착점의 변을 따라 다시 채웁니다. 이동 내내
유지되는 면에는 정사각형이 필요합니다. [정사각형 전체를 비교하는 예](../../tests/universe_replay.jhp)와
`out/jihoop test cube-universe cube-cap`을 참고하세요.
열린 타입에서도 `hcomp`와 `comp`를 구분합니다. `fixedBox`와 `movingBox`에서
남은 차원을 고정하면 매개변수가 있는 귀납 타입이 나타나고, `comp`만
매개변수 운반을 수행합니다.
[Stored 생성자](../../tests/parameter_transport.jhp)에서 `F`와 `x`를 옮기면서
`y: F(x)`도 함께 옮길 때 이 계산이 쓰입니다.

[원과 구면, 서스펜션](../../examples/inductive_replay.jhp)을 내보내면 두 파일에
`hit` 선언과 생성 경로 및 정사각형의 경계가 들어갑니다. 검사기는 타입족과
생성자를 검사한 뒤에만 참조를 허용합니다. 타입족의 선언부에서는 이전 선언만
쓸 수 있습니다. 재귀 필드는 같은 묶음의 타입족을 직접 쓰거나, 경계가 앞선 재귀
필드로 주어진 경로여야 합니다. 매개변수와 우주 인자는 고정되며 인덱스는
달라질 수 있습니다. 검사기는 각 필드가 선언된 우주에 들어가는지 확인하고
우주 수준의 최댓값을 계산할 때 인자들을 동시에 대입합니다. 타입족은 128개,
한 묶음의 생성자는 모두 합쳐 128개까지 지원합니다.

```sh
out/jihoop check --cubical-proof out/sphere.jcube examples/inductive_replay.jhp
out/jihoop check --cubical-goals out/sphere.jgoals examples/inductive_replay.jhp
out/jproof out/sphere.jcube out/sphere.jgoals
```

`rec`의 결과 타입은 분석 대상에 의존하지 않습니다. `ind`에서는 대상에 따라
달라질 수 있습니다. 검사기는 인덱스와 분석 대상을 변수로 놓고 결과 타입을
검사한 다음, 생성자 타입에서 각 분기의 변수를 복원합니다. 재귀 필드 바로
뒤에는 귀납 가설이 들어갑니다. [재귀 경로나 정사각형](../../examples/higher_fields.jhp)의
귀납 가설은 필드 전체의 상을 줍니다. 각 면을 확인할 때 나머지 차원을
변수로 남겨 두므로 네 꼭짓점이 맞아도 한 변에서 어긋나는 루프를 잡아냅니다.
[자연수 귀납법](../../examples/equations.jhp)에서처럼 분석 대상에 생성자를
대입하면 해당 분기를 계산합니다.

[두 색을 맞바꾸는 예제](../../examples/mutual_induction.jhp)에서 `warm`의
끝점은 `red(sky)`이고 `sky`는 두 번째 타입의 점입니다. `mutual` 구역에는
먼저 모든 `member` 선언부가 나오고, 두 색의 생성자는 의존 순서대로 번호를
받습니다. 각 `cell`에는 소속 타입이 표시됩니다. `multi`는 각 타입의 `rec`
또는 `ind`를 받은 뒤 생성자 순서로 분기를 받습니다. 검사기는 공통 매개변수와
우주 수준을 확인하고, 한 색의 값을 분석할 때도 두 색의 경계를 모두 검사합니다.
한쪽에만 루프가 있어도 묶음 전체에 이산 계산 규칙을 적용하지 않습니다.

```sh
out/jihoop check --cubical-proof out/colors.jcube examples/mutual_induction.jhp
out/jihoop check --cubical-goals out/colors.jgoals examples/mutual_induction.jhp
out/jproof out/colors.jcube out/colors.jgoals
```

[W 타입](w-types.md)에서 검사기는 필드의 `pi` 바인더로부터 가지마다의 귀납 가설을
구합니다. 각 정의역에 같은 블록의 타입이나 앞선 재귀 필드가 나타나는지 확인합니다.
바인더 안에서 필드를 새 변수에 적용하고 결과의 인덱스에 맞춰 동기를 구체화합니다.
메서드의 경계에서는 같은 인자에 지역 귀납 가설을 적용합니다.
[수송 예제](../../examples/branch_transport.jhp)에서는 달라지는 함수 타입 안에서
큐비컬 합성으로 함수 필드를 옮기며 정의역은 역방향으로 수송합니다.

[중첩 귀납 예제](../../examples/nested_induction.jhp)에서 `nest 0 0`은
묶음 0의 트리에서, `nest 0 1`은 그 자식 목록에서 같은 순회를 시작합니다.
검사기는 생성자 순서대로 선언을 읽으며 안쪽 컨테이너부터 번호를 붙입니다.
원래 매개변수 타입과 필드, 인덱스, 생성 면을 확인한 뒤 귀납 묶음과 각
컨테이너의 결과 타입을 검사합니다. 분기는 컨테이너부터 검사하고 마지막에
바깥 묶음을 검사합니다. 단순한 경우 분할에는 보조 분기가 필요 없습니다.
컨테이너가 만족해야 할 조건은 [중첩 재귀](nested.md)를 참고하세요.

[귀납 인덱스](inductive.md)가 있으면 분기에 공통으로 쓰이는 결과 타입을
정의할 때 그 인덱스 바로 뒤에 상을 받습니다. 검사기가 선언부에서 이 변수들을
복원합니다. 생성자에서 인덱스의 상은 국소 가설과 앞선 분기로 계산할 수
있어야 합니다. 일반 인덱스는 여전히 재귀에 의존할 수 없습니다.

[TwoTurns](../../examples/inductive_boxes.jhp)에서는 정사각형의 밑변이
생성 루프를 두 번 잇는 합성입니다. 이 밑변에 해당하는 분기를 검사할 때
`jproof`는 상자의 밑면과 옆면에 사상을 적용합니다. `rec`은 그 상들을
같은 타입에서 합성하고 `ind`는 원래 상자를 채운 경로에 따라 타입이
달라지는 의존 합성을 씁니다. 자연수처럼 닫힌 타입족에는 이산 계산
규칙을 적용할 수 있습니다. 검사기가 모든 생성자를 확인해 적용 여부를
결정하며, 생성 루프가 하나라도 있으면 이 규칙을 적용하지 않습니다.

[운반 예제](../../examples/inductive_transport.jhp)의 `htrans`는 매개변수를
바꾸고 `icoe`는 매개변수를 고정한 채 인덱스를 바꿉니다. 각각 새 차원에
따른 타입족, 시작 섬유의 입력값, 바깥 문맥의 차원 식을 담습니다. 이 식이
1인 모든 면에서 타입족이 열린 차원 전체에 걸쳐 일정해야 합니다. 양 끝점이
같아도 이 조건을 검사합니다. 해당 면에서 운반 결과는 입력값과 같습니다.
`Mark`의 인덱스 타입은 매개변수와 독립이어서 두 단계를 나누며, `Graph`의
인덱스는 타입 사이의 경로 위에서 매개변수와 함께 변합니다.

귀납 타입족에서 의존 합성을 계산할 때 `jproof`는 밑면을 도착 섬유로
옮깁니다. 각 옆면의 `r` 위치에서는 남은 경로 `i => A(r | i)`를 따라
옮기며 `r = i1`에서 원래 값을 유지합니다. 그 결과로 동질 상자를 만듭니다.
인덱스 운반을 분석할 때는 `j => A(i & j)`까지 이동한 값에 동기를 적용해
합성합니다. [slide 예제](../../examples/indexed_slide.jhp)에서는 경로 생성자의
한 끝점이 이미 운반된 점입니다. 검사기는 인덱스 이동과 바깥 상자를 모두
확인한 뒤에야 분기를 받아들입니다. `out/jihoop test cube-moving-boxes cube-slide cube-slide-errors`로
짧은 식을 직접 계산한 결과와 내보낸 끝점을 대조해 보세요.

점 생성자의 필드는 선언 순서로 옮기며, 뒤의 필드 타입에는 앞선 필드를
채운 경로가 쓰일 수 있습니다. 재귀적인 점은 구조를 따라 옮기고 재귀적인
경로는 양 끝점과 함께 옮깁니다. 결과 인덱스가 요청한 인덱스와 다르면
인덱스 타입에서 정사각형을 채운 뒤 남은 변을 따라 생성자를 옮깁니다.
[매개변수 검사](../../tests/parameter_transport.jhp)에는 세 번째 인덱스가
앞의 두 인덱스 사이의 경로인 예도 있습니다. `out/jihoop test cube-parameters`로
각 계산을 컴파일러가 내보낸 끝점과 대조하고 잘못된 필드 순서와 누락을
검사할 수 있습니다.

고차 생성자는 필드를 옮긴 뒤 각 경로 좌표를 다시 적용합니다. 앞서 옮긴
필드를 직접 사용하는 면은 새 생성자의 경계와 이미 일치할 수 있습니다.
매개변수나 재귀 경로의 적용, 상자, 인덱스 운반을 사용하는 면에는 보정이
필요할 수 있습니다. 검사기는 생성자 타입에서 이를 판정하고 각 면의 남은
경로를 따라 운반해 그 틈을 채웁니다. 인덱스가 있는 셀은 인덱스도 보정합니다.
[셀 검사 예제](../../tests/cell_transport.jhp)의 `cube`는 같은 원판에서 출발하고
끝납니다. `out/jihoop test cube-cell-moves`는 여섯 면을 모두 계산하고, 양 끝은
그대로인 채로 큐브 방향을 뒤집은 증명을 거부합니다.

[정수 경로 예제](../../examples/integer_paths.jhp)는 부호 있는 워드 사이의
경로를 이용해 두 점수를 수학적 정수와 비교합니다. 검사기는 `int64`와
`mathint`를 구분합니다. 파일에서 `i64 -2`는 부호 있는 워드이고
`integer -2`는 수학적 정수입니다. `embed`는 워드를 수학적 정수로
보냅니다. `arith`는 수학적 정수 둘의 덧셈, 뺄셈, 곱셈 또는 비교를
나타냅니다. 경로의 끝점을 대입하며 나타난 계산을 포함해 닫힌 연산은
검사기가 직접 계산합니다. 계산할 상수의 절댓값이 30비트 64개로 표현할
수 있는 범위를 넘으면 재검사를 중단합니다. `MathInt` 변수의 범위에는
제한을 두지 않습니다.

```sh
out/jihoop check --cubical-proof out/integers.jcube examples/integer_paths.jhp
out/jihoop check --cubical-goals out/integers.jgoals examples/integer_paths.jhp
out/jproof out/integers.jcube out/integers.jgoals
```

[다항식 경로 예제](../../examples/polynomial_paths.jhp)의 `ring` 증명에는
확인할 경로만 들어 있습니다. 검사기는 경로의 타입을 확인하고 두 다항식의
차를 다시 계산해 모든 계수가 0이 되는지 검사합니다. 반복되는 `f(x)` 같은
적용식은 정의상 같을 때만 같은 원자로 취급합니다. 등식이 참이거나 부등식
`!=`가 거짓이라고 주장하는 불 경로도 검사하며 경로의 원래 양 끝점을
보존합니다. 한 증명에서 서로 다른 원자는 최대 64개, 다항식당 항은 1,024개,
단항식끼리의 곱셈은 16,384회, 지수는 65,535로 제한합니다.

```sh
out/jihoop check --cubical-proof out/scores.jcube examples/polynomial_paths.jhp
out/jihoop check --cubical-goals out/scores.jgoals examples/polynomial_paths.jhp
out/jproof out/scores.jcube out/scores.jgoals
```

[바이트를 재귀와 반복으로 세는 두 함수](../../examples/verified_recursion.jhp)는
실행 한도를 넘는 입력에서도 값이 같습니다. 이 증명은 두 함수의 증명서를
`linarith`의 전제로 사용합니다. 검사기는 각 전제를 확인한 뒤 경로의 타입에서
함의의 부정을 복원합니다. `omega`는 불 식의 경우를 나누기도 합니다. 상수가
아닌 서로 다른 단항식마다 정수 변수를 하나씩 배정하며 최대 32개까지
허용합니다. 기계 정수의 범위 제한은 `Int64`에 직접 `embed`를 적용한 식에만
부여합니다. 부호 있는 정수 두 개의 곱은 한 워드의 범위를 벗어날 수 있습니다.

`linear` 증명에는 경로와 최대 64개 전제의 타입 및 증명이 들어갑니다.
별도의 `arithmetic` 구역에는 검사 순서대로 반증을 기록합니다. `split`은 실제
논리합 하나를 선택하며 두 경우를 모두 증명해야 합니다. `close`는 양의 가중치로
부등식을 합치고 JVC와 같은 정수 반올림과 절단 규칙을 재검사합니다. 한 증명에서
분기는 최대 256개입니다. 근거가 부족하거나 남으면 거부합니다. 검토용 목표에서는
이 분기 명령을 생략합니다.

같은 문맥에서 공유한 부분 증명은 처음 검사할 때만 산술 근거가 필요할 수
있습니다. 그래서 여러 정리를 한 파일에 담아도 생성기와 검사기는 같은 순서로
항 번호를 매깁니다. 생성기가 일부 행을 골라 쓰거나 곱을 이용한 증명에
실패하면 그만큼 자원 한도는 줄지만 재검사할 때 재사용할 부분 증명은
바뀌지 않습니다.

정수 비교를 조합한 불리언 식에는 `linear shared`를 씁니다. 두 분기의
타입을 확인한 뒤 같은 결과를 내는 분기와 중복 조건을 정리합니다.
가령 `if b { b } else { false }`의 첫 번째 분기에서는 `b`가 참입니다.
따라서 산술 계산에는 `b`가 한 번만 들어갑니다. 예전 `linear` 형식에서는
중복된 행까지 그대로 세어 기존 행 번호와 분기 지시를 보존합니다.

`linear`나 `linear shared` 뒤에 `choices`가 있으면 정수 비교로 값을
고르는 비의존 조건식을 두 경우로 나눕니다. 검사기가 타입을 확인한 항에서
각 조건과 피연산자를 직접 구합니다. 두 분기가 같은 비교식을 검사하면
양쪽에서 같은 경우를 선택해야 합니다. 참인 경우와 거짓인 경우 모두
반증이 필요합니다. 예전 증명처럼 `choices`가 없으면 조건식 전체를
하나의 변수로 다룹니다.

```sh
out/jihoop check --cubical-proof out/count.jcube examples/verified_recursion.jhp
out/jihoop check --cubical-goals out/count.jgoals examples/verified_recursion.jhp
out/jproof out/count.jcube out/count.jgoals
```

[산술 예제](../../examples/arithmetic.jhp)의 `boundSquare`는 `x`의 상한과
하한을 이용해 `x * x <= 7 * x`를 증명합니다. `positive` 반증을 검사할 때는
현재 분기의 두 부등식을 곱할 수 있습니다. 여기서는 `x >= 0`과 `7 - x >= 0`을
곱합니다. 검사기는 같은 인수끼리의 곱, 지수가 모두 짝수인 단항식,
`(x + y)²`과 `(x - y)²`의 항등식에서도 제곱식을 복원합니다. 곱을 전개했을 때
모든 단항식이 이미 표현된 경우만 사용합니다. 분기마다 최대 12개의 일차식으로
쌍별 곱을 한 번 구합니다. 일차식 하나는 최대 8개 항으로 이루어지며 상수항을
포함한 계수의 절댓값 합은 8,192 이하입니다. 이렇게 얻은 식에도 같은 정수
가중치 검사를 거쳐야 해당 분기의 반증이 끝납니다.

```sh
out/jihoop check --cubical-proof out/arithmetic.jcube examples/arithmetic.jhp
out/jihoop check --cubical-goals out/arithmetic.jgoals examples/arithmetic.jhp
out/jproof out/arithmetic.jcube out/arithmetic.jgoals
```

[몫과 나머지를 구하는 예제](../../examples/verified_division.jhp)는 정리에서
검증된 함수를 사용하는 방법을 보여 줍니다. 증명서의 `signed` 구역은 바이트
길이와 함께 선택한 함수와 그 함수가 호출하는 함수의 `JVC 1` 그래프를 담습니다.
검사기는 검증 조건을 하나씩 확인하고 `end-core`까지의 Core 원문을 목표에
남깁니다. 컴파일 중 닫힌 호출이 이미 계산된 경우에도 코드를 보존합니다.
같은 조건에 대한 증명만 교체하면 목표는 바뀌지 않습니다.

`icall 0`은 0번 함수에 부호 있는 정수 인수를 적용합니다. 여러 값을 반환하면
오른쪽부터 묶은 곱 타입을 사용합니다. 검사기는 인수 슬롯과 진입 시점의 값,
결과의 각 성분, 검증된 사후 조건을 이용해 `ireceipt 0`의 타입을 유도합니다.
사전 조건이 있으면 증명 인수도 하나 필요합니다. [스칼라](../../examples/signed_certificate.jhp)와
[고정 배열](../../examples/verified_rotation.jhp) 입력이 모두 닫혀 있으면 검사기가
Core를 실행합니다. 중첩된 호출까지 포함해 사전 조건과 결과를 수학적 정수로
검사합니다. 사전 조건을 만족하지 않거나 버퍼나 슬라이스에 의존하면 호출은
중립항으로 남습니다. 실행 비용 32,768이나 재귀 깊이 128을
초과할 때에도 마찬가지입니다. 계산이 오래 걸려도 사전 조건만 만족하면 증명서를
적용할 수 있습니다. 부호 있는 정수와 없는 정수를 통틀어 닫힌 호출은 최대
2,048회입니다.

부호 있는 정수를 다루는 JVC 함수에 `boolean` 행이 있으면 입력은 각각
한 워드이고 결과는 불리언 하나입니다. `jproof`는 `ensures true`일 때도
반환 경로마다 Core 워드에 대해 `0 <= result`와 `result <= 1`을
확인합니다. 결과 슬롯은 사후조건 안에서만 술어로 해석합니다. 호출을
재검사할 때는 사전조건을 증명한 뒤 두 반환값 각각에 사후조건을
적용합니다. 배치를 명시한 그래프에서 입력이 하나인 술어의 배치는
`layout bool word`입니다.

```sh
out/jihoop check --theorem splitWord --cubical-proof out/split.jcube examples/verified_division.jhp
out/jihoop check --theorem splitWord --cubical-goals out/split.jgoals examples/verified_division.jhp
out/jproof out/split.jcube out/split.jgoals
```

고정 배열은 부호 있는 정수들을 오른쪽부터 묶은 곱입니다. [세 원소
회전](../../examples/verified_rotation.jhp)의 `layout array 3 array 3`은 결과를 먼저
표시하고 그 뒤에 입력을 표시합니다. 검사기는 이 묶음이 JVC의 슬롯을 순서대로
빠짐없이 사용하는지 확인하고 목표에도 기록합니다. 원소 하나인 배열의 타입은
`Int64`입니다. 닫힌 호출에서는 각 튜플을 선언된 슬롯에 풀어 넣고 모든 결과
워드를 순서대로 돌려줍니다. 순열 조건이 있으면 호출자에게 결과를 복사하기 전에
원래 배열과 값별 등장 횟수를 비교합니다. 길이가 `n`이면 이 과정에 작업량
`n*n`이 추가됩니다. 행이나 배열 필드는 입력 묶음 안쪽에서 시작할 수
있습니다. JVC에 기록한 시작 위치부터 결과 길이만큼의 구간 전체가
한 묶음 안에 들어가야 합니다.

[정렬 비교](../../examples/sort_equivalence.jhp)는 두 함수의 증명서를 결합합니다.
`permutation`이 있으면 증명서마다 임의의 정수를 하나 정해 입력과 출력에서
그 정수와 값이 같은 위치의 개수를 셉니다. 같은 값이 여러 번 나오는 경우도 보존합니다.
`at_index`와 `search_result`도 위치별로 조건을 복원합니다. 탐색에서 −1을
반환하려면 모든 위치에서 값이 달라야 합니다.

```sh
out/jihoop check --cubical-proof out/sorting.jcube examples/sort_equivalence.jhp
out/jihoop check --cubical-goals out/sorting.jgoals examples/sort_equivalence.jhp
out/jproof out/sorting.jcube out/sorting.jgoals
```

[복사, 덧셈, 교환](../../examples/slice_certificates.jhp)을 검사할 때
`jproof`는 JVC에서 검증한 버퍼 선언을 읽습니다. `slice`는 길이와 조회 함수를
묶습니다. `buffer`는 조회 함수만 받으며 길이는 다른 인자입니다.
`copy`와 `swap`의 배치는 모두 `layout unit slice slice`입니다. 두 함수 모두
스칼라를 반환하지 않습니다. 출력 스냅샷이 하나인지 두 개인지는 검증된 쓰기
권한으로 결정합니다. 출력이 바뀌어도 `old`는 진입 시점의 스냅샷을 가리킵니다.

검사기는 JVC의 대상 워드 크기로 각 길이의 상한을 복원합니다.
[두 탐색의 비교](../../examples/search_equivalence.jhp)에 필요한 정렬 증명을
비롯한 진입 조건은 입력 스냅샷으로 확인합니다. 전칭 조건의 인덱스는 모든
버퍼가 공유하는 음이 아닌 `Int64`입니다. 각 범위 조건에는 해당 버퍼의 길이를
씁니다. 따라서 빈 슬라이스의 증명서에 인덱스 0을 주어도 원소에 관한 정보가
생기지 않습니다. 스냅샷을 받는 호출은 중립항으로 남습니다. 실제 프로그램을
실행할 때 저장 공간과 비중첩 조건은 호출자가 보장해야 합니다.

```sh
out/jihoop check --cubical-proof out/slices.jcube examples/slice_certificates.jhp
out/jihoop check --cubical-goals out/slices.jgoals examples/slice_certificates.jhp
out/jproof out/slices.jcube out/slices.jgoals
```

[안정 정렬](structural.md#같은-키의-상대-순서-보존하기)의
`stable_permutation 0`은 삽입 정렬이 이웃한 두 원소를 교환할 때마다
앞의 값이 뒤의 값보다 엄격히 크다는 증명을 요구합니다. 정렬을 위임한
함수의 `stable_call 0`은 모든 반환 경로에서 버퍼 전체에 대해 검증된
안정 정렬을 호출할 것을 요구합니다. 검사기는 해당 버퍼에 대한 그 밖의
쓰기를 거부합니다. 위치 사상과 같은 키의 상대 순서에 관한 명제는 하나의
`ireceipt`에서 함께 복원합니다. 위임한 함수의 스냅샷은 불투명하므로
그 함수의 증명서로 갱신된 내용을 추론합니다.

[부호 없는 정수 법칙](../../examples/word_laws.jhp)을 검사할 때 `jproof`는
각 피연산자의 폭을 복원하고 전제마다 타입과 증명을 확인한 뒤 이들로 만든
함의에 비트벡터 결정 절차를 실행합니다. 증명 파일에서 `uint 16`은 `UInt16`,
`word 16 42`는 리터럴 42입니다. `decide`에는 경로와 각 전제의 타입 및 증명이
들어갑니다. 검사기는 정의상 같은 중립항에 같은 입력을 배정합니다. 전제를
빠뜨리면 0으로 나누는 경우가 드러날 수 있습니다. 파일 하나에서 최대 2,048번
결정 절차를 실행하며 결정 다이어그램 연산은 총 4,800만 회로 제한합니다.

```sh
out/jihoop check --cubical-proof out/words.jcube examples/word_laws.jhp
out/jihoop check --cubical-goals out/words.jgoals examples/word_laws.jhp
out/jproof out/words.jcube out/words.jgoals
```

[검증된 함수로 만든 경로](../../examples/bitvector_paths.jhp)의 두 파일에는
바이트 길이와 함께 `JBV 1` 그래프가 들어갑니다. 선택한 정리가 의존하는
비트벡터 함수를 모두 보존하므로 닫힌 운반이 상수로 계산된 뒤에도 함수를
검사할 수 있습니다. `guards` 줄에는 `requires true`를 명시한 경우를 포함해
각 계약이 전제를 선언했는지 기록합니다. `jproof`는 Core와 계약을 검사한 뒤
0번 함수에서 `receipt 0`의 타입을 유도합니다. `call 0`은 0번 함수가 선언한
인수를 받습니다. 닫힌 호출은 전제를 만족할 때만 계산하고 그 외에는 중립항으로
남깁니다. 닫힌 호출은 최대 2,048회이며 정수 결정 절차와 검사 비용 한도를
공유합니다.

```sh
out/jihoop check --theorem agree --cubical-proof out/agree.jcube examples/bitvector_paths.jhp
out/jihoop check --theorem agree --cubical-goals out/agree.jgoals examples/bitvector_paths.jhp
out/jproof out/agree.jcube out/agree.jgoals
```

[섬유 사이의 이동 예제](https://jihoop-lang.github.io/jihoop/?example=indexed_slide#playground)에서
`read`를 선택하고 경로 방향을 뒤집어 보세요. `i0`에서 생성자가 요구하는
값은 `s`인데 결과는 `t`가 됩니다. 방향을 복원하고 두 파일을 내려받은 뒤
다운로드 폴더에서 `jproof indexed_slide.jcube indexed_slide.jgoals`를 실행하세요.
소스를 수정하면 타입 검사를 통과하더라도 두 링크가 사라집니다.
[비트 벡터 검증](https://jihoop-lang.github.io/jihoop/?example=word_laws#playground)에서
상위 바이트를 무시하면 하위 바이트가 같은 서로 다른 두 값이 반례로 나옵니다.

실행할 수 있는 프로그램에서도 증명서를 받을 수 있습니다.
[상호 재귀의 종료 증명](https://jihoop-lang.github.io/jihoop/?example=verified_halves#playground)에서
**내보낸 정리와 사용한 규칙**을 펼쳐 보세요. `partition`은 `omega,integer,vc`를
사용합니다. 두 호출의 순위를 같게 바꾸면 `n = 0`일 때 첫 호출에서 순위가
줄어들지 않는 이유를 볼 수 있습니다. 두 번째 순위를 복원한 뒤 내려받은 파일로
`jproof verified_halves.jcube verified_halves.jgoals`를 실행하세요. 두 파일에는
진입 모듈의 최상위 정리만 들어 있습니다. 소스 탐색 목록에서는 모듈 안에 선언한
정리도 선택할 수 있습니다.
[중첩 귀납](https://jihoop-lang.github.io/jihoop/?example=nested_induction#playground)에서
두 가설을 맞바꾸면 트리가 필요한 자리에 트리 목록이 들어간 위치를 보여줍니다.

**신뢰할 수 있는 증명 목표 사본을 보관하세요.** 증명 파일만 검사하면 그 안에
들어 있는 명제의 성립을 확인합니다. 별도 `JGOALS 1` 파일을 함께 주면 이름,
순서, 우주 매개변수와 타입까지 바이트 단위로 대조합니다. 명세를 검토할 때
목표가 의도한 명제를 표현하는지 확인하세요. 같은 컴파일러로 두 파일을 만들면
여전히 그 컴파일러의 명제 변환을 신뢰하게 됩니다. `--show`는 재검사 후
목표를 출력합니다. 이 전위 표기법에서 가장 가까운 바인더를 가리킬 때 일반
변수이면 `v 0`, 차원이면 `d 0`을 씁니다. 인덱스는 두 종류의 바인더를 모두
셉니다. 예를 들어 `pi bool path bool v 0 v 0`은 `(x: Bool) -> Path(Bool, x, x)`입니다.

긴 식에서는 반복되는 부분에 `save 7 term`으로 번호를 붙이고 뒤에서
`use 7`로 다시 쓸 수 있습니다. 예를 들어 `path bool save 7 true use 7`과
`path bool true true`는 양 끝점이 같습니다. 번호는 식마다 0부터 16,383까지
독립적으로 씁니다. 앞선 증명에 붙인 번호를 다음 정리의 명제에서 쓸 수 없습니다.
아직 정의하지 않은 번호나 자기 자신을 참조하거나 같은 번호를 두 번 정의하면
거부합니다. 열린 식을 `use`로 참조하려면 바인더 개수와 종류가 일치해야 합니다.
닫힌 식은 다른 범위에서도 쓸 수 있습니다.

`rename`은 열린 식을 다른 범위로 옮깁니다. 다음 증명은 `(x, fn y => x)`를
만듭니다. 저장한 `v 0`은 `x`를 가리킵니다. 두 번째 람다 안에서는 `y`가
가장 가까우므로 `x`의 인덱스가 1로 바뀝니다.

```text
JCUBE 1
theorem keep 0
type pi bool sigma bool pi bool bool
proof lam pair save 0 v 0 lam rename 0 1
end 1
```

번호 뒤에는 저장한 식에 자유롭게 나타나는 각 인덱스에 대응하는 새 인덱스를
가까운 것부터 한 번씩 씁니다. 새 인덱스는 엄격히 증가해야 하며 바인더의
종류가 같아야 합니다. 식 내부에서 묶인 변수는 그대로 둡니다. 만남 연산에
흡수된 차원과 사라지는 분기의 변수도 셉니다. 검사기는 식을 펼친 뒤의 깊이와
바인더 개수에 한도를 적용하고 새 위치의 타입과 면 제약에 맞춰 검사합니다.

식과 기대 타입이 모두 닫혀 있으면 빈 문맥에서 검사할 수 있습니다.
일반적으로도 식과 기대 타입 양쪽에서 쓰이지 않는 가장 안쪽 바인더들을
잠시 뺄 수 있습니다. 바깥 차원의 면 제약은 보존하고, 검사한 결과를 원래
문맥으로 되돌립니다. 예를 들어 `fn x => fn y => ...`의 본문이 `x`만
참조하고 기대 타입에도 `y`가 없으면 `x`만 둔 채 검사할 수 있습니다.
선형 산술 증거를 차례로 읽어야 하는 파일은 기존 검사 순서를 유지합니다.

추론 결과를 재사용하려면 바인더의 타입, 면의 제약, 우주와 선언 환경이
모두 같아야 합니다. 각 위치에서 기대하는 타입과도 대조합니다. 기대 타입을
이용해 검사한 도입항은 그 타입이 같을 때만 검사 결과를 재사용합니다.

예를 들어 두 자연수에 귀납법을 적용할 때 증명할 명제와 영, 후속자에
대한 증명이 같다고 합시다. 이 부분과 귀납족이 모두 닫혀 있으면 빈 문맥에서
한 번만 검사할 수 있습니다. 귀납족의 매개변수, 제거 방식, 중첩된 순회 위치,
우주와 선언 환경까지 같아야 합니다. 대상의 타입은 각각 추론하고, 대상의
실제 지표에 명제를 대입하고 해당 대상에 각 경우의 증명을 적용합니다.
바깥 변수를 돌려주는 등 열린 경우의 증명은 그 위치의 문맥에서 검사합니다.

`rename`이 들어간 파일은 같은 버전의 `jproof`로 검사하세요. 기존 `save`와
`use`만 담은 파일도 계속 읽을 수 있습니다. 목표 파일에는 명제 안의 번호와
인덱스 표기까지 그대로 남습니다. 컴파일러를 바꾸면 정리가 그대로여도 번호나
위치가 달라질 수 있습니다. 승인한 목표 파일은 해당 증명과 함께 보관하고
새로 내보낸 목표는 차이를 검토한 뒤 승인하세요.

기본 설정에서는 진입 모듈에 있는 모든 정리의 정규형을 지원해야 내보낼 수 있습니다.
[`cubical_automation.jhp`](../../examples/cubical_automation.jhp)에서 결합법칙만
내보내려면 두 내보내기 옵션에 각각 `--theorem associative`를 함께 쓰세요.
의존성 보고와 정책 검사도 선택한 정리에 적용합니다. 파일 전체의 타입 검사는
그대로 수행합니다. 가져온 이름이나 잘못 쓴 이름은 선택할 수 없습니다.

정규형을 표현할 수 없으면 내보내기에 실패합니다. 봉인한 본문에도 같은 제한이
적용됩니다. 검사하지 못한 항을 공리로 간주하지 않습니다.
입력은 8 MiB, 정리는 1,024개, 정리마다 우주 매개변수
32개, 동시에 유효한 바인더 60개, 상자마다 옆면 128개, 입력 중첩 깊이 192로
제한합니다. 독립 검사기의 증명 자료 할당은 50만 회, 작업량은 400만 단계로
제한합니다. `save`가 없어도 반복되는 식은 한 번만 저장할 수 있습니다.
예를 들어 두 귀납법 증명에서 생성자별 분기 목록이 같으면 이를 공유할 수
있습니다. 각 분기의 범위에서 구문을 읽은 뒤 목록 전체를 비교합니다.
마지막 분기만 달라져도 입력값에 그 생성자가 나타나는지와 관계없이
다시 검사합니다. 검사를 마친 정규형은 별도로
저장합니다. 바인더 깊이와 대입할 인자, 면의 제약이 모두 같은 치환 결과를
재사용합니다. 이동하는 자유 인덱스와 이동 거리가 같으면 그 결과도 공유합니다.
안쪽에 남겨 두는 바인더가 같으면 연속한 두 이동의 거리를 더할 수 있습니다.
예를 들어 사용하지 않는 인자 셋을 넣었다가 하나를 없애면 바깥 변수는 두
칸 이동하고 안쪽 경로의 축은 그대로입니다. 각 단계에서 범위를 확인하고
바인더를 없애기 전에 그 인덱스가 쓰이지 않았는지도 검사합니다.
`f(x, y, h)`에서 `h : P(x, y)`라면 `x`와 `y`를 순서대로 검사한 후
두 값을 `P`에 대입해 `h`의 타입을 검사합니다. 결과 타입에는 검사한
인수를 한 번에 대입합니다. 인수마다 큰 결과 타입의 사본을 만드는 일을
줄일 수 있습니다. 도중에 다음 함수 타입을 계산해야 하면 그때까지 검사한
인수를 먼저 대입합니다. 결과가 인수 하나에만 의존하고 그 인수가 변수이면
검사기는 해당 변수의 번호만 바꿀 수 있습니다. 예를 들어 `y`에만 의존하는
결과에는 `x`와 `h`가 바뀌어도 같은 변경을 재사용합니다. 안쪽 바인더의
범위는 그대로 유지하며 구간의 축과 일반 변수를 구분합니다.
치환으로 상자에 붙은 면의 번호만 달라질 때는 변하지 않는 옆면을
재사용할 수 있습니다. 새 인수는 여전히 해당 면에 제한해서 계산합니다.
면이 나뉘거나 합쳐질 수 있으면 옆면들을 다시 구성하고 겹친 면에서 값이
일치하는지 검사합니다.

자원이 부족하면 검사를 중단합니다. 이 검사의 대상은 타입을 갖는
명제와 증명입니다. 실행할 Core에는 별도의 [검증 조건](separation.md)이 있습니다.
