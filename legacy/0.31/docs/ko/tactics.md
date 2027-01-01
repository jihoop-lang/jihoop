# 증명 전술

`by` 블록은 구성하려는 항의 타입을 목표로 두고 시작합니다.
각 단계에서는 그 항을 직접 제시하거나 목표를 더 작은 목표들로 나눕니다.
예를 들어 불리언을 두 번 부정하면 원래 값이 나온다는 것을 증명하려면
입력에 이름을 붙이고 두 가지 값을 각각 검사하면 됩니다.

$$
\forall x : \mathrm{Bool},\qquad \neg(\neg x) = x
$$

```jihoop check
theorem twice : (x: Bool) -> Path(Bool, !(!x), x) by {
    intro x
    cases x
    refl
}

theorem twiceAsTerm : (x: Bool) -> Path(Bool, !(!x), x) {
    fn x => if x { refl } else { refl }
}

theorem twiceAutomatically(x: Bool) -> Path(!(!x), x) by decide
```

세 선언은 모두 같은 명제를 증명합니다. 마지막 줄에서는 매개변수로 `x`에
이름을 붙이고 [`Path`의 타입을 추론](kernel.md#선언과-항)합니다.
`decide`가 두 입력을 모두 검사합니다. 마지막 줄의 `!(!x)`를 `!x`로 바꿔 보세요.

이 페이지의 예제는 하나씩 `demo.jhp`로 저장하고 `jihoop check demo.jhp`로
검사할 수 있습니다. 저장소에서는 `./bootstrap/stage1`를 실행한 뒤
`out/jihoop run examples/tactics.jhp`도 실행해 보세요.

`twice`에서 `refl`을 지우고 다시 검사하세요. 컴파일러가 닫는 중괄호
위치에서 아직 해결하지 않은 첫 목표와 현재 범위의 지역 변수를 보여 줍니다.

```text
  x : Bool = true
  goal: Path(Bool, true, true)
```

## 다음 증명 단계 물어보기

새 `demo.jhp` 파일에 아래 두 줄만 적어 보세요. 증명할 방법을 아직 모르는
자리에 `?`를 씁니다.

```text
def flip(b: Bool) -> Bool { !b }
theorem twice(b: Bool) -> Path(flip(flip(b)), b) by ?
```

`jihoop check demo.jhp`를 실행하면 검사가 `?`에서 멈춥니다. 현재 목표와
지역 변수 `b : Bool`을 보여 주고 `by decide`를 제안합니다. `?`를 `decide`로
바꿔 다시 검사하세요. `false`와 `true` 모두 통과합니다. 이번에는 `flip`을
하나 지우고 어떤 입력에서 실패하는지 확인해 보세요.

목표의 `Path(Bool, !(!b), b)`에서 `!(!b)`는 `flip`을 두 번 펼친 결과입니다.
`&&`와 `||`도 목표에 그대로 보입니다.

[언어 서버](compiler.md#언어-서버)를 사용한다면 `?`에 마우스를 올려 목표를 확인하고
**빠른 수정**을 열어 보세요. 편집기는 저장하지 않은 변경 사항을 포함한
복사본에 전술을 넣어 보고 파일 전체가 검사를 통과할 때만 수정안을 보여 줍니다.
`flip`이 하나만 있으면 `decide`가 반례를 찾으므로 도움말은 남지만 수정안은
표시되지 않습니다.

블록 안에서도 `by { intro x; ? }`처럼 쓰면 `x`를 도입한 뒤의 목표를
확인할 수 있습니다. 두 끝점이 같으면 `refl`, 지역 가정이 목표와 맞으면
`assumption`, 일치하는 보조정리가 있으면 `exact?`를 제안할 수 있습니다.
검증한 계약에서 사전조건을 증명해야 한다면 `aesop`을 제안하기도 합니다.
이 전술은 현재 가정을 이용해 사전조건을 증명할 수 있는지 확인합니다.
검색 범위에는 제한이 있으며 제안받은 전술도 실패할 수 있습니다. 증명을
찾을 수 있어도 전술 자리에 `?`만 남겨 두면 오류가 납니다. 증명을 끝내야
증명서를 내보낼 수 있습니다.

다음 세 정리에서도 전술 이름을 `?`로 바꿔 보세요. 정수 다항식을
비교할 때는 `ring`, 정수의 대소 관계를 다룰 때는 `omega`, 부호 없는
고정 폭 정수를 검사할 때는 `bv_decide`를 제안할 수 있습니다.
`--deny-trust`로 금지한 산술 전술은 제안하지 않습니다.

```jihoop check
theorem twice(x: MathInt) -> 2 * x == x + x by ring
theorem bound(x: MathInt, h: x < 4) -> x <= 3 by omega
theorem byte(x: UInt8) -> 0 <= x by bv_decide
```

## 검증한 함수 다시 쓰기

입구를 지날 때와 좌석에 앉을 때 표 번호가 각각 1씩 커진다고 합시다.
허용한 모든 시작 번호에 대해 두 단계를 마친 번호가 얼마인지 증명해 보세요.
`next`에 조건을 적어 두면 `by contract`가 이 조건을 이용합니다.

```jihoop check
verified fn next(n: i64) -> i64
    requires n < 100
    ensures result == n + 1
= n + 1

theorem twice(n: Int64, room: n < 99) -> next(next(n)) == n + 2 by contract
```

`n < 99`를 `n < 100`으로 바꿔 보세요. 처음에 99를 넣으면 첫 호출은
가능하지만 두 번째 호출에는 100이 들어갑니다. 검사기가 증명하지 못한
사전조건을 보여 줍니다. `contract` 자리에 `?`를 써서 전술을 추천받아도 됩니다.

`contract`는 현재 범위에서 볼 수 있는 부호 있는 정수, 고정 배열, 슬라이스,
버퍼 함수의 호출을 최대 여덟 개까지 모읍니다. 같은 호출은 한 번만 셉니다. 안쪽 호출부터
사전조건을 증명한 뒤 각 호출의 `certificate`를 이용합니다.
[배열](kernel.md) 등식은 `ext`로 나누고 `omega`로 각 원소를 확인합니다.
순열 조건에서 개수를 셀 값이 필요하면 0을 씁니다. 산술 검사의 한도와
신뢰 규칙은 그대로 적용됩니다. 다른 값의 개수를 세거나 추가
가정이 필요하다면 전술 블록 안에 `omega [certificate(...)(...)]`를 직접 씁니다.

목표가 `Path(Int64, flip(a)[0], a[2])`라면 출력의 첫 원소와 입력의 세 번째
원소가 같음을 보이면 됩니다. 고정 배열은 정리에서처럼 대괄호로 표시됩니다.
큰 식에서 `...`가 보여도 검사는 식 전체를 대상으로 합니다.

큰 배열을 읽을 때는 `contract`가 `Fin` 좌표를 자동으로 나눌 수 있습니다.
함수 계약에서는 위치를 일렬로 세고 정리에서는 행과 열을 차례로 읽기도 합니다.
칸별로 증명하면 가능한 모든 위치를 행과 열의 모든 조합과 비교할 필요가 없습니다.

```jihoop check
fn cell(xs: [5][6]i64, i: Fin(xs.len), j: Fin(xs[i].len)) -> i64
    ensures result == xs[i][j] = xs[i][j]

theorem access(xs: [5][6]i64, i: Fin(5), j: Fin(6)) ->
    cell(xs, i, j) == xs[i][j] by contract
```

인덱스 범위 외에 사전조건이 없고 원소 하나를 직접 읽는 호출이 한 개일 때
이 방법을 씁니다. 현재 범위에 있는 인덱스의 조합을 최대 32개까지 나누고
각 분기에서 호출과 해당 인증서를 검사합니다.

### 읽는 위치에서 슬라이스 계약 사용하기

[복사 함수](../../lib/std/verified/slices.jhp)는 범위 안의 모든 위치에서
두 값이 같음을 보장합니다. `int_model`에 길이와 호출 전의 스냅숏을
넘깁니다. 마지막 인자 `i`는 복사를 마친 뒤 목적지에서 읽을 위치입니다.

```jihoop check
import std.verified.slices { copy }

theorem copied(n: Int64, dst: Int64 -> Int64, src: Int64 -> Int64,
    ok: int_requires(copy)(n, dst, n, src), i: Int64, live: 0 <= i < n)
    -> int_model(copy)(n, dst, n, src, i) == src(i) by contract
```

전술은 같은 입력에 대한 `int_requires`의 증명을 지역 문맥에서 찾습니다.
길이의 범위처럼 산술로 표현한 사전조건은 `omega`로 직접 증명할 수도
있습니다. 정렬 조건이나 모든 원소에 관한 입력 조건이 있다면 사전조건
전체의 증명을 가정이나 지역 `let`으로 제공하세요.
[덧셈과 교환 예제](../../examples/slice_certificates.jhp)도 참고하세요.

각 위치에서 성립하는 계약을 쓸 때는 목표에서 입력과 출력 스냅숏을 읽는
인덱스를 호출당 최대 네 개까지 모읍니다. 빈 슬라이스에서도 먼저 인덱스
0에 계약을 적용해 결과 범위처럼 위치에 무관한 사실을 얻습니다. 이어서
각 인덱스가 음수가 아님을 증명합니다. 원소에 대한 등식에는 범위 조건이
남아 있습니다. 위에서 `i < n`을 지우고 슬라이스 끝을 넘어선 값까지
보장할 수 있는지 확인해 보세요.

### 두 탐색 결과 비교하기

[`k` 이상인 첫 위치를 찾는 두 탐색](../../examples/search_equivalence.jhp)은
같은 위치를 반환합니다. 만약 두 위치가 다르다면 더 작은 위치의 원소가
`k`보다 작으면서 동시에 `k` 이상이어야 합니다. 같은 인자에 대해 원소별
계약이 있는 두 모델의 결과가 같음을 증명할 때, 두 계약 모두 결과의
하한이 0 이상임을 명시하면 `by contract`가 두 결과를 인덱스로 사용해 봅니다.

`contract at [i, j]`로 위치를 직접 고를 수도 있습니다. 이때 원소별 계약을
가진 모든 모델에서 자동으로 찾은 위치 대신 지정한 목록을 사용합니다.
아래에서는 `upper_bound` 결과 하나면 충분합니다. 이 위치가
`lower_bound`보다 앞이라면 해당 원소가 `k`보다 크면서 동시에 작아야 합니다.

```jihoop check
import std.verified.ranges { lower_bound, upper_bound }

theorem ordered(n: Int64, a: Int64 -> Int64, k: Int64, ok: int_requires(lower_bound)(n, a, k))
    -> int_model(lower_bound)(n, a, k) <= int_model(upper_bound)(n, a, k) by {
    contract at [int_model(upper_bound)(n, a, k)]
}
```

인덱스는 각각 `Int64`여야 합니다. 목록 안의 검증된 함수 호출도 여덟 개
한도에 포함하며 그 사전조건을 증명해야 합니다.
[개수 비교 예제](../../examples/count_equivalence.jhp)에서는
`contract at [cut(n, x), cut(n, y)]`로 선형 순회와 이진 탐색을 비교합니다.
전술이 두 뺄셈 모두 표현 범위 안에 있음을 먼저 증명한 다음 계산한 위치를
사용합니다. [구간의 양 끝점 예제](../../examples/verified_ranges.jhp)도 참고하세요.

## 목표 확인과 보조정리 검색

[검색 예제](../../examples/proof_search.jhp)의 13행에서는 두 함수 적용 결과를
잇는 경로가 필요합니다. 검증기는 `apply mapped(x, y)`를 제안하고 하위 목표가
하나 남는다고 알려 줍니다. 다음 줄에서는 `exact h`로 목표를 닫을 수 있습니다.

```sh
out/jihoop check --goals examples/proof_search.jhp
out/jihoop check --goal-at 13:5 examples/proof_search.jhp
out/jihoop check --goal-at 14:6 examples/dependent_congruence.jhp
printf '14:5\nall\n' | out/jihoop check --incremental --goal-at 13:5 examples/proof_search.jhp
```

`--goals`는 진입 모듈의 각 전술을 실행하기 전의 가정과 목표를 보여 주고
최대 여섯 가지 후보를 제안합니다. `cases` 뒤에서 한 전술을 공유하면 분기마다
다른 상태를 보여 줍니다. 행과 바이트 단위 열은 1부터 셉니다. 증분 세션에서
위치나 `all`을 한 줄에 입력하면 다음에 표시할 범위를 바꿉니다. 빈 줄은 기존
선택을 유지합니다. 파일이 그대로면 저장해 둔 증명 상태를 다시 씁니다. 블록에
`trace_state`를 넣으면 명령행 옵션 없이도 해당 목표만 확인할 수 있습니다.

[레코드 예제](../../examples/dependent_congruence.jhp)에서는 한 인자가
앞선 두 증명에 의존합니다. 14번째 줄을 선택하면 터미널과 편집기의
마우스 오버 도움말에 모두
`goal: PathP(path i => Data(key(i), schema(i)), u, v)`가 표시됩니다.
차원 `i`를 바인딩하여 경로의 각 지점에서 키와 스키마를 함께 평가합니다.
이름이 있는 타입족은 `PathP(P, x, y)`로, 고정된 타입은 `Path(A, x, y)`로
표시합니다.

`exact?`는 목표를 닫는 항을 찾습니다. `apply?`는 뒤쪽 전제를 다음 전술에서
풀도록 남길 수도 있습니다. 검색 대상은 지역 가정과 현재 범위에서 검사를 마친
선언을 합쳐 최대 256개입니다. 모듈 별칭으로 가져온 선언도 포함합니다.
매개변수 16개까지 일차 패턴으로 맞추며 우주 수준에는 기본값을 씁니다.
화면의 항은 일부가 생략될 수 있습니다. 선택된 적용식은 명시적으로 작성한
증명과 같은 방식으로 재검사합니다. 특정 보조정리를 지정하려면 `exact`나
`apply`를 쓰세요.

검사를 마친 유한 함수나 부호 있는 정수 모델의 `certificate(f)`도 검색합니다.
이 예제에서 `apply?`는 `certificate(next)(n)`을 찾습니다. 남은 사전조건은
`exact?`가 지역 가정 `safe`로 증명합니다.
`jihoop check --goals examples/signed_certificate.jhp`를 실행하면 선택한 항을
볼 수 있습니다.

```jihoop check
verified fn next(n: i64) -> i64
    requires n < 9223372036854775807
    ensures result == n + 1
{
    n + 1
}

theorem successor(n: Int64, safe: Path(Bool, int_requires(next)(n), true))
    -> Path(Bool, int_model(next)(n) == n + 1, true) by {
    apply?
    exact?
}
```

## 여러 단계의 증명 탐색

`aesop`은 완전한 증명을 찾습니다. 인자를 도입하고 여러 보조정리를 이어서
적용하거나, 의존쌍을 만들고 성분을 사영할 수 있습니다. 의존쌍의 첫째 성분을
선택할 때는 둘째 목표까지 증명할 수 있는지 확인합니다. 두 성분의 타입이
모두 변하는 의존쌍 사이의 경로도 같은 방식으로 찾습니다. 둘째 경로를
증명하려면 다른 첫째 경로가 필요할 때 `aesop`은 다음 후보를 시도합니다.

```jihoop check
theorem compose(A: Type, B: Type, C: Type) -> (A -> B) -> (B -> C) -> A -> C by {
    aesop
}

theorem witnessed(A: Type, P: A -> Type, x: A, h: P(x), other: A)
    -> Sigma(y: A, P(y)) by {
    aesop
}
```

`witnessed`에서 `other`를 고르면 `P(other)`의 증명이 필요합니다. 탐색기는
이 선택을 되돌리고 `x`를 골라 `h`로 증명을 마칩니다.
[전체 예제](../../examples/automated_search.jhp)에서는 두 보조정리를 적용한 뒤
지역 경로를 이어서 증명하는 모습도 볼 수 있습니다.

`aesop [lemma, f(x), fst(pair)]`와 같이 탐색에 쓸 식을 직접 지정할 수
있습니다. 남은 전제 수가 같은 후보 중에서는 지정한 힌트를 순서대로 시도한
뒤 지역 가정과 전역 선언을 살펴봅니다. `aesop only [...]`는 생성자와 인증서를
포함한 전역 선언의 자동 탐색을 끕니다. 지역 가정, 인자 도입, 사영, 유한한
경우 나누기와 내장 경로 추론은 계속 사용할 수 있습니다.

```jihoop check
theorem bridge(A: Type, x: A, y: A, z: A, h: Sigma(p: Path(A, y, x), Path(A, y, z)))
    -> Path(A, x, z) by {
    aesop only [fst(h), snd(h)]
}
```

탐색기는 첫째 성분의 경로를 뒤집고 둘째 경로를 따라 `z`에 도달합니다.
[왼쪽 역함수 예제](../../examples/hinted_search.jhp)에서는 함수로 옮긴 경로에
역함수 법칙을 두 번 적용해 얻은 경로를 잇습니다. 사용하지 않는 힌트도
타입을 추론할 수 있어야 합니다. 재검사할 증명과 신뢰 보고서에는 실제로
선택된 식만 들어갑니다.

이미 검사한 생성자와 인증서도 전제를 증명해서 사용할 수 있습니다. 목표에
나타나는 유한 변수에 의존하는 지역 변수가 없고 가능한 값이 16개 이하면
경우를 나눌 수 있습니다. 지정할 힌트와 목표별 후보는 각각 최대 24개,
탐색 깊이는 12단계이며
목표와 증인 후보를 합쳐 256회까지 시도합니다. 찾은 증명은 일반 증명과
같이 재검사합니다. 탐색에 실패하면 정리는 미증명 상태로 남습니다. 한 단계만
탐색하고 남은 전제를 직접 증명하려면 `apply?`를 사용하세요.

## 블록과 하위 목표

전술 이름 하나로 선언 전체를 증명할 수 있으면 `by refl`, `by decide`,
`by assumption`처럼 씁니다. `by ring`이나 `by omega`처럼 계산을 맡겨도
됩니다. 인자를 넘길 때(`by { exact h }`), 여러 단계를 쓸 때, 식 안에 증명을
쓸 때는 중괄호로 묶으세요.

`by { ... }`는 `def`, `theorem`, `opaque`의 본문이나 기대 타입이 있는
식 안에 쓸 수 있습니다. `let`에 전술 블록의 값을 바인딩할 때는 타입을
적으세요. 단계는 줄바꿈이나 세미콜론으로 구분합니다. 각 단계는 대기 중인
첫 목표를 다룹니다. 하위 증명을 중괄호로 묶으면 그 안에서 정확히 한
목표를 완성해야 합니다.

```jihoop check
theorem choose(A: Type, x: A) -> Sigma(y: A, Path(A, x, y)) by {
    split
    { exact x }
    { refl }
}

theorem applyTwice(A: Type, f: A -> A) -> A -> A by {
    intro x
    let first: A = by { apply f; exact x }
    apply f
    assumption
}
```

`choose`의 첫 목표는 `A`입니다. 여기서 `x`를 선택하면 두 번째 목표는
`Path(A, x, x)`가 됩니다. 전체 증명을 `by { exists x; refl }`로 줄일 수도
있습니다. `applyTwice`의 `assumption`은 현재 보이는 `A` 타입 지역 변수
중 가장 최근에 도입한 `first`를 선택합니다.

| 전술 | 동작 |
| --- | --- |
| `intro x y` | 이름마다 인자 하나를 도입합니다. 경로 목표에서는 이름이 차원을 나타내며 양 끝을 검사합니다. |
| `exact t` | 일반 큐비컬 식 `t`가 목표 타입을 갖는지 검사합니다. |
| `assumption` | 목표와 정의적으로 같은 타입을 가진 지역 변수 중 가장 최근의 것을 사용합니다. |
| `refl` 또는 `rfl` | 경로의 타입족이 상수이고 양 끝이 계산으로 일치하는지 검사합니다. |
| `let x: T = t` | 현재 증명의 나머지에서 사용할 중간 결과에 이름을 붙입니다. `t`의 타입을 추론할 수 있으면 타입 표기를 생략할 수 있습니다. |
| `apply f` | 결과가 목표 타입이 될 때까지 빠진 함수 인자를 순서대로 하위 목표로 만듭니다. |
| `split` 또는 `constructor` | `Sigma`의 두 필드를 순서대로 증명합니다. |
| `exists t` | 첫 필드로 `t`를 사용하고 두 번째 필드로 넘어갑니다. |

보조정리의 이름만 주면 `apply`는 결론에서 대괄호 매개변수를 추론합니다.
`apply equiv(f, g)`처럼 부분 적용하거나 `apply equiv[A, B](f, g)`처럼
매개변수를 직접 적을 수 있습니다. 일반 인자를 순서대로 검사하므로 앞에서
제시한 값이 다음 인자의 타입을 결정할 수 있습니다.

## 경우 분석과 귀납법

`i: Fin(n)`에서 `n`이 1부터 32 사이의 상수라면 `cases i`는 목표에
나타나는 `fst(i)`에 가능한 값을 하나씩 대입하고 나머지 단계를 실행합니다.
`xs[i]`처럼 배열을 읽는 식도 해당 위치의 원소로 바뀝니다.

```jihoop check
theorem choose(i: Fin(3)) ->
    (if fst(i) == 0 { 0 } else { if fst(i) == 1 { 1 } else { 2 } }) == fst(i) by {
    cases i
    refl
}
```

이 전술은 범위를 절반씩 나눕니다. 각 분기에서 `omega`가 `snd(i)`와
그때까지의 비교 결과로 인덱스 값을 증명합니다. 해당 값에서 얻은 증명을
`transport`로 원래 목표에 적용하며, 나머지 가정의 타입은 유지합니다.
행과 열을 모두 나누려면 `by { cases i; cases j; contract }`를 쓰세요.
칸마다 증명하므로 분기 수는 행 수와 열 수의 곱이 됩니다.

`Bool`과 [유한한 레코드와 합 타입](kernel.md#유한한-레코드와-생성자-사용하기)에
`cases x`를 쓰면 가능한 값마다 현재 블록의 나머지를 따로 실행합니다. 한 하위
목표 안에서만 분기하려면 `{ cases x; refl }`로 묶으세요. 합 타입에서
`Some(p) => { decide }`처럼 패턴을 쓰면 필드를 바인딩하고 생성자마다 다른
증명을 쓸 수 있습니다. [고차 귀납 패턴 매칭](hit.md)의 `return` 절과 귀납 가설도
쓸 수 있습니다.

```jihoop check
hit Nat { zero: Nat, suc(n: Nat): Nat }

def plusNat(a: Nat, b: Nat) -> Nat {
    match a { zero => b, suc(_) with (k) => suc(k) }
}

theorem zeroOnRight(n: Nat) -> Path(Nat, plusNat(n, zero), n) by {
    cases n {
        zero => { refl }
        suc(k) with (ih) => { rw ih; refl }
    }
}
```

후속자 분기에서 `ih`는 `Path(Nat, plusNat(k, zero), k)`를 증명합니다.
`suc` 안에서 다시 쓰면 양 끝이 모두 `suc(k)`가 됩니다. 일반 패턴 매칭
검사기가 빠진 경우, 의존 인자, 고차 생성자의 경계를 검사합니다. 어떤
변수에 의존하는 인자를 도입하기 전에 그 변수부터 분기하세요.

`decide`는 유한한 입력을 도입하고 `refl`을 시도한 뒤 식에 남아 있는
유한 변수를 분기합니다. 해결할 수 없는 첫 분기에서 멈춥니다.
[신호등 예제](../../examples/tactics.jhp)는 이 전술로 세 단계의 순환을
검사합니다. 정리를 두 단계로 바꾸면 반례인 `Amber`와 서로 다른 두 끝
`Green`, `Amber`를 볼 수 있습니다. 경우의 수는 지수적으로 늘어날 수 있어
일반적인 [검사 한도](cubical.md#적용-범위와-신뢰)가 적용됩니다.

`decide`도 `cases`와 같은 범위의 `Fin` 인덱스를 처리하며 이때
`omega`를 사용합니다. 다음 예제는 표의 여섯 칸이 각각 행과 열을
바꾼 표의 원소와 일치하는지 검사합니다.

```jihoop check
theorem table(i: Fin(2), j: Fin(3)) ->
    [[1,2,3],[4,5,6]][i][j] == [[1,4],[2,5],[3,6]][j][i] by decide
```

첫 표의 `5`를 `9`로 바꾸면 진단에 `i : Fin(2) = 1`, `j : Fin(3) = 1`과
`left = 9, right = 5`가 표시됩니다. 한쪽에 계산할 수 없는 식이 남으면
그 상태의 목표를 보여 줍니다.

### 구조적 귀납법

`induction t`는 지역 변수에 대한 일반 패턴 매칭의 패턴과 귀납 가정을
생성합니다. 각 생성자에 해당하는 블록을 선언 순서대로 하나씩 적거나
모든 분기에서 실행할 공통 스크립트를 작성할 수 있습니다.

```jihoop check
hit Tree { leaf: Tree, fork(l: Tree, r: Tree): Tree }

def mirror(t: Tree) -> Tree by {
    induction t
    { exact leaf }
    { exact fork(ih2, ih) }
}

theorem mirrorTwice(t: Tree) -> Path(Tree, mirror(mirror(t)), t) by { induction t }
```

`fork(l, r)` 분기에서 `ih`와 `ih2`는 두 재귀 호출의 결과입니다.
`mirrorTwice`를 증명할 때는 두 부분 나무에 대한 등식의 증명이 됩니다.
`induction t`로 블록을 끝내면 각 분기에서 탐색 한도가 있는 `cubical` 전술을
실행합니다. 이 예제에서는 잎의 경우 반사성을 사용하고 가지의 경우 합동성을
이용해 두 경로를 결합합니다. 독립 검증기는 생성된 증명 항을 다시 검사합니다.

자동 탐색으로 해결하지 못하는 경우 생성자별 블록을 모두 적거나 공통 스크립트를
사용하세요. 일부 생성자의 블록만 적으면 오류가 납니다. 공통 스크립트는 현재 블록의 나머지를 모두
사용합니다. 한 하위 목표 안에서만 쓰려면 `{ induction t; simp }`로 묶으세요.

필드는 선언할 때의 이름을 유지합니다. 재귀 필드마다 귀납 가정(`ih`,
`ih2`, …)을, 경로의 각 층마다 차원(`i`, `i2`, …)을 도입합니다. 기존 이름과
겹치면 밑줄을 덧붙입니다. 실제 문맥은 `trace_state`로 확인할 수 있습니다.
[원환면과 절단 예제](../../examples/induction_cells.jhp)처럼 모든 분기는
열린 경계면에서도 서로 일치해야 합니다.

유한 타입, 중첩 재귀를 이용한 접기, 서로 다른 변수를 첨자로 갖는 족도
지원합니다. 대상 변수나 첨자에 직간접으로 의존하는 타입의 지역 변수를
자동으로 일반화합니다. [잎 개수 세기](../../examples/structural_induction.jhp)처럼
재귀 호출마다 다른 누산값을 넘기려면 `induction t generalizing n`을 쓰세요.
이름을 여러 개 넣을 때는 공백으로 구분합니다. 귀납 가정의 인자 순서는
문맥을 따릅니다. 첨자가 상수나 계산식 하나이면 [첨자족](families.md)에서처럼
반환 절을 추론해 검사할 수 있습니다. 같은 첨자가 반복되거나 의존적인 동시
귀납법이 필요할 때는 `cases ... return`으로 결과 타입을 지정하세요.

패턴의 이름을 직접 정하려면 `cases t generalizing n { ... }`을 쓰고
생성자마다 전술 블록을 하나씩 적으세요. 항 안의
[`match`](families.md#패턴-매칭에서-누산값-바꾸기)에도 같은 규칙을 적용합니다.

### 생성자 사이의 경로

양쪽 끝점이 같은 생성자로 시작하면 `injection p with h1 h2`로 필드
사이의 경로를 얻습니다. 선언 순서대로 필드마다 이름을 하나씩 적습니다.
타입의 매개변수는 이미 고정되어 있습니다. 건너뛸 필드에는 `_`를 쓰세요.
서로 다른 생성자라면 `discriminate p`로 목표를 닫습니다.

```jihoop check
hit Chain(A: Type) { empty: Chain(A), link(x: A, xs: Chain(A)): Chain(A) }

theorem tails(A: Type, x: A, y: A, xs: Chain(A), ys: Chain(A),
    p: Path(Chain(A), link(A, x, xs), link(A, y, ys))) -> Path(Chain(A), xs, ys) by {
    injection p with _ rest
    exact rest
}

theorem conflict(A: Type, x: A, xs: Chain(A), p: Path(Chain(A), empty(A), link(A, x, xs)),
    C: Type) -> C by {
    discriminate p
}
```

두 전술 모두 고정된 타입 안의 경로를 받습니다. 상호 귀납 타입을 포함해
인덱스가 없고 선언 전체가 점 생성자로만 이루어진 귀납 타입에서
동작합니다. 고차 셀이 있으면 두 생성자가 같아지거나 서로 다른 필드가
연결될 수 있으므로 이런 타입에는 적용하지 않습니다. `discriminate`는
유한 타입에서 태그가 서로 다를 때도 쓸 수 있습니다.

필드 타입이 앞선 필드에 의존해도 됩니다. 전술이 생성한 패턴 매칭으로
모든 필드를 하나의 의존 쌍에 모은 뒤 각 필드의 경로를 사영합니다.
아래 `values`는 바로 앞에서 얻은 경로 `keys`를 따릅니다. `injection`
다음에 `trace_state`를 추가해 보세요. 앞선 이름이 보이는 범위에서
`values : PathP(path i => F(keys(i)), a, b)`로 표시됩니다.

```jihoop check
hit Entry(K: Type, F: K -> Type) { store(k: K, v: F(k)): Entry(K, F) }

theorem fields(K: Type, F: K -> Type, x: K, y: K, a: F(x), b: F(y),
    p: Path(Entry(K, F), store(K, F, x, a), store(K, F, y, b)))
    -> Sigma(q: Path(K, x, y), PathP(path i => F(q(i)), a, b)) by {
    injection p with keys values
    exact (keys, values)
}
```

사영한 경로를 `rw`와 `simp`에 쓸 수 있습니다. 서로 다른 생성자의
경우에는 첫 번째 생성자에서 `C -> C`이고 다른 생성자에서 `C`인 타입족을
만든 뒤 `p`를 따라 항등 함수를 운반합니다.

`aesop`도 이 방법을 자동으로 시도합니다. 일반 탐색에 실패하면 생성자
중첩을 네 단계까지 살펴봅니다. 임시 바인딩은 최대 32개, 한 선언의
생성자는 최대 64개까지 다룹니다. 최종 증명에는 실제로 사용한 경로만
남습니다. [접두부 예제](../../examples/constructor_paths.jhp)에서는
`induction prefix`와 `aesop only []` 두 단계로 두 목록에서 공통 접두부를
제거해도 목록이 같음을 증명합니다.

## 경로

```jihoop check
theorem meet(A: Type, x: A, y: A, z: A, p: Path(A, x, y), q: Path(A, z, y))
    -> Path(A, x, z) by {
    trans y
    { exact p }
    { symm; exact q }
}

theorem pointwise(A: Type, B: A -> Type, f: (x: A) -> B(x), g: (x: A) -> B(x),
    h: (x: A) -> Path(B(x), f(x), g(x))) -> Path((x: A) -> B(x), f, g) by {
    funext x
    exact h(x)
}
```

- `trans y`는 고정된 타입 안의 경로를 `y`에서 나눕니다. 두 경로는
  [`concat`](https://github.com/jihoop-lang/libmath/blob/main/foundations/cubical.jhp)과 같은 상자를 사용해 합성합니다.
- `PathP(P, x, y)`에서 `trans a at i0`는 먼저 `Path(P(i0), x, a)`를,
  이어서 `PathP(P, a, y)`를 요청합니다. `trans b at i1`은
  `PathP(P, x, b)`와 `Path(P(i1), b, y)`를 차례로 요청합니다.
  앞의 방식은 단면의 왼쪽 끝점을, 뒤의 방식은 오른쪽 끝점을 바꿉니다.
- `symm`은 목표의 방향을 뒤집습니다. `PathP`에서는 타입족도 뒤집습니다.
- `funext x`는 함수 사이의 경로를 새 인자 `x`에서의 점별 경로로 바꿉니다.
  정의역은 고정되어야 합니다. 공역은 인자와 경로 차원에 의존할 수 있습니다.
- `funext (x, y, p)`는 인자의 타입이 `P`를 따라 변할 때 씁니다.
  `x: P(i0)`, `y: P(i1)`, `p: PathP(P, x, y)`를 도입합니다. 괄호 한 쌍은
  인자 하나를 나타냅니다. 두 인자의 타입이 고정되면 `funext x y`,
  둘째 인자의 타입만 변하면 `funext x (u, v, p)`를 씁니다.

```jihoop check
theorem sections.{u, v}(A: Type.{u}, B: Type.{u}, P: Path(Type.{u}, A, B),
    F: A -> Type.{v}, G: B -> Type.{v}, Q: PathP(path i => P(i) -> Type.{v}, F, G),
    f: (x: A) -> F(x), g: (y: B) -> G(y),
    h: (x: A) -> (y: B) -> (s: PathP(P, x, y)) -> PathP(path i => Q(i, s(i)), f(x), g(y)))
    -> PathP(path i => (z: P(i)) -> Q(i, z), f, g) by {
    funext (x, y, p)
    exact h(x, y, p)
}
```

점별 목표는 `Q(i, p(i))`를 따라 `f(x)`에서 `g(y)`까지 가는 경로입니다.
`ext (x, y, p)`도 같은 변수를 도입합니다. 정의역이 변할 때 `ext`만 쓰면
점별 명제 전체를 목표로 남기므로 `ext; exact h`로도 증명할 수 있습니다.
`aesop`과 `cubical`도 이 명제를 탐색합니다. 전술은 인자의 정사각형을
채우고, 공역이 인자에 의존하면 그 대각선을 거슬러 결과를 운반합니다.

## 경로 귀납법과 외연성

`p: Path(A, x, y)`가 있을 때 `path_induction p`는 `x`를 고정하고
`y = x`, `p = refl`인 경우를 목표로 만듭니다. 목표 타입은 `y`와 `p`
모두에 의존할 수 있습니다.

```jihoop check
theorem based(A: Type, x: A, P: (y: A) -> Path(A, x, y) -> Type,
    z: P(x, refl), y: A, p: Path(A, x, y)) -> P(y, p) by {
    path_induction p
    exact z
}

theorem forward(A: Type, F: A -> Type, x: A, y: A, p: Path(A, x, y), z: F(x))
    -> F(y) by {
    path_induction <- p
    exact z
}
```

첫 증명은 `path i => P(p(i), path j => p(i & j))`를 따라 `z`를 운반합니다.
반대 방향은 `y`를 고정하고 `x`를 움직입니다. `forward`에서는 `z`의 타입도
`F(y)`로 바뀝니다. 전술은 의존하는 지역 변수를 먼저 함수의 인자로 추상화하고
운반의 시작점에서 같은 이름으로 다시 도입합니다. 움직이는 끝점은 고정된 끝점과
경로의 타입족에 나타나지 않는 변수여야 합니다. 따라서 임의의 고리 경로를
`refl`로 줄일 수는 없습니다.

[유한 타입의 분기](cubical.md) 대상이 경로를 따라 움직일 때도 경로 귀납법은
분기의 결과 타입족을 보존합니다. 아래의 `canonical`은 함수를 돌려줍니다.
고정된 끝점 `true`에서는 어떤 고리든 `refl`로 보내므로 `normalize`의
기본 단계에서는 `refl`을 자기 자신과 비교합니다.

```jihoop check
def canonical(b: Bool) -> Path(Bool, b, true) -> Path(Bool, b, true) {
    match b { false => fn p => p, true => fn _ => refl }
}

theorem normalize(b: Bool, p: Path(Bool, b, true))
    -> Path(Path(Bool, b, true), canonical(b, p), p) by {
    path_induction <- p
    refl
}
```

`p: PathP(P, x, y)`의 두 끝점은 서로 다른 타입에 속할 수 있습니다.
`path_induction p`는 `x`를 고정하고 `y`를 `transport(P, x)`로, `p`를
`fill(i => P(i), x, {})`로 바꿉니다. `path_induction <- p`는 `y`를
고정하고 역방향 타입족을 따라 채운 뒤 얻은 경로를 다시 뒤집어 원래
`P`를 따르게 합니다.

```jihoop check
theorem sectionJ.{u, v}(A: Type.{u}, B: Type.{u}, P: Path(Type.{u}, A, B), x: A,
    M: (y: B) -> PathP(P, x, y) -> Type.{v}, z: M(transport(P, x), fill(i => P(i), x, {})),
    y: B, p: PathP(P, x, y)) -> M(y, p) by {
    path_induction p
    exact z
}

theorem sectionBack.{u, v}(A: Type.{u}, B: Type.{u}, P: Path(Type.{u}, A, B), y: B,
    M: (x: A) -> PathP(P, x, y) -> Type.{v},
    z: M(transport(path i => P(~i), y), path i => fill(j => P(~j), y, {})(~i)),
    x: A, p: PathP(P, x, y)) -> M(x, p) by {
    path_induction <- p
    exact z
}
```

`sectionJ`에서 단계 `t`의 의존 경로를 `i`에서 계산한 값은
`comp(k => P(i & (t | k)), p(i & t), { i = i0 => x, t = i1 => p(i) })`입니다.
`t = i0`에서는 이 식이 채우기로 계산되고 `t = i1`에서는 두 번째 면에
의해 `p(i)`가 됩니다. 이렇게 만든 타입 경로를 따라 운반하면 원래
목표의 증명을 얻습니다. [두 방향의 증명 항](../../tests/section_induction.jhp)도
확인해 보세요.

`ext`는 끝점의 타입에 맞는 외연성 증명을 선택합니다.

- 함수 사이에서 `ext x`는 `funext x`와 같습니다.
- 의존쌍 사이에서는 먼저 첫째 성분 사이의 경로를 증명합니다. 둘째 목표는 그
  경로를 따라 둘째 성분의 타입족 안에서 움직이는 경로입니다. `ext h`라고 쓰면
  둘째 목표에서 첫 증명을 `h`로 쓸 수 있습니다.
- 경로 사이에서 `ext j`는 차원 `j`에서 두 경로가 갖는 값 사이의 경로를
  요구합니다. 검사기는 완성된 정사각형의 양쪽 옆변도 확인합니다.

```jihoop check
theorem triangle(A: Type, x: A, y: A, p: Path(A, x, y))
    -> PathP(path i => Path(A, x, p(i)), refl, p) by {
    ext j
    exact path i => p(i & j)
}
```

의존쌍과 경로 합성의 항등 법칙 예제는 `jihoop check examples/path_induction.jhp`로
검사해 보세요.

## 경로 증명 자동화

`cubical`은 인자를 도입하고 반사성과 지역 증명을 시도한 뒤 경로를 이어 봅니다.
타입족이 변하면 시작 섬유 안의 경로들, 주어진 타입족을 따르는 단면,
끝 섬유 안의 경로들을 차례로 이을 수 있습니다. 각 경로는 뒤집어 쓸 수
있으며 반대 방향의 타입족을 따르는 단면도 마찬가지입니다.
`aesop`도 이 탐색을 사용합니다.

```jihoop check
theorem mapChain(A: Type, B: Type, f: A -> B, x: A, y: A, z: A,
    p: Path(A, x, y), q: Path(A, z, y)) -> Path(B, f(x), f(z)) by {
    cubical
}

theorem movePoint(A: Type, B: Type, P: Path(Type, A, B), x: A)
    -> PathP(P, x, transport(P, x)) by {
    cubical
}
```

첫 증명은 `x`에서 `z`까지 경로를 잇고 그 경로에 `f`를 적용합니다.
둘째 증명은 운반을 정의하는 합성 상자를 채웁니다. 다음 증명은 시작 섬유와
끝 섬유에서 `z`를 한 번씩 거칩니다. `middle`을 빼면 `A` 안의 경로만
남으므로 `P`를 따른다는 보장이 없습니다.

```jihoop check
theorem overLoop(A: Type, P: Path(Type, A, A), x: A, y: A, z: A,
    l: Path(A, x, z), middle: PathP(P, z, z), r: Path(A, z, y))
    -> PathP(P, x, y) by {
    cubical
}
```

이 전술은 사영, 외연성, 경로의 일부를 잇는 방법도 시도합니다. 끝점은
최대 64개까지 탐색하며 한 번에 경로를 여덟 개까지 잇고 재귀적으로 열두
단계까지 진행합니다. 타입족이 변하면 같은 점을 시작 섬유와 끝 섬유에서
각각 셉니다.

`trans`와 같은 상자로 합성을 정의하면 양쪽 항등 법칙, 역경로 법칙, 소거 법칙,
결합 법칙을 증명하는 정사각형도 만들 수 있습니다. 이 정사각형은 일반 경로와
합성으로 이루어지며 재검사에서 경계와 겹치는 부분을 확인합니다.
`jihoop check examples/cubical_automation.jhp`로 이 법칙들과 Glue를 따른
운반 계산을 확인해 보세요.

### 합동 폐쇄

고정된 타입의 경로를 증명하면서 여러 등식을 함께 써야 할 때는 `cc`를
사용합니다. 경로를 양방향으로 따라갈 수 있습니다. 함수와 인수가 모두
바뀌면 두 경로를 함께 적용하고 그 결과에 다른 등식을 쓸 수 있습니다.

```jihoop check
theorem lookup(A: Type, B: Type, x: A, y: A, f: A -> B, g: A -> B, saved: B,
    inputs: Path(A, x, y), readers: Path(A -> B, f, g), hit: Path(B, saved, g(y)))
    -> Path(B, f(x), saved) by {
    cc
}

theorem cancel(A: Type, B: Type, f: A -> B, g: B -> A,
    undo: (x: A) -> Path(A, g(f(x)), x), x: A, y: A, p: Path(B, f(x), f(y)))
    -> Path(A, x, y) by {
    cc only [undo(x), p, undo(y)]
}
```

`cc [undo(x), undo(y)]`는 지역 경로에 두 등식을 추가합니다.
`cc only [...]`는 사용할 등식 전체를 지정하므로 두 번째 증명에서는
`p`도 적었습니다. 나열한 각 식에서 고정된 타입의 경로를 추론할 수
있어야 합니다. `aesop`도 한 번의 탐색에서 최대 네 목표에 합동 폐쇄를
시도합니다.

목표와 등식의 부분식에 타입을 붙여 그래프에 넣습니다. 함수 적용, 같은
차원에서의 경로 평가, 쌍, 사영, 인덱스 없는 타입의 점 생성자를 지원합니다.
뒤에 오는 타입을 결정하는 인수는 고정해야 합니다. 출력이 같다고 입력이
같아지는 것은 아니며 두 경로의 양 끝점이 같아도 경로는 다를 수 있습니다.
타입족이 바뀔 때는 `cubical`이나 운반을 사용하세요.

힌트는 최대 24개, 등식은 80개, 항은 160개까지 사용하며 비교는 최대
65,536회 수행합니다. 반복되는 부분 증명은 최대 96개의 바인딩을 만들어
공유합니다. 일반 검사기가 합성의 모든 경계를 포함해 결과 경로를 다시
검사합니다. [캐시 예제](../../examples/congruence_closure.jhp)는 읽어 온
같은 값의 두 사영을 쓰고 정규화를 반복해도 결과가 유지됨을 활용합니다.

정수식, 비교, 부호 없는 정수 연산, 형 변환, 결과 타입이 고정된 유한
패턴 매칭에도 경로를 적용할 수 있습니다.

```jihoop check
theorem sameThreshold(A: Type, x: A, y: A, inputs: Path(A, x, y),
    read: A -> Int64, limit: MathInt)
    -> Path(Bool, read(x) + 1 < limit, read(y) + 1 < limit) by {
    cc
}
```

여기서 `cc`는 `inputs`의 각 지점에 같은 연산을 적용합니다. 산술 판정
규칙 없이 증명을 완성합니다. 부호 있는 입력은 `int_value`를 거쳐 수학적
정수가 됩니다. 형 변환이나 함수는 순방향으로만 적용합니다. 부호 없는
시프트에서는 값의 비트 폭과 이동 횟수의 비트 폭을 각각 유지합니다.
같은 `int_model`이나 `bv_model`을 두 번 호출할 때 입력 사이의 경로로
출력 사이의 경로를 얻을 수 있습니다. 전제 조건이 있는 함수의 사후 조건을
사용하려면 인증서와 전제 조건의 증명을 제공하세요.

### 합동 폐쇄와 정수 추론 결합하기

함수나 사영에 경로를 적용한 뒤 산술 추론을 해야 할 때 `grind`를
사용하세요. 아래 두 부등식에서 두 키가 같다는 경로를 얻습니다. 이
경로에 `read`를 적용하면 한 키의 상한을 다른 키에도 쓸 수 있습니다.

```jihoop check
theorem orderedRead(x: Int64, y: Int64, read: Int64 -> MathInt,
    order: Path(Bool, x <= y && y <= x, true), m: MathInt, upper: Path(Bool, read(x) <= m, true))
    -> Path(Bool, read(y) < m + 1, true) by {
    grind
}
```

`grind`는 고정된 타입의 지역 경로들을 사용합니다. `grind [p, fst(bounds)]`는
증명을 추가하고 `grind only [p, fst(bounds)]`는 사용할 증명 전체를
지정합니다. 탐색 한도는 `cc`와 같습니다. 각 산술 단계에서 합동 폐쇄가
만들어 낸 경로를 포함해 전제를 최대 64개 사용합니다.

먼저 `cc`를 시도합니다. 이어 등식이 참이거나 두 값이 다르다는 명제가
거짓이거나 양방향 부등식이 성립하면 `omega`로 정수 사이의 등식을
증명할 수 있습니다. 논리곱이 참이면 두 명제를 모두 쓰지만 논리합이
참이라는 사실만으로 어느 한쪽이 참이라고 가정하지 않습니다. 새 경로로
합동 폐쇄를 다시 수행하고 남은 산술 목표는 그 결과로 얻은 정수 등식을
`omega`에 넘겨 증명합니다. 함수의 단조성이나 단사성을 가정하지 않습니다.

함수가 `MathInt`를 받으면 `grind`는 `ring`으로 인수 사이의 경로를
증명할 수도 있습니다. 가정이 없어도 됩니다.

```jihoop check
theorem sameIndex(A: Type, read: MathInt -> A, x: MathInt, y: MathInt)
    -> Path(A, read((x + y) * (x + y)), read(x * x + 2 * x * y + y * y)) by {
    grind only []
}
```

산술식의 노드가 64개를 넘거나 동류항을 모으기 전에 전개한 항이
64개를 넘는 인수는 이 탐색에서 건너뜁니다. 계수, 변수, 곱의 기존
한도도 적용됩니다. 더 큰 항등식은 인수의 등식을 별도로 증명해
`grind`에 제공하세요. `--deny-trust ring`은 이 정규화를 쓴 증명을
거부합니다. 이미 주어진 인수 사이의 경로를 우선 사용합니다.

[예제](../../examples/grind.jhp)에서 전제 조건이 있는 호출에
`certificate(next)(read(y), safe)`를 제공합니다. 바로 그 입력에서
전제 조건이 성립해야 합니다. `--deny-trust omega`는 최종 목표가
추상 타입의 경로라도 산술 추론에 `omega`를 사용했다면 거부합니다.
합동 폐쇄만으로 얻은 증명은 이 검사를 통과합니다.

### 의존 경로와 운반

`P: Path(Type, A, B)`, `x: A`, `y: B`가 있다고 합시다. `cubical`과
`aesop`은 `PathP(P, x, y)`와 `Path(B, transport(P, x), y)` 사이를 양방향으로
오갈 수 있습니다. 한 방향에서는 각 지점부터 남은 경로를 따라 운반합니다.
반대 방향에서는 표준 충전자가 주는 경로를 따른 뒤 `B`에서 주어진 경로를
잇습니다. 검사기는 열린 차원에서 타입족을 비교하므로 `A`에서 `B`로 가는
다른 경로로 바꾸면 증명이 성립하지 않을 수 있습니다.

```jihoop check
theorem over(A: Type, B: Type, P: Path(Type, A, B), x: A, y: B, h: Path(B, transport(P, x), y))
    -> PathP(P, x, y) by {
    cubical
}

theorem commute(A: Type, F: A -> Type, f: (z: A) -> F(z), x: A, y: A, p: Path(A, x, y))
    -> Path(F(y), transport(path i => F(p(i)), f(x)), f(y)) by {
    cubical
}
```

`commute`를 증명할 때는 먼저 의존 경로 `path i => f(p(i))`를 찾습니다.
귀납족의 매개변수와 첨자가 함께 바뀌는 왕복 운반도
[운반 자동화 예제](../../examples/transport_automation.jhp)에서 확인할 수 있습니다.

## 다시 쓰기

`p: Path(A, x, y)`가 있을 때 `rw p`는 목표 `T(x)`를 `T(y)`로 바꿉니다.
반대 방향은 `rw <- p`입니다. `refl`만으로 끝낼 수 있더라도 다시 쓰기
단계는 새 목표를 다음 전술에 넘깁니다.

```jihoop check
theorem cancel(A: Type, f: A -> A, g: A -> A,
    undo: (a: A) -> Path(A, g(f(a)), a),
    y: A, z: A, p: Path(A, f(y), f(z))) -> Path(A, y, z) by {
    rw <- undo(y)
    rw p
    exact undo(z)
}

def move(A: Type, F: A -> Type, x: A, y: A, p: Path(A, x, y), v: F(x))
    -> F(y) by {
    rw <- p via z => F(z)
    exact v
}
```

`cancel`의 첫 단계는 `y`를 `g(f(y))`로 펼칩니다. 두 번째는 `f(y)`를
`f(z)`로 바꿉니다. 마지막 단계는 `undo(z)`로 목표를 완성합니다.

자동 다시 쓰기는 정규화된 목표에서 일치하는 끝점을 모두 찾습니다. 함수 적용,
사영, 생성자, 유한 패턴 매칭, 재귀 패턴 매칭, 경로, 합성, Glue 타입 등을 다시 구성할 수
있습니다. 재귀 패턴 매칭에서는 결과 타입족과 패턴, 귀납 가설을 복원해 검사합니다.
[중첩 귀납](nested.md)에서는 컨테이너를 적용한 타입마다 생성자별 분기를 따로
복원합니다. 트리 목록에서 시작한 순회에도 적용되며 지역 가설에서도 쓸 수 있습니다.
특정 위치만 바꾸거나 더 복잡한 타입족을 다룰 때는 `via z => T(z)`로
타입을 직접 지정하세요. 검사기는 열린 차원에서 타입족을 검사하고 그 끝점을
원래 목표와 비교합니다. `move`에서 얻는 항은 `transport(path i => F(p(i)), v)`입니다.

타입족이 변하는 경로 `s: PathP(P, x, y)`에 `rw s`를 쓰면 마지막 올에서
`transport(P, x)`를 `y`로 바꿉니다. 반대 방향은 `rw <- s`입니다. `via`로
타입족을 지정하면 적어 준 타입족을 그대로 사용합니다. `simp [s]`와
`simp only [<- s]`도 쓸 수 있습니다. 인자가 있는 의존 경로 보조정리는
목록에 명시하면 단순화기가 인자를 추론합니다.

목표나 `h`의 타입이 지역 의존 경로 `s` 자체에 의존하면 `rw <- s`,
`rw <- s at h`와 `simp only [<- s]`는 `path_induction s`와 같은
기초 사례로 줄입니다. 이때 끝점과 의존 경로가 함께 바뀌며 움직이는
끝점에 대한 제약도 같습니다.

### 가정 다시 쓰기

`rw p at h`는 `h: F(x)`를 `F(y)`의 증명으로 운반합니다. 이후 단계에서
`h`는 그 결과를 가리킵니다. 두 증명을 모두 쓰려면 `rw p at h as hy`로
결과에 새 이름을 붙이세요. 원래 목표와 나머지 가정의 타입은 유지됩니다.
`at h`는 반대 방향 화살표 `<-`나 `rw p via z => F(z) at h`와 같은 명시적인
타입족, 단순화 규칙 목록과 함께 쓸 수 있습니다.

```jihoop check
theorem moveEvidence(A: Type, F: A -> Type, G: (z: A) -> F(z) -> Type,
    x: A, y: A, p: Path(A, x, y), d: F(x), h: G(x, d))
    -> G(y, transport(path i => F(p(i)), d)) by {
    simp [p] at h as moved
    exact moved
}
```

여기서 `G(y, d)`라고 쓰면 `d`가 속한 올이 맞지 않습니다. 전술은 쌍
`(d, h)`를 운반하고 둘째 성분을 사영합니다. 그 결과는 `d`를 옮겨 얻은
바로 그 값에 대한 증명입니다. 의존하는 항이 더 많으면 쌍을 중첩합니다.
`simp`를 한 번 호출하면 각 경로를 따라 한 번씩 묶음을 옮깁니다.

목표가 경로 자체에 의존하는 경우 `rw`와 `simp`는 경로 귀납법으로
경로를 반사성으로 줄일 수 있습니다. `path_induction`과 마찬가지로
바뀌는 끝점은 고정한 끝점과 독립인 변수여야 합니다. 이 예제에서는
`<- p`로 `y`를 `x`까지 줄이면 새 목표가 `base`의 타입과 일치합니다.

```jihoop check
theorem basedInduction(A: Type, x: A, y: A, p: Path(A, x, y),
    P: (z: A) -> Path(A, x, z) -> Type, base: P(x, refl)) -> P(y, p) by {
    simp [<- p]
}
```

[의존 경로 단순화 예제](../../examples/dependent_simplify.jhp)에서 반대
방향도 확인하세요. 실제로 쓴 경로는 `simp? [p, q] at h`로 확인할 수 있습니다.

## 등식 증명

```jihoop check
theorem chain(A: Type, f: A -> A, x: A, y: A, z: A,
    p: Path(A, x, y), q: Path(A, z, y)) -> Path(A, f(x), f(z)) by {
    calc {
        f(x) == f(y) by { congr; exact p }
        _ == f(z) by { simp only [<- q] }
    }
}
```

`calc`의 각 행은 경로를 하나 증명합니다. 왼쪽에 `_`를 쓰면 이전 행의
끝점에서 이어집니다. 증명은 `by p` 같은 항이나 `by { ... }` 블록으로
작성합니다. 방향을 뒤집으려면 `by <- p` 또는 `by <- { ... }`를 씁니다.
검사기는 모든 연결과 마지막 끝점을 검사합니다. 한 번에 최대 32단계까지
쓸 수 있습니다.

`P: Path(Type, A, B)`가 있을 때 섬유가 바뀌는 행에 `==[P]`를 씁니다.
그 앞에서는 `A` 안의 경로를, 그 뒤에서는 `B` 안의 경로를 증명합니다.

```jihoop check
theorem compareSections(A: Type, B: Type, P: Path(Type, A, B),
    x: A, a: A, b: B, y: B,
    l: Path(A, a, x), s: PathP(P, a, b), r: Path(B, b, y))
    -> PathP(P, x, y) by {
    calc {
        x == a by <- l
        _ ==[P] b by s
        _ == y by r
    }
}
```

가운데 행의 타입은 `PathP(P, a, b)`입니다. 이 행에서 증명의 방향을
뒤집으려면 `path i => P(~i)`를 따르는 증명이 필요합니다. `A`와 `B`가
같더라도 열린 차원에서 표시한 타입족이 목표와 일치해야 합니다.
표시가 없는 행은 `trans a at i0`와 `trans b at i1`처럼 현재 섬유에서
`hcomp`로 경로를 잇습니다.

여러 단면을 이으려면 섬유가 바뀌는 행마다 타입 경로를 표시하세요.
이 경로들은 같은 우주에 속하고 차례로 끝점과 시작점이 맞아야 합니다.
합성 함수의 이름은 자유롭습니다. 계산했을 때 합성한 타입 경로가 목표의
타입족과 일치해야 합니다.

```jihoop check
def concat[A: Type, B: Type, C: Type](P: Path(Type, A, B), Q: Path(Type, B, C))
    -> Path(Type, A, C) {
    path i => hcomp(Type, P(i), j => { i = i0 => A, i = i1 => Q(j) })
}

theorem follow(A: Type, B: Type, C: Type, P: Path(Type, A, B), Q: Path(Type, B, C),
    x: A, y: B, z: C, p: PathP(P, x, y), q: PathP(Q, y, z))
    -> PathP(concat(P, Q), x, z) by {
    calc {
        x ==[P] y by p
        _ ==[Q] z by q
    }
}
```

`concat`을 정의하는 `hcomp`는 타입으로 이루어진 정사각형의 윗변입니다.
증명은 `hfill`로 정사각형 전체를 채운 다음 `p(i)`를 밑변으로, `q(j)`를
오른쪽 변으로 삼아 그 안에서 `comp`를 수행합니다. 재검사에서는 모든 면을
다시 확인합니다.

세 행에 각각 표시하면 `concat(P, concat(Q, R))`를 따릅니다.
`concat(concat(P, Q), R)`를 따르려면 `==[concat(P, Q)]`를 쓰고
안쪽 `calc`에서 첫 두 단면을 이으세요. 보통의 `==` 행은 타입 경로를
추가하지 않고 현재 섬유 안에서 값만 바꿉니다. 합성에 상수 경로가
명시되어 있다면 `==[path i => A]`를 사용합니다.

`congr`는 같은 함수와 생성자의 적용, 쌍, 사영, 고정 차원에서의 경로 평가,
입력이 다른 같은 패턴 매칭을 지원합니다. 인자 순서대로 하위 목표를 만들며
앞에서 증명한 경로를 뒤따르는 인자의 타입에 반영합니다.
수치 연산에서는 피연산자 사이의 경로를 요청하며 부호 있는 입력은
`int_value`로 옮기기 전의 값을 사용합니다. 결과 타입이 고정된 유한
패턴 매칭에서는 검사할 값이 먼저 오고, 달라진 분기가 생성자 순서로
이어집니다. `Bool`에서는 `false` 분기가 `true` 분기보다 앞섭니다.

```jihoop check
theorem read(A: Type, B: A -> Type, C: Type, f: (x: A) -> B(x) -> C,
    x: A, y: A, p: Path(A, x, y), a: B(x), b: B(y),
    q: PathP(path i => B(p(i)), a, b)) -> Path(C, f(x, a), f(y, b)) by {
    congr
    exact p
    exact q
}
```

첫 증명에서 `p`를 선택하면 두 번째 목표는 `q`의 타입이 됩니다.
`x`에서 `y`로 가는 다른 경로를 선택하면 이 목표도 달라질 수 있습니다.
값과 타입이 모두 그대로인 인자는 건너뜁니다. 타입이 변하면 양 끝의 값이
같아도 그 타입족을 따르는 경로가 필요할 수 있습니다.

결과도 `PathP`일 수 있습니다. 인자가 최대 16개일 때는 결과 타입족과
목표를 맞춰 목표가 지정한 경로를 찾을 수 있습니다. 양 끝점이 같은 루프도
찾습니다. `congr`는 이 경로의 증명을 요청하고 `cubical`은 자동으로
채울 수 있습니다. 검사기는 각 경로와 조립한 선을 열린 타입족에서
검사합니다. [레코드 예제](../../examples/dependent_congruence.jhp)는
의존 필드 세 개를 사용하고 생성자의 매개변수와 인덱스가 함께 변하는
경우도 보여 줍니다.

서로 다른 함수 `f`와 `g` 사이의 경로 `h`가 있으면 `congr h`를 씁니다.
`f(x)`에서 `g(y)`로 가는 목표에서 이 전술은 `h`의 정의역을 따라
`x`에서 `y`로 가는 경로를 요청합니다. 이렇게 `funext`와 반대로
함수의 경로에서 점별 경로를 얻을 수 있습니다.

```jihoop check
theorem action(A: Type, B: Type, P: Path(Type, A, B), F: A -> Type, G: B -> Type,
    Q: PathP(path i => P(i) -> Type, F, G), f: (x: A) -> F(x), g: (y: B) -> G(y),
    h: PathP(path i => (u: P(i)) -> Q(i, u), f, g), x: A, y: B, p: PathP(P, x, y))
    -> PathP(path i => Q(i, p(i)), f(x), g(y)) by {
    congr h
    exact p
}
```

증명 항은 `path i => h(i, p(i))`입니다. 반대로 가려면 `congr h` 앞에
`symm`을 쓰세요. 같은 전술로 쌍 경로의 각 성분을 사영하거나 경로 사이의
경로를 고정된 차원에서 평가할 수 있습니다. `snd`의 경우 둘째 성분은
`fst(h(i))`를 따라갑니다. 정규화 뒤에도 양 끝점에 함수 적용, 사영 또는
경로 평가가 남아 있어야 합니다. `cubical`과 `aesop`은 양방향으로
지역 경로를 찾아 결과 타입족 전체가 맞는지 확인합니다.

인자가 여러 개이면 `congr h`는 `h`가 연결하는 두 함수부터 시작합니다.
다음 예제에서는 첫 증명 `p`가 둘째 목표
`PathP(path i => Q(i, p(i)), a, b)`를 결정합니다.

```jihoop check
theorem varyingRead(A: Type, B: Type, P: Path(Type, A, B), F: A -> Type, G: B -> Type,
    Q: PathP(path i => P(i) -> Type, F, G),
    f: (x: A) -> F(x) -> Bool, g: (y: B) -> G(y) -> Bool,
    h: PathP(path i => (u: P(i)) -> Q(i, u) -> Bool, f, g),
    x: A, y: B, p: PathP(P, x, y), a: F(x), b: G(y), q: PathP(path i => Q(i, p(i)), a, b))
    -> Path(Bool, f(x, a), g(y, b)) by {
    congr h
    exact p
    exact q
}
```

`h`가 이미 `f(x)`와 `g(y)`를 연결하면 마지막 인자의 경로만 남습니다.
뒤 인자의 경로가 앞 인자의 다른 경로를 요구할 때는 `aesop`과 `cubical`이
지역 경로를 다시 찾아볼 수 있습니다. 앞 인자의 두 끝점이 같아도 그 점에서
시작하고 끝나는 고리를 시도합니다.

`simp [lemma, <- p]`는 지정한 등식과 현재 보이는 지역 경로를 순서대로 찾아
반복해서 다시 씁니다. 방향을 직접 지정하면 지역 경로의 기본 방향보다
우선합니다. 귀납 가정처럼 인자를 받는 지역 등식도 인자를 추론해서 적용합니다.
왼쪽이 매개변수 하나인 규칙은 모든 항에 일치하므로 직접 지정해야 합니다.
반사성이나 일치하는 지역 가정으로 목표를 완성합니다.
`simp only [...]`를 쓰면 지역 규칙과 가정 검색을 생략합니다. 일차 패턴 매칭으로
끝점과 인자 타입에서 보조정리의 인자를 최대 16개까지 추론합니다. 더 복잡한
경우에는 인자를 직접 지정하세요. [재귀 예제](../../examples/equations.jhp)에서
`simp [plusZeroRight]`로 0을 두 번 더하는 식을 정리합니다. 다시 쓸 규칙이
없어지면 단순화된 목표에서 다음 전술을 계속할 수 있습니다. 호출마다 규칙은
최대 32개, 다시 쓰기는 24회까지입니다. 서로 반대인 규칙은 한도에 도달할 수 있습니다.

`simp only []`도 충전자를 이용해 고정된 타입의 빈 상자를 제거하고
운반 직후 역경로로 돌아오는 두 운반을 소거할 수 있습니다. 단순화할 때마다
재검사할 경로를 구성합니다. 임의의 타입 `A`에서
`Path(A, transport(path i => A, x), x)`를 증명할 때 `refl`이 실패해도
이 경로를 쓸 수 있습니다. 임의의 고리를 따른 운반은 `x`를 바꿀 수 있습니다.

같은 인자를 `simp?`에 주면 단순화를 실행하고 그 자리에 넣을 전술을
출력합니다. 사용한 규칙의 순서, 방향, 명시한 인자를 보존합니다. 마지막
목표를 지역 가정으로 해결했다면 가정 탐색을 유지합니다.

```jihoop check
theorem simplify(A: Type, f: A -> A, x: A, y: A, z: A,
    p: Path(A, x, y), q: Path(A, y, z)) -> Path(A, f(y), f(x)) by {
    simp only [<- p]
}
```

마지막 단계를 `simp? [<- p, q]`로 바꿔 보세요. `p`를 뒤집어 한 번만
다시 써도 끝점이 같아져서 검사기가 `try simp only [<- p]`를 출력합니다.

## 비트벡터 등식

`bv_decide`는 부호 없는 두 정수나 두 불리언 사이의 경로를 증명합니다.
주어진 등식 아래에서 가능한 모든 비트 조합을 확인합니다. 산술 조건은
`Bool` 타입의 비교식으로 쓰세요.

```jihoop check
theorem keep(x: UInt32) -> Path(UInt32, (x ^ 15) ^ 15, x) by {
    bv_decide
}

theorem growing(x: UInt8, h: Path(Bool, x < 255, true))
    -> Path(Bool, x + 1 > x, true) by {
    bv_decide only [h]
}
```

기본적으로 현재 범위에서 해당 타입의 경로를 찾습니다. `bv_decide [p, q]`로
증명을 추가하거나 `bv_decide only [p]`로 전제를 제한할 수 있습니다. 함수
호출을 명세와 연결할 때는 [프로그램 증명서](kernel.md)를 넘기세요. 나머지
중립항은 폭이 맞는 임의의 값으로 취급합니다. 추상화한 식의 반례에는
프로그램이 실제로 반환하지 않는 값이 들어갈 수 있습니다. 진단에는 각 입력에
대응하는 식이 순서대로 표시됩니다. 서로 다른 입력은 16개, 전제는 64개까지
지원합니다. 재검사할 때 전제를 확인하고 결정 다이어그램을 다시 구성합니다.

반복되는 식은 워드 계산을 공유할 수 있습니다. 아래 예제에서는 두 배로
만들 때마다 맨 위 비트가 사라지고 맨 아래에 0이 들어옵니다. 32번 반복하면
모든 비트가 0입니다. 바깥쪽 `shift16`을 `shift8`로 바꾸면 입력 `1`에서
비트가 하나 남습니다. 나눗셈은 한 분기에서 분모가 0이 아님을 확인해도
그 식을 계산하는 다른 분기에서 각각 확인해야 합니다.

```jihoop check
def shift1(x: UInt32) -> UInt32 { x + x }
def shift2(x: UInt32) -> UInt32 { shift1(shift1(x)) }
def shift4(x: UInt32) -> UInt32 { shift2(shift2(x)) }
def shift8(x: UInt32) -> UInt32 { shift4(shift4(x)) }
def shift16(x: UInt32) -> UInt32 { shift8(shift8(x)) }
theorem clear(x: UInt32) -> Path(UInt32, shift16(shift16(x)), 0) by {
    bv_decide
}
```

### 비트벡터 판정과 합동 폐쇄 결합하기

경로를 따라 전제 조건을 옮긴 뒤 비트벡터 연산을 검사하려면 `grind`를
사용하세요. 이 예제에서는 두 키가 같으므로 한 키에서 얻은 바이트의
상한으로 다른 키에서 값을 증가시켜도 0으로 돌아가지 않음을 보입니다.

```jihoop check
theorem byteIncrement(x: Int64, y: Int64, same: Path(Bool, x == y, true),
    read: Int64 -> UInt8, safe: Path(Bool, read(x) < 255, true))
    -> Path(Bool, read(y) + 1 > read(y), true) by {
    grind only [same, safe]
}
```

여기서 `omega`는 부호 있는 두 키 사이의 경로를 증명합니다. 합동
폐쇄가 그 경로에 `read`를 적용합니다. 마지막으로 `bv_decide`가
부호 없는 8비트 덧셈을 검사합니다. 신뢰 요약에는 두 규칙이 모두
기록됩니다. 반대로 부호 없는 값의 비교에서 정수 계산에 쓸 경로를
얻을 수도 있습니다. 각 판정에는 타입이 맞는 경로만 넘깁니다. 형
변환의 비트 폭을 보존하므로 폭을 줄인 뒤 값이 같아도 원래 값이
같다고 추론하지 않습니다.

`grind`는 경로만으로 증명을 시도한 뒤 부호 있는 정수, 수학적 정수,
그 비교로 이루어진 불리언 식에는 `omega`를 씁니다. 부호 없는 정수와
나머지 불리언 목표에는 `bv_decide`를 씁니다. 비트벡터 조건식에
나오는 부호 있는 정수의 비교는 불리언 입력으로 다룹니다. 바로 그
비교에 관한 가정으로 값을 정할 수 있습니다. 관련 없는 부호 있는
정수의 비교는 불리언 경로를 명시할 때만 비트벡터 판정에 넣습니다.

`grind`는 함수 인수에 나타나는 비트 연산의 항등식도 찾습니다.
예를 들어 하위 바이트를 다시 넓히는 것과 마스크로 상위 비트를
지우는 것은 결과가 같습니다.

```jihoop check
theorem lowByte(A: Type, read: UInt16 -> A, key: UInt16)
    -> Path(A, read((key as u8) as u16), read(key & 255)) by {
    grind
}
```

`&`, `|`, `^`와 부호 없는 형 변환을 포함한 인수 쌍을 최대 128개
비교합니다. 두 식을 합쳐 서로 다른 입력이 최대 4개, 노드가 최대
32개인 후보를 검사합니다. 증명에 쓰는 등식은 전체 비트 폭으로
`bv_decide`를 실행해 검사합니다. 식이 더 크거나 비트 위치 간에
영향을 주는 연산이 있다면 `bv_decide`로 인수의 등식을 따로 증명해
`grind`에 경로를 넘기세요.

## 다항식 항등식

`ring`은 [`MathInt`](kernel.md#부호-있는-정수-계약을-정리로-사용하기)에서
곱을 전개하고 동류항을 모읍니다.
[전체 예제](../../examples/polynomial.jhp)에서는 이렇게 얻은 경로로
의존 타입족의 값을 옮깁니다.

```jihoop check
theorem square(x: MathInt, y: MathInt)
    -> Path(MathInt, (x + y) * (x + y), x * x + 2 * x * y + y * y) by {
    ring
}

theorem difference(x: Int64, y: Int64)
    -> Path(Bool, (x + y) * (x - y) == x * x - y * y, true) by {
    ring
}
```

`square`의 `2`를 `3`으로 바꿔 보세요. `x * y`의 계수가 서로 달라져
증명에 실패합니다. 산술 연산은 `Int64` 피연산자를 `MathInt`로 변환합니다.
`MathInt` 경로의 한쪽 끝점에 워드 변수만 쓸 때는 `int_value(x)`로 변환하세요.
불리언 경로에서는 `==`가 참이거나 `!=`가 거짓임을 양방향으로 증명할 수 있습니다.

검사기는 `+`, `-`, `*`를 전개합니다. `f(x)` 같은 나머지 정수 식은
변수로 취급하고 정의적 동등성으로 같은 변수인지 판단합니다. 지역 등식은
사용하지 않습니다. 가정이 필요하면 먼저 `rw`로 다시 쓰세요. 재검사 단계에서
목표의 양변을 다시 다항식으로 전개합니다. 이 규칙을 사용하면 다항식 정규화기도
신뢰하는 산술 검사기의 일부가 됩니다. `refl`은 여전히 두 끝점이 계산으로
일치해야 합니다.

한 번 정규화할 때 변수는 최대 64개, 각 지수는 최대 65,535까지 허용합니다.
한 합에는 단항식이 최대 1,024개 들어가고 단항식의 곱셈은 16,384회까지
가능합니다. 계수의 정밀도 한도는 다른 `MathInt` 식과 같으며 커널 작업량
한도도 적용됩니다.

## 라이브러리로 환 등식 증명하기

추상적인 환 `C`에서 경로를 증명하려면 `ringSolver`라는 이름의
모듈을 가져온 뒤 `by { ring C }`를 씁니다. 다른 모듈을 선택하려면
`ring C via S`를 쓰세요. `S` 자리에 `algebra.solver` 같은 경로도
가능합니다. [독립 실행 예제](../../examples/ring_solver.jhp)는
덧셈의 교환법칙만 가정하므로 합의 두 항을 교환하고 곱은 그대로
둡니다. `jihoop check --deny-trust ring examples/ring_solver.jhp`로
내장 정수 규칙 없이 검사할 수 있습니다.

[libmath](https://github.com/jihoop-lang/libmath)를 쓴다면
`import "@libmath/algebra/ringsolver.jhp" { ringSolver }`로 가져오세요.
`C: CommRing(A)`가 주어지면 이 모듈로 `A`의 다항식 항등식을 증명할
수 있습니다. `p`가 `a`에서 `b`로 가는 경로라면 두 제곱의 차는
$(a+b)(a-b)$로 인수분해됩니다. 따라서 두 제곱이 같다는 목표에
`ring C using [(plus(fst(C), a, b), p)]`를 쓸 수 있습니다.
`ring C via S using [p, (k, q)]`에서 두 경로의 계수는 각각 1과
`k`입니다. 각 경로의 양 끝점의 차에 계수를 곱해 더한 값이 목표의
왼쪽 끝점에서 오른쪽 끝점을 뺀 값이 되도록 경로의 방향과 계수를
지정하세요.

### 증명 모듈 제공하기

컴파일러는 선택한 모듈에서 다음 공개 순수 선언을 찾습니다.
구현자는 인덱스와 식, 환경의 타입을 정하고 각 증서가 보장하는
내용을 명시합니다.

| 선언 | 용도 |
| --- | --- |
| `zero(C)`, `one(C)`, `neg(C)`, `add(C)`, `mul(C)` | 목표의 바탕 타입 위에 정의된 상수 둘, 단항 연산 하나, 이항 연산 둘 |
| `first`, `next(i)`, `atom(i)` | 남은 식에 첫 인덱스부터 번호를 매겨 구문 트리에서 참조 |
| `zeroTerm`, `oneTerm`, `negTerm(x)`, `addTerm(x,y)`, `mulTerm(x,y)` | 인식한 다섯 연산에 대응하는 식 구성 |
| `empty(C)`, `push(C,x,v)` | 첫 변수가 맨 앞에 오도록 환경 구성 |
| `prove(C,v,e,f,refl)` | 두 식에 대한 증서를 검사해 바탕 타입의 경로 반환 |
| `weight(k,l,r)`, `join(s,t)` | `using`에서 가정의 식에 계수를 붙이고 오른쪽부터 결합 |
| `proveUsing(C,v,e,f,s,h,refl)` | 결합식 `s`와 증거 `h`를 검사하며 `h`는 경로 하나 또는 오른쪽으로 중첩된 경로 쌍 |

목표와 모든 가정은 하나의 고정된 타입 안에 있는 경로여야 합니다.
새 변수에 연산을 적용해 얻은 꼴로 식을 인식합니다. 연산이 사영으로
계산되면 선택한 인수만 남을 수 있습니다. 양쪽 끝점과 계수, 가정에서
정의상 같은 식은 인덱스를 공유합니다. 식을 구문 트리로 옮길 때
서로 다른 원자식은 64개, 깊이는 96, 노드는 4,096개까지 허용합니다.
깊이 중첩된 증서는 그보다 먼저 커널의 항 깊이 한도에 이를 수 있습니다.

재검사에서는 선택한 증명을 보통 방식으로 적용한 항이 원래 목표와
일치하는지 확인합니다. 식을 잘못 인식하거나 모듈이 끝점이 다른
경로를 반환하면 이 검사를 통과하지 못합니다. 완성된 증명은 사용한
항의 신뢰 의존성을 이어받습니다.

## 정수 부등식

`linarith`는 현재 문맥의 정수 비교식과 등식을 조합합니다. 부정, 논리곱,
논리합, `if`로 여러 비교식을 묶었다면 `omega`를 사용하세요. 두 전술 모두
`Path(Int64, x, y)`, `Path(MathInt, x, y)`와 비교식이 참이나 거짓이라는
명제를 다룹니다. `omega`는 두 비교식의 결과가 일치한다는 것도 증명합니다.

산술식 안에서 정수 비교로 값을 고를 수도 있습니다. `omega`는 두 경우를
모두 확인하며 선택한 값에 적용한 `+`, `-`, `*`까지 계산합니다. 아래 예제는
부호를 정하면 일차 부등식이 됩니다. 각 경우에 곱의 범위까지 알아야 한다면
`nlinarith`를 쓰세요.

```jihoop check
def abs(x: MathInt) -> MathInt = if x < 0 { 0 - x } else { x }
theorem triangle(x: MathInt, y: MathInt) -> abs(x + y) <= abs(x) + abs(y) by omega
```

`omega`와 `nlinarith`는 조건식의 분기 안에서 그 조건이 다시 나올 때
이미 아는 참·거짓을 이용합니다. 아래 정의는 호출할 때마다 같은 인자를
두 번 쓰지만 증명에서는 `x < y`를 한 번만 사용합니다.

```jihoop check
def twice(b: Bool) -> Bool { b && b }
theorem nextBelow(x: MathInt, y: MathInt, h: Path(Bool, twice(twice(x < y)), true))
    -> Path(Bool, x + 1 <= y, true) by {
    omega only [h]
}
```

```jihoop check
theorem transitive(x: MathInt, y: MathInt, z: MathInt,
    lo: Path(Bool, x < y, true), hi: Path(Bool, y <= z, true))
    -> Path(Bool, x + 1 <= z, true) by {
    linarith
}

theorem split(x: MathInt, y: MathInt, h: Path(Bool, x < 0 || y < 0, true),
    lower: Path(Bool, x >= 0, true)) -> Path(Bool, y <= -1, true) by {
    omega only [h, lower]
}
```

목록에서 `lower`를 지워 보세요. 첫 번째 조건 `x < 0`이 참이면
`y`에는 아무 값이나 올 수 있어서 증명에 실패합니다. 전술 이름만 쓰면
현재 보이는 산술 가정 중 전술이 처리할 수 있는 가정을 모두 사용합니다.
`linarith [p, q(x)]`로 증명 식을 더하거나 `linarith only [p]`로
`p`만 선택할 수 있습니다. `omega`도 같은 문법을 지원합니다.
[인증서 예제](../../examples/arithmetic.jhp)에서는 사전 조건을 증명하고
`linarith [certificate(next)(n, safe)]`로 반환값의 상한을 구합니다.

검사기는 반례가 있을 수 있는 분기마다 연립 부등식을 만듭니다.
포함 사상을 거친 워드에는 부호 있는 정수 범위를 적용하고, 연산은 수학적
정수에서 수행합니다. 따라서 `x`가 `Int64`여도 `x + 1`은 부호 있는 워드의
최댓값을 넘을 수 있습니다. 동류항을 모은 뒤 서로 다른 단항식은 독립된
정수로 간주합니다. 이 탐색으로는 `x * x >= 0` 같은 비선형 성질을
증명하지 못할 수 있습니다.

목표가 논리곱이면 `omega`는 각 항을 따로 검사할 수 있습니다. 먼저 조건 없이
쓸 수 있는 사실을 사용하고, 현재 목표의 변수가 나타나는 논리합부터 나눕니다.
다음 예에서 `x`의 상한은 첫 논리합을, `y`의 상한은 둘째 논리합을 사용합니다.

```jihoop check
theorem bits(x: MathInt, y: MathInt,
    h: Path(Bool, (x == 0 || x == 1) && (y == 0 || y == 1), true))
    -> Path(Bool, x <= 1 && y <= 1, true) by {
    omega
}
```

재검사기는 전제를 복원하고 나눈 경우의 양쪽 분기를 모두 검사합니다.
현재 사실만으로 이미 모순이 증명되면 그 분기는 더 나누지 않아도 됩니다.
각 잎에서는 양의 가중치를 곱한 부등식의 합과 정수 내림 단계를 사용합니다.
[묶음 예제](symbolic.md#주문-수량에-딱-맞는-묶음-찾기)에서 서로 다른 두 상한이
하나의 하한과 모순을 일으키는 과정과 내림으로 좁힌 범위를 다음 단계에
활용하는 방법을 볼 수 있습니다.
재검사기는 정확한 정수 상수로 계산해 모든 변수 계수가 소거되고 음의 상수만
남는지 확인합니다. 산술 규칙, 비교식 변환, 재검사기는 신뢰 대상입니다.
탐색은 불완전하므로 증명 실패만으로 반례가 존재한다고 볼 수 없습니다.

최대 64개 전제, 상수가 아닌 단항식 32개, 256개 경우와 증명 노드 8,192개를
지원합니다. [선형 탐색](symbolic.md)의 계수, 상수, 작업량 한도도 적용됩니다.

## 제곱과 곱의 부등식

`nlinarith`는 `omega`가 만든 각 분기에 몇 가지 부등식을 추가합니다.
`boundSquare`에서 `x`와 `7 - x`는 모두 0 이상입니다. 두 식의 곱을 전개하면
`7 * x - x * x >= 0`입니다. `cross`에서는 `x - y`의 제곱이 0 이상이라는
사실을 사용합니다.

```jihoop check
theorem boundSquare(x: MathInt, h: Path(Bool, 0 <= x && x <= 7, true))
    -> Path(Bool, x * x <= 7 * x, true) by {
    nlinarith only [h]
}

theorem cross(x: MathInt, y: MathInt) -> Path(Bool, 2 * x * y <= x * x + y * y, true) by {
    nlinarith
}
```

재검사기는 원래 식에서 이 부등식들을 복원합니다. 모든 지수가 짝수인
단항식과 비교식 양변에 직접 쓴 제곱을 최대 16개까지 인식합니다.
`x * y`가 나타나면 `x + y`와 `x - y`의 제곱도 고려합니다.
0 이상인 선형식 최대 12개에서 두 식을 골라 곱하는 단계를 한 번 수행합니다.
각 인수는 상수항을 포함해 최대 8개 항으로 이루어지며, 계수 절댓값의
합은 8,192 이하여야 합니다. 곱을 전개한 결과에서 상수가 아닌 단항식
모두가 기존 부등식에 나타나는 경우에만 그 곱을 사용합니다.
일반적인 비선형 정수 산술을 모두 판정하지는 않습니다.

## 증명 검사

컴파일러는 목표를 이용해 증명 식을 만듭니다. `cases`와 `decide`의 각
분기에는 자체 식이 생깁니다. 가장 바깥 `by` 블록이 끝나면 [큐비컬 검사기](cubical.md)가
원래 문맥에서 중첩 증명까지 포함한 전체 식을 다시 검사합니다. 암묵적 인자를
복원하고 의존 피연산자를 순서대로 검사합니다. 이 단계에서 미해결 목표나
전술 스크립트가 남아 있으면 실패합니다. 사용하지 않는 선언에 불필요한
단계가 들어가도 오류입니다.

이후 선언과 런타임 코드 생성에는 두 번째 검사를 마친 결과만 사용합니다.
[신호등 프로그램](../../examples/tactics.jhp)처럼 유한한 `def`에서 이
결과로 계산할 수 있습니다. [작업량 보고서](compiler.md#큐비컬-작업량-한도)에
완료한 재검사 횟수가 표시됩니다.
