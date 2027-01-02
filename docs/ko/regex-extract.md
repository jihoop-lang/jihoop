# 정규식으로 구조체 읽기

[English](../regex-extract.md) · [정규식](regex.md)

캡처 이름을 구조체의 필드 이름과 같게 지정하세요. `extract_full`이 전체 입력이
일치하는지 확인하고 캡처한 바이트를 필드 타입에 맞춰 변환합니다. 아래 프로그램은
`Alice 24 true`를 출력합니다.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

struct User { name: str, age: i64, active: bool }

let mem = arena()
defer release(mem)
let pattern = `(?<name>\p{L}+) age=(?<age>\d+) active=(?<active>true|false)`
match regex.compile(mem, pattern) {
    Ok(re) => {
        match regex.extract_full(User, mem, re, "Alice age=23 active=true") {
            Ok(user) => println(user.name, user.age + 1, user.active)
            Err(e) => println(e.field, e.start, e.end, e.message)
        }
    }
    Err(e) => println(e.offset, e.message)
}
```

`jihoop examples/script/regex_extract.jhp`로
[티켓 로그 예제](../../examples/script/regex_extract.jhp)를 실행해 보세요.
두 번째 티켓에 적힌 `2023-02-29`는 정규식에 일치하지만 달력에 없는 날짜입니다.
프로그램은 원본의 42번부터 51번 바이트에 있는 `due` 필드의 오류를 알리고
세 번째 티켓까지 읽습니다.

## 변환할 대상 고르기

모든 함수가 `Result(T, regex.ExtractError)`를 반환합니다.

| 호출 | 대상 |
| --- | --- |
| `extract(T, mem, re, text)` | 입력에서 처음 일치한 부분 |
| `extract_full(T, mem, re, text)` | 입력 전체와 일치한 결과 |
| `extract_captures(T, mem, re, groups)` | 같은 정규식에서 저장한 그룹을 다시 검색하지 않고 변환 |
| `next_extract(T, mem, &cursor)` | `find_all`이나 `find_overlapping` 커서의 다음 결과 |

변환에 실패해도 커서는 한 번 전진합니다. `regex.ExtractNoMatch`를 받으면
순회를 끝내세요. 순회하는 동안 입력과 정규식을 유지하세요. 직접 검색하거나
커서로 읽을 때는 정규식의 캡처 슬롯을 그대로 써서 그룹 목록을 할당하지 않습니다.
결과의 문자열, `Match.text`와 큰 정수는 `mem`에 저장하므로 입력 버퍼를
재사용할 수 있습니다. 뒤쪽 필드에서 변환이 실패해도 앞서 할당한 공간은
아레나에 남습니다. 큰 로그를 읽을 때는 결과용 아레나를 따로 두고 각 행을
처리한 뒤 초기화하세요.

## 필드와 타입 고르기

컴파일러는 Jihoop 구조체의 [각 필드에 맞춰 반복문을 펼칩니다](language.md#구조체의-필드-순회하기).
공개 필드를 사용하세요. 공용체와 지원하지 않는 필드 타입은 컴파일 오류로
알려 줍니다. `Option`을 포함해 모든 필드에 같은 이름의 그룹이 있어야 합니다.
대소문자까지 정확히 일치해야 합니다. 필드에 쓰지 않은 그룹은 무시합니다.
선언 순서로 변환하며 처음 실패한 필드의 오류를 반환합니다.

| 필드 타입 | 변환 규칙 |
| --- | --- |
| `str` | 중간의 NUL을 포함한 원본 바이트 |
| `regex.Match` | 원본의 시작 및 끝 바이트 위치와 캡처한 바이트의 사본 |
| `bool` | 정확히 `true` 또는 `false` |
| `i8`, `i16`, `i32`, `i64` | 범위를 확인하는 부호 있는 10진 정수 |
| `u8`, `u16`, `u32`, `u64` | 범위를 확인하는 부호 없는 10진 정수. 음수 부호는 허용하지 않음 |
| `f32`, `f64` | 지수도 지원하는 [10진수 입력 규칙](api.md#숫자나-글자를-한-줄씩-입력받기) |
| `std.date.Date`, `std.date.DateTime` | [그레고리력 날짜 또는 UTC 오프셋이 있는 시각](api.md#날짜와-시각) |
| `std.bigint.BigInt`, `std.bigint.BigUint` | 부호가 있거나 없는 임의 정밀도 10진 정수 |
| `std.option.Option(T)` | 그룹을 건너뛰면 `None`, 일치하면 위 타입 중 하나로 변환한 뒤 `Some`으로 감싼 값 |

빈 문자열과 일치한 그룹은 캡처에 참여한 것입니다. 이때 `Option(str)`은
`Some("")`을 받고 `Option(i64)`는 변환 오류를 냅니다. 숫자를 읽을 때는
앞뒤의 ASCII 공백을 무시합니다. 반복된 그룹에서는 마지막으로 참여한 캡처를
씁니다.

## 오류 처리하기

`kind`는 오류 종류입니다. `field`는 필드 이름이며 필드가 없으면 `""`입니다.
`group`은 그룹 번호입니다. `start`와 `end`는 원본 입력에서 바이트 단위로 센
`[start, end)` 범위입니다. 알 수 없는 번호와 위치에는 `-1`을 씁니다.
필드 이름과 `message`는 입력을 해제해도 사용할 수 있습니다.

| `std.regex`의 오류 종류 | 의미 |
| --- | --- |
| `ExtractNoMatch` | 검색 결과나 커서의 다음 결과가 없거나 저장한 그룹 목록이 빔 |
| `UnknownGroup` | 패턴에 필드와 이름이 같은 그룹이 없음 |
| `AbsentCapture` | 필수 그룹이 일치에 참여하지 않음 |
| `InvalidCapture` | 캡처한 문자열을 요청한 타입으로 변환할 수 없음 |
| `CaptureOverflow` | 값이 필드 타입의 범위나 할당 한도를 넘음 |
| `InvalidExtractInput` | 아레나, 정규식, 커서가 없거나 저장한 그룹 목록이 불완전함 |
