# Jihoop Lambda의 파일 모듈

[English](modules.md) · [언어 안내서](README.ko.md)

경로를 계산하는 모듈은 나침반이 방향을 바꾸는 방식을 몰라도 됩니다.
저장소 루트에서 [나침반](examples/modules/compass.jhl),
[경로](examples/modules/route.jhl), [프로그램](examples/modules/main.jhl)을
함께 검사하고 실행해 보세요.

```sh
out/jihoop-lambda check -- lambda/examples/modules/*.jhl
out/jihoop-lambda -o out/direction -- lambda/examples/modules/*.jhl
out/direction
```

출력은 `south`입니다. 나침반 모듈에서 공개한 정리를 써서 프로그램의
목적지가 남쪽이라는 사실까지 검사합니다.

## 공개 범위

```jhl
pub data Direction = North | East | South | West

def right(d: Direction): Direction =
    match d with North => East, East => South, South => West, West => North end

pub def reverse(d: Direction): Direction = right(right(d))
```

`import`, `pub`, `private` 중 하나라도 쓰면 그 파일에 독립된 이름 공간이
생깁니다. 이때 `pub`을 붙인 선언만 다른 파일에서 가져올 수 있습니다.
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

## 소스 입력

네이티브 컴파일러는 `--` 뒤에 나열한 파일을 이름과 내용이 담긴 불변
목록으로 받습니다. 필요한 파일을 한 번씩만 지정하세요. 순서는 자유롭습니다.
컴파일러는 비공개 정의와 프로그램에서 직접 쓰지 않는 정리를 포함해 모든
선언을 검사합니다. 실행 파일은 `def main`이 하나만 있어야 합니다.
`stream`에서는 `def step`이 하나만 있어야 합니다. 비공개 함수도 후보에 포함됩니다.

상대 경로의 기준은 import를 쓴 파일의 디렉터리입니다. 절대 경로와
`@`로 시작하는 이름은 입력 목록에서 직접 찾습니다.
`import "@math/field.jhl" as field`를 쓰려면 `@math/field.jhl`이라는
입력을 함께 지정하세요. 패키지 저장소나 네트워크를 조회하지 않습니다.
연속된 슬래시와 `.`, `..`는 경로 문자열에서 정리하며, 두 경로가 같은지 비교할 때
심볼릭 링크를 따라가지 않습니다. 입력 누락, 정규화한 경로의 중복,
순환 import를 오류로 처리합니다.

## 기존 프로그램

import나 공개 범위 표시가 없는 기존 파일들은 이름 공간을 공유합니다.
입력 전체가 이런 파일이면 컴파일러를 빌드할 때와 마찬가지로 파일
사이에 줄바꿈을 하나씩 넣고 합칩니다. 모듈과 함께 사용할 때는 각 파일의
선언이 파일 안에서 끝나야 합니다. 기존 파일끼리는 서로의 이름을 볼 수 있고,
모듈에서는 각 파일이 직접 선언한 이름을 가져올 수 있습니다. 한 파일의 모든
이름을 비공개로 두려면 한 선언에 `private`를 붙이세요. 처음 공개할 선언에
`pub`을 붙여도 파일 범위가 적용됩니다.
