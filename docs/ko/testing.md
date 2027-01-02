# Jihoop 프로그램 테스트하기

새 [프로젝트](packages.md)에 들어 있는 테스트를 실행해 보세요.

```sh
jihoop init hello
cd hello
jihoop test main/greeting
```

`tests/main.jhp`에는 `pub fn test_greeting`이 있습니다. 그룹 이름은
`main`이고 `test_` 뒤의 `greeting`이 테스트 이름입니다. `jihoop test`를
실행하면 기본 테스트를 돌립니다. 하위 디렉터리에서는 가장 가까운
프로젝트를 찾습니다. 프로젝트 파일이 없으면 현재 디렉터리에서
`tests/main.jhp`를 찾습니다.

## 그룹 추가하기

`tests/math.jhp`에 테스트 두 개와 비공개 보조 함수를 작성하세요.

```text
import std.testing { expect_equal }

fn square(n) = n * n

// 음수를 제곱하면 양수가 된다.
pub fn test_square() {
    expect_equal(square(-7), 49)
}

pub fn test_zero() = square(0) == 0
```

`tests/main.jhp`의 다른 `import` 옆에 한 줄을 추가하세요.

```text
pub import "math.jhp" as math
```

`as` 뒤의 별칭이 그룹 이름입니다. 각 그룹은 `tests/main.jhp`에서 직접
등록하세요. 그룹마다 서로 다른 별칭을 쓰고 `tests/` 아래의 `.jhp` 파일을
상대 경로로 지정합니다. 시작 파일과 등록한 모듈 맨 바깥에 선언한
공개 함수 중 이름이 `test_`로 시작하는 함수만 테스트에 포함됩니다.
보조 함수는 비공개로 두거나 일반 `import`로 가져오세요. 함수 바로 위에
`//`나 `///`로 쓴 한 줄이 설명에 표시됩니다. 설명을 고쳐도 ID는 그대로입니다.

```sh
jihoop test --groups
jihoop test --list math
jihoop test --show math/square
jihoop test --json --filter 음수
jihoop test math/square main/greeting
jihoop test --offline -O3 math
```

앞의 네 명령은 로컬 파일의 선언만 읽습니다. 의존성을 받기 전에도
그룹별 개수, ID, 소스 코드 또는 `id`, `group`, `description`, `file`,
`line`을 담은 JSON 배열을 확인할 수 있습니다. 타입 검사, 다운로드,
테스트 실행은 건너뜁니다. WASI 컴파일러에서도 이 목록을 볼 수 있습니다.
테스트를 실행하려면 네이티브 호스트가 필요합니다.

그룹 이름이나 `그룹/테스트` ID를 정확히 입력하세요. Jihoop은 패키지를
찾거나 테스트를 실행하기 전에 입력한 이름을 모두 확인합니다.
예를 들어 `square` 테스트가 한 그룹에만 있으면 `jihoop test square`를
입력했을 때 `math/square`를 제안합니다. 오타가 있어도 비슷한 이름을
제안할 수 있습니다. 두 경우 모두 테스트는 실행하지 않습니다.

여러 번 선택한 테스트도 한 번만 실행합니다. `main` 그룹부터 시작해
소스에 선언한 순서로 실행합니다. `--filter 검색어`를 붙이면 ID나 설명에
검색어가 들어 있는 테스트만 남습니다. 영문 대소문자는 구분하지 않습니다.
ID를 선택하거나 검색할 때는 밑줄 대신 하이픈을 쓸 수 있습니다. 예를 들어
`--filter home-page`로 `browser/home_page`를 찾을 수 있습니다. 설명에서는
하이픈과 밑줄을 구분합니다. `--filter`는 완성형 `한글`과 자모로 나뉜
`한글`을 같은 글자로 검색합니다. 구절을 검색할 때는 전각 공백을 비롯한
유니코드 공백이 이어져도 공백 하나로 봅니다. 전체 ID로 테스트를 선택할 때는
`--list`에 표시된 이름을 그대로 쓰세요.

