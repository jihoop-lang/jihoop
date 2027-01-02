# 프로그램 설치와 배포 준비

리눅스, macOS, Windows에서 `jihoop install`로 로컬 파일, 프로젝트 또는
Git 저장소의 프로그램을 명령으로 설치할 수 있습니다. `jihoop stage`는
테스트하거나 배포할 디렉터리를 만듭니다. 두 명령 모두 [프로젝트 선언](project.md)을
직접 읽고 선택한 진입점을 `-O3`으로 컴파일합니다. 이 과정에서 `build.jhp`,
`ci.jhp`나 설치 스크립트를 실행하지 않습니다. 신뢰할 수 있는 도구만 실행하세요.

## 명령과 라이브러리 찾기

컴파일러에는 한국어와 영어로 검색할 수 있는 작은 패키지 목록이 들어
있습니다. 설정이나 프로젝트를 읽지 않고 오프라인에서도 검색합니다.
결과에는 실행할 명령과 설명, Git URL이 나옵니다. 별도 진입점이 있으면
경로도 함께 보여 줍니다. 완성형 `셸`과 자모로 나뉜 `셸`로 검색하면
같은 명령이 나옵니다.

```sh
jihoop tool search
jihoop tool search --ko 셸
jihoop tool search CSV
jihoop install jsh
jihoop install jtop
printf 'Code Jihoop code\n' | jihoop tool run jtop -- 1
```

마지막 명령은 `code 2`를 출력합니다. `jtop`, `jsales`, `jlogs`는
[Jihoop 스크립트](script.md)를 네이티브 명령으로 설치합니다. 별도 증명
검사기는 `jihoop install jproof`로 설치하세요. 라이브러리는 프로젝트 안에서
`jihoop add image`처럼 `jihoop add`로 추가합니다.

