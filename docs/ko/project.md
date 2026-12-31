# 프로젝트 선언

`project.jhp`는 패키지 이름, 의존성, 함께 설치할 파일과 보조 프로그램을
선언하는 Jihoop 모듈입니다. 빌드나 테스트에서 공개 함수를 가져와도 되고
애플리케이션에서 직접 사용해도 됩니다.

## 효과를 검사하는 프로젝트 선언하기

`jihoop init --checked hello`는 다음과 같이 순수한 값으로 프로젝트를 정의합니다.
`jihoop -C hello ci --offline`으로 빌드하고 인사말에 대한 증명을 확인해 보세요.

```jihoop
import std.checked.package *

pub def project : Package = package("hello", "0.1.0", "src/main.jihoop")
```

라이브러리가 `hello/arithmetic`에 있다면
`pub def dependencies : List Dependency = [pathDep("math", "arithmetic")]`을
추가하세요. 패키지 설정은 동작을 실행하지 않고 리터럴 필드에서 읽습니다.
프로그램과 테스트를 쓰는 방법은 [효과와 증명](checked.md)을 참고하세요.
아래에서는 `jihoop init`으로 만드는 시스템 프로젝트의 설정을 설명합니다.

## 프로젝트 이름 읽기

네이티브 컴파일러로 새 프로젝트를 만드세요.

```sh
jihoop init hello
cd hello
jihoop check --lib --offline project.jhp
```

`project.jhp`를 열어 보세요. 각 필드의 타입은
[표준 패키지 모듈](../../lib/std/package.jhp)에 정의되어 있습니다.

```text
import std.package *

pub fn project() = Package {
    name: "hello",
    version: "0.1.0",
    entry: "src/main.jhp",
}
```

같은 디렉터리에 다음 코드를 `about.jhp`로 저장하세요.

```text
import "project.jhp" { project }

let p = project()
println(p.name, p.version, p.entry)
```

`jihoop run about.jhp`를 실행하면 `hello 0.1.0 src/main.jhp`가 출력됩니다.
버전을 한 곳에서 바꾸고 다시 실행해 보세요. 파일 인자 없이 `jihoop run`을
실행하면 레코드의 `entry`에 지정한 파일로 시작합니다.

## 파일이나 디렉터리에 증명 요구하기

`project.jhp`에 `verified()`를 선언하면 명령을 실행할 때마다 옵션을 주지 않아도
[증명을 요구](safety.md)할 수 있습니다. 예를 들어 계산을 `src/math/`에 모으고
결과를 출력하는 진입점은 `src/main.jhp`에 두세요. 디렉터리와 파일을 만든 뒤
다음 선언을 추가하세요.

```text
pub fn verified() = ["src/math", "src/packet.jhp"]
```

컴파일러가 지정한 모듈을 읽을 때 사용하지 않는 비공개 도우미까지 모든 함수를
검증합니다. 디렉터리를 지정하면 하위 디렉터리도 포함합니다. 파일을 지정하면
타깃에 맞춰 선택한 구현에도 적용합니다. `include`로 합치는 파일을 지정하면
그 파일이 속한 모듈 전체에 적용합니다. 가져온 패키지는 각자 검증 경로를
지정할 수 있습니다. 빌드에 쓰지 않는 파일을 따로 불러오지는 않습니다.
패키지 안에 실제로 있는 경로를 쓰고 `..`는 넣지 마세요. `src/` 전체를
검증하려면 `["src"]`로 지정하세요.

매니페스트를 저장하면 편집기와 실행 중인 증분 검사에 반영됩니다. 검증 범위가
달라진 모듈은 이전 검사 결과를 재사용하지 않습니다.

## 의존성 목록 확인하기

필요하면 `dependencies()` 함수로 배열을 반환하세요. 각 항목에는 프로젝트에서
사용할 별칭과 디렉터리 또는 Git 저장소를 적습니다. 아래 함수를 모듈에 추가하면
로컬 라이브러리와 Git 태그를 선언할 수 있습니다. 소스를 가져오기 전에 예제의
URL을 실제 저장소 주소로 바꾸세요.

```text
pub fn dependencies() = [
    path("math", "../arithmetic"),
    git("colors", "https://git.example.org/team/colors.git", tag("v2.0.0")),
]
```

