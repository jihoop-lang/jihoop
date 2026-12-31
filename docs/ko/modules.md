# 모듈과 공개 범위

파일마다 독립된 이름 공간이 있습니다. `.`으로 공개된 선언을 선택하고
`as`로 모듈에 다른 이름을 붙일 수 있습니다. 아래 예제에는 `map`이 두 개 있습니다. 직접 작성한
함수는 정수를 두 배로 만들고 라이브러리 함수는 그 연산을 `Option` 안의 값에
적용합니다.

```jihoop run
import std.io
import std.option as opt

fn map(n: i64) -> i64 { n * 2 }

fn main() {
    let answer: opt.Option(i64) = opt.Some(21) |> opt.map(map)
    io.print_int(opt.value_or(answer, 0))
    io.println("")
}
```

실행 결과는 `42`입니다. 라이브러리의 이름을 쓰려면 먼저 가져와야 합니다.
같은 디렉터리의 파일이나 [패키지 의존성](packages.md)에도 같은 문법을 씁니다.

[효과를 검사하는 코드](checked.md)에서도 공개한 정의와 증명을 이름으로 가져올 수
있습니다. 예를 들어 [circle.jihoop](../../examples/checked/circle.jihoop)은
`import "toggle.jihoop" { line }`으로 경로 `line`을 가져옵니다. 비공개 함수
`flip`은 원래 파일 안에서만 쓸 수 있습니다. 다른 모듈의 동작을 호출할 때도
그 동작이 선언한 효과를 호출자가 모두 허용해야 합니다.

## 패키지와 파일 가져오기

`import std.io`는 `@std/io.jhp`를 찾아 마지막 부분인 `io`를 모듈 이름으로
씁니다. `import std`는 [@std/mod.jhp](../../lib/std/mod.jhp)를 가져옵니다.
이 파일이 공개하는 공통 하위 모듈을 통해 `std.io.println`이나
`std.option.map`을 호출할 수 있습니다. 따옴표를 쓴
`import "@std" as std`도 같은 파일을 가리킵니다.

패키지의 대표 파일을 거치지 않고 여러 파일을 선택하려면 패키지 이름 뒤에
경로를 묶어 적으세요. 각 경로를 개별적으로 가져오는 것과 같습니다.
경로 사이는 쉼표나 줄 바꿈으로 구분하고, 경로마다 별칭, 이름 목록 또는
`*`를 붙일 수 있습니다.

```text
import std {
    io { println, print_int }
    option as opt
    bytes { length }
}
```

상대 경로나 하이픈이 있는 패키지 별칭에는 따옴표를 씁니다. 두 형식 모두
[패키지 해석 규칙](packages.md)을 따르며 현재 타깃에 맞는 구현을 고릅니다.

## 필요한 이름 선택하기

| 가져오는 방법 | 이 파일에서 쓸 이름 |
| --- | --- |
| `import "@std/io.jhp" as io` | `io.println`, `io.print_int` 등 공개된 멤버 |
| `import "@std/io.jhp" { println, print_int as number }` | `println`과 `number` |
| `import "@std/io.jhp" *` | 이 모듈이 공개하는 모든 이름 |

목록은 여러 줄에 걸쳐 쓰고 마지막 이름 뒤에도 쉼표를 붙일 수 있습니다.
패턴에 쓸 생성자도 이름으로 가져옵니다. 표현식에서는 지역 변수가 모듈
별칭보다 우선합니다. 따라서 `p`가 레코드이면 `p.x`는 그 필드를 읽습니다.
서로 다른 두 선언을 같은 이름으로 가져오면 컴파일러가 두 위치를 알려 줍니다.
필요한 것만 고르거나, 이름을 바꾸거나, 모듈별로 별칭을 붙이세요.

예를 들어 [십진 단위](../../examples/modules/decimal.jhp)와
[이진 단위](../../examples/modules/binary.jhp)는 모두 `bytes`를 공개합니다.
내부 상수 `SCALE`의 값은 서로 다릅니다.
[전체 프로그램](../../examples/modules/main.jhp)에서 두 변환을 함께 써 봅시다.