리눅스에서 `jihoop install jwc`를 실행하면 [JWC Wayland 컴포지터](https://github.com/jihoop-lang/jwc)와
[보조 프로그램](#실행에-필요한-파일-포함하기) `jwc-shell`이 함께 설치됩니다.
기존 Wayland 세션에서 `jwc`를 실행하세요. 데스크톱은 Vulkan을 사용합니다.

현재 디렉터리에 같은 이름의 폴더가 있어도 목록의 이름만 쓰면 Git 저장소를
선택합니다. 로컬 폴더를 설치하려면 `jihoop install ./jsh`처럼 경로를
적으세요. 목록의 기본 브랜치는 `main`입니다. 프로젝트의 `jihoop-lang` 의존성은
`jihoop fetch`로 브랜치 캐시를 갱신합니다. `jihoop.lock`에는 외부 Git
의존성만 기록합니다. 설치할 때 `--tag`,
`--branch`, `--rev`로 바꿀 수 있습니다. `jihoop tool info jsh`로 URL과
커밋을 확인하세요. 업데이트할 때는 설치 당시 기록한 출처를 사용합니다.
목록에 없는 패키지도 경로나 지원하는 Git URL을 지정하면 됩니다.

로컬에 `foloi`가 없을 때 `jihoop install foloi`를 실행하면
`jihoop install folio`를 제안하고 설치 디렉터리를 만들기 전에 멈춥니다.
`foloi`라는 폴더가 있으면 그 폴더를 사용합니다. 제안한 이름으로
자동으로 바꾸거나 명령을 실행하지 않습니다.

## 로컬 명령 써 보기

새 프로젝트 안에 도구를 설치해 봅시다. `PATH`를 바꾸지 않고도 실행할 수 있습니다.

```sh
jihoop init hello
cd hello
export JIHOOP_PREFIX="$PWD/out/tools"
jihoop install . --offline
jihoop tool list
jihoop tool doctor
jihoop tool info hello
jihoop tool path hello
jihoop tool run hello -- "two words" ""
jihoop tool update hello --offline
jihoop tool remove hello
unset JIHOOP_PREFIX
```

`tool run`은 빈 문자열을 포함해 `--` 뒤의 인자를 각각 그대로 전달하고
프로그램의 종료 상태를 반환합니다. 어느 프로젝트에서나 명령을 쓰려면 기본
설치 경로인 `$HOME/.local`에 설치하고 그 아래의 `bin` 디렉터리를 `PATH`에
추가하세요. Windows에서는 `HOME`을 쓸 수 없을 때 `USERPROFILE`을 사용합니다.
다른 절대 경로를 쓰려면 `JIHOOP_PREFIX`에 지정하거나 명령에 직접 넘기세요.

```sh
jihoop install . --prefix "$PWD/out/tools"
jihoop tool --prefix "$PWD/out/tools" run hello
```

설치 도움말은 `jihoop tool --prefix "$PWD/out/tools" install --ko --help`로
확인하세요. 영어로 보려면 `--ko`를 빼세요. 도움말을 볼 때는 설치
디렉터리를 열지 않습니다. 설치한 프로그램에 `--help`를 전달하려면
`jihoop tool --prefix "$PWD/out/tools" run hello -- --help`처럼
`--` 뒤에 적으세요.

`jihoop tool install`도 `jihoop install`과 같습니다. 프로젝트를 설치하면
프로젝트에 선언한 이름, 버전, 진입점과 실행에 필요한 파일을 가져옵니다.
파일 하나를 `jihoop install scripts/report.jhp`로 설치하면 명령 이름은
`report`입니다. 이름을 바꾸려면 `--name NAME`을 쓰세요. 같은 프로젝트의
다른 프로그램을 고르려면 `--entry tools/check.jhp`를 사용합니다. 이때
프로젝트의 의존성은 그대로 쓰고 기본 프로그램의 버전, 데이터, 보조 프로그램은
생략합니다.

`./current`처럼 직접 지정한 로컬 디렉터리는 심볼릭 링크여도 됩니다.
`jihoop install ./current`와 `jihoop install ./current/report.jhp` 모두
링크를 따라가서 실제 디렉터리 경로를 기록합니다.
나중에 `current`의 대상을 바꿔도 `tool update`는 원래 디렉터리를 사용합니다.
`jihoop tool info report`로 기록된 소스 경로를 확인하세요.

기록된 경로 자체가 링크를 통해 다른 디렉터리로 이어지면 업데이트가 실패합니다.
파일이 디렉터리로 바뀌거나 디렉터리가 파일로 바뀌어도 마찬가지입니다.
두 경우 모두 기존에 설치한 명령은 계속 쓸 수 있습니다.
단독 소스 파일, 프로젝트 진입점과 실행에 필요한 파일은 일반 파일이어야 합니다.

## 소스에서 Jihoop 설치하기

리눅스의 Jihoop 소스 디렉터리에서 먼저 컴파일러를 한 번 빌드합니다.
[프로젝트 선언](../../project.jhp)에 표준 라이브러리와 설명서, 라이선스가
포함되어 있습니다. 아래 예제는 새 컴파일러를 별도 경로에 설치합니다.

```sh
./bootstrap/stage1
export JIHOOP_PREFIX="$PWD/out/my-tools"
out/jihoop install . --offline
"$JIHOOP_PREFIX/bin/jihoop" --version
"$JIHOOP_PREFIX/bin/jihoop" doc tasks
out/jihoop tool update jihoop --offline
unset JIHOOP_PREFIX
```

소스를 변경한 뒤에는 같은 설치 경로에서 업데이트 명령을 다시 실행하면
설치한 컴파일러를 새로 빌드합니다. 증명 검사기는
`out/jihoop build jproof --offline`으로 별도 빌드하며 결과는 `out/jproof`에
생깁니다.

## 프로젝트 의존성 설치하기

`hello`에서 `jihoop init ../formatter`로 다른 프로그램을 만드세요.
`hello/project.jhp`에 이 프로그램을 의존성으로 선언하고 별칭을 붙입니다.

```text
pub fn dependencies() = [path("fmt", "../formatter")]
```

직접 선언한 의존성을 설치하려면 `@fmt`를 사용하세요. 명령 이름은 패키지에서
가져옵니다. 다른 이름을 쓰려면 `--name`을 지정하세요.

```sh
export JIHOOP_PREFIX="$PWD/out/tools"
jihoop install @fmt --offline
jihoop tool info formatter
jihoop tool run formatter
jihoop tool update formatter --offline
jihoop tool remove formatter
unset JIHOOP_PREFIX
```

`git(...)`으로 선언한 의존성도 같은 명령으로 설치합니다. 태그나 브랜치 등은
`project.jhp`에서 고릅니다. 도구와 그 도구가 가져오는 코드, 리소스 모두
의존성을 선언한 프로젝트의 캐시와 외부 잠금 항목을 사용합니다. 브랜치의 최신 커밋을
반영하려면 해당 프로젝트에서 `jihoop update fmt`를 실행한 뒤
`jihoop tool update formatter`를 실행하세요. 두 번째 명령은 어느 디렉터리에서
실행해도 설치할 때 기록한 프로젝트를 다시 엽니다. 의존성 선언이 사라져도
기존 명령은 계속 실행할 수 있습니다.

새 CI 환경에 도구를 설치하려면 `ci.jhp`에서 `std.ci`를 가져올 때
`jihoop`을 목록에 추가하고 다음 작업을 정의하세요.

```text
pub fn tools(ctx: *Context) {
    jihoop(ctx, ["install", "@fmt", "--offline"])
    jihoop(ctx, ["tool", "run", "formatter"])
}
```

새 설치 경로로 `JIHOOP_PREFIX="$PWD/out/ci-tools" jihoop ci tools --offline`을
실행해 보세요. 설치한 도구를 유지하는 환경에서는 다음 실행부터 `tool update`를 쓰세요.

## Git에서 설치하기

저장소의 HTTPS URL이나 `file:///` URL을 사용하세요. 예제의 주소는 실제
저장소 주소로 바꾸세요. 다운로드하려면 `PATH`에 Git이 있어야 합니다.

```sh
jihoop install https://git.example.org/team/report.git --tag v1.0.0
jihoop install https://git.example.org/team/report.git --branch main --name report-dev
jihoop tool info report-dev
jihoop tool update report-dev
```

옵션을 생략하면 저장소의 기본 브랜치를 따라갑니다. 브랜치와 태그가 가리키는
커밋은 업데이트할 때마다 다시 확인합니다. 커밋을 고정하려면 `--rev`에
소문자로 쓴 전체 커밋 ID를 넘기세요. 로컬 저장소에서 `jihoop install ./repo`는
작업 디렉터리의 현재 파일을 빌드하고 `jihoop install ./repo --branch main`은
해당 브랜치에 커밋한 파일을 빌드합니다. 프로그램의 [패키지 의존성](packages.md)은
그 프로젝트의 캐시와 외부 잠금 항목을 사용합니다.

`jihoop tool update NAME --offline`은 로컬 파일을 다시 빌드하거나 마지막으로
기록한 Git 커밋을 사용합니다. Git에서 가져온 도구를 처음부터 오프라인으로
설치하려면 캐시에 있는 커밋을 `--rev`로 지정하세요. Git 의존성도 모두 캐시에
있어야 합니다. `jihoop tool update --all`은 설치 경로 아래의 도구를 전부
업데이트합니다. 모든 프로그램을 같은 컴파일러로 빌드하기 위해 실행 중인
컴파일러는 마지막에 업데이트합니다. 빌드가 실패하거나 설치 기록이 없거나
손상된 경우에도 나머지 도구의 업데이트를 계속합니다. 하나라도 실패하면
종료 상태는 1입니다. `jihoop tool doctor`로 점검이 필요한 도구를 확인하세요.

```sh
jihoop tool update --all --offline
jihoop tool doctor
```

`jihoop update`와 `jihoop remove`는 현재 프로젝트의 의존성을 관리합니다.

## 설치한 명령 확인하기

`report`를 설치한 뒤 `jihoop tool run repotr`를 입력하면
`report`를 제안할 수 있습니다. 선택한 설치 경로에서만 찾고 후보가
여럿이면 제안하지 않습니다. 설치된 명령은 그대로 둡니다.
`tool update`나 `tool remove`도 설치 경로가 없으면 만들지 않습니다.

`jihoop tool doctor`를 실행하면 명령 디렉터리와 함께 도구마다 `ok` 또는
`broken`이 표시됩니다. 하나만 검사하려면 `jihoop tool doctor report-dev`를
사용하세요. 설치 기록을 읽고 공개된 명령을 여전히 Jihoop이 관리하는지
확인합니다. SHA-256 기록이 있으면 설치된 실행 파일과 대조합니다.
프로그램을 실행하거나 소스를 바꾸지 않으며 오프라인에서도 동작합니다.
검사에 실패하면 종료 상태는 1입니다. 검사 범위는 공개 명령과 기본 실행
파일입니다. 보조 프로그램과 데이터 파일, 소스의 신뢰도는 따로 확인하세요.

`jihoop tool outdated`는 Git 커밋이 바뀐 도구를
`report-dev    a12bc345 -> 6789def0`처럼 한 줄씩 표시합니다.
Git으로 기본 브랜치, 지정한 브랜치와 태그가 가리키는 커밋만 조회하므로
새 소스를 내려받지 않습니다. 로컬 경로나 직접 `--rev`를 지정해 설치한
도구는 건너뜁니다. `@별칭`으로 설치한 Git 도구는 해당 의존성을 선언한
프로젝트의 `jihoop-lang` 캐시, 외부 잠금 항목 또는 명시한 `rev`를 따릅니다.
프로젝트에서 `jihoop fetch`로 `jihoop-lang` 참조를 갱신한 뒤 도구의
업데이트를 확인하세요.

조회 중에 설치된 명령과 프로젝트 파일은 바뀌지 않습니다. 업데이트할
도구가 있어도 조회가 성공하면 종료 상태는 0입니다. 조회에 실패하거나
프로젝트에 필요한 커밋이 고정되어 있지 않거나 `--offline`으로 원격 조회가
막히면 이유를 표시하고 종료 상태 1을 반환합니다. 표시된 도구를 업데이트하려면
`jihoop tool update NAME`을 실행하세요. 그사이 브랜치나 태그가 가리키는
커밋이 다시 바뀔 수 있습니다.

## jpm으로 설치한 프로그램 옮기기

두 도구 모두 기본적으로 `$HOME/.local/bin`에 명령을 설치하고 설치 기록은
따로 보관합니다. 기존 명령을 지우기 전에 새 설치 경로에서 먼저 시험해
보세요. 예를 들어 `report` 디렉터리에 소스가 있다면 다음과 같이 실행합니다.

```sh
export JIHOOP_PREFIX="$HOME/.local/jihoop-tools"
jihoop install ./report --name report
jihoop tool doctor report
jihoop tool run report
```

이후 업데이트할 때도 `JIHOOP_PREFIX`를 같은 값으로 지정하세요.
새 명령을 기본으로 사용하려면 `$JIHOOP_PREFIX/bin`을 `PATH` 맨 앞에
추가합니다. 새 명령을 확인한 뒤 이전 버전은 설치할 때 썼던 도구로
제거하세요. 소스 라이브러리는 `jihoop add NAME git URL`이나
`jihoop add NAME path DIR`로 [프로젝트 의존성](packages.md)에 추가하세요.

## 실행에 필요한 파일 포함하기

`hello` 프로젝트에 `manual.txt`와 `assets` 디렉터리를 만드세요.
간단한 보조 프로그램으로 `src/worker.jhp`에 `println(42)`를 저장하고
`project.jhp`에 다음 함수를 추가하세요.

```text
pub fn resources() = [
    file("manual.txt", "share/hello/manual.txt"),
    tree("assets", "assets"),
    companion("src/worker.jhp", "hello-worker"),
]
```

`file`과 `tree`의 대상 경로는 배포 디렉터리를 기준으로 합니다. 원본은 프로젝트
디렉터리나 선언한 의존성을 기준으로 지정합니다. 예를 들어 `tree("@icons/assets", "assets")`는
`icons`에서 파일을 가져옵니다. 심볼릭 링크와 `..`가 없는 일반 파일과 디렉터리를
사용하세요. 실행 파일을 포함해 모든 출력 파일의 경로가 서로 달라야 합니다.

`companion`은 프로젝트 안의 `.jhp` 소스를 기본 프로그램과 같은 타깃,
의존성, 최적화 설정으로 컴파일합니다. `jihoop install`은 설치 경로의 `bin`
디렉터리에 기본 명령만 공개합니다. `--name`으로 이 명령의 이름을 바꿔도
`hello-worker`는 그대로입니다.
업데이트 중 보조 프로그램 컴파일에 실패하면 기존 설치가 유지됩니다.

디렉터리를 복사하다가 실패하면 문제가 된 파일과 대상 경로가 표시됩니다.
예를 들어 두 리소스가 모두 `assets/dark/logo.svg`를 만들려고 하면
`cannot copy resource @icons/assets/dark/logo.svg to assets/dark/logo.svg: destination already exists`라는
오류가 나올 수 있습니다. `resources()`에서 한쪽의 대상 경로를 바꾸세요.
복사가 실패해도 기존에 설치한 명령은 그대로 남습니다.

```sh
jihoop stage --offline --dest out/bundle
out/bundle/bin/hello
out/bundle/bin/hello-worker
jihoop stage --offline --target windows --dest out/windows
```

첫 디렉터리에는 `share/hello/manual.txt`와 `assets/`가 들어갑니다.
`bin/hello-worker`를 실행하면 `42`가 출력됩니다. Windows용 실행 파일은
`bin/hello.exe`와 `bin/hello-worker.exe`입니다. Windows용으로 준비할 때는
호스트가 대소문자를 구분해도 ASCII 문자의 대소문자를 무시하고 경로 충돌을
검사합니다. 예를 들어 `Bin/HELLO.EXE`를 리소스 경로로 쓰면 실행 파일과
충돌합니다. ASCII 외의 문자도 모든 플랫폼에서 같은 표기로 쓰세요.

다른 플랫폼은 [타깃 설명서](targets.md)를 참고하세요.
배포할 때마다 새 경로를 지정하세요.
없는 상위 디렉터리는 자동으로 만들고, 이미 있는 대상은 그대로 둡니다.

이 작업에 이름을 붙이려면 `build.jhp`에서 `std.build`를 가져올 때 `stage`를
목록에 추가하고 다음 함수를 작성하세요.

```text
pub fn dist(ctx: *Context) {
    stage(ctx, "out/dist")
}
```

`jihoop build dist --offline`을 실행해 보세요.
[빌드 함수](../../lib/std/build.jhp)가 타깃과 오프라인 설정을
`jihoop stage`에 전달합니다.

## 설치된 파일의 위치

설치 경로 아래의 `share/jihoop-tools/apps/NAME`에 프로그램별로 실행 파일,
리소스와 설치 기록을 보관합니다. 실행 파일을 기준으로 리소스를 찾으려면
`std.path.executable`을 사용하세요. `bin` 아래에 놓는 명령은 리눅스와
macOS에서는 심볼릭 링크이고 Windows에서는 네이티브 실행기입니다.

설치할 때는 기존 명령을 덮어쓰지 않습니다. 업데이트할 때는 새 버전에 필요한
파일을 모두 준비한 뒤 교체합니다. 빌드가 실패하거나 파일이 누락되어도 이전
버전을 계속 실행할 수 있습니다. 설치할 때 선택한 이름과 직접 지정한 진입점도
유지됩니다. 도구를 제거하면 명령과 설치한 파일을 지웁니다. 원래 프로젝트와
`share/jihoop-tools/sources`의 Git 캐시는 남습니다.