`jihoop deps`는 프로젝트 코드 실행, 캐시 생성, 원격 접속 없이 선언과 잠금
파일만 읽습니다. 각 줄에 별칭과 위치를 탭으로 구분해 출력합니다. Git
의존성은 요청과 일치하는 잠긴 커밋이 있으면 그 ID를, 없으면 `unlocked`를
함께 표시합니다. [`jihoop deps --cache`](packages.md#오프라인에서-캐시-확인하기)로
간접 의존성까지 잠금 파일의 커밋과 캐시의 Git HEAD를 비교할 수 있습니다.
의존성을 받기 전에도 `jihoop check --lib project.jhp`로
선언이 `std.package`의 타입과 맞는지 확인할 수 있습니다.

지원하는 Git 저장소라면 어느 호스팅 서비스를 이용하든 같은 `git` 생성자를
씁니다. 태그는 `tag("v2.0.0")`, 브랜치는 `branch("main")`, 특정 커밋은
전체 ID를 넣은 `rev("…")`, 기본 브랜치는 `head()`로 선택합니다.
`import colors.palette`에서 별칭 `colors`는 디렉터리를, `palette`는
그 안의 `palette.jhp`를 가리킵니다.

`jihoop add`는 새 의존성을 확인한 뒤 배열에 추가합니다. `jihoop remove`로
마지막 의존성을 지우면 함수는 사라지고 주석은 모듈에 남습니다.
의존성 해석에 실패하면 기존 선언과 잠금 파일은 그대로 남습니다.
[패키지 문서](packages.md)에서 Git, 로컬 체크아웃, 오프라인 빌드 예제를
확인하세요.

## 실행에 필요한 파일 설치하기

실행 파일과 함께 설치할 데이터는 `resources()`에 선언합니다.
아래 예제는 코드와 같은 `colors` 소스에서 리소스를 가져옵니다.

```text
pub fn resources() = [
    file("LICENSE", "share/hello/LICENSE"),
    tree("@colors/assets", "assets"),
    companion("src/worker.jhp", "hello-worker"),
]
```

`file`과 `tree`의 원본은 프로젝트 디렉터리 또는 선언한 `@별칭/`을 기준으로,
목적지는 설치 디렉터리를 기준으로 지정합니다. 각 경로는 해당 디렉터리 안에
있어야 합니다.
의존성을 지울 때는 먼저 해당 별칭을 사용하는 리소스 선언을 제거하세요.

보조 프로그램은 `companion`으로 선언합니다. 이 프로젝트 안의 `.jhp` 소스
경로와 디렉터리나 확장자를 뺀 명령 이름을 지정하세요. 보조 프로그램에서도
프로젝트의 의존성을 가져올 수 있습니다. `jihoop stage`와 `jihoop install`은
이를 컴파일해 기본 실행 파일과 같은 `bin/` 디렉터리에 넣습니다.
[도구 설치](tools.md)에서 설치할 프로그램과 파일을 미리 확인하는 방법을
살펴보세요.

## 프로젝트를 찾는 방법

컴파일러는 모듈을 가져오기 전에 의존성부터 알아야 합니다. 일반 Jihoop
소스와 같은 방식으로 토큰을 읽되 아래의 리터럴 선언만 받습니다.

- `import std.package *`로 시작하거나 `import std.package { Package, path }`
  처럼 필요한 이름만 선택하세요. 맨 앞에 주석을 써도 됩니다.
- `pub fn project() = Package { … }`에 세 필드를 모두 적습니다.
  값은 비어 있지 않은 문자열 리터럴이어야 합니다. 진입점에는 프로젝트
  디렉터리 기준 상대 경로를 씁니다.
- 선택 사항인 배열도 `pub fn 이름() =` 형태로 선언합니다. 항목이 없으면 함수를
  생략하세요. `verified()`에는 문자열 리터럴을, `dependencies()`와 `resources()`에는
  위에서 소개한 생성자를 씁니다.
- 필드, 배열 항목, 인자는 쉼표나 줄바꿈으로 구분합니다. 마지막 항목 뒤의
  쉼표는 생략해도 됩니다.
- 반복문, 조건문, 외부 명령은 [빌드와 CI 작업](tasks.md)에 작성하세요.
  매니페스트를 읽는 단계에서 실행문이나 계산이 필요한 값은 거부됩니다.

프로젝트 안에서 `src/project.jhp` 같은 이름의 일반 모듈을 계속 사용할 수
있습니다. 맨 앞의 `std.package` 가져오기 구문으로 매니페스트를 식별합니다.

[언어 서버](compiler.md#언어-서버)는 열려 있는 `project.jhp`의 수정 내용을
의존성을 받거나 잠금 파일을 갱신하지 않고 검사합니다. 다른 소스의 가져오기
경로에 변경 사항을 반영하려면 파일을 저장하세요. 리눅스에서
`jihoop check --watch`는 저장된 진입점과 의존성 변경도 감지합니다.
