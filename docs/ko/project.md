# 프로젝트 선언

`project.jhp`는 패키지 이름, 의존성, 함께 설치할 파일과 보조 프로그램을
선언하는 Jihoop 모듈입니다. 빌드나 테스트에서 공개 함수를 가져와도 되고
애플리케이션에서 직접 사용해도 됩니다.

## 프로젝트 이름 읽기

네이티브 컴파일러로 새 프로젝트를 만드세요.

```sh
jihoop init hello
cd hello
jihoop check --offline
jihoop run --offline
jihoop build --project --offline
```

`build --project`는 선언한 진입점을 컴파일합니다. 위 프로젝트에서 `build`만
쓰면 함께 생성된 `build.jhp` 작업을 검사합니다. 이 작업에서 가져오는
`std.task`는 현재 `std/bytes.jhp`에서 검증에 실패합니다. 테스트와 CI 작업도
같은 제약이 있습니다.

의무 검증을 사용하는 버전에서는 프로젝트 설정을 선언으로 읽습니다.
`project.jhp`를 라이브러리로 직접 검사하면 아직 지원하지 않는
`std.package`의 타입 때문에 중단됩니다. 아래 0.29.0 배포판의 예제에는
이 설정을 함수로 불러오는 방식도 포함되어 있습니다.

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

현재 컴파일러는 [불러온 모든 구현을 검증](safety.md)합니다. 기존
`project.jhp`의 다음 선언은 이전 버전과 호환되며 어떤 경로에서 먼저
검증을 시작했는지 기록할 때 쓸 수 있습니다.

```text
pub fn verified() = ["src/math", "src/packet.jhp"]
```

패키지의 소스를 사용할 때 경로가 실제로 존재하는지 검사합니다. 패키지 안의
디렉터리나 `.jhp` 파일을 가리켜야 하며 `..`는 허용되지 않습니다.
이 선언 때문에 파일을 새로 가져오지는 않습니다. 목록을 비우거나 삭제해도
진입점, 의존 패키지와 선택된 타깃별 구현을 모두 검증합니다.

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
