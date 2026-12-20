# 라이브러리 레퍼런스

찾는 선언의 이름을 검색하거나 아래에서 모듈을 선택하세요.
각 모듈 페이지에는 그 파일이 직접 가져오는 모듈과 공개한 선언이 나옵니다.
가져온 모듈 옆의 `pub`은 [다시 공개한 이름](modules.md#공개할-이름-정하기)이
있다는 표시입니다. 이름 옆의 소스 링크를 누르면 구현이 시작되는 줄로 이동합니다.

`*`는 해당 모듈의 공개 이름 전체를 뜻합니다.
[표준 라이브러리의 진입점](../../lib/std/mod.jhp)에 나오는 `as io`처럼
별칭을 붙이면 그 이름으로 모듈을 사용할 수 있습니다.

## 선언 읽기

[option.jhp](../../lib/std/option.jhp)의 `map` 타입을 살펴봅시다.

```text
pub fn map(comptime T: type, comptime U: type, x: Option(T), comptime f: fn(T) -> U) -> Option(U)
```

입력에는 `T`가, 출력에는 `U`가 들어갑니다. `T`를 받아 `U`를 돌려주는
함수를 넘기면 컴파일러가 입력값과 함수에서 두 타입을 추론합니다.
아래 예제에서는 정수를 불리언으로 변환합니다.

```jihoop run
import "@std/io.jhp" { println }
import "@std/option.jhp" { None, Some, map, value_or }

fn positive(n: i64) -> bool { n > 0 }

fn main() {
    let answer = Some(42) |> map(positive) |> value_or(false)
    println(if answer { "yes" } else { "no" })
}
```

`Some(42)`를 `None`으로 바꿔 보세요. 이번에는 `value_or`의 기본값이
결과가 됩니다. 특수화 과정은
[타입과 함수를 인자로 전달하기](language.md#타입과-함수를-인자로-전달하기)에서
다룹니다.

## 로컬에서 검사하기

설치한 `bin/`과 `docs/` 옆의 `lib/`에서 소스를 읽을 수 있습니다.
`main`이 없는 라이브러리 파일을 검사하려면 `jihoop check --lib FILE.jhp`를 실행하세요.
수학 정리의 선언과 소스는 [libmath 레퍼런스](https://jihoop-lang.github.io/libmath/docs/ko/api/)에서 볼 수 있습니다.