```sh
out/jihoop run examples/modules/main.jhp
```

## 공개할 이름 정하기

선언은 기본적으로 비공개입니다. 다음 `decimal.jhp`에서 다른 모듈이 볼 수 있는
이름은 `bytes`뿐입니다.

```text
const SCALE = 1000

pub fn bytes(kB: i64) -> i64 { kB * SCALE }
```

함수, 상수, 타입, 모듈, 시그니처, 증명 선언과 `mutual` 블록 전체에
`pub`을 붙일 수 있습니다. 합 타입과 고차 귀납 타입을 공개하면 생성자도
공개됩니다. `pub opaque`의 본문은 변환 검사에서 펼쳐지지 않습니다.

`struct`와 `union`의 필드는 기본적으로 공개됩니다. 필드 앞에 `private`를
붙이면 선언한 모듈과 그 모듈이 `include`한 파일, 그 안에 중첩된 모듈에서만
필드 이름을 쓸 수 있습니다. 외부에서는 그 필드를 읽거나 쓰고, 주소를 얻고,
초기화하거나 오프셋을 구할 수 없습니다. 비공개 필드가 있는 레코드는
생성 함수를 제공하세요. 값 전체를 복사하거나 `zeroed(T)`로 만들고 크기를
구하는 일은 여전히 가능합니다. 메모리 배치와 포인터 연산도 그대로입니다.

보통의 `import`로 가져온 이름은 해당 모듈 안에서만 보입니다. 두 변환을 한
곳에서 제공하려면 `units.jhp`에서 아래와 같이 다시 공개합니다.

```text
pub import "decimal.jhp" { bytes as kilobytes }
pub import "binary.jhp" { bytes as kibibytes }
```

이제 `import "units.jhp" as units`로 `units.kilobytes`와 `units.kibibytes`를
쓸 수 있습니다. [표준 라이브러리의 prelude](../../lib/std/prelude.jhp)처럼
공개 이름 전체를 전달하려면 `pub import "file.jhp" *`를 씁니다.

두 파일 모두 `bytes`라는 이름을 유지하려면
[units.jhp](../../examples/modules/units.jhp)처럼 모듈 자체를 공개하세요.

```text
pub import "decimal.jhp" as decimal
pub import "binary.jhp" as binary
```

`import "units.jhp" as units`로 가져오면 `units.decimal.bytes(2)`와
`units.binary.bytes(2)`를 호출할 수 있습니다. 첫 별칭 뒤에 오는 각 이름은
공개되어 있어야 합니다. `import "units.jhp" { binary as bin }`처럼
하위 모듈만 골라 쓸 수도 있습니다. 일반 `import`의 별칭은 비공개입니다.

## 모듈 안의 모든 함수 검증하기

모듈에 새로 추가하는 보조 함수까지 검증하려면 `verified module`을
씁니다. 비공개 함수와 쓰이지 않는 함수도 검사하며, 블록 안에 일반
모듈을 선언해도 이 규칙을 이어받습니다. 모듈 자체를 공개할 때는
`pub verified module`을 씁니다. 외부에 공개할 멤버에도 각각 `pub`을
붙입니다.

```jihoop run
pub verified module Tickets {
    fn price(n: i64) -> i64
        requires 1 <= n <= 6
        ensures result == n * 7
    = n * 7

    pub fn quote(n: i64) -> i64 {
        if 1 <= n <= 6 { price(n) } else { 0 }
    }
}

println(Tickets.quote(0), Tickets.quote(6))
```

출력은 `0 42`입니다. `quote`의 분기 조건 덕분에 `price`를 호출할 때
사전 조건이 성립합니다. 이 분기의 상한을 `7`로 바꾸면 컴파일러가
호출을 거부합니다. 모든 `i64` 입력에 대해 `n + 1`을 계산하는 비공개
함수를 추가해도 최댓값에서 오버플로가 나므로 검증에 실패합니다.

계약 조항을 생략한 일반 함수의 본문은 `ensures true`를 썼을 때와
같은 방식으로 검사합니다. 호출하는 쪽에서 결과에 관한 성질이 필요하면
`ensures`에 명시합니다. 계약을 직접 쓰거나 `verified fn`을 쓰면 기존
규칙이 적용됩니다. `const` 초기화 식이나 `comptime` 식 안에서도 검증기가
계약을 확인할 수 있는 함수만 호출할 수 있습니다.

