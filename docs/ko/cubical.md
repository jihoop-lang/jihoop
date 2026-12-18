# 큐비컬 프로그램과 증명

jihoop은 실험적인 소규모 의존 타입 이론에서 항을 검사합니다. 타입 사이의 경로에는
계산이 담길 수 있습니다. 불 값의 부정으로 만든 경로는 양 끝의 타입이 모두
`Bool`이지만 이 경로를 따라 `true`를 운반하면 `false`가 됩니다. 원 위에서 이
계산을 쓰는 방법은 [고차 귀납 타입](hit.md)을, 루프를 이중 덮개로 들어 올리는
방법은 [인덱스가 있는 타입족](families.md)을 참고하세요.

다음을 `flip.jhp`로 저장하고 `jihoop check flip.jhp`를 실행하세요. 검사에 성공하면
종료 상태는 0입니다. 큐비컬 선언이 있는 파일에는 `main`이 없어도 됩니다.

```jihoop check
import "@libmath/foundations/cubical.jhp" { concatTypes, equiv, ua }
import "@libmath/foundations/univalence.jhp" { typePathExt }

def neg(x: Bool) -> Bool { !x }

theorem twice(x: Bool) -> Path(Bool, neg(neg(x)), x) {
    if x { refl } else { refl }
}

def flip : Equiv(Bool, Bool) { equiv(neg, neg, twice, twice) }

def toggle(x: Bool) -> Bool { transport(ua(flip), x) }

theorem computes : Path(Bool, toggle(true), false) { refl }

def flippedTwice : Path(Type, Bool, Bool) { concatTypes(ua(flip), Bool, ua(flip)) }

theorem orderTwo : Path(Path(Type, Bool, Bool), flippedTwice, refl(Bool)) {
    typePathExt(flippedTwice, refl(Bool), twice)
}
```

`computes`에서 `false`를 `true`로 바꿔 보세요. `refl`을 검사하기 전에 두 끝점을
계산하므로 컴파일러가 `false != true`를 보고합니다. `neg`를 상수 함수로 바꿔도
실패하는데 이번에는 `twice`의 증명에서 실패합니다. 컴파일러는 쓰이지 않는 선언도
포함해 모든 논리 선언을 검사합니다.

뒤집기 경로는 상수 경로와 다릅니다. 두 경로를 따라 `true`를 운반하면 다른 답을
얻습니다. `orderTwo`는 뒤집기를 두 번 하면 상수 경로가 된다는 것을 경로 사이의
경로로 증명합니다. `typePathExt`를 사용해 이 문제를 모든 입력에서 두 운반이
일치한다는 증명 `twice`로 환원합니다.

## 동치에서 실행 파일까지

동치 $e : A \simeq B$에 유니밸런스를 적용하면 타입 사이의 경로를 얻습니다. 이
경로를 따른 운반은 순방향 사상을 계산합니다. 여기서는 이 사상을 $e_1$로 씁니다.

$$
\operatorname{ua}(e):A=_{\mathcal U} B,\qquad
\operatorname{transport}(\operatorname{ua}(e),x)=e_1(x).
$$

`A`와 `B`의 동치에는 `A`에서 `B`로 가는 함수 `f`, `g(f(x)) = x`라는 증명을 갖춘
왼쪽 역함수, `f(h(y)) = y`라는 증명을 갖춘 오른쪽 역함수가 있습니다. 두 역함수는
달라도 됩니다. 도우미 `equiv(f, g, left, right)`는 양쪽에 같은 함수를 씁니다.
컴파일러는 명시한 타입의 변수에 대해 증명을 검사합니다. 두 타입의 생성자 수가
같다는 이유만으로 동치를 추론하지 않습니다.

[cubical.jhp](../../lib/libmath/foundations/cubical.jhp)의 정의는 일반 소스 코드입니다.

```text
def ua.{u}[A: Type.{u}, B: Type.{u}](e: Equiv(A, B)) -> Path(Type.{u}, A, B) {
    path i => Glue(i, A, B, e)
}
```