## 선택 테스트 등록하기

별도 도구나 디스플레이가 필요한 그룹은 `tests/optional.jhp`에
`pub import "browser.jhp" as browser`처럼 등록하세요. 두 목록의 그룹
이름은 서로 달라야 합니다. `--list`와 `--groups`는 선택 그룹도 표시하며
`--json`은 해당 항목에 `"optional":true`를 추가합니다. 선택 그룹은 이름을
지정하거나 `--all`을 쓸 때 실행합니다. `--filter`만 지정하면 선택 그룹은
기본 실행 대상에서 제외됩니다.

```sh
jihoop test --check
jihoop test --check --all
jihoop test browser/home_page
```

`--check`는 선택한 테스트와 가져온 모듈의 타입만 검사합니다. 실행에 쓸
인자나 시간 제한은 함께 지정할 수 없습니다.

## 여러 CI 작업에 테스트 나누기

`--shard INDEX/TOTAL`로 선택한 테스트를 여러 작업에 나눠 실행할 수 있습니다.
1부터 전체 작업 수인 `TOTAL`까지 번호를 붙이고 각 작업에서 별도로 소스를
체크아웃하세요. 결과 파일 이름도 다르게 지정하세요. 아래 예제에서는 첫 번째
작업에 배정된 목록을 확인한 뒤 두 작업에서 각각 한 줄씩 실행합니다.

```sh
jihoop test --list --shard 1/2
jihoop test --offline --shard 1/2 --report-json part-1.json
jihoop test --offline --shard 2/2 --report-json part-2.json
```

소스와 선택 조건, 작업 수가 같으면 각 테스트를 정확히 한 작업에서 실행합니다.
`그룹/테스트` ID로 작업을 정하므로 선언 순서를 바꾸거나 테스트를 추가해도
기존 ID의 작업 번호는 그대로입니다. 필터를 적용하거나 실패한 테스트만 다시
실행해도 마찬가지입니다. 각 작업은 선언 순서대로 테스트를 실행합니다.
테스트 수와 실행 시간은 작업마다 다를 수 있습니다.
Jihoop은 UTF-8 ID의 64비트 FNV-1a 해시에서 최상위 비트를 0으로 바꾸고
`TOTAL`로 나눈 나머지에 1을 더합니다. 두 인수는 모두 1 이상 2147483647 이하의
십진수입니다.

`--shard`로 목록이나 소스를 조회하면 그 작업에서 실행할 테스트만 표시합니다.
선택 그룹을 포함하려면 그룹 이름이나 `--all`을 지정하세요. 조건에 맞는 테스트가
모두 다른 작업에 배정되면 현재 작업은 다운로드와 컴파일을 건너뛰고 성공합니다.
이때 실행 결과는 `0 passed, 0 failed`, `--json` 출력은 `[]`입니다.
이름이 잘못됐거나 전체 작업에서 조건에 맞는 테스트가 하나도 없으면 종료 코드는 2입니다.

### 작업별 보고서 합치기

실행할 테스트가 없었던 작업까지 각 작업에서 보고서를 하나씩 받으세요.
합치기 명령은 프로젝트를 읽거나 테스트를 실행하지 않고 파일만 읽어 버전 1
보고서 하나를 표준 출력으로 보냅니다. 프로젝트에서 `--failed-from`에 이
보고서를 넘기면 모든 작업에서 실패한 테스트를 한 번에 확인할 수 있습니다.

```sh
jihoop test --merge-reports part-1.json part-2.json > combined.json
jihoop test --list --failed-from combined.json
```

