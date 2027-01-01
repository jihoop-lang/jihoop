# Jihoop 0.32의 파일 모듈

[English](modules.md) · [시작하기](../README.ko.md) · [언어 안내서](language.ko.md)

[나침반](../examples/modules/compass.jhl) 모듈은 방향을 나타내는 타입과
정리를 공개합니다. [경로](../examples/modules/route.jhl) 모듈은 그 정리를
다시 공개하고 방향을 바꾸는 함수에 별칭을 붙입니다.
[프로그램](../examples/modules/main.jhl)은 두 모듈을 이용해 목적지가 남쪽임을
증명하고 `south`를 출력합니다.

`out`에 컴파일러를 준비한 뒤 저장소 최상위 디렉터리에서 다음 명령을
실행하세요. Windows의 실행 파일은 `out/jihoop.exe`입니다.

```sh
out/jihoop check examples/modules/main.jhl
out/jihoop prove examples/modules/main.jhl
out/jihoop run examples/modules/main.jhl
```

`check`는 성공하면 아무것도 출력하지 않습니다. `prove`는
`proved 2 theorems in 3 files`를 출력합니다. `theorem`과 `lemma`를
모두 세며, 정리가 하나 이상 있어야 성공합니다.

## 파일 하나로 시작하기

```sh
out/jihoop build -o out/direction examples/modules/main.jhl
out/direction
out/jihoop run examples/modules/main.jhl -- "두 단어" ""
```

진입 파일을 지정하면 Jihoop이 `import`를 따라가며 필요한 로컬 파일을
읽습니다. 여러 파일이 같은 모듈을 가져와도 정규화한 이름이 같으면 한 번만
검사합니다. 같은 디렉터리에 있어도 참조하지 않은 파일은 읽지 않습니다.

`run`은 현재 시스템에서 실행할 프로그램을 컴파일합니다. `--` 뒤의 인자를
프로그램에 전달하고 표준 입력은 프로그램이 읽도록 둡니다. 종료 상태도
그대로 돌려줍니다. 위 예제에서는 빈 문자열까지 인자 두 개를 전달합니다.
나침반 프로그램은 두 인자를 사용하지 않습니다. 시스템별 실행 방식은
[빌드 대상 안내](targets.ko.md)에서 확인하세요.

다른 플랫폼용 코드를 생성하려면 `build`나 `object`에
`--target TARGET`을 지정하세요. `out/jihoop targets`로 지원하는 호스트를,
`out/jihoop targets kernel`로 부팅 가능한 대상을 확인할 수 있습니다.
진입 파일을 명시하면 기본 출력은 표준 출력입니다. 파일로
저장할 때는 `-o NEW`에 새 경로를 지정하세요. Windows에서는 첫 번째 예제에
`-o out/direction.exe`를 쓰세요.

## 프로젝트 설정

Jihoop은 작업 디렉터리의 `jihoop.project`를 읽습니다. 이 파일에서
기본 진입 파일과 출력 이름, 테스트 디렉터리, 로컬 패키지 경로를
지정할 수 있습니다. 다음은 나침반 프로그램을 기본 진입점으로 지정한 예입니다.

```text
entry "examples/modules/main.jhl"
output "out/direction"
tests "tests"
tests "tests/regression"
package libmath "../libmath"
```

파일 인자 없이 `check`, `prove`, `run`, `lock`이나 코드 생성 명령을 실행하면
기본 진입 파일을 사용합니다. `output` 설정은 기본 진입 파일로 호스트용
`build`를 실행할 때만 적용되고, `-o`를 직접 지정하면 그 경로가 우선합니다.
기본 진입 파일과 파일 인자가 모두 없으면 `check`, `prove`, `build`는 표준 입력에서 `.jhl`을
읽습니다. 프로젝트 안에서도 진입 파일 자리에 `-`를 쓰면 표준 입력에서
소스를 읽습니다. `run -`은 표준 입력을 컴파일에 사용하므로 프로그램이
입력을 받아야 할 때는 파일 이름을 지정하세요. 소스 잠금은 디스크에
저장된 파일에 적용합니다.

