# 빌드할 때 정규식 검사하기

[English](../regex-static.md) · [정규식](regex.md) · [타입이 있는 캡처](regex-extract.md)

프로그램에 포함할 패턴은 리터럴이나 문자열 상수로 작성할 수 있습니다.
컴파일러가 패턴을 검사하고 반복을 펼친 뒤 명령어 표를 만듭니다.
한 번의 컴파일에서 이스케이프를 해석한 내용이 같은 리터럴은 명령어 표를
공유합니다. 구조체의 필드는 타입마다 따로 검사합니다.
다음 예제는 `true`와 `서울 42`를 출력합니다.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

struct Ticket { team: str, id: u32 }
const TICKET = `(?<team>\p{L}+)-(?<id>[0-9]+)`

let mem = arena()
defer release(mem)
let re = regex.static_compile(mem, TICKET)
println(regex.full_match(re, "서울-42"))
match regex.static_extract(Ticket, mem, TICKET, "서울-42") {
    Ok(ticket) => println(ticket.team, ticket.id)
    Err(e) => println(e.field, e.message)
}
```

두 번째 그룹에서 `?<id>`를 지워 보세요. `jihoop check`가 호출 위치와
그룹 이름이 필요한 `id` 필드를 함께 가리킵니다. 그룹을 닫지 않으면
이스케이프가 들어간 문자열에서도 여는 괄호를 가리킵니다. 메시지의
패턴 위치는 이스케이프를 해석한 UTF-8 바이트를 0부터 센 값입니다.

## 메모리를 할당하는 시점 고르기

- `static_compile(mem, pattern)`은 유효한 아레나에 검색기를 만듭니다.
  반복문에서는 이 검색기를 재사용하세요. 검색과 캡처의 의미는 `compile`과
  같고 포인터를 바로 돌려줍니다. 아레나가 널이면 널 포인터를 돌려줍니다.
- `static_extract(T, mem, pattern, text)`는 검색기를 만들고 첫 일치 결과를
  `T`로 변환합니다. 선택 필드를 포함해 모든 필드는 공개 상태여야 하고
  각각에 대응하는 이름 그룹이 필요합니다.
  일치하는 부분이 없거나 필수 그룹이 빠지거나 값이 잘못된 경우에는 실행 중
  `Err`를 돌려줍니다. 변환을 반복할 때는 `static_compile`로 한 번만 만들고
  `extract`나 `extract_full`에 검색기를 넘기세요.
- `const IMAGE = regex.static_pattern(TICKET)`은 명령어 표만 프로그램에
  넣습니다. `regex.load(mem, IMAGE)`는 새 검색기를 `Result`로 돌려줍니다.
  [전체 예제](../../examples/script/regex_static.jhp)에서 확인하세요.

세 함수는 직접 호출해야 합니다. 가져올 때 붙인 별칭이나
`let pattern: str = TICKET`처럼 값을 바꿀 수 없는 바인딩은 원래 리터럴과
소스 위치를 유지합니다. 가변 바인딩이나 실행 중에 계산한 패턴에는
`compile(mem, pattern)`을 쓰세요.

## 컴파일한 데이터 재사용하기

`encode(mem, re)`는 `Result(str, RegexError)`를 돌려줍니다.
성공한 경우 값은 길이를 가진 이진 `str`입니다. 0 바이트가
들어갈 수 있으니 원래 바이트를 그대로 보관하세요. `load`는 명령어 범위와
연결, 문자 클래스, 이름, 그룹 슬롯을 검사하고 검색 큐를 새로 만듭니다.
불러온 뒤에 입력 데이터는 해제해도 됩니다. 잘못된 이미지는 이미지 안의
바이트 위치를 담은 `RegexError`를 돌려줍니다.

이 형식은 컴파일러와 표준 라이브러리 버전에 종속됩니다. 유니코드 표가
바뀌거나 버전을 올리면 이미지를 다시 만드세요. 오래 보관하려면 패턴을
저장하고 다시 컴파일하세요. 한 프로세스 안에서 작업자끼리 프로그램을
공유하려면 `prepare`와 `matcher`를 사용하세요.