파일을 어떤 순서로 넘겨도 작업 번호순으로 실행한 테스트를 나열합니다.
각 실행 시간을 유지하고 `not_run`을 포함한 건수를 합산합니다. 한 작업이라도
공유 자원을 정리하는 데 실패했다면 그 사실도 기록합니다. 같은 리비전에서
실행한 보고서를 사용하세요. 작업 번호, 최적화 수준, 테스트 ID와 건수를
확인하고, 나누기 전에 선택한 ID 목록의 해시도 비교합니다. 필터가 서로
달라 두 작업 모두 테스트를 하나도 실행하지 않은 경우도 잡아냅니다.
ID는 그대로 두고 테스트 본문만 바꾸면 구분할 수 없습니다. 해시가 없는
이전 보고서는 그런 보고서끼리만 합칠 수 있습니다. 합친 파일도 리더의
한도인 16 MiB와 JSON 값 131,072개를 넘을 수 없습니다.

실패한 테스트가 있어도 합치기에 성공하면 종료 코드는 0입니다. 각 CI 작업의
종료 코드를 따로 확인하세요. 입력이 잘못되면 표준 출력에 아무것도 쓰지 않고
종료 코드 2를 반환합니다. 두 번째 명령도 실패한 테스트가 없으면 2를 반환합니다.

## 값과 명령 실행 결과 확인하기

[std.testing](../../lib/std/testing.jhp)은 `expect(조건)`,
`expect_equal(실제값, 기댓값)`, `fail(메시지)`를 제공합니다.
`expect_equal`에는 비교하고 출력할 수 있는 값을 전달하세요.
C 문자열은 내용을 비교합니다. 두 인자에 문자열 리터럴만 쓰면 C 문자열로
추론합니다. 중간에 0 바이트가 있으면 `str` 값을 전달하거나
`expect_equal(str, "a\0b", "a\0b")`처럼 타입을 지정하세요.

테스트 함수는 [std.task](../../lib/std/task.jhp)의 `Context`를 받을 수
있습니다. `pub fn test_greeting(ctx)`처럼 타입을 추론하게 해도 되고
아래처럼 `*Context`를 명시해도 됩니다. 종료 코드와 표준 출력, 표준 오류를 함께 검사하려면
인사말 테스트와 그 테스트에서 쓰는 `import`를 아래 코드로 바꿔 보세요.
`math`를 가져오는 줄은 그대로 두세요.

```text
import std.task { Context, output }
import std.testing { expect_equal }

pub fn test_greeting(ctx: *Context) {
    let result = output(ctx, [ctx.compiler, "run", "--offline", ctx.opt])
    expect_equal(result.code, 0)
    expect_equal(result.stdout, "Hello, jihoop!\n")
    expect_equal(result.stderr, "")
}
```

`output`으로는 예상한 오류 코드가 나왔는지도 확인할 수 있습니다.
표준 출력만 필요하고 종료 코드가 0이 아니면 테스트를 실패로 처리할 때는
`capture`를 쓰세요. `--` 뒤의 인자는 선택한 모든 테스트의 `ctx.args`에
들어갑니다. 예를 들어 `jihoop test math -- "two words" ""`는 인자 두 개를
전달합니다.

명령의 결과를 한 번에 확인하려면 `std.testing`의
`expect_command(ctx, words, code, stdout, stderr)`를 쓰세요.
`expect_input(ctx, words, input, code, stdout, stderr)`은 표준 입력도
전달합니다. 두 출력에는 각각 전체 일치인 `exact(text)`, 일부 일치인
`includes(text)`, 또는 검사하지 않는 `AnyOutput`을 지정합니다.
`exact("")`는 해당 출력이 비어 있는지 확인합니다.

## 실행과 실패 처리

Jihoop은 현재 컴퓨터에서 실행할 테스트 프로그램을 한 번 컴파일합니다.
그런 다음 선택한 테스트마다 프로젝트 루트에서 새 프로세스를 시작합니다.
기본값은 `-O0`입니다. `-O3`으로 최적화를 켜고 `--offline`으로 패키지
다운로드를 끌 수 있습니다. `--timeout-ms 5000`을 주면 각 테스트의 실행
시간을 5초로 제한합니다.