`out/jihoop lock`은 선택한 소스를 검사하고 각 파일의 경로와 SHA-256
해시를 `jihoop.lock`에 기록합니다. `check`, `prove`, `build`, `run`에
`--locked`를 쓰면 소스가 기록과 일치할 때만 진행합니다. 진입 파일과
파일 순서도 같아야 합니다. `out/jihoop lock -o NEW`로 변경된 기록을
새 파일에 저장해 기존 파일과 비교할 수 있습니다.

## 로컬 패키지

`--package NAME DIR`은 `@NAME/`으로 시작하는 가져오기 경로를 로컬
디렉터리 `DIR`에 연결합니다. 예를 들어 Jihoop과 같은 상위 디렉터리에
[libmath의 830b61f 버전](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)을
두면 [`.jhl` 예제](../examples/libmath.jhl)에서 `@libmath/algebra/f2.jhp`를
바로 가져올 수 있습니다.

```sh
out/jihoop check --package libmath ../libmath examples/libmath.jhl
printf '1\n' | out/jihoop run --package libmath ../libmath examples/libmath.jhl
out/jihoop run --package libmath ../libmath ../libmath/examples/switches.jhp
```

`.jhl` 예제는 `0 1`을 출력하고, libmath의 원본 예제는 `false true false`를
출력합니다. 지원하는 문법은 [순수 `.jhp` 소스](pure.ko.md)를 참고하세요.

패키지가 여러 개면 `--package`를 반복해서 쓰세요. 이름은 영문자나 `_`로
시작하고, 그 뒤에는 숫자와 `-`도 쓸 수 있습니다. 프로젝트 파일에서는
`-`가 들어간 이름을 따옴표로 감싸세요. 같은 이름을 명령줄 안에서 두 번
지정하거나 프로젝트 파일 안에서 두 번 지정할 수 없습니다. 명령줄 설정이
프로젝트 설정보다 우선합니다. 둘 다 `std`를 지정하지 않으면 Jihoop이
`@std/`를 설치된 표준 라이브러리에 연결합니다. `out/jihoop path std`로
위치를 확인하세요. 컴파일러는 로컬 파일만 읽으며 의존성을 다운로드하거나
빌드 스크립트를 실행하지 않습니다.

상대 경로로 지정한 패키지 디렉터리의 기준은 현재 작업 디렉터리입니다.
`@NAME/` 뒤의 경로를 정규화한 결과는 지정한 디렉터리 안에 있어야 합니다.
이후 각 파일의 상대 경로는 그 파일이 있는 디렉터리를 기준으로 계산합니다.
오류에는 실제로 읽은 경로가 표시됩니다.

## 공개 범위

```jhl
pub data Direction = North | East | South | West

def right(d: Direction): Direction =
    match d with North => East, East => South, South => West, West => North end

pub def reverse(d: Direction): Direction = right(right(d))
```

`.jhl` 파일에서 `import`, `pub`, `private`, `module`, `mutual` 중 하나라도
선언하면 그 파일에 독립된 이름 공간이 생깁니다. 중괄호 문법의 `.jhp` 파일에는 항상 독립된 이름 공간이
있습니다. 이때 `pub`을 붙인 선언만 다른 파일에서 가져올 수 있습니다.
공개한 `data`의 생성자와 레코드의 필드도 함께 공개됩니다.
위의 `right`는 나침반 안에서만 보이지만, 다른 모듈도 `reverse`를 사용해
계산할 수 있습니다. 타입 검사 중에 정의를 펼치지 않도록 하려면
`pub opaque`로 검사한 뒤 본문을 숨기세요.

모든 import는 첫 선언 앞에 둡니다. 파일 경로는 따옴표로 감쌉니다.
`as`는 이름 공간에 별칭을 붙이고, 중괄호는 지정한 이름만 가져오고,
`*`는 공개된 이름을 모두 가져옵니다.

