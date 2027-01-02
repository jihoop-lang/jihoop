# Jihoop 스크립트

## 스크립트 실행하기

아래 코드를 `squares.jhp`로 저장하세요. 짝수만 골라 제곱을 더한 뒤 `20`을
출력합니다. 파일 맨 위에 가져오기 선언이나 식을 바로 쓸 수 있습니다.

```jihoop run
import std.slice { sum }

let squares = [for n in 1..=5 if n % 2 == 0 => n * n]
println(sum(squares))
```

```sh
jihoop squares.jhp
jihoop -e 'println(6 * 7)'
printf 'println(42)\n' | jihoop -
```

네이티브 컴파일러가 각 프로그램을 검사하고 실행합니다. `-e`와 `-c`는 소스
문자열을 받습니다. `-`는 표준 입력에서 프로그램을 읽습니다. 프로그램이
표준 입력에서 데이터를 읽어야 한다면 소스를 파일에 저장하세요.
[단어 빈도 예제](../../examples/script/top.jhp)는 유니코드 대소문자를
구분하지 않고 단어를 센 뒤 자주 나온 순서로 출력합니다.
[플레이그라운드](https://jihoop-lang.github.io/jihoop/?example=script/top#playground)에서
실행하거나 소스 저장소에서 다음 명령을 실행해 보세요.

```sh
printf 'Code Jihoop code\n' | jihoop examples/script/top.jhp 1
```

결과는 `code 2`입니다. `1`을 `2`로 바꾸면 두 단어가 모두 나옵니다.
`std.text.casefold_nfc`를 써서 완성된 음절로 쓴 `한글`과 자모가 분리된
`한글`도 한 단어로 합쳐 셉니다.

## JSON과 CSV 처리하기

[json_get](../../examples/script/json_get.jhp)으로 값 하나를 골라 간결한
JSON으로 출력할 수 있습니다. [JSON 포인터](api.md#json-값-선택하고-출력하기)
뒤에 파일 이름을 붙이거나 생략해 표준 입력을 읽으세요. 다음 명령은
`{"name":"Mina","paid":false}`를 출력합니다.

```sh
printf '{"orders":[{"name":"Mina","paid":false}]}\n' | jihoop examples/script/json_get.jhp /orders/0
```

전체 문서를 한 줄로 출력하려면 `''`를 넘기세요. 선택한 값이 `null`이면
`null`을 출력합니다. 문서나 경로가 잘못되었거나 값이 없거나 이름이 중복되면
표준 오류에 원인을 알리고 종료 상태 1을 반환합니다.

[청구서 예제](../../examples/script/invoices.jhp)는 JSON 배열에서 결제한
주문을 건너뛰고 [prices.jhp](../../examples/script/prices.jhp)의 함수를
호출해 배송비를 더합니다. 파일 이름이나 표준 입력을 뜻하는 `-`를 넘기세요.
인자를 생략하면 내장 예제 데이터를 씁니다. 첫 번째 명령은 `Pat 54`를 출력합니다.

```sh
printf '[{"customer":"Pat","amount":49}]\n' | jihoop examples/script/invoices.jhp -
jihoop examples/script/sales.jhp --top 1 --json
jihoop examples/script/sales.jhp --csv --top 1
printf 'product,quantity,price\nbook,3,200\n' | jihoop examples/script/sales.jhp -
```

[도시별 평균 예제](../../examples/script/averages.jhp)도 파일, `-` 또는
내장 데이터를 사용합니다. 도시마다 측정값 배열을 하나씩 받습니다. 평균을
계산할 때 `null`은 건너뛰고 숫자가 하나도 없는 도시는 `null`을 출력합니다.
측정값이 잘못되면 결과를 출력하기 전에 중단합니다. 다음 명령은
`{"서울":19.75,"제주":null}`을 출력합니다.

```sh
printf '{"서울":[18.5,null,2.1e1],"제주":[]}\n' | jihoop examples/script/averages.jhp -
```

[매출 예제](../../examples/script/sales.jhp)는 `product`, `quantity`,
`price` 열이 있는 CSV 파일을 여러 개 읽어 상품별 매출을 집계합니다.
파일 앞에 UTF-8 BOM이 있어도 됩니다. 상품명에 쉼표나 줄바꿈이 있으면
큰따옴표로 감싸고 안에 있는 큰따옴표는 두 번 쓰세요. 구문 오류에는 입력
이름과 레코드 번호가 나옵니다. 헤더가 1번입니다.
`--top`으로 표시할 행 수를 제한해도 텍스트와 JSON의 합계에는 모든 상품이
포함됩니다. 다른 도구에서 결과를 읽으려면 `--csv`를 쓰세요. `product,amount`
헤더 다음에 선택한 상품과 정수 금액을 매출이 큰 순서대로 출력합니다.
이 형식에서는 전체 합계를 생략하며 `--json`과 함께 쓸 수 없습니다.
주문 금액, 상품별 합계, 전체 합계 중 하나라도 부호 있는 64비트 정수
범위를 벗어나면 금액을 출력하기 전에 중단합니다.

[JSON Lines 예제](../../examples/script/jsonl.jhp)는 한 줄에 한 건씩 읽어
오류 메시지를 표준 오류로 보냅니다. 다른 명령은 표준 출력에서 JSON 결과만
읽을 수 있습니다. 한 행에 `quantity` 필드가 여러 개 있거나, 수량이
음수이거나, 누적 합계가 정수 범위를 넘으면 해당 행을 건너뛰고 다음 줄을
읽습니다.
JSON 문법 오류가 있으면 처음 오류가 난 줄과 열을 알려 줍니다.
도시별 평균, 청구서, 테스트 실행 시간 예제에서는 파일 이름이나 `stdin`도
함께 표시합니다. 열 번호는 유니코드 스칼라 단위로 1부터 셉니다.

JSON Lines와 [단어 빈도 예제](../../examples/script/top.jhp)는 입력을
한 줄씩 읽습니다. 한 줄에 16 MiB를 넘으면 JSON Lines는 줄 번호를 알리고
해당 줄을 건너뜁니다. 단어별로 횟수를 저장하는 단어 빈도 예제는 너무 긴
줄을 만나면 중단합니다. 매출 예제는 따옴표 안의 줄바꿈을 포함해 CSV 레코드
하나당 최대 16 MiB를 읽습니다. 청구서, 도시별 평균, `json_get` 예제는 파일이나
입력 스트림 하나당 최대 16 MiB를 읽습니다. [라이브러리 참조](api.md)에서
`std.input.next_line`, `std.csv`, `std.json`, `std.counter`를 살펴보세요. 소스 저장소에서
`jihoop test --offline script_examples`로 예제 출력을 확인할 수 있습니다.

[실행 시간 예제](../../examples/script/slowest.jhp)는
[테스트 결과](testing.md) 파일이나 표준 입력에서 최대 16 MiB를 읽습니다.
오래 걸린 순서로 테스트 ID, 나노초 단위 실행 시간, 상태를 출력합니다.
시간이 같으면 실행 순서를 유지하고, 측정값이 없는 테스트는 건너뜁니다.
소스 저장소에서 다음 명령으로 가장 오래 걸린 테스트 세 개를 찾아보세요.

```sh
jihoop test --offline --report-json timings.json script_examples
jihoop examples/script/slowest.jhp timings.json 3
```

처음 기록한 테스트의 모든 필드를 보려면
`jihoop examples/script/json_get.jhp /cases/0 timings.json`을 실행하세요.

## 다른 프로그램에 인자 전달하기

다음 내용을 `check.jhp`로 저장하세요. 이름에 공백이 있어도 파일 하나가
인자 하나로 전달됩니다. `std.task.jihoop`은 스크립트를 시작한 컴파일러를
호출하고 검사가 실패하면 멈춥니다.

```text
#!/usr/bin/env jihoop
import std.arena { release }
import std.task { context, jihoop }

fn main(argc: i64, argv: **u8) {
    let ctx = context(argc, argv)
    defer release(ctx.mem)
    for path in ctx.args {
        jihoop(ctx, ["check", "--offline", path])
    }
}
```

```sh
jihoop check.jhp squares.jhp
jihoop run --offline check.jhp -- squares.jhp
```

첫 번째 명령에서 `check.jhp` 뒤에 오는 인자는 옵션이나 `--`까지 모두
스크립트로 넘어갑니다. 컴파일러에 옵션을 줄 때는 두 번째 형식을 쓰세요.
유닉스에서는 첫 줄을 넣고 `chmod +x check.jhp`를 실행하면
`./check.jhp squares.jhp`처럼 직접 실행할 수도 있습니다.

이 스크립트는 컨텍스트를 직접 만들었으므로 `main`이 반환할 때
`ctx.mem`을 해제합니다. [빌드 대상, CI 작업, 테스트](tasks.md)에
전달되는 컨텍스트는 Jihoop이 생성한 호출 코드에서 만들고 해제합니다.

다른 실행 파일을 호출할 때 `run(ctx, ["git", "status", "--short"])`은
출력을 터미널로 보냅니다. `output`은 `code`, `stdout`, `stderr`가 담긴
레코드를 돌려줍니다. `feed`로 자식 프로그램에 표준 입력도 줄 수 있습니다.
모두 인자를 배열로 받아 셸을 거치지 않고 전달합니다.

## Jihoop Script 프로그램 옮기기

예전 `jihoop-script` 인터프리터는 `.jhps` 파일을 사용했습니다. 로직을
`.jhp`로 옮기고 `jihoop check`로 검사하세요. 확장자만 바꾸면 동적 값,
자동으로 주어지던 `args`와 기존 네이티브 브리지 호출은 그대로 남습니다.

| 예전 방식 | Jihoop에서 쓰는 방법 |
| --- | --- |
| 암묵적으로 주어지는 인자 | 위 예제처럼 `main`에서 `ctx.args`를 읽고 `defer release(ctx.mem)`으로 해제 예약 |
| 수를 거르는 파이프라인 | 위 제곱 예제처럼 조건을 둔 컴프리헨션 |
| 단어 빈도 계산과 대소문자 통일 | `std.counter`와 `std.text.casefold` |
| 네이티브 브리지 호출 | `.jhp` 모듈에서 함수 가져오기 |
| 외부 도구 실행 | `std.task`에 인자를 각각 배열 원소로 전달 |

[옮겨 놓은 예제](../../examples/script/)와 내 프로그램을 비교해 보세요.
자주 실행하는 명령은 [빌드와 CI 작업](tasks.md)에, 기대하는 결과는
[테스트](testing.md)에, 의존성은 [프로젝트 선언](project.md)에 적습니다.