매개변수에는 타입을 명시하고 값을 반환하는 함수에는 결과 타입도
씁니다. `comptime T: type`으로 선언한 타입 매개변수도 쓸 수 있습니다.
실제로 쓰인 각 조합을 따로 검증합니다.
[제네릭 함수 검증하기](symbolic.md#제네릭-함수-검증하기)를 참고하세요.
`fn idle() {}` 같은 프로시저의 결과는 `()`입니다. 지원하는
타입에는 `i64`와 고정 길이 `i64` 배열, 부호 없는 정수, 유한 타입이
있습니다. 각 증명기는 자신이 지원하는 범위 안에서 시그니처를 검사합니다.
`i64` 코드에서 쓰기 가능한 버퍼 없이 `()`를 반환하는 프로시저를 호출한다면
`--vc-proof`로 증명을 내보냅니다. 큐비컬 증명으로는 이런 프로시저를
표현할 수 없습니다.

타입, 구조체, 정의, 정리도 함수와 나란히 선언할 수 있습니다. 이 규칙은
일반 모듈 블록에만 적용할 수 있습니다. 블록 안에서 모듈 매개변수,
템플릿, 인스턴스는 지원하지 않습니다.

소스 파일 전체와 `include`로 읽어 들인 파일에 같은 규칙을 적용하려면
`jihoop check --verified --lib numbers.jhp`를 실행합니다. 실행 파일을
만들려면 `fn main()`을 선언하고 `--lib`를 뺍니다. 이 모드에서는 암묵적인
진입점을 만드는 최상위 문장을 허용하지 않습니다. `import`로 가져오는
모듈에는 각 모듈의 검증 규칙이 그대로 적용됩니다.

## 블록 안에서 이름 열기

함수, 순수 식 블록과 전술 스크립트에서 `open`을 쓰면 그 지점부터 블록
끝까지 공개 이름을 직접 쓸 수 있습니다. 목록으로 이름을 고르거나 바꿀 수
있습니다.

```text
import std

fn show(n: i64) {
    open std.io { print_int as number, println }
    number(n)
    println("")
}
```

지역 변수가 우선합니다. 안쪽 블록에서는 다른 모듈을 열어 같은 이름을
쓸 수 있습니다. 한 블록에서 두 모듈을 열었을 때 겹치는 이름은 같은 선언을
가리켜야 합니다. 선택 목록은 모듈 이름과 같은 줄에서 시작하세요.
다음 식과는 줄 바꿈이나 세미콜론으로 구분합니다.

## 모듈 시그니처

`signature`에는 모듈이 공개해야 할 타입과 함수를 적습니다.
[reader.jhp](../../examples/modules/reader.jhp)의 `Pairs`는 `Cursor` 타입과
그에 맞는 `read` 함수를 제공하는 모듈을 받아 값을 두 번 읽습니다. 커서의
내부 구조는 각 구현에서 정합니다.

```jihoop run
import std.io

signature Reader {
    type Cursor
    fn read(c: *Cursor) -> i64
}

module Pairs(comptime R: Reader) {
    pub fn sum(c: *R.Cursor) -> i64 {
        let first = R.read(c)
        first + R.read(c)
    }
}

module Counter {
    pub struct Cursor { private n: i64 }
    pub fn read(c: *Cursor) -> i64 {
        c.n += 1
        c.n
    }
}

module Repeat {
    pub struct Cursor { value: i64 }
    pub fn read(c: *Cursor) -> i64 { c.value }
}

module Counting = Pairs(Counter)
module Fixed = Pairs(Repeat)

fn main() {
    var a = zeroed(Counter.Cursor)
    var b = Repeat.Cursor { value: 21 }
    io.print_int(Counting.sum(&a))
    io.println("")
    io.print_int(Fixed.sum(&b))
    io.println("")
}
```

실행하면 `3`과 `42`가 차례로 나옵니다. 첫 커서는 0에서 시작해 읽을 때마다
1씩 증가하고, 두 번째 커서는 두 번 모두 21을 돌려줍니다. 컴파일러는 각
인자를 검사하고 선택한 함수를 직접 호출하는 코드를 만듭니다.

인자로 넘기기 전에도 구현 모듈 안에 `implements Reader`를 쓰거나 바깥에
`implements Reader for Counter`를 쓰면 시그니처를 검사합니다.
[std.terminal](../../lib/std/terminal.jhp)도 이 방법으로 네이티브 타깃별
드라이버를 검사합니다. 다시 공개한 이름도 쓸 수 있습니다. 구현이 다른
이름을 더 공개하더라도 `R`을 통해서는 시그니처에 적은 이름만 보입니다.
타입 멤버는 실제 구현의 타입과 그 공개 필드를 그대로 사용합니다. 이 타입을
대입한 뒤 함수 타입이 정확히 일치해야 합니다. 제네릭 선언을 그대로
멤버로 제공할 수는 없습니다.

시그니처와 템플릿을 공개하려면 `pub signature`와 `pub module`을 씁니다.
`module Copy(comptime In: Source, comptime Out: Sink)`처럼 매개변수를
여러 개 둘 수 있습니다. 본문에는 비공개 보조 함수를 포함해 `fn` 선언을
둡니다. 컴파일러는 인자를 적용할 때마다 템플릿을 정의한 범위에서 함수를
검사합니다. 인스턴스를 공개하려면 `pub module Counting = Pairs(Counter)`를 씁니다.

## 매개변수화된 모듈

`module` 블록은 자체 비공개 이름을 가지며 바깥 범위의 선언을 볼 수 있습니다.
이름 공간을 공개하려면 `pub module`을 씁니다. 일반 모듈 안에는 다른 모듈이나
런타임 선언도 둘 수 있습니다. 매개변수가 있는 증명 모듈에서는 `def`, `theorem`,
`opaque`가 공통 매개변수와 그 타입에 대한 가정을 공유합니다.
파일을 가져오는 `import`는 파일 최상위에 둡니다. 멤버 안에서 그 이름을
직접 쓰거나 본문 안에서 `open`으로 열 수 있습니다.

[switch.jhp](../../examples/modules/switch.jhp)의 `Switch`는 두 값 중 하나를 고릅니다.
불 값이 `false`이면 두 번째 값을 돌려준다는 정리를 한 번만 증명합니다.

```jihoop run
import std.io

// A single proof works for either choice of values, at any type.
module Switch[A: Type](on: A, off: A) {
    pub def read(b: Bool) -> A { if b { on } else { off } }
    pub theorem initial : Path(A, read(false), off) { refl }
}

type Color = Red | Green
module Signal = Switch(Green, Red)
module Invert = Switch(false, true)

theorem stopped : Path(Color, Signal.read(false), Red) { Signal.initial }
theorem lit : Path(Bool, Invert.read(false), true) { Invert.initial }

fn main() {
    open Signal
    match read(false) { Red => io.println("red"), Green => io.println("green") }
    io.println(if Invert.read(false) { "on" } else { "off" })
}
```

`Signal`과 `Invert`가 같은 증명 `initial`을 공유합니다. 첫 번째 모듈의 값은 색이고
두 번째는 불 값입니다. 프로그램은 `red`와 `on`을 한 줄씩 출력합니다.
인스턴스를 통해 공개한 멤버만 사용할 수 있습니다. 검사기는 쓰이지 않는 증명을
포함한 모든 멤버를 검사합니다. 모듈 자체는 런타임 객체를 만들지 않습니다.

[함수 호출](cubical.md)과 같이 뒤의 인자로 대괄호 안의 매개변수를 추론하여
앞의 람다, 쌍, `refl`을 검사할 수 있습니다. `Switch(Green, Red)`에서는 `Green`으로 타입을 정합니다.
`Pair.{u, v}[A: Type.{u}, B: Type.{v}](x: A, y: B)`라면 `Pair(true, Type)`으로
두 타입과 우주 수준을 모두 알 수 있습니다.
`Switch[Color](Green, Red)`처럼 직접 지정할 수도 있습니다. 매개변수의 타입은
앞서 선언한 매개변수에 의존할 수 있습니다. 모듈과 각 멤버에 우주 매개변수를
둘 수 있습니다.

```jihoop check
module Pointed.{u}[A: Type.{u}](x: A) {
    pub def point : A { x }
    pub opaque seal : A { x }
}

module Left = Pointed(true)
module Right = Pointed[Bool](true)
module Types = Pointed.{1}[Type](Bool)

theorem same : Path(Bool, Left.seal, Right.seal) { refl }
theorem large : Path(Type, Types.point, Bool) { refl }
```

같은 모듈에 같은 인자를 주면 두 인스턴스의 불투명 선언도 같은 항을 가리킵니다.
`Right`를 `Pointed(false)`로 바꾸면 `same` 증명이 실패합니다.
`pub module`로 인스턴스를 공개할 수도 있고, 매개변수화된 모듈을 공개해서
다른 파일에서 인자를 고르게 할 수도 있습니다.

증명도 모듈 인자가 될 수 있습니다. [함자 예제](functors.md)에서는
`map`과 그 항등 및 합성 법칙을 모듈에 넘깁니다. 모듈 안에서 증명한
왕복 변환 법칙을 여러 자료구조에 적용할 수 있습니다.

## 여러 증명에서 한 선언 공유하기

다시 공개해도 원래 선언을 가리킵니다. 같은 선언을 두 경로로 가져와도 타입이
새로 생기거나 같은 증명을 두 번 검사하지 않습니다. 모듈 안에서 다른 모듈의 타입을 참조할 수도 있습니다.

```jihoop check
module Colors {
    pub type Light = Red | Green
}
module Panel {
    pub def initial : Colors.Light { Colors.Red }
}
theorem one : Path(Colors.Light, Panel.initial, Colors.Red) { refl }
```

다른 모듈에서 독립적으로 선언한 타입은 이름이 같아도 구별됩니다. 예를 들어
`a.Box`가 필요한 자리에 필드가 똑같은 별개의 `b.Box`를 넘길 수 없습니다.
이름이 겹치면 진단과 `emit-core` 출력에 소스 경로가 함께 나옵니다.

## 수정한 부분만 다시 검사하기

리눅스에서는 `jihoop check --watch demo.jhp`를 실행하고 파일이나 의존성을
수정해 보세요. 검사할 때마다 재사용한 모듈 수가 나옵니다. 편집기에서
표준 입력으로 요청하려면 `jihoop check --incremental demo.jhp`를 실행한 뒤
저장할 때마다 줄 바꿈을 보내세요. 캐시 수명, 오류 복구와 WASI 지원은
[검사 세션](compiler.md#검사-세션)에서 설명합니다.

## include로 구현 나누기

비공개 이름을 여러 파일에서 함께 쓸 때는 `include "part.jhp"`를 씁니다.
조각 파일은 자신을 불러온 모듈에서 나중에 선언하는 함수를 부를 수 있고,
그 모듈도 조각의 함수를 부를 수 있습니다. [컴파일러](../../compiler/main.jhp)는
서로 호출하는 처리 단계를 이렇게 나눕니다.
[네이티브 예제](../../examples/native/start.jhp)에서는 아키텍처별 어셈블리를
고르는 데 사용합니다.

조각 파일의 최상위에는 `pub` 선언을 둘 수 없습니다. 빌드 한 번에 파일 하나는 모듈
하나에만 속합니다. 같은 모듈에서 같은 파일을 여러 번 포함해도 한 번만
읽습니다. 한 파일에 `import`와 `include`를 섞어 쓰거나 순환 참조를 만들면
오류입니다. `main`과 직접 정의한 `_start`는 루트 모듈에서 찾습니다.

두 구문 모두 그 구문이 적힌 파일을 기준으로 상대 경로를 해석하며
[타깃별 파일 선택 규칙](targets.md#소스-선택과-검증)을 따릅니다.
가져온 모듈에서 사용하지 않는 증명도 모두 검사합니다.
진입점이 없는 모듈은 `jihoop check --lib file.jhp`로 검사하세요.