| 문법 | 사용법 |
| --- | --- |
| `import "compass.jhl" as c` | `c.Direction`과 `c.reverse(c.North)`를 쓸 수 있습니다. 패턴에는 `c.West`처럼 씁니다. |
| `import "compass.jhl" { Direction, North, reverse as turnBack }` | `turnBack(North)`처럼 씁니다. 필요한 생성자도 직접 선택하세요. |
| `import "compass.jhl" *` | 모든 공개 선언을 원래 이름으로 가져옵니다. |
| `pub import "compass.jhl" as c` | 이 파일을 `m`으로 가져온 프로그램은 `m.c.reverse(m.c.North)`를 쓸 수 있습니다. |

어떤 import에도 `pub`을 붙여 다시 공개할 수 있습니다. 같은 선언을
여러 경로로 가져오면 하나의 선언으로 취급합니다. 서로 다른 선언을
같은 이름으로 가져오면 거부합니다. 이때는 별칭으로 구분하세요.
함수의 인자가 이름 공간과 같은 이름이면 인자가 우선합니다.
`def read(c: Box): U64 = c.x`의 점은 레코드 인자의 필드를 선택합니다.

중괄호 문법의 `.jhp` 파일에서는 `List`, `nil`, `cons`, `same` 같은 내장 이름보다
해당 파일에서 선언하거나 가져온 이름, 지역 변수가 우선합니다.
예를 들어 `List(A)`는 사용자가 정의한 타입 족을 가리킬 수 있습니다.
`.jhl`에서 이 이름들을 가져오려면 `l.List(A)`, `l.nil(A)`처럼 이름 공간을
앞에 붙이거나 `import "list.jhp" { List as Seq, nil as Nil, cons as Cons }`처럼
별칭을 쓰세요. 내장 리스트는 그대로 `List[A]`와 `nil[A]()`로 씁니다.

## 소스 입력

필요한 소스 전체를 직접 지정하려면 첫 파일 이름 앞에 `--`를 쓰세요.
다음 두 명령은 모듈 세 개를 명시적으로 전달합니다.

```sh
out/jihoop check -- examples/modules/*.jhl
out/jihoop build -o out/compass-app -- examples/modules/*.jhl
```

이 형식에서는 프로젝트 설정과 기본 패키지 경로를 적용하지 않으며 가져올
파일도 자동으로 찾지 않습니다. 패키지 경로가 필요하면 `--` 앞에
`--package`를 쓰세요. 각 소스를 한 번씩만 지정하세요. 파일 모듈의 순서는
자유롭습니다. 비공개 정의와 프로그램에서 직접 쓰지 않는 정리도 모두
검사합니다. `run`에서는 `--` 뒤에 실행할 프로그램의 인자를 씁니다.

## 프로그램 진입점 선택

Jihoop은 파일 최상위의 `def`를 이름으로 선택하고 그 함수의 타입을
검사합니다. 비공개 정의도 후보에 포함합니다. 선택한 이름으로 정의한
함수가 둘 이상이면 오류입니다.

| 명령 | 진입점 |
| --- | --- |
| 호스트용 `build`, `run` | `main`을 우선합니다. 없으면 `step`과 `driver` 중 하나만 있어야 합니다. |
| `build --target x86_64-multiboot`, `build --target aarch64-virt` | `kernel`이 있으면 `kernel`, 없으면 `main` |
| `object` | `main` |

호스트에서 실행하는 프로그램의 `main`은 대화형 입출력을 위해 `Process`를,
바이트 스트림을 위해 `Transition`을 반환할 수 있습니다.
[한 줄 읽기 예제](../examples/tool.jhl)는 `Process`를,
[줄바꿈 변환 예제](../examples/stream.jhl)는 `Transition`을 반환하는 `main`을 정의합니다.
두 예제 모두 `run`으로 바로 실행할 수 있습니다.

```sh
printf 'one\ntwo\n' | out/jihoop run examples/tool.jhl
printf 'left\r\nright\r' | out/jihoop run examples/stream.jhl
```

