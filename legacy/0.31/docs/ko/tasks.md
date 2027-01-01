# 스크립트, 빌드와 CI

리눅스, macOS, Windows에서는 Jihoop 컴파일러와 표준 라이브러리로
프로젝트를 만들고 CI에서 수행할 검사를 내 컴퓨터에서도 실행할 수 있습니다.

```sh
jihoop init hello
jihoop -C hello build --list
jihoop -C hello test --list
jihoop -C hello ci --offline
```

마지막 명령은 진입점을 검사하고 `-O0`과 `-O3`에서 인사말을 테스트한 뒤
`out/` 아래에 `hello` 실행 파일을 만듭니다. 새 프로젝트에는 아래 다섯
파일과 `.gitignore`가 들어 있습니다.

| 파일 | 역할 |
| --- | --- |
| [project.jhp](project.md) | 이름, 버전, 진입점, 의존성과 함께 설치할 파일 선언 |
| `src/main.jhp` | `jihoop run`으로 실행할 프로그램 작성 |
| `build.jhp` | `jihoop build`로 만들 결과물 지정 |
| [tests/main.jhp](testing.md) | 테스트 그룹 등록과 테스트 작성 |
| `ci.jhp` | `jihoop ci`로 수행할 검사 정의 |

기존 디렉터리를 초기화하면 원래 있던 파일은 그대로 둡니다. 새 진입점을
만들면서 기존 빌드, CI, 테스트 파일이 없을 때만 예제 작업과 테스트를 추가합니다.

## 스크립트 실행하기

아래 코드를 `greet.jhp`로 저장하세요. 첫 줄은 생략해도 됩니다.
Jihoop은 파일의 맨 처음에 있는 `#!`만 인식하고 이 줄을 1행으로 셉니다.

```text
#!/usr/bin/env jihoop
import std.arena { release }
import std.task { context }

fn main(argc: i64, argv: **u8) {
    let ctx = context(argc, argv)
    defer release(ctx.mem)
    for name in ctx.args { println(f"Hello, {name}!") }
}
```

```sh
jihoop greet.jhp "Ada Lee" "지후"
jihoop -e 'println(6 * 7)'
printf 'println(42)\n' | jihoop -
```

스크립트는 인자마다 한 줄씩 인사합니다. 파일 이름 뒤에 오는 `--help`와
`--`도 그대로 인자로 받습니다. 유닉스에서는 `chmod +x greet.jhp`로
실행 권한을 주고 `./greet.jhp Ada`로 실행해도 됩니다. 첫 줄에 위와 같이
`#!`가 있으면 파일 이름에서 확장자를 빼고 `./greet Ada`처럼 경로를
지정해 실행할 수도 있습니다. 컴파일러 옵션을
지정하려면 `jihoop run --offline greet.jhp -- Ada`를 사용하세요.
`-e`, `-c`, `-`로 입력한 코드는 프로젝트를 찾지 않습니다.
`println(42)` 같은 문장은 `main` 함수 없이 실행할 수 있습니다.

`context(argc, argv)`를 호출하면 컨텍스트와 인자 목록, 임시 데이터를
담을 아레나가 생깁니다. 이 아레나를 소유한 스크립트에서
`defer release(ctx.mem)`을 적어 두면 `main`이 일찍 반환해도 해제합니다.
컨텍스트와 그 안의 데이터는 해제하기 전까지만 쓰세요.

## 빌드 대상 추가하기

`hello` 디렉터리에서 `build.jhp`를 아래 코드로 바꿔 보세요.
공개 함수가 빌드 대상이 됩니다. 여러 대상에서 쓰는 코드는 비공개 함수로
묶을 수 있습니다.

빌드 대상, CI 작업, 테스트는 Jihoop이 생성한 코드가 호출합니다. 이
코드가 컨텍스트를 만들고 작업 함수가 반환하면 아레나를 해제합니다.
함수에 전달받은 `ctx.mem`은 임시 데이터에 쓰고 해제는 호출한 쪽에
맡기세요.

```text
import std.build { Context, program, project }
import "project.jhp" as config

// Build the default executable.
pub fn build(ctx: *Context) {
    project(ctx)
}

// Compile a second copy and print its final path.
pub fn preview(ctx: *Context) {
    let file = program(ctx, config.project().entry, "out/preview")
    println(file)
}

// Print one line for each argument.
pub fn show(ctx: *Context) {
    for word in ctx.args { println(word) }
}
```

