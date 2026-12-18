# 모듈과 공개 범위

소스 파일 하나를 모듈로 쓸 수 있습니다. `as`로 모듈에 이름을 붙이고 `.`으로
공개된 선언을 선택하세요. 아래 예제에는 `map`이 두 개 있습니다. 직접 작성한
함수는 정수를 두 배로 만들고 라이브러리 함수는 그 연산을 `Option` 안의 값에
적용합니다.

```jihoop run
import "@std/io.jhp" as io
import "@std/option.jhp" as opt

fn map(n: i64) -> i64 { n * 2 }

fn main() {
    let answer: opt.Option(i64) = opt.Some(21) |> opt.map(map)
    io.print_int(opt.value_or(answer, 0))
    io.println("")
}
```

실행 결과는 `42`입니다. 라이브러리의 이름을 쓰려면 먼저 가져와야 합니다.
같은 디렉터리의 파일이나 [패키지 의존성](packages.md)에도 같은 문법을 씁니다.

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
모듈 별칭 자체는 그 모듈 안에서만 씁니다.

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

## include로 구현 나누기

비공개 이름을 여러 파일에서 함께 쓸 때는 `include "part.jhp"`를 씁니다.
조각 파일은 자신을 불러온 모듈에서 나중에 선언하는 함수를 부를 수 있고,
그 모듈도 조각의 함수를 부를 수 있습니다. [컴파일러](../../compiler/main.jhp)는
서로 호출하는 처리 단계를 이렇게 나눕니다.
[네이티브 예제](../../examples/native/start.jhp)에서는 아키텍처별 어셈블리를
고르는 데 사용합니다.

조각 파일에는 `pub` 선언을 둘 수 없습니다. 빌드 한 번에 파일 하나는 모듈
하나에만 속합니다. 같은 모듈에서 같은 파일을 여러 번 포함해도 한 번만
읽습니다. 한 파일에 `import`와 `include`를 섞어 쓰거나 순환 참조를 만들면
오류입니다. `main`과 직접 정의한 `_start`는 루트 모듈에서 찾습니다.

두 구문 모두 그 구문이 적힌 파일을 기준으로 상대 경로를 해석하며
[타깃별 파일 선택 규칙](targets.md#소스-선택과-검증)을 따릅니다.
가져온 모듈에서 사용하지 않는 증명도 모두 검사합니다.
진입점이 없는 모듈은 `jihoop check --lib file.jhp`로 검사하세요.