첫 번째 명령은 `one`을 출력합니다. 두 번째 명령은 `left`와 `right`를
한 줄씩 출력하고, 각 줄은 LF로 끝납니다.

## 가져오기 경로 해석

상대 경로의 기준은 `import`를 쓴 파일의 디렉터리입니다. 모든 플랫폼에서
가져오기 경로를 쓸 때는 `/`로 구분하세요. `/`로 시작하는 경로나 패키지를
지정하지 않은 `@NAME/` 경로는 그대로 사용합니다. 예를 들어 `math` 패키지를
지정하지 않았다면 `import "@math/field.jhl" as field`는 작업 디렉터리에서
`@math` 디렉터리를 찾습니다. 소스를 직접 지정할 때는 `@math/field.jhl`도
목록에 넣어야 합니다.

컴파일러는 연속된 슬래시와 `.`, `..`를 경로 문자열에서 정리합니다.
경로 두 개를 비교할 때 심볼릭 링크를 따라가지 않으며 절대 경로와 상대
경로는 별개로 취급합니다. 모듈 누락, 명시한 목록에서 정규화한 모듈
경로의 중복, 순환 참조는 오류입니다.

선언 본문을 검사하지 않고 직접 가져오는 파일만 확인하려면
`out/jihoop imports examples/modules/main.jhl`을 실행하세요.
컴파일러와 같은 구문 분석기로 `import`를 읽고 입력 순서대로 파일마다
레코드 하나를 출력합니다. 레코드에는 정규화한 소스 이름, 직접 가져오는
파일의 정규화한 이름들, 마지막에 빈 필드 하나가 들어갑니다.
파일 이름은 가져오는 순서대로 나열하고 모든 필드는 NUL 바이트로
끝냅니다. 따라서 `import`가 없어도 파일 이름 뒤에 NUL이 두 번 나옵니다.

## 기존 프로그램

`import`, 공개 범위 표시, `module` 블록, `mutual` 그룹이 없는 `.jhl` 파일은
이름 공간을 공유합니다. 입력 전체가 이런 파일이면 컴파일러를 빌드할 때처럼 파일
사이에 줄바꿈을 하나씩 넣고 합칩니다. 모듈과 함께 사용할 때는 각 파일의
선언이 파일 안에서 끝나야 합니다. 기존 파일끼리는 서로의 이름을 볼 수 있고,
모듈에서는 각 파일이 직접 선언한 이름을 가져올 수 있습니다. 한 파일의 모든
이름을 비공개로 두려면 한 선언에 `private`를 붙이세요. 처음 공개할 선언에
`pub`을 붙여도 파일 범위가 적용됩니다.
기존 파일이 `import` 없이 다른 파일을 참조한다면 `out/jihoop check -- FILE1 FILE2`로
두 파일을 함께 지정하거나 시작 파일에서 둘 다 가져오세요.

## 중첩 이름 공간

`module` 블록으로 한 파일 안의 정의를 묶을 수 있습니다. 블록의
멤버는 파일에서 가져온 이름, 같은 블록의 다른 멤버, 바깥 범위의
선언을 참조할 수 있습니다. 블록과 멤버의 공개 여부는 각각 정합니다.
아래 예제에서 사용자는 `Offset.Example.read(2)`를 호출할 수 있습니다.
`base`는 `Offset` 안과 그 하위 블록에서만 사용할 수 있습니다.

```jhl
pub module Offset {
    def base(): U64 = 40
    pub module Example {
        pub def read(n: U64): U64 = base() + n
    }
}

theorem answer(): Path(U64, Offset.Example.read(2), 42) = refl
```

다른 파일에서 `import "offset.jhl" { Offset as O }`로 이름 공간을
가져오면 `O.Example.read(2)`를 쓸 수 있습니다. `pub import`는 이름을
그대로 유지하거나 별칭을 붙여 다시 공개합니다. 서로 다른 이름
공간에서 같은 이름으로 선언한 자료형은 각각 독립된 타입입니다.
이름 공간 안에서 정의한 `main`은 진입점이 될 수 없습니다. 비공개 멤버와
사용하지 않는 증명도 모두 검사합니다.