테스트가 프로젝트 파일을 공유하므로 임시 파일은 `ctx.tmp`에 저장하세요.
Jihoop이 테스트마다 이 디렉터리를 만들고 실행이 끝나면 지웁니다.
`std.task`에서 `cd`를 가져와 `cd(ctx, ctx.tmp)`를 호출하면 그 안에서 작업할 수
있습니다. 프로젝트 루트는 `ctx.root`, 테스트 ID는 `ctx.test_id`에서
확인하세요. 자식 프로세스에도 `JIHOOP_TEST_TMP`와 `JIHOOP_TEST_ID`가 전달됩니다.

같은 명령에서 여러 테스트가 함께 쓰는 도구는 `ctx.work`에 빌드할 수
있습니다. 각 테스트를 따로 실행해도 동작하도록 필요할 때 도구를 만드세요.
Jihoop은 명령을 마칠 때 이 디렉터리를 지웁니다. 프로젝트 루트만 열어 둔
WASI 호스트처럼 상대 경로가 꼭 필요하면 `std.testing`의 `project_dir(ctx)`를
호출하세요. 그 테스트만 쓰는 디렉터리를 만들고 프로젝트 루트 기준의 경로를
반환합니다. 테스트가 실패하거나 시간이 지나도 실행기가 정리합니다.

반환값이 없는 함수는 정상 종료하면 통과합니다. 반환 타입이 `bool`이면
`true`, `i64`이면 0을 반환해야 통과합니다. 기댓값과 결과가 다르면 해당
테스트를 중단하고 ID와 위치를 출력한 뒤 다음 테스트를 실행합니다.
명령의 종료 코드는 성공하면 0, 빌드나 테스트가 실패하면 1입니다.
옵션이나 이름이 잘못됐거나 작업을 나누기 전에 선택한 테스트가 하나도 없으면 2입니다.

시간 초과를 포함해 첫 번째 실패에서 멈추려면 `jihoop test --fail-fast`를 쓰세요.
선택한 테스트는 미리 한 번에 컴파일합니다. 실행을 멈춘 뒤에도 임시 파일을
정리하고 남은 테스트 수를 표시합니다. 예를 들어 `1 passed, 1 failed, 2 not run`은
마지막 두 테스트를 시작하지 않았다는 뜻입니다. CI에서는 현재 작업만 멈춥니다.
실행 전용 옵션이므로 `--check`나 목록과 소스를 조회하는 옵션과 함께 쓸 수 없습니다.

## 테스트 결과 저장하기

네이티브 실행기는 한 번의 실행으로 재시도에 쓸 JSON과 CI에 올릴 JUnit XML을
함께 저장할 수 있습니다. 한 형식만 골라도 됩니다. 터미널 출력은 그대로입니다.
기존 디렉터리 안에 형식별로 다른 새 파일 이름을 지정하세요. 상대 경로는
`-C`를 적용한 뒤의 작업 디렉터리를 기준으로 합니다. 위에서 `math` 그룹을
추가했다면 다음 명령으로 결과를 저장해 보세요.

```sh
jihoop test --offline --report-junit tests.xml --report-json results.json math
```

실행기는 테스트를 시작하기 전에 두 경로를 확인합니다. 실패하거나 시간 제한을
넘긴 테스트가 있어도 실행을 마치면 각 파일에 결과를 씁니다. 기존 파일을
덮어쓰지 않습니다. 한 파일을 쓰지 못하면 종료 코드는 1이며 다른 파일은
그대로 쓸 수 있습니다. 테스트 선택이나 빌드 단계에서 실패하면 결과 파일을
만들지 않습니다. 두 형식 모두 명령행 인수와 환경 변수, 표준 출력과 표준
오류를 저장하지 않습니다. 결과 저장 옵션은 `--check`나 목록과 소스를 조회하는
옵션과 함께 쓸 수 없습니다. 실행 없이 목록만 보려면 `--json`을 쓰세요.

### CI용 JUnit XML

