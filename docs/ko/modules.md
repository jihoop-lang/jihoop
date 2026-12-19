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

## 패키지와 파일 가져오기

`import std.io`는 `@std/io.jhp`를 찾아 마지막 부분인 `io`를 모듈 이름으로
씁니다. `import std`는 [@std/mod.jhp](../../lib/std/mod.jhp)를 가져옵니다.
이 파일이 공개하는 하위 모듈 다섯 개를 통해 `std.io.println`이나
`std.option.map`을 호출할 수 있습니다. 따옴표를 쓴
`import "@std" as std`도 같은 파일을 가리킵니다.

패키지의 대표 파일을 거치지 않고 여러 파일을 선택하려면 패키지 이름 뒤에
경로를 묶어 적으세요. 각 경로를 개별적으로 가져오는 것과 같습니다.
경로 사이는 쉼표나 줄 바꿈으로 구분하고, 경로마다 별칭, 이름 목록 또는
`*`를 붙일 수 있습니다.

```text
import libmath {
    algebra.group { Group, mul }
    data.nat as n
    foundations.cubical { sym }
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

`fn`, `const`, `struct`, `type`, `def`, `opaque`, `theorem`, `hit`과
`mutual` 블록 전체에 `pub`을 붙일 수 있습니다. 합 타입과 고차 귀납 타입을
공개하면 생성자도 공개됩니다. 공개 범위는 이름에 적용됩니다. 공개한
레코드의 필드에는 계속 접근할 수 있고 `pub opaque`의 본문은 변환 검사에서
펼쳐지지 않습니다.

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

## 매개변수화된 모듈

`module` 블록은 자체 비공개 이름을 가지며 바깥 범위의 선언을 볼 수 있습니다.
이름 공간을 공개하려면 `pub module`을 씁니다. 일반 모듈 안에는 다른 모듈이나
런타임 선언도 둘 수 있습니다. 매개변수가 있는 모듈에서는 `def`, `theorem`,
`opaque`가 공통 매개변수와 그 타입에 대한 가정을 공유합니다.
파일을 가져오는 `import`는 파일 최상위에 둡니다. 멤버 안에서 그 이름을
직접 쓰거나 본문 안에서 `open`으로 열 수 있습니다.

[groups.jhp](../../examples/modules/groups.jhp)에서는 임의의 군에 대한
단위원 법칙을 `GroupTheory` 안에서 한 번 검사합니다. 정수의 덧셈군을
넣으면 `Integers.square`는 정수를 두 배로 만드는 함수가 됩니다. 원소가
두 개인 덧셈군에서는 어느 원소든 두 번 더하면 0입니다.

```jihoop run
import std.io
import libmath {
    algebra.group as group
    algebra.f2 { f2Add }
    algebra.intgroup { integerGroup }
    data.integer { Int, intZero, up }
}

// The same definitions and unit law work for every group.
module GroupTheory[A: Type](G: group.Group(A)) {
    pub def square(x: A) -> A { group.mul(G, x, x) }

    pub def cube(x: A) -> A {
        open group { mul }
        mul(G, square(x), x)
    }

    pub theorem squareUnit : Path(A, square(group.unit(G)), group.unit(G)) {
        open group
        unitMul(G, unit(G))
    }
}

module Integers = GroupTheory(integerGroup)
module Bits = GroupTheory(fst(f2Add))

def twice(x: Int) -> Int { Integers.square(x) }
theorem twiceZero : Path(Int, twice(intZero), intZero) { Integers.squareUnit }
theorem twiceOne : Path(Int, twice(up(intZero)), up(up(intZero))) { refl }
theorem bitZero : Path(Bool, Bits.square(false), false) { Bits.squareUnit }

fn main() {
    open Bits
    io.println(if square(true) { "1 + 1 = 1" } else { "1 + 1 = 0" })
    io.println(if cube(true) { "1 + 1 + 1 = 1" } else { "1 + 1 + 1 = 0" })
}
```

`twiceZero`와 `bitZero`는 같은 증명 `squareUnit`을 두 군에 각각 적용합니다.
`twiceOne`은 정수에서 1을 두 번 더한 결과가 2임을 확인합니다.
프로그램은 `1 + 1 = 0`과 `1 + 1 + 1 = 1`을 출력합니다. 인스턴스에서는
공개한 멤버만 볼 수 있습니다. 실행 전에 사용하지 않은 증명을 포함한 모든
멤버를 검사합니다. 모듈 자체는 런타임 객체를 만들지 않습니다.

`GroupTheory(integerGroup)`처럼 첫 번째 일반 인자로 대괄호 안의 매개변수를
추론할 수 있습니다. 추론이 어려우면 `GroupTheory[Int](integerGroup)`처럼
직접 지정하세요. 매개변수의 타입은 앞에 나온 매개변수에 의존할 수 있습니다.
모듈과 개별 멤버에 각각 우주 매개변수를 둘 수 있습니다.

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

## 여러 증명에서 한 선언 공유하기

다시 공개해도 원래 선언을 가리킵니다. 같은 선언을 두 경로로 가져와도 타입이
새로 생기거나 같은 증명을 두 번 검사하지 않습니다. 아래의 `n.Nat`과
`data.jhp`가 공개하는 `Nat`은 같은 타입입니다.

```jihoop check
import "@libmath/data/nat.jhp" as n
import "@libmath/data.jhp" { Nat, suc as next }

theorem one : Path(Nat, n.suc(n.zero), next(n.zero)) { refl }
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