```sh
jihoop build
jihoop build preview --target wasm32 -O3
jihoop build show -- "two words" --help
jihoop check --lib build.jhp
```

`preview`는 `out/preview.wasm`을 출력합니다. `program`은 대상에 따라
확장자를 붙이고 필요한 상위 디렉터리를 만듭니다. 경로를 정확히 지정하려면
`executable(ctx, source, path)`를 사용하세요. `project(ctx)`는
`jihoop build --project`로 선언한 진입점을 직접 컴파일하므로 `build.jhp`를
다시 호출하지 않습니다. `stage(ctx, "out/dist")`는 최적화한 실행 파일과
실행에 필요한 자료를 담은 [배포 디렉터리](tools.md)를 만듭니다.

빌드 파일이 없으면 `jihoop build`는 프로젝트 진입점을 컴파일합니다.
`jihoop build --list`에 표시되는 유일한 대상을 이름으로 실행할 수도 있습니다.
예를 들어 `jihoop build build --target wasm32`는 같은 진입점을 WebAssembly로 컴파일합니다.
소스 파일, `-o` 또는 저수준 컴파일러 옵션을 명시해도 컴파일러가 직접
처리합니다. `run`, `check`, `stage`, `install`은 빌드 파일을 실행하지 않습니다.

## CI 작업 정의하기

`ci.jhp`에서 로컬과 같은 함수를 호출할 수 있습니다. 아래 `quick`은
기본 CI 작업의 일부로 실행되며 `jihoop ci quick`으로 따로 실행할 수도 있습니다.

```text
import std.ci { Context, check, test, build }

// Check only the project entry.
pub fn quick(ctx: *Context) {
    check(ctx)
}

// Check the project and run the tests at both optimization levels.
pub fn ci(ctx: *Context) {
    quick(ctx)
    for opt in ["-O0", "-O3"] { test(ctx, opt) }
    build(ctx)
}
```

