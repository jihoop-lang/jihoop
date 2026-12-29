# 함자 법칙

센서 측정값을 리스트에 모았는데 중간중간 값이 빠졌다고 합시다.
측정한 비트를 각각 두 번씩 뒤집으면 빈자리까지 원래대로 남아 있어야
합니다. **모든 리스트**에서 이 성질이 성립하는지 증명해 봅시다.

```jihoop check
import std.verified.functor { Mapping }
import std.verified.functor_models { List, Maybe, Sequence, optional }

module Batch = Mapping(fn A => List(Maybe(A)), Sequence.compose(Maybe, optional))

def flip(x: Bool) -> Bool { !x }
theorem twice(x: Bool) -> Path(Bool, flip(flip(x)), x) by decide

theorem unchanged(xs: List(Maybe(Bool)))
    -> Path(List(Maybe(Bool)), Batch.map(flip, Batch.map(flip, xs)), xs) {
    Batch.roundTrip(flip, flip, twice, xs)
}
```

`twice`는 불리언 입력 두 가지를 검사합니다. `unchanged`는 길이에
관계없이 모든 리스트에 적용되는 `map`의 성질을 이용합니다.
`Sequence.compose`가 리스트와 값의 유무에 대한 증명을 합쳐 주므로
중첩된 타입을 위해 귀납법을 다시 쓸 필요가 없습니다.

## 함자가 보장하는 것

타입 생성자 `F`가 있을 때 `map`은 함수 `f: A -> B`를 받아
`F(A)`를 `F(B)`로 변환합니다. [함자](../../lib/std/verified/functor.jhp)는
이 연산과 두 가지 법칙의 증명을 함께 담습니다.

| 법칙 | 모든 `xs`에 대해 증명할 내용 |
| --- | --- |
| 항등 법칙 `Identity` | `map(fn x => x, xs)`는 `xs`와 같습니다. |
| 합성 법칙 `Composition` | `map(g, map(f, xs))`는 `map(fn x => g(f(x)), xs)`와 같습니다. |

`checked(F, map, unit, fusion)`은 두 증명이 인자로 받은 `map`에
대해 성립하는지 검사합니다. 타입이 같은 다른 함수로 바꾸면 그 함수에
대한 증명이 필요합니다. [모델](../../lib/std/verified/functor_models.jhp)에서는
`Maybe`의 두 법칙을 경우 분석으로, `List`의 두 법칙을 귀납법으로
증명합니다. 둘 다 순수한 [고차 귀납 타입](hit.md)입니다. 런타임의
`std.option`과 힙에 할당하는 리스트에는 별도의 구현이 있습니다.

일반 정리 `mapRoundTrip`은 먼저 합성 법칙을 써서 두 번의 변환을
한 번으로 합칩니다. 원소 `x`마다 `g(f(x))`에서 `x`로 가는 경로가 있으면
합성한 함수를 항등 함수로 바꿀 수 있습니다. 마지막으로 항등 법칙을
적용하면 원래 값이 나옵니다. 역함수 법칙은 이 한 방향만 필요합니다.

## 직접 만든 map 검사하기

아래의 `Reader`는 불리언 입력마다 값을 하나씩 돌려줍니다. `map`은
그 결과에 `f`를 적용합니다. 이 예제는 별도 파일에 저장하세요.

```jihoop check
import std.verified.functor { Identity, Composition, Mapping, checked }

def Reader(A: Type) -> Type { Bool -> A }

def post(A: Type, B: Type, f: A -> B, r: Reader(A)) -> Reader(B) {
    fn b => f(r(b))
}

theorem unit: Identity(Reader, post) by {
    intro A r
    funext b
    refl
}

theorem fusion: Composition(Reader, post) by {
    intro A B C f g r
    refl
}

module Read = Mapping(Reader, checked(Reader, post, unit, fusion))

theorem observe(r: Reader(Bool), b: Bool)
    -> Path(Bool, Read.map(fn x => x, r, b), r(b)) {
    path i => Read.identity(r, i, b)
}
```

`post` 안의 `r(b)`를 `r(false)`로 바꿔 보세요. 입력이 `true`일 때의
결과가 사라질 수 있으므로 항등 법칙의 증명이 실패합니다.

각 [모듈 인스턴스](modules.md#매개변수화된-모듈)에서는 `identity`,
`composition`, `congruent`, `roundTrip`을 쓸 수 있습니다.
`lift(e)`는 `Equiv(A, B)`의 두 역함수와 그 증명을 각각 옮겨
`Equiv(F(A), F(B))`를 만듭니다. `transportMap`은 이 동치로 만든
`Glue` 경로를 따라 값을 옮기는 결과가 순방향 함수를 `map`으로 적용한
결과와 같음을 보여 줍니다. 어느 [우주 수준](cubical.md#우주-매개변수)을
고르든 이 증명들을 사용할 수 있습니다.

## 유한한 입력과 출력으로 실행하기

입력과 출력이 유한한 순수 계산을 런타임 함수의 명세로 쓸 수 있습니다.

```jihoop run
import std.verified.functor_models { Optional, none, some }

def flipped(bit: Bool) -> Bool {
    match Optional.map(fn b => !b, some(Bool, bit)) {
        none => false
        some(value) => value
    }
}

verified fn fast(bit: bool) -> bool implements flipped { !bit }
println(flipped(false), fast(false))
```

`some(Bool, bit)`에서 `b`의 타입을 알 수 있습니다. 이어서 검사기가
`fn b => !b`의 [결과 타입을 추론](cubical.md#항-작성하기)하므로
`[Bool, Bool]`을 생략해도 됩니다. 실행하면 `true true`가 나옵니다.
`fast`의 본문을 `{ bit }`로 바꾸면 컴파일러가 `fast(false)`를
반례로 알려 줍니다.

## 증명 재검사하기

저장소에서 [전체 예제](../../examples/functor_laws.jhp)를 실행하고
증명과 기대하는 명제를 따로 내보내세요.

```sh
out/jihoop run examples/functor_laws.jhp
out/jihoop run examples/functor_laws.jhp -- on
out/jihoop build jproof --offline
out/jihoop check --cubical-proof out/maps.jcube examples/functor_laws.jhp
out/jihoop check --cubical-goals out/maps.jgoals examples/functor_laws.jhp
out/jproof out/maps.jcube out/maps.jgoals
```

처음에는 `Low Low`, 다음에는 `High High`가 나옵니다.
[독립 검사기](kernel.md#독립적인-큐비컬-증명-재검사)는 큐비컬 정리
일곱 개를 다시 검사합니다. 컴파일러는 `verified fn direct`가 `first`와
같은지 별도로 검사합니다. 두 내보내기 명령에서 소스 파일을
`lib/std/verified/functor.jhp`로 바꾸면 일반 정리를,
`lib/std/verified/functor_models.jhp`로 바꾸면 두 인스턴스의 법칙
네 개를 다시 검사할 수 있습니다.