`--report-junit FILE`을 쓰면 실행마다 `testsuite` 하나를 UTF-8로 저장합니다.
각 `testcase`의 `name`에는 `그룹/테스트` ID를, `classname`에는 그룹 이름을
기록합니다. `file`은 프로젝트 루트 기준 상대 경로이고 `line`은 선언 줄입니다.
`time`은 초 단위로 소수점 아래 아홉 자리까지 표시하며 전체 시간은 개별
실행 시간의 합입니다. 시간을 측정할 수 없으면 해당 테스트와 전체 결과에서
`time`을 생략합니다.

종료 코드가 0이 아니면 `failure`로, 시간 초과와 시그널, 실행기 오류는
`error`로 표시합니다. 공유 자원 정리에 실패하면 별도 오류 항목을 추가합니다.
`--fail-fast`로 시작하지 못한 테스트는 `skipped`로 표시합니다. 배정된 테스트가
없는 작업도 테스트 수가 0인 결과를 남깁니다. 각 작업의 XML을 CI에 올리세요.
`--merge-reports`와 `--failed-from`에는 JSON 파일을 사용하세요.

### 분석과 재시도용 JSON

`--report-json FILE`로 저장한 JSON 객체에는 `version`(1),
`optimization`(`"-O0"` 또는 `"-O3"`), 통과한 수
`passed`, 실패한 수 `failed`와 실행 순서대로 나열한 `cases` 배열이 있습니다.
`--shard 1/2`로 실행하면 `shard` 객체의 `index`는 1, `total`은 2입니다.
같은 객체의 `selected`와 `selection_sha256`은 나누기 전에 선택한 전체
테스트 수와 ID 목록의 해시입니다. 선언 순서대로 각 ID의 UTF-8 바이트 뒤에
LF를 하나씩 붙여 해시를 구합니다. 모든 작업에서 통과한 수, 실패한 수,
시작하지 않은 수의 합은 `selected`와 같아야 합니다.
`--fail-fast`로 실행을 멈춰 시작하지 않은 테스트가 있으면 그 수를 `not_run`에
기록합니다. `cases`에는 실행을 시도한 테스트만 들어가므로 `--failed-from`은
실패가 기록된 테스트만 다시 실행합니다. 나머지 테스트까지 확인하려면 원래
선택한 범위로 다시 실행하세요.
각 항목에는 목록의 모든 필드와 다음 정보가 들어갑니다.

- `status`는 `passed`, `failed`, `timeout`, `signal`, `process_error`,
  `setup_error`, `cleanup_error` 중 하나입니다. 종료 코드가 0이 아니면
  `exit_code`, 시그널로 종료하면 `signal`, 프로세스 오류가 나면 `error`를
  함께 기록합니다.
- `duration_ns`는 단조 시계를 쓸 수 있을 때 기록하는 나노초 단위 실행 시간입니다.
  각 프로세스를 시작해 종료를 확인할 때까지 측정합니다. 컴파일이나 디렉터리
  정리에 걸린 시간은 포함하지 않습니다.

임시 파일 정리에 실패하면 해당 테스트에, 공유 자원 정리에 실패하면 최상위
객체에 `cleanup_failed`를 `true`로 표시합니다.

측정한 테스트 중 오래 걸린 항목을 찾으려면
[실행 시간 예제](../../examples/script/slowest.jhp)에 파일을 전달하세요.
두 번째 인수로 표시할 개수를 정합니다.

```sh
jihoop examples/script/slowest.jhp results.json 5
```

## 실패한 테스트 다시 실행하기

오류를 수정한 뒤 `--failed-from FILE`을 쓰면 이전에 실패한 테스트만
선택합니다. 다시 실행하기 전에 목록을 확인할 수 있습니다.

```sh
jihoop test --list --failed-from results.json
jihoop test --offline --failed-from results.json --report-json retry.json
```

Jihoop은 ID가 정확히 일치하는 테스트를 현재 소스의 선언 순서로 실행합니다.
시간 초과나 준비·정리 단계의 오류도 실패에 포함됩니다. 그룹 이름이나 개별 ID,
`--filter`로 범위를 더 좁힐 수 있습니다. 선택 그룹을 실행하려면 이름을
지정하거나 `--all`을 덧붙이세요. 결과 파일에서 명령행 옵션을 읽지 않으므로
필요한 인수, 최적화 수준과 시간 제한은 다시 지정하세요.

