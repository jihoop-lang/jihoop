# 큐비컬 프로그램과 증명

스위치를 두 번 누르면 처음 상태로 돌아온다는 걸 증명해 봅시다.
아래 코드를 `switch.jhp`로 저장하고 `jihoop check switch.jhp`를 실행하세요.

```jihoop check
def flip(b) = !b

theorem twice(b) -> flip(flip(b)) == b by decide
theorem off: flip(true) == false by refl
```

`decide`는 처음에 스위치가 켜진 경우와 꺼진 경우를 모두 검사합니다.
`off`는 양쪽을 바로 계산해 같은지 확인할 수 있어서 `refl`로 증명합니다.
`flip(flip(b))`를 `flip(b)`로 바꿔 보세요. 어느 입력에서 `twice`가 깨지나요?
두 번 뒤집게 복원하고 `decide` 대신 `?`를 쓰면 증명할 목표와 다음 단계에
대한 힌트가 보입니다. 목표를 해결하는 [전술](tactics.md)로 `?`를 바꿔야
증명이 완성됩니다.

양쪽 타입이 같으면 정리의 `left == right`는 `Path(left, right)`와 같은 뜻입니다.
검사기가 양쪽의 공통 타입을 추론합니다. `twice`의 결론을 풀어 쓰면
`Path(Bool, flip(flip(b)), b)`입니다. 양쪽 모두 타입을 알려 줘야 할 때는
`Path(A, left, right)`를, 경로를 따라 타입이 바뀔 때는 `PathP`를 씁니다.

## 조건을 그대로 증명하기

어떤 정수에 1을 더하면 더 큰 정수가 됩니다. `grows`의 결론을
수식처럼 `x < x + 1`이라고 써 보세요. `MathInt`는 크기에 제한이 없는
정수입니다. `omega`는 아래와 같은 정수의 대소 관계를 검사합니다.

```jihoop check
def isOn(b: Bool) = b == true
theorem reads(b: Bool) -> isOn(b) == b by decide
theorem either(b: Bool) -> b || !b by decide
theorem grows(x: MathInt) -> x < x + 1 by omega
theorem bounded(x: MathInt, h: 0 <= x < 10) -> 1 <= x + 1 <= 10 by omega
theorem step(x: MathInt, y: MathInt, h: x < y) -> x + 1 <= y by omega
theorem copy(A: Type, x: A, y: A, h: x == y) -> x == y by assumption
```

`bounded`의 `0 <= x < 10`은 `0 <= x && x < 10`과 같은 뜻입니다.
가정과 결론에 모두 이렇게 범위를 쓸 수 있어요.

`step`은 `x < y`를 가정하고 `x + 1 <= y`를 증명합니다. 가정의 이름은
`h`입니다. `<=`를 `<`로 바꾸면 어떻게 될까요? `x = 3`이고 `y = 4`일
때 두 끝값이 같아지므로 더 이상 증명할 수 없어요.

- `theorem`의 가정과 결론에서 가장 바깥쪽의 `x == y`는 `Path(x, y)`입니다.
  `copy`에서는 가정 `h`가 곧 증명입니다.
- 다른 불리언 조건 `p`는 `Path(Bool, p, true)`로 읽습니다. 따라서 `b: Bool`은
  불리언 값 하나를, `h: b`는 그 값이 참이라는 증명을 받습니다. 화살표
  `->` 양쪽에도 이 규칙을 적용합니다.
- 값 안의 `==`는 불리언을 계산합니다. `def`, `opaque`, 명시적인 `Path`의
  인자에서는 원래 의미를 유지합니다. 비교 결과를 끝점으로 쓰려면
  `(x < x + 1) == true`처럼 묶으세요. `x < x + 1 == true`는 모호합니다.

## 계산할 수 있는 경로

jihoop은 실험적인 소규모 의존 타입 이론에서 항을 검사합니다. 타입 사이의 경로에는
계산이 담길 수 있습니다. 불 값의 부정으로 만든 경로는 양 끝의 타입이 모두
`Bool`이지만 이 경로를 따라 `true`를 운반하면 `false`가 됩니다. 원 위에서 이
계산을 쓰는 방법은 [고차 귀납 타입](hit.md)을, 인덱스에 의존하는 결과 타입은
[인덱스가 있는 타입족](families.md)을 참고하세요.

다음을 `flip.jhp`로 저장하고 `jihoop check flip.jhp`를 실행하세요. 검사에 성공하면
종료 상태는 0입니다. 큐비컬 선언이 있는 파일에는 `main`이 없어도 됩니다.

```jihoop check
def neg(x: Bool) -> Bool { !x }

theorem twice(x: Bool) -> Path(Bool, neg(neg(x)), x) {
    if x { refl } else { refl }
}

def flip : Equiv(Bool, Bool) { (neg, ((neg, twice), (neg, twice))) }
def line : Path(Type, Bool, Bool) { path i => Glue(i, Bool, Bool, flip) }
def toggle(x: Bool) -> Bool { transport(line, x) }

theorem computes : Path(Bool, toggle(true), false) { refl }
theorem returns(x: Bool) -> Path(Bool, toggle(toggle(x)), x) by { cases x; refl }
```

