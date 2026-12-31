# 프로젝트와 패키지

리눅스, macOS, Windows에서 [jihoop](../../README.md#get-the-compiler)을 사용해 봅시다.
소스 파일 하나는 프로젝트나 라이브러리가 없어도 컴파일할 수 있습니다.

`jihoop init --checked hello`를 실행하면 `.jihoop` 프로그램과 증명, [순수한
패키지 선언](project.md)을 만듭니다. `jihoop -C hello ci --offline`으로 확인하세요.
아래에서는 `.jhp` 시스템 프로그램을 만듭니다.

## 설치된 라이브러리

[리눅스 설치 프로그램](https://jihoop-lang.github.io/jihoop/#install)은
컴파일러, 설명서와 라이브러리 두 개를 설치합니다. `lib/` 아래의 각 디렉터리에
가져오기 경로의 첫 부분이 대응합니다.

| 디렉터리 | 예제 | 내용 |
| --- | --- | --- |
| `lib/std/` | `import "@std/io.jhp" as io` | 이식 가능한 함수와 레코드, Option과 Result |
| `lib/libjihoop/` | `import "@libjihoop/platform.jhp" as os` | 런타임과 타깃별 연산 |

10진수 출력에는 `import std.number`, 유니코드 스칼라 읽기에는
`import std.utf8`을 씁니다. [라이브러리 레퍼런스](api.md)에서 크기 제한이
있는 파일 읽기, 환경 변수와 리눅스 전용 모듈도 살펴볼 수 있습니다.

두 라이브러리는 단일 파일에서도 프로젝트에서도 쓸 수 있습니다.
가져오기 문법은 [모듈과 공개 범위](modules.md)를 참고하세요.
바로 [첫 애플리케이션](#애플리케이션-만들기)부터 시작해도 됩니다.

`./bootstrap/stage1`로 빌드했다면 저장소 안의 [라이브러리](../../lib/)와 설명서를
사용하세요. 저장소 최상위 디렉터리에서 다음을 실행합니다.

```sh
export PATH="$PWD/out:$PATH"
```

네이티브 호스트는 실행 파일을 기준으로 `../lib/`와 `../docs/`를 찾습니다.
리눅스와 macOS에서는 심볼릭 링크의 실제 경로를 사용합니다. 수동으로 설치할 때는 세 디렉터리를
함께 두세요. 컴파일러만 있다면 다음처럼 버전이 맞는 저장소를 가리키면 됩니다.

```sh
export JIHOOP_LIB="$PWD/lib"
export JIHOOP_DOCS="$PWD/docs"
```

이 설정은 설치된 파일보다 우선합니다. 환경 변수를 해제하면 기본값으로
돌아갑니다. `JIHOOP_LIB`는 `std/`와 `libjihoop/`를 담은
디렉터리를 가리킵니다.
[WASI](#wasi-컴파일러)에서는 필요한 디렉터리를 미리 열어야 합니다.

Windows에서는 심볼릭 링크 권한 없이도 별도로 설치한 라이브러리를 연결할 수
있습니다. `lib/NAME`이 없으면 컴파일러가 일반 파일 `lib/NAME.path`에서 줄바꿈
없는 UTF-8 절대 경로 하나를 읽습니다. 최대 두 번까지 경로 파일을 따라가므로
라이브러리를 업데이트해도 도구를 다시 빌드할 필요가 없습니다. 프로젝트의
의존성이 우선하고 `std`와 `libjihoop`에는 경로 파일을 사용하지 않습니다.

수학 라이브러리를 쓰려면 프로젝트 안에서 다음 명령을 실행하세요.
[libmath 문서](https://jihoop-lang.github.io/libmath/docs/ko/math/)의 예제처럼 `@libmath/` 경로로 가져올 수 있습니다.

```sh
jihoop add libmath git https://github.com/jihoop-lang/libmath.git branch main
jihoop fetch
```

## 애플리케이션 만들기

```sh
jihoop init hello
cd hello
jihoop run
jihoop test
jihoop build
out/hello
```

두 번 모두 `Hello, jihoop!`가 출력됩니다. 함께 생성된 [테스트](testing.md)는
이 인사말을 검사합니다. `jihoop ci`를 실행하면 [`ci.jhp`에 적은 순서](tasks.md)대로
애플리케이션을 검사하고 테스트한 다음 빌드합니다.

현재 디렉터리에서 시작하려면 `jihoop init`의 디렉터리 인자를 생략하세요.
기존 파일은 그대로 두며 `project.jhp`가 이미 있으면 생성을 중단합니다.
`src/main.jhp`를 새로 만들면서 `build.jhp`, `ci.jhp`, `tests/`가 모두
없을 때만 빌드, 테스트, CI 예제 파일을 추가합니다. 새 `.gitignore`는
`/.jihoop/`와 `/out/`을 제외합니다. 기존 파일이 있으면 두 줄을 직접 추가하세요.

`project.jhp`에 생성된 [프로젝트 선언](project.md)을 살펴보세요.

```text
import std.package *

pub fn project() = Package {
    name: "hello",
    version: "0.1.0",
    entry: "src/main.jhp",
}
```

컴파일러는 모듈을 실행하지 않고 Jihoop 리터럴로 쓴 선언을 읽습니다.
의존성을 받기 전에도 `jihoop check --lib project.jhp`로 타입을 검사할 수
있습니다. 버전은 이 패키지에 대한 정보이고 가져올 의존성은 Git 선택자가
결정합니다. 진입점은 프로젝트 디렉터리 기준 상대 경로입니다.

`run`, `build`, `check`, `emit-core`에서 소스 인자를 생략하면 현재
디렉터리부터 상위 디렉터리로 올라가며 가장 가까운 `project.jhp`를 찾습니다.
파일을 지정하면 그 파일의 디렉터리에서 탐색을 시작합니다.
매니페스트가 없어도 단독 소스 파일은 사용할 수 있습니다.
네이티브 호스트에서 `jihoop build`는 `build.jhp`가 있으면 그 안의 공개 함수
`build`를 실행합니다. 선언한 진입점을 직접 컴파일하려면
`jihoop build --project`를 쓰세요.

```sh
jihoop check
jihoop emit-core
jihoop run -- one two
jihoop build -O3
jihoop build --target wasm32
jihoop build --target aarch64 -o hello.arm64
```

네이티브 호스트에서 기본 출력은 프로젝트 아래 `out/NAME`입니다. Windows
타깃에는 `.exe`, WebAssembly에는 `.wasm` 확장자가 붙습니다. `-o`로 작업 디렉터리를 기준으로 다른 위치를
지정할 수 있습니다. `build`에 소스 파일을 직접 지정할 때는 `-o`도 필요합니다.

## 로컬 라이브러리 사용하기

`hello` 디렉터리에서 라이브러리를 만들고 별칭을 지정합니다.

```sh
mkdir arithmetic
cat > arithmetic/double.jhp <<'EOF'
pub fn double(n: i64) -> i64
    requires -4611686018427387904 <= n <= 4611686018427387903
    ensures result == n * 2
= n * 2
EOF
jihoop check --lib arithmetic/double.jhp
jihoop add math path arithmetic
```

`project.jhp`의 `dependencies()`가 반환하는 배열에
`path("math", "arithmetic")`이 추가됩니다. `jihoop deps`로 확인해 보세요.
`src/main.jhp`를 아래 프로그램으로 바꾸고 `jihoop run`을 실행하세요.
웹에서는 예제에 필요한 파일을 미리 준비해 두었습니다.

```jihoop run project=local
import "@math/double.jhp" as arithmetic

println(arithmetic.double(21))
```

결과는 `42`입니다. `double`의 인자를 `4611686018427387904`로 바꿔 보세요.
결과가 `i64` 범위를 벗어나므로 호출이 거부됩니다.
인사말 테스트의 기댓값을 `"42\n"`으로 바꾸고 `jihoop ci`를 실행해 보세요.
저장소의 [완성된 예제](../../examples/packages/project.jhp)는
최상위 디렉터리에서 `out/jihoop run --offline examples/packages/src/main.jhp`로
실행할 수 있습니다. 경로 의존성은 원래 위치에서 읽으므로 수정한 내용은
다음 실행에 바로 반영됩니다. 하위 디렉터리에서 `add`를 실행하더라도 상대
의존성 경로는 선언이 들어 있는 매니페스트의 위치를 기준으로 해석합니다.

`examples/packages/`에서 `jihoop build info`를 실행하면 `project.jhp`에서
가져온 이름과 버전이 출력됩니다. `jihoop ci --offline`은 라이브러리와
애플리케이션을 함께 테스트합니다.

별칭은 ASCII 영문자나 밑줄로 시작하고 이후에는 숫자와 하이픈도 쓸 수
있습니다. 패키지 이름은 숫자로도 시작할 수 있습니다. 둘 다 128바이트
이내여야 합니다. `std`는 [표준 라이브러리](#설치된-라이브러리) 전용
별칭입니다. `@std`는 단독 파일에서도 쓸 수 있습니다.

## Git에서 라이브러리 가져오기

이번에는 공개 jihoop 저장소를 라이브러리로 사용합니다.
네트워크에 연결하고 `PATH`에서 Git을 실행할 수 있는 환경에서
`hello` 프로젝트 안에서 다음을 실행하세요.

```sh
jihoop add release git https://github.com/jihoop-lang/jihoop.git tag v0.26.0
```

또는 `project.jhp`의 `dependencies()` 배열에 다음 항목을 직접 추가하세요.

```text
git("release", "https://github.com/jihoop-lang/jihoop.git", tag("v0.26.0")),
```

이제 `src/main.jhp`에서 버전을 고정한 라이브러리의 공개 이름을 가져옵니다.
`@release`는 앞에서 선언한 의존성을 가리킵니다.

```jihoop run project=release
import "@std/io.jhp" { print_int, println }
import "@release/lib/std/option.jhp" { Some, value_or }

fn main() {
    print_int(Some(42) |> value_or(0))
    println("")
}
```

`jihoop run`은 의존성을 해석하고 없는 소스를 내려받은 뒤 `42`를
출력합니다. 웹에서는 잠금 파일에 기록된 소스를 사용합니다. 의존성만
미리 준비하려면 `jihoop fetch`를 실행하세요. `check`, `build`,
`emit-core`도 같은 방식으로 의존성을 해석합니다. 선언된 의존성 그래프
전체를 검사하지만 `import`와 `include`로 도달한 파일의 선언만 프로그램에
들어갑니다.

| Git 선택자 | 처음 가져올 때 결정되는 커밋 |
| --- | --- |
| `tag("v0.26.0")` | 태그가 가리키는 커밋 |
| `branch("main")` | 브랜치의 최신 커밋 |
| `rev("c324885cd4a7c24cde647176a4fc7e0cfead4eea")` | 지정한 커밋 |
| `head()` 또는 `jihoop add`에서 생략 | 원격 저장소의 기본 `HEAD` |

명령줄에서는 `tag v0.26.0`, `branch main`, `rev COMMIT`처럼 선택자와
값을 각각 별도 인자로 전달하세요.
`rev`에는 소문자 16진수 40자리 또는 64자리의 전체 커밋 ID를 쓰세요.
[Git 클라이언트](../../compiler/pkg/git.jhp)는 공개 HTTPS URL, 절대
`file:///` URL과 `/`, `./`, `../`로 시작하는 로컬 저장소 경로를
지원합니다. Git을 실행할 때 입력을 요청하지 않고 전역 설정, 시스템 설정,
체크아웃 훅, 재귀적인 서브모듈 다운로드도 사용하지 않습니다. Git 의존성도
HTTPS 의존성을 가져올 수 있습니다. 이때 경로 의존성과 상대 경로로
가져오는 파일은 자신의 체크아웃 안에 있어야 합니다.

## 빌드 재현하기

**`project.jhp`와 `jihoop.lock`을 함께 커밋하세요.** Git 의존성을
처음 해석할 때 각 요청의 전체 커밋 ID가 잠금 파일에 기록됩니다. 다음에
새로 체크아웃해도 태그나 브랜치가 옮겨진 것과 관계없이 그 커밋을 사용합니다.
원격 저장소에서 더 이상 해당 커밋을 제공하지 않으면 다운로드에 실패합니다.
로컬 경로 의존성은 디스크의 파일을 사용하므로 따로 배포해야 합니다.

```sh
jihoop fetch
jihoop run --offline
jihoop build --offline -O3
jihoop update release
jihoop remove release
```

| 명령 | 동작 |
| --- | --- |
| `jihoop deps [list]` | 소스를 받지 않고 직접 선언한 별칭, 위치와 고정된 Git 커밋을 출력합니다. |
| `jihoop deps --cache` | 간접 의존성까지 잠금 파일의 Git 커밋과 캐시의 체크아웃을 비교합니다. |
| `jihoop deps --tree` | 하위 경로와 고정된 Git 커밋을 포함한 의존성 트리를 보여 줍니다. |
| `jihoop deps --json` | 같은 그래프를 형식 버전이 있는 JSON 객체로 출력합니다. |
| `jihoop path NAME` | 별칭이나 `gui/image` 같은 별칭 경로에 해당하는 로컬 디렉터리를 출력합니다. |
| `jihoop add NAME` | [목록의 패키지](tools.md)를 Git URL과 `main` 브랜치로 풀어 쓰고 커밋을 고정합니다. |
| `jihoop add NAME path DIR` | 소스 디렉터리를 추가합니다. |
| `jihoop add NAME git URL [tag TAG]` | Git 의존성을 추가하고 가져옵니다. 위의 다른 선택자도 쓸 수 있습니다. |
| `jihoop fetch` | 컴파일하지 않고 의존성 그래프를 해석합니다. |
| `jihoop fetch --locked` | 고정한 커밋을 준비하고 잠금 파일이 의존성 그래프와 다르면 실패합니다. |
| `jihoop update NAME` | 직접 선언한 Git 의존성 하나를 갱신합니다. |
| `jihoop update` | 모든 Git 의존성을 갱신합니다. `rev`로 고정한 커밋은 유지됩니다. |
| `jihoop remove NAME` | 선언과 잠금 항목을 지웁니다. 소스와 캐시는 유지합니다. |

예를 들어 `math`를 선언한 뒤 `jihoop path maht`를 입력하면
`math`를 제안합니다. 각 패키지가 선언한 별칭만 비교하며 후보가 여럿이면
제안하지 않습니다. `jihoop path gui/imgae`는 `gui`가 선언한 별칭을
찾아 `gui/image`를 제안할 수 있습니다. `jihoop remove maht`도 프로젝트를 수정하지 않고
멈춥니다. 목록의 패키지 이름을 `jihoop add libmtah`처럼 잘못 입력하면
`jihoop add libmath` 명령 전체를 제안합니다.

### 오프라인에서 의존성 그래프 확인하기

어떤 패키지가 특정 의존성을 가져오는지 보려면 `jihoop deps --tree`를
실행하세요. [examples/packages](../../examples/packages/project.jhp)에서 실행하면
다음과 같이 나옵니다.

```text
answer "0.1.0"
  math path "arithmetic"
```

각 줄은 최상위 프로젝트부터 이어지는 별칭 경로로 시작합니다.
예를 들어 `panel/math`는 `panel`이 `math`를 선언했다는 뜻입니다.
선언 순서대로 각 디렉터리의 의존성을 한 번씩만 펼칩니다.
`-> panel/math`로 끝나는 줄은 `panel/math`와 같은 디렉터리와 하위
의존성을 사용합니다. Git 의존성에는 요청한 선택자와 고정한 커밋의
전체 ID가 표시됩니다.

스크립트에서는 `jihoop deps --json`을 쓰세요. 형식 버전 1의 최상위
객체에는 숫자 `version`, 프로젝트 정보 `root`, 트리와 같은 깊이 우선
순서로 나열한 1차원 배열 `dependencies`가 있습니다. 각 항목에는
별칭 경로 `key`, 종류 `kind`(`path` 또는 `git`), 선언한 위치 `location`이
있습니다. Git 항목에는 `commit`과 `selector`(`head`, `branch`, `tag`,
`rev`)가 있고 `head` 외에는 `reference`도 있습니다. 처음 방문한
디렉터리의 `package`에는 `root`처럼 `name`, `version`, `entry`가
들어갑니다. 일반 디렉터리면 `null`입니다. 다시 방문할 때는 첫 번째
항목의 키를 `shared`에 기록합니다. 그 키로 하위 의존성을 찾을 수 있습니다.

두 명령 모두 `jihoop fetch --locked --offline`과 같은 방식으로 전체
그래프를 확인합니다. 여러 경로가 공유하거나 `rev`로 고정한 경우에도
Git 별칭마다 선언에 맞는 잠금 항목과 캐시의 체크아웃이 필요합니다.
로컬 경로 의존성만 있으면 잠금 파일이 없어도 됩니다. 선언을 읽을 때
Git이나 프로젝트 코드를 실행하지 않으며 진입 파일을 검사하거나 파일을
쓰지도 않습니다. 의존성 해석에 실패하거나 출력이 16 MiB를 넘으면
표준 오류에 원인을 알리고 종료 상태 1을 반환합니다. 이때 표준 출력은
비어 있습니다.

### 오프라인에서 캐시 확인하기

오프라인 빌드에 앞서 `jihoop deps --cache`로 어떤 체크아웃이 빠졌는지
확인하세요. Git 없이도 동작하며 프로젝트와 캐시를 변경하지 않습니다.
잠금 파일에 기록된 순서대로 한 줄에 한 항목씩 출력합니다. 각 줄은
상태, 의존성 경로(예: `widget/math`), 전체 커밋 ID와 소스 위치를 탭으로
구분합니다. `widget`의 체크아웃이 없어도 그 아래에 고정한 커밋을 볼 수 있습니다.

| 상태 | 의미 |
| --- | --- |
| `cached` | 체크아웃 디렉터리의 분리된 Git HEAD가 고정된 커밋과 일치합니다. |
| `missing` | 지정된 경로에 체크아웃 디렉터리가 없습니다. |
| `invalid` | 경로나 HEAD를 읽을 수 없거나 유형이 잘못되었거나 커밋이 일치하지 않습니다. |

체크아웃이 없거나 잘못되었으면 종료 상태는 1입니다. 모든 커밋이 캐시에
있어도 직접 선언한 Git 의존성의 잠금 항목이 없거나 선언과 다르거나
이미 지운 최상위 별칭이 남아 있으면 표준 오류에 알리고 실패합니다.
의존성과 잠금 항목이 모두 없으면 아무것도 출력하지 않고 성공합니다.
직접 선언한 Git 의존성이 있는데 `jihoop.lock`이 없으면 오류입니다.
직접 선언한 의존성이 모두 로컬 경로라면 안내만 출력하고 성공합니다.

작업 트리의 내용은 신뢰하고 하위 매니페스트는 읽지 않습니다.
로컬 디렉터리의 의존성까지 전체 그래프와 잠금 파일을 비교하려면
`jihoop fetch --locked --offline`을 실행하세요.

### CI에서 잠금 파일 확인하기

신뢰하는 프로젝트를 내려받은 뒤 최상위 디렉터리에서 다음 명령을 실행하세요.

```sh
jihoop fetch --locked
jihoop ci --offline
```

`fetch --locked`는 `jihoop.lock`을 만들거나 수정하지 않습니다. 간접 의존성과
`rev`로 지정한 커밋까지 모든 Git 의존성 경로의 URL, 선택자, 커밋을 확인합니다.
경로 의존성만 있는 프로젝트에는 잠금 파일이 필요 없습니다. 누락되거나 더 이상
쓰지 않는 항목이 있거나 고정된 커밋이 서로 충돌하면 로컬에서 `jihoop fetch`를
실행하고 변경 내용을 확인한 뒤 잠금 파일을 커밋하세요.

첫 명령은 기본적으로 캐시에 없는 커밋을 잠금 파일에 따라 내려받을 수 있습니다.
다운로드 없이 기존 캐시를 확인하려면 `jihoop fetch --locked --offline`을
실행하세요. 아래의 `--local` 옵션도 `--locked`와 함께 쓸 수 있습니다.

### 여러 저장소의 변경을 함께 시험하기

네이티브 호스트에서는 직접 의존성과 간접 의존성을 신뢰하는 로컬 Git 저장소에서
가져올 수 있습니다. 프로젝트 파일과 잠금 파일에는 기존 URL이 유지됩니다.

```sh
jihoop fetch --local math ../libmath --local tui ../tui
jihoop path math
jihoop update math --local ../libmath
jihoop build --offline
```

`fetch --local NAME DIR`은 요청과 일치하는 잠금 항목이나 `rev`에 지정한
커밋을 가져옵니다. 저장소마다 옵션을 반복할 수 있습니다.
`update NAME --local DIR`은 선언한 브랜치나 태그, 기본 HEAD를 로컬
저장소에서 찾아 잠금 항목을 갱신합니다. `rev`는 그대로 유지합니다.
두 명령 모두 커밋한 내용만 사용합니다. 나머지 Git 의존성은 이미 캐시에
있어야 하며 원격 다운로드로 재시도하지 않습니다. 다른 사람이 원격에서
받을 수 있도록 새 커밋을 해당 URL에 올린 다음 잠금 파일을 공유하세요.

앱이 `gui`에 의존하고 `gui`만 `image`에 의존한다면 간접 의존성의 키는
`gui/image`입니다. 새로 커밋한 `image`의 리비전을 `gui`의 `rev`에 지정하고
그렇게 커밋한 `gui`의 리비전을 앱에서 지정했다고 합시다. 앱 디렉터리에서
아래 명령을 실행하세요.

```sh
jihoop fetch --local gui/image ../image --local gui ../gui
jihoop path gui/image
jihoop fetch --locked --offline
```

첫 명령은 옵션 순서와 관계없이 먼저 상위 패키지에 커밋된 선언을 읽은 뒤
하위 패키지를 가져옵니다. 선언한 커밋으로 앱의 `jihoop.lock`을 새로 만들거나
갱신할 수 있습니다. 브랜치, 태그, HEAD에는 해당 키의 요청과 일치하는 잠금 항목이
필요합니다. 키를 찾지 못하거나 같은 패키지에 서로 다른 커밋을 지정했거나 필요한
체크아웃이 없으면 기존 잠금 파일이 유지됩니다. `update`는 직접 선언한 별칭만 받습니다.

완성된 잠금 파일을 변경하지 않고 복원하려면
`jihoop fetch --locked --local gui ../gui --local gui/image ../image`를
실행하세요. `jihoop deps --cache`로 기록된 키를 확인할 수 있습니다.
로컬 브랜치가 바뀌어도 잠금 파일에 지정한 커밋을 가져옵니다.

예를 들어 편집기가 이미 `gui` 커밋을 고정한 상태에서 `jterm`을 추가했다고
합시다. `jterm`도 같은 HTTPS URL과 브랜치로 `gui`를 요청하면
`jihoop update jterm --local ../jterm`은 매니페스트에 `jterm`이 먼저 나와도
새 `jterm/gui` 항목에 고정된 커밋을 재사용합니다. 캐시가 비어 있어도
`jihoop fetch --local jterm ../jterm --local gui ../gui`로 두 `gui` 항목을
같은 체크아웃에서 가져올 수 있습니다. 이름을 지정해 갱신하면 다른 경로에서
기존 요청과 일치하는 잠금 항목은 유지됩니다. `jterm/gui`가 다른 커밋을
가리키면 그 커밋이 이미 캐시에 있거나 `--local jterm/gui DIR`로
해당 경로의 저장소를 따로 지정해야 합니다.

로컬 의존성 `path("widget", "../widget")`이 같은 `gui` 브랜치를
새로 사용한다고 합시다. 아직 `widget/gui`의 커밋을 고정하지 않았다면
`widget`이 먼저 나와도 `jihoop update gui --local ../gui`로 두 경로에
새 커밋을 쓸 수 있습니다. 다음에 같은 명령을 실행하면 이미 고정한
`widget/gui` 커밋은 유지됩니다.

스크립트에서 의존성의 디렉터리를 구하려면 `jihoop path NAME`을 사용하세요.
직접 선언한 의존성은 `math=$(jihoop path math)`처럼 조회합니다. 간접
의존성은 `jihoop deps --tree`나 `jihoop deps --json`에 나오는 키를 그대로
쓰세요. 예를 들어 프로젝트가 `gui`를 사용하고 `gui`가 `image`를 선언했다면
`jihoop path gui/image`를 실행합니다. 각 이름은 바로 앞 패키지가 선언한
의존성을 가리킵니다. 프로젝트가 직접 선언한 `image`는 다른 커밋일 수 있습니다.

요청한 별칭만 따라가므로 다른 의존성이 없어도 조회할 수 있습니다. 파일을
내려받거나 프로젝트 파일과 잠금 파일을 변경하지 않습니다. 각 Git 의존성은
최상위 잠금 파일의 전체 키에 해당하는 커밋이나 고정된 `rev`와 일치하는
체크아웃이 캐시에 있어야 합니다. 네이티브 호스트에서는 보통 절대 경로를,
WASI에서는 미리 연 디렉터리 기준 상대 경로를 출력합니다.

캐시는 `.jihoop/deps/COMMIT/`에 있습니다. 다시 만들 수 있는 디렉터리이므로
안의 파일을 직접 수정하지 마세요. 캐시가 있으면 분리된 Git HEAD를 확인하고
작업 트리의 내용을 신뢰합니다. 이때는 Git 실행 파일이 필요 없습니다.
다운로드에 실패해도 기존 체크아웃과 잠금 파일은 그대로입니다. Git을 실행할 수
없으면 Jihoop이 임시 참조 파일이나 체크아웃을 지웁니다. `PATH`에서 Git을
찾을 수 있게 설정한 뒤 명령을 다시 실행하세요. 깨진 캐시를 다시 만들려면
`.jihoop/`을 다른 곳으로 옮기고 `jihoop fetch`를 실행하세요.

`fetch`, `check`, `build`, `emit-core`, `run`에 `--offline`을 붙이면 Git
다운로드를 막습니다.
이 옵션은 패키지 해석 단계에만 적용됩니다. 빌드하거나 실행하기 전에
프로젝트의 의존성을 검토하세요.

`jihoop build --offline`이 실패하면 오류 메시지에서 의존성 경로를
확인하세요. 예를 들어 `widget/math`는 `widget`이 사용하는 `math`입니다.
잠금 파일이 없거나 고정한 항목의 URL이나 선택자가 선언과 다르면 온라인에서
`jihoop fetch`를 실행하고 새 잠금 파일을 검토하세요. 잠금 파일은 맞지만
오류에 `.jihoop/deps/` 아래의 체크아웃이 나오면 `jihoop fetch --locked`로
잠금 파일을 바꾸지 않고 해당 커밋을 받을 수 있습니다. 오프라인에서 브랜치를
갱신하려면 `jihoop update math --local ../libmath`처럼 로컬 Git 디렉터리를
지정하세요.

## 파일 가져오기와 타깃 선택

`@math/double.jhp`는 `math`가 가리키는 디렉터리에서 시작합니다.
라이브러리도 `project.jhp`로 의존성을 선언할 수 있습니다.
그 소스의 별칭은 해당 라이브러리의 매니페스트를 따릅니다. 패키지 사이의
순환은 오류입니다. 단순한 소스 디렉터리에는 매니페스트가 필요 없습니다.

`import math.double as arithmetic`은 `@math/double.jhp`를 선택합니다.
`import math`나 `import "@math" as math`를 지원하려면 의존성 디렉터리 바로
아래의 `mod.jhp`에서 패키지의 인터페이스를 공개하세요. 매니페스트에 지정한
실행 진입점과 독립적입니다. `import math { double, other as more }`처럼
[묶어서 가져올 때](modules.md#패키지와-파일-가져오기)는 `mod.jhp`가 없어도 됩니다.

`@name/file.jhp`를 해석할 때는 해당 파일을 가져오는 패키지가 선언한 의존성을
먼저 찾습니다. 별칭이 없으면 설치 경로에서 `lib/name/file.jhp`를 찾습니다.
설치된 라이브러리 내부에서 파일을 가져올 때는 애플리케이션의 별칭을 쓰지 않습니다.
`std`는 예약된 별칭입니다. 상대 경로는 구문이 적힌 파일을 기준으로 합니다.

`import`와 `include`는 모두 [타깃별 규칙](targets.md#소스-선택과-검증)에 따라
`@math/double.jhp`에서 `double.ARCH.jhp`를 먼저 찾습니다. 예제의 경로에서
`math`는 디렉터리를 고르고 `as arithmetic`은 현재 범위에서 모듈에 이름을
붙입니다. 모듈마다 다른 별칭을 고를 수 있습니다.

## WASI 컴파일러

네이티브 컴파일러는 어느 타깃의 의존성이든 가져올 수 있습니다.
WASI 컴파일러는 오프라인으로 동작합니다. 네이티브 호스트에서 `jihoop fetch`로
캐시를 준비한 뒤 프로젝트, 잠금 파일과 캐시, 설치한 라이브러리를 위한 `lib/`가
들어 있는 디렉터리를 미리 열어 두세요. 이 디렉터리가 프로젝트 탐색의
경계입니다. 저장소 최상위 디렉터리에서 [Node 실행기](targets.md#webassembly)를
사용하는 예입니다.

```sh
out/jihoop build --target wasm32 compiler/main.jhp -o out/jihoop.wasm
node scripts/wasi.cjs --dir . out/jihoop.wasm build examples/packages/src/main.jhp -o out/answer.wasm
node scripts/wasi.cjs out/answer.wasm
```

WASI 호스트에서는 `fetch --offline`으로 준비한 의존성을 확인합니다.
`init`, `add`, `remove`, `update`, `run`은 네이티브 호스트에서 사용하세요.
WASI에서 `-o`를 생략한 프로젝트 빌드 결과는 매니페스트 옆에 생성됩니다.