실패한 ID가 사라졌거나 파일이 잘못되었거나 작업을 나누기 전에 선택한 테스트가
없으면 빌드 전에 상태 2로 종료합니다. 이전에 모두 통과했다면 아무 테스트도 실행하지 않습니다.
버전 1 결과 파일을 사용하세요. 파일 크기는 16 MiB 이하여야 하며
[JSON 읽기 제한](api.md#json-읽기)을 따릅니다.

## 교차 컴파일한 파일 검사하기

현재 컴퓨터에서 Windows용 빌드를 확인하려면 `tests/images.jhp`를 만드세요.

```text
import std.task { Context, jihoop }
import std.testing { expect_image }

pub fn test_windows(ctx: *Context) {
    let path = format(ctx.mem, f"{ctx.tmp}/hello.exe")
    jihoop(ctx, ["build", "--offline", ctx.opt, "--target", "windows",
                 "src/main.jhp", "-o", path])
    expect_image(path, "x86_64-windows")
}
```

`tests/main.jhp`에 `pub import "images.jhp" as images`를 추가한 뒤
`jihoop test images/windows`를 실행하세요. `expect_image`는 파일을
실행하지 않고 검사합니다. [대상 이름](targets.md)은 짧은 이름과 전체
이름을 모두 쓸 수 있습니다. Linux 정적 ELF의 세그먼트, Jihoox JX64 이미지,
Windows와 UEFI PE의 섹션, macOS Mach-O의 로드 명령과 각 실행 파일의 진입점을
확인합니다. [`uefi`](targets.md#x86-64-uefi)는 EFI 애플리케이션 하위 시스템,
비어 있는 가져오기 표와 재배치 디렉터리도 검사합니다.
Wasm은 처음의 식별 바이트와 버전만 확인합니다.

이미 메모리에 읽어 둔 파일은 `check_image(ctx.mem, bytes, target)`에
`[]u8` 슬라이스로 전달하세요. 결과 타입은 `Result([]u8, str)`입니다.
성공하면 비교에 쓸 수 있는 원래 바이트를 돌려주고 실패하면 이유를
문자열로 돌려줍니다.
[Jihoox](targets.md#x86-64-jihoox)에서는
[`libjihoop.jx.inspect`](../../lib/libjihoop/jx.jhp)로 파일 형식과 시작 ABI의
버전, 진입점의 종류와 코드 오프셋, 서비스 비트, 세그먼트 범위, 파일 전체
길이를 검사합니다. `jihoop test jihoox/header`로 바이트를 직접 채운 이미지에
이 검사를 적용해 볼 수 있습니다.

시스템 라이브러리와 동적으로 연결한 Linux 실행 파일에는
`expect_dynamic_image(path, target)` 또는
`check_dynamic_image(ctx.mem, bytes, target)`을 쓰세요. 두 함수는
Jihoop이 만든 동적 ELF의 세그먼트와 진입점, RELRO가 보호하는 로더
페이지를 검사합니다. 정적 ELF와 동적 ELF 모두 로드 세그먼트가 대상에
맞게 정렬되었는지, 파일에서 한 페이지를 공유하더라도 가상 메모리에서는
서로 다른 페이지를 쓰는지 확인합니다.

컴파일러 버전별 코드 크기를 비교할 때는
`image_code_size(ctx.mem, bytes, target)`를 호출하세요. 결과 타입은
`Result(i64, str)`입니다. Linux에서는 실행 권한이 있는 로드 세그먼트,
Jihoox에서는 디버그 영역 앞의 코드, Windows와 UEFI에서는 패딩을 뺀 `.text` 섹션, macOS에서는 `__text`
섹션, Wasm에서는 모듈 전체의 바이트 수를 셉니다. Linux에서는 이전
버전의 파일 배치도 허용합니다. 현재 배치와 진입점은 `check_image` 또는
`check_dynamic_image`로 검사하세요.