[저장소 예제](../examples/namespaces/store.jhl)는 이름 공간 안에
`pub mutual` 블록을 선언합니다. [사용 예제](../examples/namespaces/main.jhl)는
이름 공간을 붙인 생성자로 패턴 매칭을 합니다. 두 자료형의 `return`
절을 명시하고 필드와 인덱스에 대한 귀납 가정을 사용합니다.

```sh
out/jihoop check examples/namespaces/main.jhl
out/jihoop run examples/namespaces/main.jhl
```

프로그램은 `42`를 출력합니다. 네이티브 `.jhl` 파일과 순수 `.jhp`
파일 모두 일반 모듈 블록과 `mutual` 블록을 지원합니다. 각 블록의
식과 바인더는 해당 파일의 문법을 따릅니다. 파일을 가져오는
`import`는 첫 선언 앞에 둡니다.

## 매개변수가 있는 모듈

여러 정의와 증명에서 똑같은 매개변수를 쓴다면 모듈에 한 번만 선언할 수
있습니다. 각 매개변수의 타입은 앞선 매개변수에 의존해도 됩니다.
[선택 모듈](../examples/namespaces/choice.jhl)은 같은 타입의 값 두 개를 받아
조건에 맞는 값을 돌려줍니다. 아래는 이 모듈을 줄인 예입니다.

```jhl
pub module Choice[A: Type](yes: A, no: A) {
    def pick(b: Bool): A = if b then yes else no
    pub def read(b: Bool): A = pick(b)
    pub theorem whenFalse(): Path(A, read(false), no) = refl
}

module Invert = Choice(false, true)
module Label = Choice[Bytes]("urgent", "normal")
theorem defaultLabel(): Path(Bytes, Label.read(false), "normal") = Label.whenFalse()
```

`Choice(false, true)`에서는 `A = Bool`로 추론합니다. 인자를 직접 주려면
대괄호를 씁니다. 대괄호 안의 인자만 필요한 경우에도
`module Text = Identity[Bytes]()`처럼 끝에 괄호를 붙이세요.
모듈과 각 멤버에 서로 다른 우주 수준과 암시적 매개변수를 선언할 수 있습니다.
[실행 예제](../examples/choices.jhl)의 `Queue.map`은 출력에 쓸 함수의
반환 타입을 추론합니다.

```sh
printf '!hello\n' | out/jihoop run examples/choices.jhl
```

실행하면 `!urgent !hello`와 줄바꿈이 출력됩니다. 실행 파일에서는 일반
함수로 동작하므로 별도의 모듈 객체가 필요하지 않습니다.

`Label`처럼 인자를 준 인스턴스를 통해 공개 멤버를 사용합니다. 도우미 함수
`pick`은 비공개로 남습니다. 다른 파일에서 인자를 선택하게 하려면
`pub module Choice...`로 모듈을 공개하세요. 특정 인스턴스만 공개하려면
`pub module Label = Choice(...)`처럼 선언합니다. 모듈과 인자가 우주 수준까지
모두 같으면 두 인스턴스의 `opaque` 멤버는 같은 정의를 가리킵니다.
타입을 비교할 때도 `opaque`의 본문은 펼치지 않습니다.

검사기는 사용하지 않는 증명을 포함해 모든 매개변수, 인스턴스, 멤버를
검사합니다. 매개변수가 있는 모듈 안에는 `def`, `theorem`, `opaque`를
선언할 수 있고 네이티브 파일에서는 `lemma`도 쓸 수 있습니다. 자료형,
중첩 모듈, 재귀 함수는 바깥 범위에 두세요. 인스턴스나 멤버를 거치는
순환 참조는 거부합니다. `import`는 파일 맨 앞에 둡니다. [`out/jihoop port`](port.ko.md)는
모듈 선언과 인스턴스를 보존하고 생성한 소스 전체를 다시 검사합니다.