CI에서는 신뢰하는 저장소를 내려받고 Jihoop을 설치한 뒤
[`jihoop fetch --locked`](packages.md#ci에서-잠금-파일-확인하기)와
`jihoop ci --offline`을 차례로 실행하세요. 각 실행 환경에서 같은 커밋을
가져오도록 `jihoop.lock`도 커밋하세요. [패키지 예제](../../examples/packages/ci.jhp)처럼
로컬 의존성만 있으면 두 번째 명령부터 실행할 수 있습니다.

`jihoop build 이름`과 `jihoop ci 이름`에는 `-O0`, `-O3`, `--target ARCH`,
`--offline`, `-- ARG ...`를 쓸 수 있습니다. 작업은 호스트에서 실행하며
가장 가까운 프로젝트의 루트를 작업 디렉터리로 삼습니다. 선언 파일이 없으면
현재 디렉터리를 씁니다. 교차 컴파일 대상을 지정해도 테스트는 호스트에서
실행합니다. 작업 함수는 인자를 생략하거나 `*Context` 하나를 받습니다.
정상적으로 끝나거나 `true` 또는 `0`을 반환하면 성공합니다. `false`나 0이
아닌 정수를 반환하면 실패합니다. 1부터 255까지는 그대로 종료 코드가 됩니다.

`jihoop build --list`와 `jihoop ci --list`는 공개 함수와 그 바로 위의 한 줄
주석을 보여 줍니다. 목록을 읽을 때는 의존성을 가져오거나 작업을 실행하지
않습니다. `jihoop ci qucik`처럼 이름을 잘못 입력하면 작업을 실행하지 않고
`quick`을 제안할 수 있습니다. 실제 작업은 사용자 계정의 권한으로 실행합니다.
`--offline`은 패키지 해석기의 다운로드를 막습니다. 작업에서 호출한 Jihoop 명령도
`JIHOOP_OFFLINE=1`을 통해 이 설정을 물려받습니다. 작업 코드에서 다른
프로그램을 실행하거나 네트워크를 사용하는 것은 가능합니다.

## 네이티브 배포 패키지 만들기

태그를 붙여 배포할 프로그램은 `ci.jhp`에 지원 대상을 선언하세요.
`release`라는 작업에서 [std.release](../../lib/std/release.jhp)를 사용하고
[project.jhp](project.md)에 선언한 패키지를 전달합니다.

```text
import "project.jhp" { project }
import std.ci { Context }
import std.release { packages }

pub fn release(ctx: *Context) {
    packages(ctx, project(), ["x86_64-linux", "aarch64-linux"])
}
```

두 리눅스 대상을 모두 포함하세요. 프로그램이 지원한다면 배열에
`aarch64-macos`, `x86_64-windows`나 `x86_64-jihoox`를 추가할 수 있습니다. 패키지를 만들지
않고 코드만 검사하려면 `jihoop check --lib ci.jhp`를 실행하세요.

Git, GNU tar, gzip, `sha256sum`을 갖춘 리눅스 CI 환경에서 먼저 태그를
체크아웃하고 잠금 파일에 지정한 의존성을 가져옵니다. 배포 이벤트에서
받은 태그 이름과 소문자로 쓴 전체 커밋 ID를 별도 인자로 넘기세요.

```sh
jihoop ci release --offline -- "$TAG" "$COMMIT"
```

버전이 `1.2.3`이면 태그는 `v1.2.3`이어야 합니다. 태그와 `HEAD` 모두
인자로 받은 커밋을 가리켜야 합니다. Git에서 추적하는 파일이 바뀌거나
추적하지 않는 잠금 파일이 있으면 작업을 중단합니다.

이 작업은 [jihoop stage](tools.md)로 대상마다 실행 파일과 선언한 리소스를
준비합니다. 패키지 루트의 `package.json`은 이름, 버전, 진입점, 대상과
커밋을 기록하는 데 쓰므로 비워 두세요. 압축을 푼 디렉터리를 준비한 파일과
대조하고 실행 파일 형식과 SHA-256 체크섬을 검사합니다. 성공하면 대상마다
`NAME-COMMIT-TARGET.tar.gz`와 대응하는 `.tar.gz.sha256` 파일을 담은 새
디렉터리로 `out/release`를 교체합니다. 빌드나 검사에 실패하면 기존
디렉터리를 유지합니다. 명령이 성공한 뒤 별도 단계에서 파일을 업로드하세요.

프로그램별 검사가 필요하면 `checked_packages`의 네 번째 인자로
`fn(*Context, str)` 타입의 함수를 넘기세요. 콜백은 압축을 푼 호스트용
실행 파일의 경로를 받습니다. 이 도우미는 패키지를 준비할 때 별도 프로세스에서
`release` 작업을 다시 호출합니다. 추가 작업은 `if checked_packages(...) { ... }`
안에 넣어 배포 디렉터리를 교체한 뒤 한 번만 실행하세요.

## 명령 실행과 결과 확인

[std.task](../../lib/std/task.jhp)의 아래 함수는 `std.build`와 `std.ci`에서도
가져올 수 있습니다. 문자열 배열에 인자를 하나씩 넣으면 셸에서 해석하는 과정
없이 그대로 프로그램에 전달합니다.

| 호출 | 결과 |
| --- | --- |
| `jihoop(ctx, ["check", "--offline"])` | `PATH`에 없어도 현재 컴파일러 실행 |
| `arguments(ctx, ["run", "main.jhp", "--"], ctx.args)` | 빈 문자열과 공백을 보존하여 전달받은 인자를 하나씩 추가 |
| `run(ctx, ["git", "status"])` | 터미널을 공유하고 실패하면 작업 중단 |
| `status(ctx, words)` | 종료 코드 반환 |
| `capture(ctx, words)` | 표준 출력 반환, 표준 오류 전달, 실패하면 작업 중단 |
| `output(ctx, words)` | 빈 입력으로 실행해 `code`, `stdout`, `stderr` 반환 |
| `feed(ctx, words, input)` | 입력을 전달하고 같은 세 필드 반환 |
| `getenv(ctx, key)`, `set_env(ctx, key, value)` | 이후 자식 프로세스에 전달할 환경 변수 읽기와 변경 |
| `cd(ctx, dir)` | 작업과 자식 프로세스의 작업 디렉터리 변경. 원래 경로는 `ctx.root`에 유지 |
| `write(ctx, name, data)`, `read(ctx, name)` | 새 파일 생성 또는 일반 파일 읽기. 중간의 0 바이트도 보존 |
| `replace_file(ctx, name, data)` | 개인용 일반 파일 생성 또는 교체(유닉스 권한 `0600`) |
| `try_replace_file(ctx, name, data)` | 선택적 결과 파일을 원자적으로 생성하거나 교체합니다. 실패하면 `false`를 반환합니다(유닉스 권한 `0600`) |
| `publish_file(ctx, name, data)` | 공개용 일반 파일 생성 또는 교체(유닉스 권한 `0644`) |

세 교체 함수 모두 대상 파일이 심볼릭 링크이면 거부합니다.
기존 파일을 교체할 때는 같은 디렉터리의 별도 파일에 쓰기를 마친 뒤
이름을 바꿉니다. 임시 파일 이름은 대상 파일 이름과 무관하므로
파일 이름이 최대 길이여도 그대로 다시 쓸 수 있습니다.
유닉스에서는 프로세스의 umask가 요청한 권한을 더 제한할 수 있습니다. Windows에서는
새 파일이 디렉터리 권한을 상속합니다.

`ctx.compiler`는 현재 컴파일러 경로입니다. `ctx.root`, `ctx.args`,
`ctx.target`, `ctx.opt`, `ctx.offline`에서 실행 정보를 확인할 수 있습니다.
메모리 할당에는 `ctx.mem`을 사용하세요. `ctx.timeout_ms`의 기본값은
제한 시간이 없는 0입니다. 양수로 지정하면 각 명령에 제한 시간이 적용됩니다.
시간을 초과하면 종료 코드 124, 명령을 시작할 수 없으면 1로 끝납니다.
가져오는 출력은 스트림별로, 읽는 파일은 파일별로 최대 16 MiB입니다.

## 빌드에 성공한 뒤 결과물 교체하기

`std.build.publish`를 사용하면 새 미리보기를 만드는 동안 이전 버전을
계속 볼 수 있습니다. 예를 들어 `build.jhp`에 다음 대상을 추가하세요.

```text
import std.build { Context, publish }

pub fn site(ctx: *Context) {
    publish(ctx, "out/site", ["dist", "index.txt"], [ctx.compiler, "site.jhp", "preview"])
}
```

Jihoop은 지정한 인자를 그대로 전달하고 마지막에 `out/site` 안의 임시
디렉터리 경로를 덧붙입니다. 다음 예제를 `site.jhp`로 저장한 뒤
`jihoop build site`를 실행하세요.

```text
import std.arena { release }
import std.build { context, fresh_directory, mkdir, publish_file }
import std.testing { expect }

fn main(argc: i64, argv: **u8) {
    let ctx = context(argc, argv)
    defer release(ctx.mem)
    expect(ctx.args.len == 2)
    let work = ctx.args[1]
    expect(fresh_directory(ctx, "out/site", work))
    mkdir(ctx, format(ctx.mem, f"{work}/dist"))
    publish_file(ctx, format(ctx.mem, f"{work}/dist/index.html"), ctx.args[0])
    publish_file(ctx, format(ctx.mem, f"{work}/index.txt"), "dist/index.html\n")
}
```

`fresh_directory(ctx, base, dir)`는 `dir`이 `base` 바로 아래에 있는 빈
디렉터리인지 확인합니다. 심볼릭 링크와 하위 경로는 거부합니다.
이렇게 검사하면 생성 프로그램을 직접 실행했을 때 기존 파일을 덮어쓰는
실수를 막을 수 있습니다.

목록에는 바로 아래에 있는 파일이나 디렉터리 이름을 중복 없이 적으세요.
결과물은 일반 파일 또는 디렉터리여야 하며 기존 항목과 종류가 같아야 합니다.
명령에 실패하면 이전 결과물이 그대로 남습니다. 종료 코드가 0이면 Jihoop이
지정한 항목을 하나씩 옮기고, 도중에 실패하면 앞에서 옮긴 항목을 원래대로
돌려놓습니다. 대상 디렉터리의 다른 파일은 그대로 둡니다. 정리하거나
복구하는 데 실패하면 확인할 디렉터리를 알려 줍니다. 같은 결과물을 교체하는
작업은 한 번에 하나씩 실행하세요.

## 기존 프로젝트 옮기기

필요한 빌드 대상을 `build.jhp`로 옮기고 검사를 `tests/main.jhp`에
등록합니다. `.jhps` 스크립트를 `.jhp`로 실행하려면 일반 Jihoop 문법으로
옮겨야 합니다. [스크립트](script.md)에서 예제를 보고 [테스트](testing.md)에서
테스트 선언 방법을 확인하세요. 소스에서 명령을 설치하는 방법은
[jihoop install과 jihoop tool](tools.md)을 참고하세요.