`i0`에서의 타입은 `A`, `i1`에서의 타입은 `B`이고 중간의 타입은 `e`를 기억합니다.
이 선을 따라 운반할 때는 먼저 입력에 `fst(e)`를 적용한 뒤 목표 타입 안에서
운반합니다. 고정된 유한 타입에서는 마지막 운반이 항등함수로 줄어듭니다. 일반적인
타입에 대해서는 라이브러리의 `uaBeta`가 계산 규칙을 경로로 증명합니다.
`backwards(ua(e), y)`는 역방향으로 갈 때 오른쪽 역함수를 사용합니다. 검사기에
`ua`라는 이름에만 적용되는 규칙은 없습니다.

`A`에서 `B`로 가는 경로 `p`와 `B`에서 `C`로 가는 경로 `q`는
`concatTypes(p, C, q)`로 잇습니다. 합성 상자의 양 끝이 운반 방법을 정합니다. 예를
들어 `concatTypes(ua(flip), Bool, ua(flip))`를 따라 불 값을 운반하면 두 번
부정합니다.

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
| `(x: A) -> B`, `A -> B` | 의존 함수와 의존하지 않는 경우의 축약형입니다. 화살표는 오른쪽부터 묶습니다. |
| `fn x => t`, `fn (x: A) => t` | 기대 함수 타입으로 검사하는 람다와 정의역을 명시한 람다입니다. |
| `Sigma(x: A, B)` | 의존 쌍입니다. `(x, y)`를 쌍 타입으로 검사하며 `fst(p)`와 `snd(p)`로 사영합니다. |
| `Path(A, x, y)` | 한 타입 안의 경로입니다. `refl`은 끝점이 정의상 같은지 검사합니다. `refl(x)`는 상수 경로를 추론합니다. |
| `PathP(p, x, y)` | 타입 경로 `p` 위의 의존 경로입니다. 끝점은 `p(i0)`과 `p(i1)`에 있습니다. |
| `path i => t`, `p(i)` | 차원을 추상화하거나 경로를 차원에 적용합니다. 검사기는 추상화의 양 끝을 평가합니다. |
| `Equiv(A, B)` | 사상과 위에서 설명한 두 역함수의 증거로 이루어진 의존 쌍입니다. |
| `transport(p, x)` | 타입 경로의 첫 끝점에서 두 번째 끝점으로 `x`를 옮깁니다. |
| [`by { ... }`](tactics.md) | 검사기가 기대 타입을 아는 곳에서 증명 전술로 항을 만듭니다. |

`def`, `theorem`과 `opaque`에는 결과 타입과 본문이 필요합니다. 정의는 순서와
관계없이 쓸 수 있지만 순환하면 거부됩니다. 본문은 [전술 블록](tactics.md)이나
중괄호로 감싼 식 하나로 씁니다. 식 앞에 불변 `let` 바인딩을 넣을 수 있고 지역
바인딩의 타입 표기는 선택 사항입니다. 불 값의 `if`와 모든 경우를 다루는 `match`로
유한 타입을 제거합니다. 매칭하는 값에 따라 달라지는 결과를 증명하려면 그 변수에
타입이 의존하는 후속 인자를 도입하기 전에 변수를 매칭하세요.
[`hit` 선언](hit.md)은 [중첩 필드](nested.md)에 대한 귀납법과
[귀납적 귀납 타입족](inductive.md)에 대한 동시 귀납법을 지원합니다.

경로의 에타 규칙은 `i`가 `p`에 나타나지 않을 때 `path i => p(i)`를 `p`와
동일시합니다. 고차 경로 안에서도 적용되므로 `path i => path j => s(i, j)`는
반사성으로 `s`와 일치합니다. 축 순서에는 의미가 있습니다.