`computes`에서 `false`를 `true`로 바꿔 보세요. `refl`을 검사하기 전에 두 끝점을
계산하므로 컴파일러가 `false != true`를 보고합니다. `neg`를 상수 함수로 바꿔도
실패하는데 이번에는 `twice`의 증명에서 실패합니다. 컴파일러는 쓰이지 않는 선언도
포함해 모든 논리 선언을 검사합니다.

`returns`는 `toggle`을 두 번 적용한 결과를 검사합니다. 경로 자체에 대한
증명은 [libmath의 유니밸런스 증명](https://jihoop-lang.github.io/libmath/docs/ko/univalence/)에서 볼 수 있습니다.

## 동치에서 실행 파일까지

동치 $e : A \simeq B$에 유니밸런스를 적용하면 타입 사이의 경로를 얻습니다. 이
경로를 따른 운반은 순방향 사상을 계산합니다. 여기서는 이 사상을 $e_1$로 씁니다.

$$
\operatorname{ua}(e):A=_{\mathcal U} B,\qquad
\operatorname{transport}(\operatorname{ua}(e),x)=e_1(x).
$$

`A`와 `B`의 동치에는 `A`에서 `B`로 가는 함수 `f`, `g(f(x)) = x`라는 증명을 갖춘
왼쪽 역함수, `f(h(y)) = y`라는 증명을 갖춘 오른쪽 역함수가 있습니다. 두 역함수는
달라도 됩니다. 위 예제는 양쪽에 같은 함수를 씁니다.
컴파일러는 명시한 타입의 변수에 대해 증명을 검사합니다. 두 타입의 생성자 수가
같다는 이유만으로 동치를 추론하지 않습니다.

`Glue`를 사용해 동치를 경로로 만드는 함수를 직접 정의할 수 있습니다.

```text
def ua.{u}[A: Type.{u}, B: Type.{u}](e: Equiv(A, B)) -> Path(Type.{u}, A, B) {
    path i => Glue(i, A, B, e)
}
```

`i0`에서의 타입은 `A`, `i1`에서의 타입은 `B`이고 중간의 타입은 `e`를 기억합니다.
이 선을 따라 운반할 때는 먼저 입력에 `fst(e)`를 적용한 뒤 목표 타입 안에서
운반합니다. 고정된 유한 타입에서는 마지막 운반이 항등함수로 줄어듭니다. 역방향으로 운반할 때는 `path i => ua(e)(~i)`를 씁니다.

[스위치 예제](../../examples/univalence.jhp)는 `Bool`과 `type Switch = On | Off`를
사용합니다. 불 값은 1바이트, 스위치는 8바이트를 차지합니다. 태그의 순서도
반대입니다. 운반은 검사한 사상으로 값을 변환합니다. 따라서 타입 사이에 경로가
있다는 사실만으로 포인터 캐스팅이 가능하거나 크기가 같다고 결론 내릴 수 없습니다.

```sh
out/jihoop run examples/univalence.jhp
out/jihoop run -O3 examples/univalence.jhp -- on
out/jihoop emit-core examples/univalence.jhp
```

첫 실행은 `Off`와 `false`를, 두 번째는 `On`과 `true`를 출력합니다. 마지막 명령은
`toSwitch`와 `toBool`의 분기를 보여 줍니다. 생성된 프로그램에는 경로 인터프리터가
필요하지 않습니다.

## 항 작성하기

| 형식 | 의미 |
| --- | --- |
| `Type`, `Type1`, `Type2` | 술어적 우주입니다. `Type`은 `Type0`이며 `Type1`에 속합니다. 수준은 정확히 일치해야 합니다. |
| `Bool`, `bool` | 일반 함수와 공유하는 불 타입입니다. |
| `i64`, `Int64` | 부호 있는 64비트 정수입니다. 증명에서 두 정수의 합은 `MathInt`로 계산합니다. |
| `u8`, `u16`, `u32`, `u64` | `UInt8`부터 `UInt64`까지의 부호 없는 정수입니다. 각 연산 결과가 해당 비트 폭에 맞게 순환합니다. |
| `(x: A) -> B`, `A -> B` | 의존 함수와 의존하지 않는 경우의 축약형입니다. 화살표는 오른쪽부터 묶습니다. |
| `fn x => t`, `fn (x: A) => t` | 기대 함수 타입으로 검사하는 람다와 정의역을 명시한 람다입니다. |
| `Sigma(x: A, B)` | 의존 쌍입니다. `(x, y)`를 쌍 타입으로 검사하며 `fst(p)`와 `snd(p)`로 사영합니다. |
| `[3]i64`, `[1, 2, 3]`, `a[2]`, `a[i]` | [부호 있는 정수의 고정 배열](kernel.md#배열과-슬라이스-증명서)을 리터럴이나 `i: Fin(3)`으로 읽습니다. |
| `x == y`, `Path(x, y)` | 정리의 가정과 결론에서는 등식으로 줄여 쓸 수 있습니다. `Path(x, y)`는 다른 선언에서도 쓸 수 있습니다. |
| `Path(A, x, y)` | 한 타입 안의 경로입니다. `refl`은 끝점이 정의상 같은지 검사합니다. `refl(x)`는 상수 경로를 추론합니다. |
| `PathP(p, x, y)` | 타입 경로 `p` 위의 의존 경로입니다. 끝점은 `p(i0)`과 `p(i1)`에 있습니다. |
| `path i => t`, `p(i)` | 차원을 추상화하거나 경로를 차원에 적용합니다. 검사기는 추상화의 양 끝을 평가합니다. |
| `Equiv(A, B)` | 사상과 위에서 설명한 두 역함수의 증거로 이루어진 의존 쌍입니다. |
| `transport(p, x)` | 타입 경로의 첫 끝점에서 두 번째 끝점으로 `x`를 옮깁니다. |
| [`by { ... }`](tactics.md) | 검사기가 기대 타입을 아는 곳에서 증명 전술로 항을 만듭니다. |

`def flip(on) = !on`에서 `!`를 보고 입력과 결과가 모두 불리언임을
알 수 있습니다. `theorem twice(on)`에서도 `flip`을 호출하므로 `on`의 타입이
정해집니다. [스위치 예제](../../examples/learn/switch.jhp)는 프로그램과
증명 양쪽에서 같은 `flip`을 씁니다. `def start = true`처럼 외부 입력이 없는
유한 값도 양쪽에서 이름으로 바로 쓸 수 있고, 유한 함수는 타입이 정해진
콜백으로도 넘길 수 있습니다.

일반적인 `def`와 `theorem`에서는 용도가 분명한 입력의 타입을 생략할 수
있습니다. 불리언 연산, `if` 조건, 유한 타입의 `match`, 생성자와의 비교나
직접 호출에서 타입을 알아냅니다. [배열 뒤집기](../../examples/learn/reverse.jhp)에서는
`flip(a)`를 보고 `a`의 타입이 `[3]i64`임을 알아냅니다. 정리에서는 명제만
보고 입력 타입을 정합니다. 어떤 전술을 쓰더라도 증명할 내용은 같습니다.

`def keep(x: bool) = x`처럼 값을 그대로 돌려줄 때나 비트 폭을 정할 수 없는
산술식에서는 입력 타입을 적으세요. 의존 타입과 다형성을 쓰거나 `opaque`로
선언할 때도 직접 적으세요. 본문만으로 결과 타입을 정할 수 없을 때는 `def id: Bool -> Bool = fn b => b`처럼 씁니다. `theorem`과 `opaque`에는
항상 검사할 명제를 명시하세요. 정의는 순서와 관계없이 쓸 수 있지만 순환하면
거부됩니다. 결과 타입이 있으면 본문을 [전술 블록](tactics.md)이나
중괄호로 감싼 식 하나로 씁니다. 식 앞에 불변 `let` 바인딩을 넣을 수 있고 지역
바인딩의 타입 표기는 선택 사항입니다. 불 값의 `if`와 모든 경우를 다루는 `match`로
유한 타입을 제거합니다. 변수를 매칭할 때는 그 변수에 의존하는 다른 인자를
도입하기 전에 검사기가 결과 타입족을 추론할 수 있습니다.

계산한 값을 매칭할 때는 `return` 절에 결과 타입족을 적습니다. 아래에서
새 변수 `b`의 타입은 `Bool`입니다. 두 분기에는 각각 `F(true)`와
`F(false)`의 값이 필요하며 전체 식의 타입은 `F(!x)`입니다.

```jihoop check
theorem select(F: Bool -> Type, f: F(false), t: F(true), x: Bool)
    -> F(!x) {
    match !x return { Bool(b) => F(b) } { true => t, false => f }
}
```

전술 블록의 `cases`에도 같은 문법을 씁니다. `type Switch = Off | On`처럼
유한 합 타입을 선언했다면 `return { Switch(s) => F(s) }`라고 적습니다.
타입족에 도입한 `s`에만 각 생성자를 대입하므로 바깥 변수와 그 타입은
두 분기에서 그대로 유지됩니다.

[`hit` 선언](hit.md)은 [가지 함수](w-types.md)와 [중첩 필드](nested.md)에 대한 귀납법과
[귀납적 귀납 타입족](inductive.md)에 대한 동시 귀납법을 지원합니다.

경로의 에타 규칙은 `i`가 `p`에 나타나지 않을 때 `path i => p(i)`를 `p`와
동일시합니다. 고차 경로 안에서도 적용되므로 `path i => path j => s(i, j)`는
반사성으로 `s`와 일치합니다. 축 순서에는 의미가 있습니다.

대괄호 안의 매개변수마다 그 값이 타입에 드러나는 인자를 찾습니다. 기대 타입
없이도 타입을 알 수 있는 인자부터 차례로 살핍니다. 이렇게 하면 뒤의 인자로
앞의 람다, 쌍, `refl`을 검사할 수 있습니다. 예를 들어 `run(fn x => x, Type)`에서는
`Type`으로 `A = Type1`과 `u = 2`를 알아냅니다.

```jihoop check
def run.{u}[A: Type.{u}](f: A -> A, x: A) -> A { f(x) }

theorem later : Path(Type1, run(fn x => x, Type), Type) { refl }
```

함수 타입이 `A -> B`일 때 `A`를 알고 있으면 람다 본문에서 `B`도
추론할 수 있습니다. 아래에서는 `true`로부터 `A = Bool`을 알아내므로
`b`의 타입을 정하고 두 분기에서 `B = UInt8`을 추론합니다. 두 번째
호출에서는 결과 타입이 속한 우주 수준도 달라집니다.

```jihoop check
def runWith.{u,v}[A: Type.{u}, B: Type.{v}](f: A -> B, x: A) -> B { f(x) }

theorem byte : Path(UInt8, runWith(fn b => if b { 1u8 } else { 0u8 }, true), 1u8) { refl }
theorem larger : Path(Type1, runWith(fn _ => Type, false), Type) { refl }
```

모듈 인자에도 같은 방식이 적용됩니다. 검사기는 앞서 추론한 매개변수와
명시한 타입 인자를 사용합니다. 람다의 입력 타입을 먼저 알아야 하고
추론한 `B`는 람다 안의 지역 변수에 의존할 수 없습니다. 본문을 검사할
때 목표가 필요하면 `runWith[Bool, Path(Bool, true, true)](fn _ => refl, false)`처럼
대괄호 안에 타입을 명시하세요.

접미사가 없는 숫자는 다른 인자에서 알아낸 타입으로 검사할 수 있습니다.
숫자 자체에서 타입을 정해야 할 때는 보통의 리터럴 기본값을 씁니다.
예를 들어 `def second[A: Type, B: Type](x: A, y: B) -> B { y }`를
`second(true, false)`로 호출하면 첫 인자에서 `A`, 둘째 인자에서 `B`를 추론합니다.
두 인자를 한 인자 목록에 적어야 합니다. 인덱스가 있는 타입족과 경로의 양 끝점에도
이 방법을 쓸 수 있습니다. `[T: Type]` 매개변수가 있고
`F: Bool -> Type`일 때 `x: F(b)`에서 `T = F(b)`를 추론할 수 있습니다.
`d: Sigma(A: Type, A)`라면 `snd(d)`에서 `fst(d)`를 추론할 수 있습니다. 추론한
타입은 요청한 우주에 속해야 하며 대입한 뒤의 인자 타입 전체가 맞아야 합니다.
추론할 수 없으면 `ua[Bool, Bool](flip)`처럼 인자를 명시하세요. 수준과 대괄호
매개변수가 정해지면 호출은 커리되므로 `f(a, b)`와 `f(a)(b)`가 일치합니다.

비교식, 사영, 함수 적용, 경로 안에 나타나는 값도 추론할 수 있습니다. 아래에서
검사기는 `i`의 상한에서 `n`을, 결론에서 `a`를 찾습니다. 지역 인덱스 `i`의
범위는 증명 안으로 제한됩니다.

```jihoop check
def Nonnegative(n: Int64, a: Int64 -> Int64) -> Type {
    (i: Int64) -> Path(Bool, 0 <= i && i < n, true) -> Path(Bool, a(i) >= 0, true)
}

def lookup[n: Int64, a: Int64 -> Int64](h: Nonnegative(n, a)) -> Int64 -> Int64 { a }

theorem inferred(n: Int64, a: Int64 -> Int64, h: Nonnegative(n, a), j: Int64)
    -> Path(Int64, lookup(h)(j), a(j)) { refl }
```

`apply`의 목표에서도 같은 방식으로 값을 찾습니다. 정규화된 `MathInt`에서
`Int64` 값을 가져올 때는 부호 있는 64비트 범위에 들어야 합니다. 예를 들어
`i < 9`에서 `i < n`의 `n`은 찾지만 `n * n = 9`를 풀거나 지역 변수 `i`에
의존하는 값을 고르지는 않습니다. 추론한 값을 대입한 뒤 인자 전체를 다시
검사합니다.

```jihoop check
def sym[A: Type, x: A, y: A](p: Path(A, x, y)) -> Path(A, y, x) { path i => p(~i) }

theorem reverseTwice[A: Type, x: A, y: A](p: Path(A, x, y))
    -> Path(Path(A, x, y), sym(sym(p)), p) {
    refl
}

opaque pointwise(A: Type, B: Type, f: A -> B, g: A -> B,
    h: (x: A) -> Path(B, f(x), g(x))) -> Path(A -> B, f, g) {
    path i => fn x => h(x)(i)
}

theorem rightEnd(A: Type, B: Type, f: A -> B, g: A -> B,
    h: (x: A) -> Path(B, f(x), g(x))) -> Path(A -> B, pointwise(A, B, f, g, h, i1), g) {
    refl
}
```

이후 증명에서 명제만 있으면 되는 보조정리에는 `opaque`를 사용하세요. 검사기가
본문을 검증한 뒤 이후 사용을 위해 이름과 타입을 유지합니다. 호출 때마다 큰 증명을
펼치는 비용을 아낄 수 있습니다. 여기서는 `pointwise`의 타입에 `g`가 나타나므로
끝점 `i1`에서 `g`로 계산됩니다. 가변 차원에서는 본문이 숨겨집니다. 이후 계산에
본문을 쓰려면 `theorem`으로 선언하세요.

## 우주 매개변수

`def`, `theorem` 또는 `opaque` 선언의 이름 뒤에 `.{u}`를 쓰면 임의의 우주 수준에
대해 한 번에 검사합니다. 수준은 자연수입니다. `Type.{0}`은 `Type`이고 `Type.{u}`는
`Type.{u+1}`에 속합니다. 우주 간에 암묵적으로 수준을 올리지 않습니다.

```jihoop check
def keep.{u}[A: Type.{u}](x: A) -> A { x }

def maps.{u, v}(A: Type.{u}, B: Type.{v}) -> Type.{max(u, v)} { A -> B }

theorem keepType : Path(Type, keep(Bool), keep.{1}[Type](Bool)) { refl }
theorem mixedMaps : Path(Type1, maps(Bool, Type), Bool -> Type) { refl }
```

수준은 수, 매개변수 또는 둘 이상의 수준에 대한 `max`로 쓰며 뒤에 수를 더할 수
있습니다. 예를 들어 `Type.{max(u, v)+1}`과 `Type.{max(v+1, u+1)}`은 계산 결과가
같습니다. `Glue` 양쪽의 타입은 같은 우주에 속해야 합니다. 함수의 정의역과 공역은
수준이 달라도 됩니다.

`maps.{0, 1}`처럼 명시적인 목록을 쓰면 모든 수준을 순서대로 줍니다. 생략하면
검사기는 대괄호 안을 포함해 호출에 등장하는 모든 타입 인자에서 수준 제약을
모읍니다. 예를 들어 `PointedMap.{u, v}`가 `X: Type.{u}, x: X, Y: Type.{v}, y: Y`를
받으면 `PointedMap(Bool, true, Type, Bool)`에서 `u = 0`과 `v = 1`을 추론합니다.
모듈과 고차 귀납 타입의 생성자도 같은 규칙을 따릅니다.

값의 타입에서 직접 드러나는 수준도 씁니다. 예를 들어 `P: Bool -> Type.{v}`를
`at(P)`에 넘기면 공역에서 `u = v`를 알아냅니다. 이 규칙은 명시적으로
대괄호 인자를 준 경우와 생략한 경우 모두에 적용됩니다. 함수의 정의역과
공역, 시그마 타입의 양쪽, 경로의 타입족, 고차 귀납 타입의 수준 목록에서
제약을 모읍니다. [범주의 사상 타입](https://jihoop-lang.github.io/libmath/docs/ko/yoneda/#화살표와-제한)도
한 예입니다. 기대 타입이 필요한 `fn x => x`와 `refl`은 다른 인자에서
수준을 구한 뒤 검사합니다.

```jihoop check
def at.{u}(P: Bool -> Type.{u}) -> Type.{u} { P(true) }

theorem use.{v}(P: Bool -> Type.{v}) -> Path(Type.{v}, at(P), P(true)) { refl }
```

대괄호를 생략하면 값의 타입에서 숨은 인자도 찾습니다. `keep(Bool)`에서는
`A = Type`과 `u = 1`을 알아냅니다. `apply` 전술은 보조정리의 결론과 목표를
대조합니다.

아래에서 `A = Bool`이므로 `u = 0`이고, 함수의 공역이 `Type1`이므로
`max(0, v) = 1`입니다. 따라서 `v = 1`입니다.

```jihoop check
def family.{u, v}[A: Type.{u}](f: A -> Type.{max(u, v)}) -> A -> Type.{max(u, v)} { f }

theorem inferred(f: Bool -> Type1) -> Path(Bool -> Type1, family(f), family.{0, 1}(f)) { refl }
```

검사기는 `max`와 상수 덧셈에 대해 각 수준의 상한을 구합니다. 여러 해가
있으면 모든 상한을 만족하는 가장 큰 값을 선택합니다. 예를 들어
`max(u, v) = 1`만 주어지면 둘 다 1로 정합니다. 제약이 없는 수준은
0으로 둡니다. 마지막으로 인자 타입 전체를 다시 대조하므로
`u+1 = 0`처럼 불가능한 식은 거부됩니다. 다른 해를 선택하려면 수준을
명시하세요. 이름만 값으로 쓰거나 런타임 코드에서 호출할 때도 기본 수준은
0입니다. 더 높은 수준의 인스턴스를 값으로 전달하거나 `maps.{1, 0}(Type)(Bool)`처럼
여러 단계로 적용하려면 이름을 명시적으로 특수화하세요. 수준은 항 인자와 별개이고
런타임에 지워집니다. [고차 귀납 타입](hit.md#우주-수준)도 수준을 바인딩하고 결과 우주를 지정할 수 있습니다.

## 차원과 합성

차원 식에는 `i0`, `i1`, 바인딩한 차원, 반전 `~i`, 만남 `i & j`와 이음 `i | j`를
씁니다. 이들은 자유 드모르간 대수를 이룹니다. 예를 들어 `~(~i)`는 `i`로 줄어들지만
`i | ~i`가 꼭 `i1`일 필요는 없습니다. 일반 `if`로 차원을 검사할 수 없습니다.

- `comp(i => T, base, { r = i0 => u, r = i1 => v })`는 `T[i0/i]`에서 `T[i1/i]`로
  합성합니다. 차원 `i`의 범위는 타입족과 옆면입니다. 검사기는 문맥을 각 면에
  제한하고 `i0`에서 각 옆면을 밑면과 대조한 뒤 모든 겹침에서 옆면끼리 비교합니다.
- `hcomp(T, base, i => { ... })`는 고정된 타입을 씁니다. 지정한 면에서는 결과가
  해당 옆면의 `i1` 값으로 줄어듭니다. 매개변수가 있는
  [고차 귀납 타입](hit.md#계산과-적용-범위)에서 `hcomp`는 동질 상자를 직접
  만듭니다. 일반적인 `comp`는 상수 타입족에서도 밑면과 옆면의 운반을 남길 수
  있습니다.
- `fill(i => T, base, { ... })`는 밑면에서 합성 결과까지 이어지는 의존 경로 전체를
  만듭니다. 고정된 타입에는 `hfill(T, base, i => { ... })`를 씁니다. 이 경로를
  차원 `r`에 적용하면 `i & r`과 추가 옆면 `r = i0 => base`를 써서 `r`까지 합성합니다.
- `transp(p, r, x)`는 `r = i1`에서 상수인 옆면을 가진 운반입니다. 그곳에서
  타입족은 상수여야 합니다. `r = i0`인 경우는 `transport(p, x)`와 같습니다.
- `Glue(i, A, B, e)`는 붙이기를 한 차원의 두 끝에 특수화해 0에서는 동치 `e`를,
  1에서는 항등 동치를 씁니다. `glue(i, A, B, e, x, y)`에서는 `fst(e)(x)`와 `y`가
  0인 면에서 일치해야 합니다. `unglue(i, A, B, e, t)`는 `B`로 사영합니다.
  [libmath 증명](https://jihoop-lang.github.io/libmath/docs/ko/univalence/)도 참고하세요.

### 면 조건과 채우기

면을 지정하는 등식에는 바깥 차원의 이름과 끝점 하나를 씁니다. `&`로 교집합을,
`|`로 합집합을 만듭니다. 교집합을 먼저 계산하며 괄호로 순서를 바꿀 수 있습니다.
검사기는 합집합을 이루는 각 면에서 모든 지역 변수의 타입을 특수화합니다. 전술로
생성한 증명을 다시 검사할 때도 같은 규칙을 적용합니다. 빈 교집합은 건너뜁니다.
조건 자체가 모순인 옆면은 오류입니다. 바깥 면에서 이미 차원이 반대쪽 끝점으로
고정되었다면 해당 안쪽 면은 사라집니다. 두 끝점 `i = i0 | i = i1`은 내부를 포함하지
않습니다.

면 `i = i1`은 `i = i1 & j = i0`을 포함합니다. 검사기는 두 면이 겹치는 곳에서
선의 내부까지 일치하는지 확인한 뒤 정규형에는 더 넓은 면만 남깁니다.
`Glue`의 면이나 치환 뒤에 다른 면에 포함되는 면도 같은 방식으로 처리합니다.

다음 정사각형의 각 점에는 경로가 있습니다. 마주 보는 두 꼭짓점에서는 `k`의 모든
위치에서 `p`를 따릅니다. 나머지 두 꼭짓점에서는 빈 상자를 채워 경로를 만듭니다.

```jihoop check
def corner[A: Type, x: A, y: A](p: Path(A, x, y)) -> Path(A, x, y) {
    let square = path i => path j => hfill(A, x, k => {
        (i = i0 & j = i1) | (i = i1 & j = i0) => p(k)
    })
    square(i0, i1)
}

theorem prescribed[A: Type, x: A, y: A](p: Path(A, x, y))
    -> Path(Path(A, x, y), corner(p), p) { refl }
```

새 줄에 `i = i0 => x`를 추가해 보세요. 경로 `p`가 `k`에 따라 달라질 수 있으므로
컴파일러는 `i = i0 & j = i1`에서 옆면끼리 일치하지 않는다고 알려 줍니다.
[채우기 예제](../../examples/filling.jhp)에서는 변하는 타입 위에서 `x`와
`transport(p, x)`를 잇는 경로도 볼 수 있습니다.

### 면 조건 살펴보기

`out/jihoop check --faces examples/filling.jhp`를 실행하거나 `jihoop lsp`를
연결한 편집기에서 `hfill` 위에 마우스를 올려 보세요. `corner`에서는 같은 위치에
쓴 합집합이 두 면으로 나뉩니다.

```text
  k from i0 to i1, base x
  [1] i = i1 & j = i0 => p(k) at 11:9
  [2] i = i0 & j = i1 => p(k) at 11:9
  columns i, rows j
        i0   *  i1
  i1 |   2   .   .
   * |   .   .   .
  i0 |   .   .   1
  * free, . open, + overlap
```

가로로 읽으면 `i`가 변합니다. 축의 `*`는 그 차원을 아직 고정하지 않았다는
뜻입니다. 점이 찍힌 곳의 값은 채우기 연산이 정합니다. 숫자는 지정한 옆면의
번호이고, `+`는 여러 면이 겹치는 곳입니다. 앞서 설명한 옆면을 추가해 보세요.
오류 메시지 앞에 표시되는 표에서 `!`로 충돌 위치를 찾을 수 있습니다.

`--faces`는 진입 모듈의 `comp`, `hcomp`, `fill`, `hfill`과 면을 직접 나열한
`Glue`, `glue`, `unglue`를 표준 오류로 출력합니다. `examples/gluing.jhp`로 각
면의 값과 공통된 상도 확인해 보세요. 면 조건에 차원이 세 개 나오면 단면 세 개를
그리고 더 많으면 식을 나열합니다. 한 번에 최대 24개 면을 표시하며 검사는 모든
면에 대해 수행합니다. 이미 검사한 항을 사용하므로 정규화 비용이 늘지 않습니다.

### 여러 면을 따라 붙이기

`Glue(B, { ... })`로 각 면에 타입 `T`와 동치 `e: Equiv(T, B)`를 지정할 수 있습니다.
각 면의 타입은 `B`와 같은 우주에 속해야 합니다. 면을 선택하면 붙인 타입은 `T`로
줄어듭니다. 남은 면이 없으면 `B`로 줄어듭니다. 겹치는 곳에서는 타입과 동치가
모두 일치해야 합니다. 동치의 역함수와 증명도 검사합니다.

```jihoop check
def bridge(A: Type, B: Type, C: Type, e: Equiv(A, B), f: Equiv(C, B))
    -> Path(Type, A, C) {
    path i => Glue(B, { i = i0 => (A, e), i = i1 => (C, f) })
}

theorem through(A: Type, B: Type, C: Type, e: Equiv(A, B), p: Path(Type, B, C), x: A)
    -> Path(C, transport(path i => Glue(p(i), { i = i0 => (A, e) }), x),
        transport(p, fst(e)(x))) { refl }
```

`glue(B, { i = i0 => (T, e, x) }, y)`로 면 위의 값 `x: T`와 공통된 상 `y: B`를
지정합니다. 검사기는 그 면에서 `fst(e)(x)`와 `y`를 비교하고 겹치는 곳에서 각 면의
값을 비교합니다. 사영할 때는 `unglue(B, { i = i0 => (T, e) }, t)`를 씁니다.
`t`의 타입이 열린 Glue로 남아 있으면 `unglue(t)`로 줄여 쓸 수 있습니다.
붙인 값을 사영하면 `y`를 얻습니다. 각 면에 제한한 값과 사영을 다시 붙이면
원래 값을 얻습니다.

합성은 먼저 밑면의 타입으로 사영한 뒤 목표 면의 동치를 따라 값을 올립니다.
지정한 옆면과 합성 전체에 걸친 면을 보존합니다. 목표 면이 일부만 지정되면
차원 치환을 기다립니다. 밑면의 타입이 추상적일 때 상수 타입족을 따른 운반이
기호로 남을 수 있습니다. [색상표 예제](../../examples/gluing.jhp)에서는 세 타입이
모두 유한합니다. `jihoop run -O3 examples/gluing.jhp`를 실행하면 첫째 동치의 순방향
사상과 둘째 동치의 오른쪽 역함수를 따라 `Red`를 `Rouge`로 옮깁니다.

[Glue의 역함수 선택](https://jihoop-lang.github.io/jihoop/?example=glue_transport#playground)에서
오른쪽 역함수를 왼쪽 역함수로 바꿔 보세요. 각 역함수 법칙이 성립해도
두 함수가 정의상 같다는 보장이 없어 `backward` 증명이 실패합니다.
[소스](../../examples/glue_transport.jhp)의 `via`에는 추상적인 밑타입 `B`의
`refl(B)`를 따르는 운반이 두 번 남습니다. 사영한 값을 `B`에서 합성할 때
한 번, 반대 방향의 Glue 경로로 올릴 때 한 번입니다.

`out/jihoop test cube-glue-transport`를 실행하면 `jproof`가 합성식을 직접
계산합니다. 지정된 옆면과 합성 내내 유지되는 면이 만나는 정사각형의
내부를 대조합니다. 순방향 함수의 값이 같더라도 다른 원상으로 조립하면
검사가 실패합니다.

### 타입들의 상자

`Type`이나 더 높은 우주에서의 합성은 각 면의 타입 경로를 기록합니다. 빈 상자는
밑면으로, 선택된 면은 그 끝점으로 줄어듭니다. 양 끝의 타입이 같아도 루프는
자명하지 않게 작용할 수 있습니다.

`p: Path(Type, A, B)`에 대해 다음 선은 `A`에서 시작해 `B`에서 끝납니다.
시작점에서는 유일한 면이 사라집니다.

```jihoop check
def rising[A: Type, B: Type](p: Path(Type, A, B)) -> Path(Type, A, B) {
    path i => hcomp(Type, A, j => { i = i1 => p(j) })
}

theorem rise[A: Type, B: Type](p: Path(Type, A, B), x: A)
    -> Path(B, transport(rising(p), x), transport(p, transport(refl(A), x))) { refl }
```

일반적으로 계산은 시작 면을 거꾸로 내려가고 밑면을 가로질러 목표 면을 올라갑니다.
없는 면은 건너지 않아도 됩니다. `A`가 임의의 타입일 때 `refl(A)`를 따른 운반도
기호로 남을 수 있습니다. [커널 예제](../../tests/kernel.jhp)에는 추가로 지정한
옆면과 합성 전체에 걸친 면도 있습니다. 일부만 지정된 목표는 차원 치환으로 남은
면을 선택하거나 제거할 때까지 열린 상태로 남습니다.

## 적용 범위와 신뢰

- 실험적인 검사기입니다. 구현, 메타이론, 정규화와 코드 생성의 정확성을 기계로
  검증한 증명은 없습니다. 라이브러리를 검사하면 이 검사기가 자체 규칙에 따라
  무엇을 받아들이는지 알 수 있습니다. 논리 함수의 증명이 기계어의 정확성까지
  보장하지는 않습니다.
- 논리 항에서는 [검증한 함수의 모델](kernel.md#함수에서-증명-사용하기)을 쓸 수
  있습니다. 검증하지 않은 실행 함수, 런타임 상수, 포인터, 원시 메모리, 배치 질의,
  시스템 호출, 일반 재귀 호출과 `comptime`은 쓸 수 없습니다.
- 일반 코드에서 불리언, [유한한 레코드와 합 타입](kernel.md#유한한-레코드와-생성자-사용하기),
  `Int64`, 부호 없는 정수, 길이가 1부터 32까지인 고정 `i64` 배열과
  이들로 구성한 [튜플](kernel.md#증명에서-튜플-사용하기)을 다루는 구체적인 `def`를 호출할 수
  있습니다. `Sigma`의 두 번째 성분이 경로나 경로를 반환하는 함수이면 첫 번째 값만 반환합니다.
  `Fin` 인자를 받는 `def`에서는 리터럴이나 앞에 나온 부호 있는 정수를
  상한으로 씁니다. 이때 인자와 결과에는 부호 있는 정수나 고정 `i64` 배열을
  쓰며 호출자가 범위를 증명해야 합니다. 이때 [정수 검증기](symbolic.md#한도)가
  경로마다 허용하는 독립 정수는 32개입니다. 고정 배열의 각 원소와 인덱스가
  모두 이 한도에 포함됩니다. `theorem`과 `opaque`에는 실행
  진입점이 없습니다. 고차 연산은 먼저 구체적인 정의로 감싸세요.
- 분기, 사영, 부호 있는 정수 비교, 부호 없는 정수 연산, 실행 가능한 순수
  정수 모델 호출을 실행 코드로 옮길 수 있습니다. `int_model`이나 `bv_model`을
  거친 호출도 각 호출 지점에서 전제조건을 증명해야 합니다. 부호 없는
  나눗셈과 나머지 연산은 0이 아닌 제수가 미리 정해져 있어야 합니다. 수학적
  정수의 연산 결과를 기계 정수로 자동 변환하지 않습니다. 이런 계산은 검증하는
  `fn` 안에 작성하세요. 검증 대상인 호출자 안에서는 실행 코드로 옮긴 연산도
  해당 검증기로 증명할 수 있어야 합니다.
- 합성은 유한 데이터, 함수, 쌍, 경로와 [타입들의 상자](#타입들의-상자)에서
  계산됩니다. 붙이기 선은 두 끝 사이의 운반을 지원합니다. 열린 사영과 합성은
  기호로 남을 수 있습니다. 검사기는 줄일 수 없는 등식을 거부할 수 있고 하위 코드로
  변환할 때 `opaque`가 감춘 정수처럼 계산할 수 없는 결과를 거부할 수 있습니다.
- 커널의 정규형 깊이 한도는 256이며 기본 작업량 한도는 선언당 400만 단위, 번역
  단위당 1,600만 단위입니다.
  [작업량 한도와 통계](compiler.md#큐비컬-작업량-한도)를 참고하세요. 변환이
  실패했을 때 바깥 항에서 차이가 드러나지 않으면 검사기가 처음 다른 분기, 면이나
  부분 항을 보여 줍니다.

바탕이 되는 구성은
[Cohen, Coquand, Huber와 Mörtberg의 논문 4~7절](https://arxiv.org/abs/1611.02108),
[HoTT 책 4.3절의 양쪽 역함수가 있는 사상](https://hott.github.io/book/hott-a4-15-ge428abf.pdf#page=142)과
[Cubical Agda의 운반 및 Glue 설명](https://agda.readthedocs.io/en/stable/language/cubical.html)을
참고하세요.