대괄호 안의 매개변수는 첫 일반 인자의 타입에서 추론할 수 있습니다. 직접 드러나는
타입과 경로의 양 끝점에 이 방법을 쓸 수 있습니다. `[T: Type]` 매개변수가 있고
`F: Bool -> Type`일 때 `x: F(b)`에서 `T = F(b)`를 추론할 수 있습니다.
`d: Sigma(A: Type, A)`라면 `snd(d)`에서 `fst(d)`를 추론할 수 있습니다. 추론한
타입은 요청한 우주에 속해야 하며 대입한 뒤의 인자 타입 전체가 맞아야 합니다.
추론할 수 없으면 `ua[Bool, Bool](flip)`처럼 인자를 명시하세요. 수준과 대괄호
매개변수가 정해지면 호출은 커리되므로 `f(a, b)`와 `f(a)(b)`가 일치합니다.

```jihoop check
import "@libmath/foundations/cubical.jhp" { sym }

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
검사기가 `maps`처럼 앞에 나열한 타입 인자에서 수준을 하나씩 읽을 수 있습니다.
대괄호를 생략하면 첫 일반 인자의 타입도 쓸 수 있습니다. `keep(Bool)`에서는
`A = Type`과 `u = 1`을 알아냅니다. [범주](yoneda.md#화살표와-제한)의 사상 타입처럼
필드에서 직접 우주를 읽을 수도 있습니다. 그 뒤 인자 타입 전체를 검증합니다.
`apply` 전술도 같은 방식으로 보조정리의 결론과 목표를 사용할 수 있습니다.

검사기는 `max`가 들어간 방정식을 풀지 않습니다. 전체 목록을 알아내지 못하면 수준의
기본값은 0입니다. 이름만 값으로 쓰거나 런타임 코드에서 호출할 때도 기본 수준은
0입니다. 더 높은 수준의 인스턴스를 값으로 전달하거나 `maps.{1, 0}(Type)(Bool)`처럼
여러 단계로 적용하려면 이름을 명시적으로 특수화하세요. 수준은 항 인자와 별개이고
런타임에 지워집니다. [귀납 타입족](families.md)의 올은 여전히 작으며 결과는
`Type`입니다.

## 차원과 합성

차원 식에는 `i0`, `i1`, 바인딩한 차원, 반전 `~i`, 만남 `i & j`와 이음 `i | j`를
씁니다. 이들은 자유 드모르간 대수를 이룹니다. 예를 들어 `~(~i)`는 `i`로 줄어들지만
`i | ~i`가 꼭 `i1`일 필요는 없습니다. 일반 `if`로 차원을 검사할 수 없습니다.

- `comp(i => T, base, { r = i0 => u, r = i1 => v })`는 `T[i0/i]`에서 `T[i1/i]`로
  합성합니다. 차원 `i`의 범위는 타입족과 옆면입니다. 각 면은 바깥 차원 하나의 끝점
  하나를 지정합니다. 검사기는 문맥을 그 면에 제한하고 `i0`에서 각 옆면을 밑면과
  대조한 뒤 모든 겹침에서 옆면끼리 비교합니다.
- `hcomp(T, base, i => { ... })`는 고정된 타입을 씁니다. 지정한 면에서는 결과가
  해당 옆면의 `i1` 값으로 줄어듭니다. 매개변수가 있는
  [고차 귀납 타입](hit.md#계산과-적용-범위)에서 `hcomp`는 동질 상자를 직접
  만듭니다. 일반적인 `comp`는 상수 타입족에서도 밑면과 옆면의 운반을 남길 수
  있습니다.
- `transp(p, r, x)`는 `r = i1`에서 상수인 옆면을 가진 운반입니다. 그곳에서
  타입족은 상수여야 합니다. `r = i0`인 경우는 `transport(p, x)`와 같습니다.
- `Glue(i, A, B, e)`는 붙이기를 한 차원의 두 끝에 특수화해 0에서는 동치 `e`를,
  1에서는 항등 동치를 씁니다. `glue(i, A, B, e, x, y)`에서는 `fst(e)(x)`와 `y`가
  0인 면에서 일치해야 합니다. `unglue(i, A, B, e, t)`는 `B`로 사영합니다.
  라이브러리의 `uaLine`과 `uaProject`를 참고하세요.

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

[CheckUniverse.agda](../../tests/CheckUniverse.agda)는 합성 전체에 걸친 면에 쓰는
정사각형을 독립적으로 검사합니다. Cubical Agda로 양 끝점과 지정한 옆면과의
교집합을 검증합니다. 컴파일러 코드와 별개로 구성을 손으로 옮긴 것입니다.

## 증명이 보장하는 것

`out/jihoop check lib/libmath/foundations/univalence.jhp`를 실행하세요. 정리
`univalence`는 같은 우주의 임의의 두 타입에 적용됩니다.

```text
theorem univalence.{u}(A: Type.{u}, B: Type.{u}) -> Equiv(Path(Type.{u}, A, B), Equiv(A, B))
```

[증명](../../lib/libmath/foundations/univalence.jhp)은 `pathToEquiv`를 순방향
사상으로, `ua`를 양쪽 역함수로 사용합니다. `uaRight`는 역함수의 증거가 명제를
이룸을 보여 점별 계산을 동치 전체 사이의 경로로 확장합니다. `uaEta`는 정사각형을
채워 반대 방향을 증명합니다. 이 논증은 컴파일러의 기본 합성 및 붙이기 규칙을
사용합니다. 미완성 증명을 허용하는 자리표시자, 공리 선언이나 임의의 경로를
자동으로 동일시하는 규칙은 없습니다.

### 논증의 독립 검증

[CheckUa.agda](../../tests/CheckUa.agda)는 두 역법칙과 불 값 예제를 손으로 옮긴
파일입니다. 두 역함수의 증거가 Agda의 `Glue`에 필요한 수축 가능한 올을 준다는 것을
증명합니다. 모듈은 `--safe`와 `--cubical`을 켜고 Agda 내장 모듈만 씁니다. 이
방법으로 수학적 내용을 jihoop과 별도로 검사합니다. 번역과 검사기 구현 자체는
검증되지 않았습니다.

이 선택적 검사는 Agda 2.8.0으로 시험했습니다. 생성한 Agda 파일을 `out/`에 두려면
프로젝트 최상위에서 실행하세요.

```sh
mkdir -p out/agda
cp tests/CheckUa.agda out/agda/
(cd out/agda && agda --no-libraries --ignore-interfaces CheckUa.agda)
```

## 적용 범위와 신뢰

- 실험적인 검사기입니다. 구현, 메타이론, 정규화와 코드 생성의 정확성을 기계로
  검증한 증명은 없습니다. 라이브러리를 검사하면 이 검사기가 자체 규칙에 따라
  무엇을 받아들이는지 알 수 있습니다. 논리 함수의 증명이 기계어의 정확성까지
  보장하지는 않습니다.
- 논리 항 안에서는 런타임 함수의 이름, 상수, 포인터, 원시 메모리, 배치 질의,
  시스템 호출이나 `comptime`을 쓸 수 없습니다. 논리 영역은 불 값, 생성자가 128개
  이하인 비제네릭 무페이로드 합 타입과 사용자 정의 고차 귀납 타입을 허용합니다.
  일반 재귀 호출은 지원하지 않습니다.
- 런타임에서 인자와 결과가 유한 데이터인 `def`를 호출할 수 있습니다. 다형 연산이나
  고차 연산은 먼저 구체적인 정의로 감싸세요. 런타임에서 호출할 진입점은 `def`에만
  있습니다. 반환할 비트가 `opaque` 선언의 숨은 본문에 의존하면 비트를 계산할 수
  없어 하위 코드로 변환하는 단계에서 실패합니다.
- 합성은 유한 데이터, 함수, 쌍, 경로와 [타입들의 상자](#타입들의-상자)에서
  계산됩니다. 붙이기 선은 두 끝 사이의 운반을 지원합니다. 열린 사영과 합성은
  기호로 남을 수 있습니다. 검사기는 줄일 수 없는 등식을 거부할 수 있고 하위 코드로
  변환할 때 유한 데이터로 바꿀 수 없는 결과를 거부할 수 있습니다.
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
