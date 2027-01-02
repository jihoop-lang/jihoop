# 라이브러리 레퍼런스

찾는 선언의 이름을 검색하거나 아래에서 모듈을 선택하세요.
각 모듈 페이지에는 그 파일이 직접 가져오는 모듈과 공개한 선언이 나옵니다.
가져온 모듈 옆의 `pub`은 [다시 공개한 이름](modules.md#공개할-이름-정하기)이
있다는 표시입니다. 이름 옆의 소스 링크를 누르면 구현이 시작되는 줄로 이동합니다.

`*`는 해당 모듈의 공개 이름 전체를 뜻합니다.
[표준 라이브러리의 진입점](../../lib/std/mod.jhp)에 나오는 `as io`처럼
별칭을 붙이면 그 이름으로 모듈을 사용할 수 있습니다.

터미널에서 `jihoop doc sum`을 실행하면 가져오는 방법과 짧은 예제가 나옵니다.
`jihoop repl` 안에서는 `:doc sum`을 입력하세요. `jihoop doc --ko std`로
인터넷 연결 없이 [공개 이름을 찾아볼 수 있습니다](compiler.md#터미널에서-문서-읽기).

## 프로젝트 관리하기

[std.package](project.md)로 프로젝트 정보를 선언하고 [std.testing](testing.md)으로
예상 결과를 검사합니다. 네이티브 환경에서 명령을 실행하거나 프로그램을 빌드할 때는
[std.task, std.build, std.ci](tasks.md)를 직접 가져오세요. 컴파일러도
`std.file.write_new`로 기존 파일을 덮어쓰지 않고 새 파일을 만들고
`std.path.executable_path`로 대상에 맞는 실행 파일 이름을 정합니다.
`std.file.write_new_mode`의 네 번째 인수로 유닉스 권한을 지정할 수 있습니다.
공개할 파일을 쓸 때는 `std.task.publish_file`을 사용하세요.

## 숫자나 글자를 한 줄씩 입력받기

**프로그램 입력** 칸에 `42`를 넣고 **실행**을 누르면 `Ok(42)`가 나옵니다.
`4.2`로 바꾸면 `Err(InvalidInteger)`가 나옵니다. 입력 칸을 비우고 다시
실행하면 `Err(EndOfInput)`이 나옵니다.

터미널에서는 `out/jihoop run examples/learn/input.jhp`로
[같은 프로그램](../../examples/learn/input.jhp)을 실행하고 `42`를 입력한 뒤
Enter를 누르세요.

```jihoop run stdin
import std.input { read_int }

println(read_int())
```

[`std.input`](../../lib/std/input.jhp)에서 한 줄이나 정수를 읽는 함수는
`Result(T, InputError)`를 반환합니다.
`match`로 값과 오류를 각각 어떻게 처리할지 정할 수 있습니다.
[`Result`, `Ok`, `Err`](../../lib/std/result.jhp)도 같은 모듈에서 가져올 수 있습니다.

- `read_int()`는 표준 입력에서 한 줄을 읽습니다. 성공하면 `i64` 값을
  돌려줍니다. 이미 문자열이 있다면 `parse_int("  -42 ")`로 `Ok(-42)`를
  얻습니다. `*u8` 문자열의 끝은 처음 만나는 NUL 바이트입니다.
- 두 함수 모두 앞뒤의 ASCII 공백을 무시합니다. `+`나 `-` 부호는 생략할
  수 있고 `0`부터 `9`까지의 숫자가 한 자리 이상 있어야 합니다. 빈 문자열이나
  공백뿐인 문자열은 `EmptyLine`, 형식이 잘못되었거나 포인터가 널이면
  `InvalidInteger`가 나옵니다. −9223372036854775808부터
  9223372036854775807까지의 범위를 벗어나면 `IntegerOutOfRange`가 나옵니다.
- `parse_uint(text)`는 0부터 18446744073709551615까지의 `u64`를 읽습니다.
  공백과 숫자 규칙은 같고 `+`를 쓸 수 있습니다. `"-0"`처럼 값이 0이라도
  `-`가 있으면 `InvalidInteger`를 반환합니다.
- `read_line(mem)`은 끝에 NUL을 붙인 문자열을 아레나에 저장합니다.
  아레나를 초기화하거나 해제할 때까지 사용할 수 있습니다. 빈 줄을 읽으면
  `Ok("")`, 한 바이트도 읽기 전에 입력이 끝나면 `Err(EndOfInput)`을 반환합니다.

[목록에서 숫자만 골라 더해 보세요](../../examples/learn/parse.jhp).
가운데 값은 정수로 읽을 수 없어서 `14`와 `28`만 더합니다. `"oops"`를
`"-2"`로 바꾸면 합계는 `40`이 됩니다.

```jihoop run
import std.input { parse_int, Ok }

var total = 0
for text in ["14", "oops", "28"] {
    if let Ok(n) = parse_int(text) { total += n }
}
println(total)
```

이 목록의 원소는 `str`입니다. `u8` 배열이나 슬라이스도 전달할 수 있습니다.
지정한 길이만큼만 읽으므로 `parse_int("42x"[..2])`의 결과는 `Ok(42)`입니다.
그 안에 NUL이 있으면 오류가 납니다. 따옴표로 쓴 문자열을 그대로 넘기거나
`*u8`를 쓰면 위에서 설명한 C 문자열 규칙을 따릅니다.

소수로 기록한 측정값은 `parse_f32`나 `parse_f64`로 읽으세요.
[측정값 예제](../../examples/learn/readings.jhp)의
마지막 값은 단위가 붙어 있어서 `Err(InvalidFloat)`가 나옵니다.

```jihoop run
import std.input { parse_f32, parse_f64 }

println(parse_f32(".125"))
for s in [" -2.5 ", "3e-2", "12kg"] { println(parse_f64(s)) }
```

두 함수 모두 `parse_int`와 같은 문자열과 바이트 입력을 받습니다.
앞뒤의 ASCII 공백을 무시하고 부호, 소수점, `e`나 `E`로 시작하는 지수를
읽습니다. 소수점 앞이나 뒤에 숫자가 한 자리 이상 있어야 합니다. 지수에도
부호를 쓸 수 있고 숫자가 한 자리 이상 필요합니다. 빈 입력, 밑줄, 타입 접미사,
`inf`, `nan`은 `InvalidFloat`가 됩니다. `FloatError`의 다른 경우인
`FloatOutOfRange`는 오버플로를 뜻합니다. 지정한 정밀도로 한 번만 반올림하며
정확히 중간이면 마지막 비트가 0인 쪽을 택합니다. 아주 작은 값은 부호를
유지한 채 0으로 반올림될 수 있습니다.

이번에는 이름을 받아 볼까요? 아래에 `Robin`을 입력하고 실행하면
`Hello, Robin`이 나옵니다. 아레나는 `release(mem)`을 호출할 때까지
읽어 온 한 줄을 보관합니다.

```jihoop run stdin
import std.arena { arena, release }
import std.input { read_line, Ok, Err }

let mem = arena()
match read_line(mem) {
    Ok(name) => println("Hello,", name)
    Err(reason) => println(reason)
}
release(mem)
```

`read_line`과 `read_int`의 한 줄 길이 제한은 `LINE_LIMIT`(4096바이트)입니다.
다른 크기가 필요하면 쓰기 가능한 슬라이스를 `read_line_into(storage)`에
넘기세요. 마지막 NUL에 한 바이트를 남기고 그 앞에 쓴 바이트 수를 돌려줍니다.
예를 들어 `var buf = zeroed([33]u8)`를 준비하면 `read_line_into(buf[..])`로
32바이트까지 읽을 수 있습니다. 실패하면 첫 바이트를 0으로 바꿉니다.
슬라이스가 비어 있거나 아레나 포인터가 널이면 입력을 읽지 않고
`MissingStorage`를 반환합니다.

세 함수 모두 줄 끝의 LF나 CRLF를 제거합니다. 마지막 줄에 줄바꿈이 없어도
읽을 수 있고 CR만 있으면 그대로 둡니다. 줄이 너무 길거나 NUL이 들어 있으면
그 줄을 끝까지 읽고 `LineTooLong`이나 `EmbeddedNul`을 반환합니다.
다음 호출은 새 줄에서 시작합니다. 인터럽트로 읽기가 중단되면 다시 시도합니다.
다른 시스템 오류는 `os_read`가 돌려준 음수 코드를 `ReadFailed(code)`에 담아
반환합니다.

열린 파일이나 파이프에서 여러 줄을 읽으려면 `let r = line_reader(mem, fd, limit)`로
리더를 한 번 만드세요. 표준 입력의 `fd`는 `0`입니다. `limit`은 LF나 CRLF를
제외한 한 줄의 최대 바이트 수입니다. 아레나가 널이거나 디스크립터가 음수이거나
한도가 0부터 536870911까지의 범위를 벗어나면 널 포인터를 반환합니다.

- `next_line(r)`는 중간의 0 바이트와 LF 없이 끝나는 마지막 줄도 그대로
  읽어 `Ok(line)`에 빌린 `str`을 담아 반환합니다. 다음 호출 전에 쓰거나
  복사하세요. 읽는 동안 리더의 아레나를 유지하세요.
- `Err(LineTooLong)`이 나오면 다음 줄을 계속 읽을 수 있습니다.
  `Err(EndOfInput)`이나 `Err(ReadFailed(code))`가 나오면 읽기가 끝납니다.
- 여러 줄을 미리 읽을 수 있으므로 끝까지 같은 리더를 쓰고 직접 연 파일은
  닫아 주세요. 다른 코드와 표준 입력을 공유하는 프롬프트에서는 `read_line`을 쓰세요.

[JSON Lines 예제](../../examples/script/jsonl.jhp)는 디코딩한 값에 별도
아레나를 쓰고 한 줄을 처리할 때마다 초기화합니다.

## 문자열 다루기

[이름별로 점수를 합산해 보세요](../../examples/learn/scoreboard.jhp).
각 줄의 첫 칸은 이름이고 나머지 칸에 숫자가 있으면 점수에 더합니다.
`17`을 `22`로 바꾸면 세 사람의 점수가 같아집니다.

```jihoop run
import std.text { lines, split }
import std.input { parse_int, Ok }

let results = "Ada,12,30\nLin,20,17\nMax,9,8,25"
for row in lines(results) {
    var total = 0
    for i, field in split(row, ",") {
        if i == 0 {
            print(f"{field}: ")
            continue
        }
        if let Ok(points) = parse_int(field) { total += points }
    }
    println(total)
}
```

[`std.text`](../../lib/std/text.jhp)는 `str`이 가리키는 바이트를 빌려 씁니다.
잘라 낸 조각을 모두 쓸 때까지 원래 저장 공간을 유지하세요. 반복문은
조각을 하나씩 받아 오고 `break`를 만나면 즉시 멈춥니다.

- `lines(s)`는 줄 끝의 LF나 CRLF를 떼고 중간에 있는 빈 줄은 유지합니다.
  맨 끝에 줄바꿈이 하나 있어도 빈 줄을 하나 더 만들지 않습니다.
- `split(s, ",")`는 맨 앞과 뒤를 포함해 빈 칸도 돌려줍니다. 여러 바이트로
  된 구분자도 쓸 수 있습니다. 따옴표는 일반 문자처럼 취급합니다.
- `words(s)`는 연속된 ASCII 공백을 건너뜁니다. `trim(s)`은 문자열 양 끝의
  ASCII 공백을 지웁니다.
- `unicode_words(s)`는 줄 바꿈 없는 공백과 전각 공백을 포함해 유니코드
  `White_Space` 문자로 단어를 나눕니다. 문장 부호는 그대로 둡니다.
  스칼라 하나에 같은 판정을 적용하려면 `unicode_space(cp)`를 씁니다.
  전각 공백은 `unicode_space(0x3000)`이 `true`를, 폭이 없는 공백은
  `unicode_space(0x200b)`가 `false`를 돌려줍니다.
- `chars(s)`와 `split(s, "")`는 유니코드 스칼라 하나씩 돌려줍니다.
  잘못된 바이트도 하나씩 돌려줍니다. 글자와 결합 기호는 따로 나옵니다.
  `s` 자체에 `for`를 쓰면 바이트 단위로 읽습니다.
- 자모로 풀어 쓴 한글이나 결합 기호가 붙은 글자를 한 번에 읽으려면
  `std.grapheme`에서 `clusters`를 가져오세요. [예제](../../examples/script/graphemes.jhp)는
  `"é한🇰🇷👩🏾‍🚀"`를 네 조각으로 읽습니다. 각 조각은 원본 바이트를 빌립니다.
  `clusters(s)`는 유니코드 18의 [UAX #29](https://www.unicode.org/reports/tr29/tr29-49.html)에
  정의된 기본 확장 자소 군집 규칙을 따릅니다. 잘못된 바이트는 하나씩
  따로 돌려줍니다. 직접 커서를 옮길 때는 `std.grapheme.next`에 `&cursor`를
  넘기면 `Some(str)`이나 `None`을 받습니다.
- `index_of(s, part)`는 `Some(byteOffset)`이나 `None`을 돌려줍니다.
  빈 문자열의 시작 위치는 0입니다. 포함 여부나 시작과 끝만 확인하려면
  `contains`, `starts_with`, `ends_with`를 쓰세요. 빈 문자열은 셋 다 참입니다.
- `collect(mem, parts)`는 `split(text, ",")` 같은 커서에 남은 조각을
  변경 가능한 슬라이스에 모읍니다. 조각을 인덱스로 찾거나 순서를 바꿀 수
  있습니다. 각 조각은 원본을 빌리며 기존 커서는 움직이지 않습니다.
- `count(text, pattern)`은 겹치지 않는 일치 항목의 수를 셉니다. 빈 패턴은
  `replace`와 마찬가지로 문자 사이와 양 끝에 일치합니다.
- `repeat(mem, text, times)`는 문자열을 지정한 횟수만큼 반복해 아레나에
  저장합니다. 횟수가 0 이하이면 빈 문자열을 반환합니다.
- `join(mem, values, separator)`는 문자열 슬라이스의 각 항목 사이에 구분자를
  넣어 `mem`에 복사합니다. 빈 문자열과 NUL 바이트는 그대로 유지하고,
  빈 슬라이스에서는 `""`를 돌려줍니다. 예를 들어
  `join(mem, ["a", "", "b"], ":")`의 결과는 `"a::b"`입니다.
  `repeat`와 `join`은 복사하기 전에 결과의 전체 바이트 수가 아레나의
  단일 할당 한도인 1 GiB 이내인지 확인하고 한 번만 할당합니다.
- `replace(mem, s, part, value)`는 왼쪽부터 겹치지 않는 `part`를 모두
  `value`로 바꾼 결과를 아레나 `mem`에 복사합니다. `part`가 비어 있으면
  양 끝과 `chars`가 돌려주는 조각 사이마다 `value`를 넣습니다.
- `upper(mem, s)`와 `lower(mem, s)`는 유니코드 18 기본 규칙에 따라 대문자나
  소문자로 바꾼 결과를 `mem`에 복사합니다. 시스템의 언어 설정과 관계없이
  `upper(mem, "Straße")`는 `"STRASSE"`를, `lower(mem, "ΟΣ")`는 `"ος"`를
  돌려줍니다. 중간에 있는 0과 잘못된 UTF-8 바이트는 그대로 둡니다.
- `casefold(mem, text)`는 대소문자 구분 없이 비교할 수 있도록 유니코드 18의
  기본 전체 케이스 폴딩 규칙을 적용합니다. `"Straße"`와 `"STRASSE"`는 모두
  `"strasse"`가 되고 그리스어 소문자 시그마 두 형태는 `"σ"`가 됩니다.
  중간에 있는 0과 잘못된 바이트를 보존하며 유니코드 정규화는 하지 않습니다.
- `nfc(mem, text)`와 `nfd(mem, text)`는 유니코드 18의 정규 조합형과 정규
  분해형으로 문자열을 아레나에 복사합니다. 예를 들어 `nfc(mem, "한")`은
  `"한"`을, `nfd(mem, "é")`는 `e` 뒤에 결합 악센트가 붙은 문자열을 반환합니다.
  중간에 있는 0과 잘못된 바이트를 보존합니다. 호환 문자 변환을 적용하지
  않으므로 `"①"`과 `"1"`은 서로 다릅니다.
- 대소문자와 정규화 방식에 관계없이 같은 키를 얻으려면
  `casefold_nfc(mem, text)`를 쓰세요. `"CAFÉ"`와 `"café"`가 모두 `"café"`가
  됩니다. [단어 빈도 예제](../../examples/script/top.jhp)는 이 키로 횟수를 셉니다.
  원본 문자열과 식별자, 일반 바이트 비교 규칙은 바뀌지 않습니다.

## 정규식으로 찾기

겹치는 검색, 캡처 순회, 치환 템플릿과 콜백은 [정규식 안내](regex.md)를 참고하세요.

[티켓 예제](../../examples/script/regex.jhp)는 번호 두 개를 찾아 가립니다.
아래 프로그램은 `7 10 #42`와 `18 22 #107`을 출력합니다. 한글 한 음절이
UTF-8에서 3바이트를 차지하므로 `서울 ` 다음의 첫 번호는 7번 바이트에서 시작합니다.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

let mem = arena()
defer release(mem)
match regex.compile(mem, `#\d+`) {
    Ok(re) => {
        for hit in regex.find_all(re, "서울 #42, Busan #107") {
            println(hit.start, hit.end, hit.text)
        }
    }
    Err(e) => println(e.offset, e.message)
}
```

[`std.regex`](../../lib/std/regex.jhp)는 패턴을 아레나에 한 번 컴파일합니다.
문법 오류가 있으면 0부터 센 바이트 위치 `offset`과 설명 `message`를 돌려줍니다.
컴파일한 정규식은 검색에 필요한 메모리를 재사용합니다. 동시에 검색하려면
`prepare(mem, pattern)`으로 한 번 컴파일한 뒤 각 스레드에서
`matcher(local_mem, program)`으로 검색기를 따로 만드세요. 모든 검색기가
끝날 때까지 프로그램의 아레나를 유지하세요. `compile`은 한 아레나에서 두 단계를 수행합니다.

- `is_match(re, text)`는 입력 어디든 일치하는 부분이 있는지 확인합니다.
  `^`와 `$`는 전체 입력의 처음과 끝을 뜻합니다. `find(re, text)`의 반환 타입은
  `Option(Match)`입니다. 가장 왼쪽에서 시작하는 결과를 고르고 시작 위치가
  같으면 패턴에 적힌 순서를 따릅니다.
- `full_match(re, text)`는 입력 전체와 일치하는 경로가 있는지 검사합니다.
  `a|ab`로 `ab`를 검색하면 `find`는 `a`를 반환하고 `full_match`는 `ab`로 성공합니다.
  `full_captures(mem, re, text)`는 전체가 일치한 경로의 그룹을 저장합니다.
- `find_all(re, text)`는 서로 겹치지 않는 결과를 차례로 돌려줍니다.
  `hit.text`는 원본의 `text[hit.start..hit.end]`를 빌립니다. 빈 문자열이
  일치하면 유니코드 스칼라 하나만큼 전진합니다. 입력의 끝에서도 한 번 일치할 수
  있습니다. 잘못된 UTF-8 바이트는 하나씩 U+FFFD로 읽고 결과에는 원본을 보존합니다.
- `captures(mem, re, text)`는 일치하는 부분이 없으면 빈 슬라이스를 반환합니다.
  일치하면 0번에 전체 결과를 담고 여는 괄호 순서대로 그룹 번호를 붙입니다.
  한 번도 일치하지 않은 그룹은 `None`이고 빈 문자열을 캡처하면 시작 위치와
  끝 위치가 같은 `Some`입니다. 반복한 그룹에는 마지막 캡처가 남습니다.
- `(?<id>\d+)` 또는 `(?P<id>\d+)`처럼 그룹에 최대 256바이트의 고유한 UTF-8 식별자를 붙이세요.
  이름이 있는 그룹도 여는 괄호 순서대로 번호를 받습니다. `captures`나
  `full_captures`의 결과에서 `named(re, groups, "id")`로 그룹을 찾습니다.
  이름이 없거나 그룹이 일치하지 않으면 `None`입니다. `group_count(re)`는 0번을
  제외한 그룹 수를 반환합니다. `group_index(re, name)`과 `group_name(re, index)`는
  각각 번호와 이름을 `Option`으로 반환합니다.
- `replace(mem, re, text, replacement)`는 일치하는 부분을 모두 `replacement`
  그대로 바꿔 `mem`에 복사합니다. `split(mem, re, text)`는 빈 필드까지
  포함한 목록을 `mem`에 저장하고 각 필드의 바이트는 원본에서 빌립니다.

`.`은 LF를 제외한 스칼라 하나, `[a-z]`와 `[^a-z]`는 문자 범위와 그 여집합,
`|`는 여러 선택지를 뜻합니다. `(…)`는 캡처하고 `(?:…)`는 묶기만 합니다.
`\d`, `\s`, `\w`는 각각 ASCII 숫자, 공백 문자, 단어 문자(영문자, 숫자,
밑줄)를 뜻합니다. 대문자로 쓰면 각각의 여집합입니다. `\b`와 `\B`는 ASCII
단어 경계인지, 경계가 아닌지를 검사합니다. `*`, `+`, `?`, `{n}`, `{n,}`,
`{n,m}`은 가능한 한 많이 반복합니다. 뒤에 `?`를 붙이면 가능한 한 적게
반복합니다. 전후방 탐색에는 [`compile_with_lookaround`](regex-lookaround.md)를
사용하세요. 역참조는 지원하지 않습니다.

유니코드 18 속성은 `\p{Hangul}`, `\p{L}`처럼 쓰고 여집합은 `\P{Nd}`처럼
씁니다. [플래그와 유니코드](regex.md#플래그와-유니코드)에서 대소문자 무시,
여러 줄과 확장 패턴 사용법을 확인하세요.

패턴이 고정되어 있으면 검색 한 번에 걸리는 시간은 입력 길이에 비례합니다.
여러 결과를 순회할 때는 일치한 부분 다음부터 새로 검색합니다. 패턴은
16,384바이트, 그룹 중첩은 64단계, 캡처는 32개, 반복 횟수에 쓰는 수는
1,000까지 허용합니다. 반복을 펼친 뒤의 크기는 8,192단계로 제한합니다.

## 날짜와 시각

[`std.date`](../../lib/std/date.jhp)는 그레고리력으로 `0001-01-01`부터
`9999-12-31`까지 다룹니다. 이 프로그램은 `2024-02-29`와 유닉스 기준 시각
1나노초 전인 `1969-12-31T23:59:59.999999999Z`를 출력합니다.

```jihoop run
import std.arena { arena, release }
import std.date
import std.result { Ok }

let mem = arena()
defer release(mem)
if let Ok(today) = date.parse_date("2024-02-28") {
    if let Ok(tomorrow) = date.add_days(today, 1) {
        println(date.format_date(mem, tomorrow))
    }
}
println(date.format_datetime(mem, date.from_unix_ns(-1)))
```

- `parse_date`는 `YYYY-MM-DD` 형식을 읽습니다. 달력에 없는 날짜는
  `Err(InvalidDate)`입니다. `weekday`는 월요일을 1, 일요일을 7로 셉니다.
  `to_days`와 `from_days`는 1970년 1월 1일을 0일로 잡습니다.
  `days_between(a, b)`는 `a`에서 `b`까지의 날짜 차이를 부호와 함께 돌려줍니다.
- `parse_datetime`에는 `YYYY-MM-DDThh:mm:ss` 다음에 필요하면 소수점과
  1~9자리 숫자를 쓰고 끝에 `Z`나 `+09:00` 같은 고정 오프셋을 붙입니다.
  `format_datetime`은 소수부 끝의 0을 버리고 UTC를 `Z`로 씁니다.
  두 출력 함수 모두 필드 값이 잘못되면 빈 문자열을 돌려줍니다.
- `with_offset(t, minutes)`는 같은 순간을 다른 오프셋으로 표시합니다.
  UTC보다 동쪽을 양수로 두고 −1439분부터 1439분까지 지정할 수 있습니다.
  [약속 시각 예제](../../examples/script/date.jhp)에서 날짜가 바뀌는 모습을
  확인하세요. 하루는 86,400초입니다. 지역명 기반 시간대와 윤초는 지원하지 않습니다.
- `from_unix`와 `to_unix`는 초 단위를 쓰며, 초로 바꿀 때는 내림합니다.
  `from_unix_ns`에는 [`std.time.unix_ns()`](../../lib/std/time.jhp)로
  읽은 시각처럼 부호 있는 나노초 값을 넘깁니다. `to_unix_ns`의 결과가
  `i64` 범위를 벗어나면 `Err(OutOfRange)`를 돌려줍니다.
- `duration_between(a, b)`는 양쪽 오프셋을 반영해 경과 시간을 구합니다.
  `Duration`에는 내림한 정수 초와 0~999,999,999 범위의 나노초를 담습니다.
  `add_duration`은 원래 오프셋을 유지합니다.

## 임의 정밀도 정수

기본 정수 범위를 넘는 값은 [`std.bigint`](../../lib/std/bigint.jhp)로
계산하세요. 아래에서는 `json.as_bigint`가 원래 적힌 십진수를 그대로 읽습니다.
여기에 1을 더하면 정확히 `18446744073709551616`이 나옵니다.

```jihoop run
import std.arena { arena, release }
import std.bigint
import std.json
import std.option { Some }

let mem = arena()
defer release(mem)
let value = json.decode(mem, "18446744073709551615")
if let Some(n) = json.as_bigint(mem, value) {
    let next = bigint.add(mem, n, bigint.from_i64(mem, 1))
    println(bigint.to_string(mem, next))
}
```

- 부호 있는 `BigInt`는 `from_i64`나 `parse`로, 부호 없는 `BigUint`는
  `from_u64`나 `parse_uint`로 만듭니다. 두 파서 모두 앞뒤의 ASCII 공백과
  양수 부호를 허용합니다. 부호 없는 정수는 `-0`도 거부합니다.
  2~36진수에는 `parse_radix`, `parse_uint_radix`, `to_radix`를 쓰세요.
  진법 접두사와 자릿수 구분자는 생략합니다.
- `compare(a, b)`는 −1, 0, 1 중 하나를 반환합니다. 십진수로 출력하려면
  `to_string(mem, n)`을 쓰세요. `to_i64(n)`과 `to_u64(n)`은 대상 타입의
  범위를 벗어나면 `None`을 돌려줍니다.
- `add`와 `mul`에는 같은 타입의 피연산자 두 개를 넘깁니다. 뺄셈은 부호가
  있으면 `sub`, 없으면 `sub_uint`를 씁니다. `sub_uint`는 결과가 음수이면
  `Err(NegativeUnsigned)`를 돌려줍니다.
- `div`, `rem`, `div_rem`은 0으로 나누기를 거부합니다. 몫은 0 방향으로
  잘라 내며 0이 아닌 나머지는 피제수와 부호가 같습니다. `div_rem`은
  `quotient`와 `remainder` 두 필드에 몫과 나머지를 한 번에 담습니다.
  `pow`의 지수는 음수가 아닌 `i64`입니다.
  [부분집합 예제](../../examples/script/bigint.jhp)는 2의 100제곱을 구합니다.
- 산술 연산은 전달한 아레나에 결과를 저장합니다. `abs`, `negate`,
  `from_uint`는 원본의 저장 공간을 공유하므로 결과를 쓰는 동안 원본이
  들어 있는 아레나를 유지하세요.

## JSON 읽기

[`std.json`](../../lib/std/json.jhp)으로 문자열을 읽고 필드 값을 확인하세요.
`json.decode(mem, source)`는 루트 값의 포인터를 반환합니다. 잘못된 입력이면
널을 돌려줍니다. `json.field(root, "amount")`처럼 찾은 필드를 `json.as_int`에
전달하면 `Option(i64)`를, `json.as_string`에 전달하면 `Option(str)`을
얻습니다. `json.as_bool`은 `Option(bool)`을 반환하며 `false`는 `Some(false)`가
됩니다. 필드가 없거나 값이 JSON null이거나 타입이 맞지 않으면 `None`입니다.
부호 있는 64비트 범위를 넘는 정수는 [`json.as_bigint(mem, value)`](#임의-정밀도-정수)로
읽어 `Option(bigint.BigInt)`를 얻습니다. 두 정수 함수 모두 소수점이나 지수가
있는 숫자는 거부합니다.
문자열은 중간의 0 바이트를 포함해 디코딩한 바이트를 빌립니다.
`json.encode_string(mem, s)`로 특수 문자를 이스케이프하고 따옴표를 붙이세요.
아레나 버퍼에 바로 쓰려면 `json.quote_slice(b, bytes)`를 사용하세요.
양쪽 따옴표를 포함해 버퍼에 추가한 바이트 수를 돌려줍니다.
`b`에 `null`을 넘기면 쓰지 않고 길이만 구합니다. 두 함수 모두
잘못된 UTF-8 바이트를 하나씩 `\ufffd`로 바꿉니다.

객체와 배열을 포함해 디코딩한 노드 하나를 버퍼에 쓰려면
`json.append_value(b, value)`를 사용하세요. 추가한 바이트 수를 돌려줍니다.
버퍼가 널이면 길이만 구합니다. 노드가 없으면 아무것도 쓰지 않고 JSON 널이면
`null` 네 바이트를 씁니다. 리더에서 받은 노드를 수정하지 않고 넘기세요.

배열과 객체도 각각 값 하나로 세어 최대 131,072개까지 읽습니다.
루트의 깊이는 0이며 가장 깊은 값의 깊이는 64까지 허용합니다.
객체의 키에는 NUL 바이트를 쓸 수 없습니다. 문자열은 올바른 UTF-8이어야 합니다.
리더와 인코더는 부모 포인터 64개를 담는 고정 크기 배열로 중첩 구조를
추적합니다. [JSON 값 선택 예제](../../examples/script/json_get.jhp)를
`--target wasm32 --static-safety` 옵션으로 빌드할 수 있습니다.

바이트 슬라이스가 있으면 `json.parse_slice(mem, bytes, null)`로 바로
읽을 수 있습니다. 실패하면 널 포인터를 반환합니다. 오류 위치도 필요하면
`var issue = zeroed(json.JsonError)`를 선언하고 마지막 인수로 `&issue`를
넘기세요. 읽은 키, 문자열, 숫자의 원래 표기는 `mem`에 저장됩니다.
호출이 끝나면 바로 입력 버퍼를 재사용해도 됩니다.

`json.try_decode(mem, source)`는 `Result(*json.Value, json.JsonError)`를
반환합니다. 실패하면 `offset`은 0부터 센 바이트 위치이며 `line`과 `column`은
1부터 센 줄과 열입니다. 탭을 포함한 유니코드 스칼라 하나를 한 열로 셉니다.
CRLF, CR, LF는 각각 줄바꿈 하나로 셉니다. `message`는 정적 C 문자열입니다.
다음 예제는 `1 13 trailing comma`를 출력합니다.

```jihoop run
import std.arena { arena, release }
import std.json
import std.result { Ok, Err }

let mem = arena()
match json.try_decode(mem, `{"도시": ["🌒",]}`) {
    Ok(_) => println("ok")
    Err(e) => println(e.line, e.column, e.message)
}
release(mem)
```

정수, 소수나 지수 표기로 적은 측정값은 `json.as_f64(value)`로 읽습니다.
가장 가까운 `f64`를 `Some`에 담아 반환하며 0의 부호도 보존합니다.
범위를 넘거나 타입이 맞지 않으면 `None`입니다. 53비트를 넘는 정수
식별자를 정확히 읽어야 할 때는 `as_int`나 `as_bigint`를 쓰세요.

`json.at(items, 0)`은 배열의 첫 원소를 반환합니다. 인덱스가 음수이거나
원소가 없거나 배열이 아니면 널 포인터를 돌려줍니다. JSON `null` 원소는
`kind`가 `json.NIL`인 노드입니다. 인덱스로 찾을 때마다 처음부터 읽으므로
배열이나 객체를 한 번에 순회하려면 `for item in json.children(items)`를
쓰세요. 객체 필드는 키가 중복되어도 입력 순서대로 모두 나오며
`str(item.key)`로 이름을 읽을 수 있습니다. 값이 없거나 스칼라이면
반복하지 않습니다. [도시별 평균 예제](../../examples/script/averages.jhp)를 참고하세요.

`str`로 받은 이름의 필드가 하나만 있어야 한다면 `json.unique_field(row, name)`을
쓰세요. 메모리를 새로 할당하지 않고 `/`와 `~`를 글자 그대로 읽습니다.
이름이 없거나 중복된 경우, 이름에 NUL이 있거나 입력이 객체가 아닌 경우에는
널 포인터를 반환합니다. `{"x":1,"\u0078":2}`는 두 키 모두 `x`로 해석하므로
`json.unique_field(row, "x")`의 결과는 널입니다. C 문자열을 받는
`json.field(row, "x")`는 첫 번째 값을 반환합니다.
[JSON Lines 예제](../../examples/script/jsonl.jhp)를 참고하세요.

필드가 많은 객체에서 이름으로 여러 번 찾을 때는
`let fields = json.index_fields(mem, row)`로 색인을 한 번 만드세요.
`json.lookup(fields, name)`은 키를 O(log n)번 비교해
`json.unique_field(row, name)`과 같은 노드를 돌려줍니다. 색인을 정렬할 때는
키를 O(n log n)번 비교하고 `mem`에 필드마다 포인터 하나를 저장합니다.
원본의 필드 순서는 그대로입니다. 조회하는 동안 색인과 트리를 해제하거나
트리를 수정하지 마세요. 아레나나 노드가 없거나 입력이 객체가 아니면 색인이
비어 있습니다. [필드 조회 벤치마크](../../bench/json_fields.jhp)도 참고하세요.

배열의 원소를 인덱스로 여러 번 찾을 때는 `let rows = json.collect(mem, json.children(items))`로
한 번만 모아 두세요. `0 <= i < rows.len`이면 `rows[i]`를 상수 시간에 읽을 수
있습니다. 모으는 시간은 커서에 남은 자식 수에 비례하고, `mem`에 자식마다
포인터 하나를 저장합니다. 커서 위치는 그대로이며 슬라이스 순서를 바꿔도
트리의 순서는 유지됩니다. 포인터를 쓰는 동안 디코딩한 트리를 해제하지 마세요.

### JSON 값 선택하고 출력하기

`json.pointer(root, path)`는 메모리를 새로 할당하지 않고 JSON 포인터
(RFC 6901)를 따라가 디코딩한 트리의 노드를 빌립니다. 다음 예제는
`{"n":1.20,"ok":false}`를 출력합니다.

```jihoop run
import std.arena { arena, release }
import std.json

let mem = arena()
let root = json.decode(mem, `{"a/b": [{"~key": {"n": 1.20, "ok": false}}]}`)
let value = json.pointer(root, "/a~1b/0/~0key")
if value != null { println(json.encode(mem, value)) }
release(mem)
```

- `""`는 루트를 선택합니다. `/`마다 새 경로 요소가 시작되므로 `"/"`는
  객체에서 이름이 빈 문자열인 필드를 선택합니다. `~`는 `~0`, `/`는 `~1`로
  씁니다. 유니코드 정규화나 URL 디코딩 없이 이름을 그대로 비교합니다.
- 배열 인덱스는 `0`부터 시작합니다. 부호나 공백 없이 십진 숫자로 쓰고
  앞에 0을 붙이지 마세요. 객체에는 `"01"` 같은 이름도 쓸 수 있습니다.
- 경로가 잘못되었거나 값이 없거나 찾는 이름이 같은 객체에 여러 번
  나오면 널 포인터를 반환합니다. JSON `null`은 `kind`가 `json.NIL`인 노드입니다.

`json.encode(mem, value)`는 선택한 하위 트리를 공백 없는 JSON으로
`mem`에 복사합니다. 객체 필드의 순서와 중복된 이름, 숫자의 원래 표기,
문자열 안의 0 바이트를 보존합니다. 문자열은 다시 이스케이프하므로 표기가
바뀔 수 있습니다. 널 포인터는 빈 문자열로, JSON `null`은 `null`로 인코딩합니다.
위의 깊이와 값 개수 제한 안에서 디코딩한 노드를 수정하지 않고 전달하세요.
출력은 아레나의 단일 할당 한도(1 GiB) 안에 들어야 합니다.

## CSV 레코드 읽기

[`std.csv`](../../lib/std/csv.jhp)는 쉼표로 구분한 필드를 읽습니다.
큰따옴표 안에 쉼표와 줄바꿈을 넣을 수 있고, 큰따옴표 두 개는 하나로 읽습니다.
[도시 예제](../../examples/learn/records.jhp)는 `city count` 다음 줄에
`Seoul, KR 42`를 출력합니다. 이 입력에서는 두 레코드 모두 필드가 두 개입니다.

```jihoop run
import std.arena { arena, release }
import std.csv
import std.result { Ok, Err }

let mem = arena()
let input = csv.rows(mem, "city,count\n\"Seoul, KR\",42")
while true {
    match csv.read_row(input) {
        Ok(fields) => {
            if fields.len != 2 { println("expected two columns"); break }
            println(fields[0], fields[1])
        }
        Err(reason) => {
            if reason != csv.EndOfCsv { println(reason) }
            break
        }
    }
}
release(mem)
```

- `csv.rows(mem, text)`는 입력 문자열을 빌립니다. 이미 연 파일이나
  표준 입력에는 `csv.stream(mem, fd, limit)`을 쓰세요. 읽는 동안
  아레나를 유지하고 직접 연 파일은 다 읽은 뒤 닫으세요. 아레나가 널이거나
  디스크립터가 음수이거나 한도가 0부터 536870911까지의 범위를 벗어나면
  널 포인터를 반환합니다.
- `csv.read_row(input)`은 `Result([]str, CsvError)`를 반환합니다. 보관할
  필드는 다음 호출 전에 복사하세요. 레코드는 LF, CRLF, CR 또는 입력 끝에서
  끝납니다. 입력 맨 앞의 UTF-8 BOM과 빈 줄은 건너뜁니다. `input.record`는
  헤더를 포함해 1부터 세는 레코드 번호입니다.
- 스트림 한도에는 큰따옴표, 쉼표, 따옴표 안의 줄바꿈 바이트를 모두 포함하며
  레코드 끝의 줄바꿈은 제외합니다. 한도를 넘으면 `RecordTooLong`입니다.
  따옴표가 잘못되면 `QuoteInField`, `UnterminatedQuote`, `InvalidDelimiter`
  중 하나를 반환합니다. 시스템 오류는 `CsvReadFailed(code)`, 리더가 없으면
  `InvalidReader`입니다. 오류가 나면 읽기가 중단됩니다. 정상적으로 입력을
  모두 읽은 경우에만 `EndOfCsv`가 나옵니다.

`csv.encode_row(mem, fields)`는 레코드 한 건을 아레나에 복사합니다.
끝의 줄바꿈은 직접 붙이세요. 다음 예제는 `"Seoul, KR",42`를 출력합니다.

```jihoop run
import std.arena { arena, release }
import std.csv

let mem = arena()
println(csv.encode_row(mem, ["Seoul, KR", "42"]))
release(mem)
```

쉼표, 큰따옴표, CR, LF가 들어 있는 필드는 큰따옴표로 감싸고 안에 있는
큰따옴표는 두 번 씁니다. 다시 읽으면 공백, 0 바이트, 첫 필드 맨 앞의
UTF-8 BOM도 유지됩니다. 목록이 비어 있으면 레코드를 만들지 않습니다.
빈 필드 하나는 리더가 건너뛰지 않도록 `""`로 씁니다.

[매출 예제](../../examples/script/sales.jhp)는 필드를 인덱스로 읽기 전에
헤더와 각 행의 필드 수를 확인합니다. 결과를 CSV로 저장하려면 `--csv`를 쓰세요.

## 숫자, 바이트와 네이티브 코드

- [`std.number`](../../lib/std/number.jhp)는 `f32`, `f64`와 `u64`를
  문자열로 만듭니다. 문자열을 다 쓴 뒤 `NumberBuffer`를 다시 사용하세요.
  `checked_add`, `checked_sub`, `checked_mul`은 계산 결과가 `i64` 범위 안에
  들어오면 `Some(result)`를, 범위를 벗어나면 `None`을 반환합니다.
  [`checked_div`와 `checked_rem`](safety.md#정수-나눗셈의-안전성-증명하기)은
  0으로 나누거나 `i64` 최솟값을 `-1`로 나눌 때 모두 `None`을 반환합니다.
  예를 들어 `-7`을 `3`으로 나누면 몫은 `Some(-2)`, 나머지는 `Some(-1)`입니다.
- [`std.file.read`](../../lib/std/file.jhp)는 일반 파일을 지정한 바이트
  한도 안에서 아레나에 읽고 오류가 나면 널을 반환합니다. 이진 데이터에는
  버퍼의 `len`을 쓰세요. 끝에 덧붙인 0 바이트는 길이에 포함되지 않습니다.
- `std.file.read_stream(mem, fd, limit)`는 표준 입력(`0`)처럼 이미 열린
  디스크립터에서 끝까지 읽고 디스크립터를 열어 둡니다. 중간의 0과 줄바꿈을
  보존합니다. 오류가 나거나 한도를 넘으면 널을 반환합니다. 한도 초과 여부를
  확인할 때 한도를 넘긴 첫 바이트까지 읽습니다.
- [`std.utf8.decode`](../../lib/std/utf8.jhp)는 포인터와 바이트 수를 받아
  유니코드 스칼라 하나를 읽습니다. 잘못된 입력은 `valid = false`, U+FFFD,
  너비 1로 보고합니다. 빈 입력의 너비는 0입니다.
  바이트 슬라이스나 `str`에는 `utf8.decode_slice(bytes)`를 쓰세요.
  특정 바이트 위치에서 읽으려면 `utf8.decode_at(bytes, offset)`을 쓰세요.
  위치가 슬라이스 범위를 벗어나면 너비가 0입니다. 연속 바이트에서
  시작하면 너비가 1이고 `valid`가 거짓입니다.
  `utf8.encode(code, &bytes)`는 스칼라 하나를 `[4]u8` 배열에 쓰고
  바이트 수를 반환합니다. 끝에 0을 덧붙이지 않습니다. 잘못된 스칼라를
  받으면 배열을 그대로 두고 0을 반환합니다.
- [`std.env.get`](../../lib/std/env.jhp)은 널로 끝나는 `NAME=value` 포인터
  배열에서 값을 찾아 그 주소를 반환합니다. 네이티브 호스트에서는 `argv + argc + 1`을
  넘기세요. Windows에서는 ASCII 이름의 대소문자를 구별하지 않습니다. 이름이 없으면 널이고 값이 비어 있으면 0 바이트를 가리킵니다.
- [리눅스](targets.md#리눅스에서-c-호출하기)와 [macOS 및 Windows](targets.md#macos와-windows)에서
  `std.ffi`로 C 함수를 불러올 수 있습니다. 리눅스에서는 `libjihoop.socket`으로 [디스크립터를 전달](targets.md#유닉스-소켓과-공유-메모리)할 수 있습니다.

- [프로세스와 경로](targets.md#네이티브-프로세스와-경로)에서 `std.process`, `std.path`,
  `std.time`과 `std.env.with_value` 사용법을 설명합니다.
- 리눅스와 [Jihoox](targets.md#x86-64-jihoox)에서는 `std.thread.cpu_count()`와
  `std.thread.current_cpu()`로 사용할 수 있는 CPU 수와 현재 CPU 번호를 확인합니다.
  `spawn`과 `join`은 [네이티브 스레드](targets.md#네이티브-스레드와-터미널)를 참고하세요.
- `std.path.file_uri(mem, path)`는 언어 서버에 보낼 절대 경로를 퍼센트 인코딩합니다.
  `std.path.file_path(mem, uri)`는 로컬 파일 URI를 경로로 되돌립니다. 이스케이프나
  UTF-8이 잘못됐거나 호스트가 원격이면 null을 돌려줍니다. 두 함수 모두 널로
  끝나는 문자열을 받아 결과를 `mem`에 할당합니다.
- [`std.sha256.hex`](../../lib/std/sha256.jhp)는 `[65]u8`에 소문자 16진수 64자리와
  마지막 널 바이트를 기록합니다.

## 슬라이스와 컬렉션

[슬라이스](language.md#슬라이스)는 원소를 빌려 쓰는 뷰입니다.
[이 프로그램](../../examples/slice_collections.jhp)은 아레나에 원소를 저장하고
`42`를 출력합니다. 마지막 원소를 추가한 뒤 벡터를 빌려 정렬하고 맵에서
바이트 문자열을 찾습니다.

```jihoop run
import std.arena { arena, release }
import std.vec
import std.hashmap as map
import std.string
import std.sort
import std.io { print_int, println }
import std.option { value_or }

fn main() {
    let mem = arena()
    let values = vec.new(i64, mem)
    vec.append(values, [19, 7, 42, 3][..])
    vec.push(values, 8)
    let xs = vec.view(values)
    sort.insertion_sort(xs)
    let index = sort.binary_search(xs, 42)

    let positions = map.new([]u8, i64, mem, string.hash, string.equal)
    let key = string.trim_ascii(string.from_c("  answer  "))
    map.put(positions, key, index)
    let i = value_or(map.get(positions, string.from_c("answer")), -1)
    if i >= 0 && i < xs.len { print_int(xs[i]); println("") }
    release(mem)
}
```

- [`std.slice`](../../lib/std/slice.jhp)의 `get(xs, i)`는 원소 하나를 복사하고
  `get_range(xs, start, end)`는 `xs[start..end]`를 읽기 전용으로 빌립니다.
  두 함수 모두 위치가 잘못되면 `None`을 반환합니다. `xs.len..xs.len`처럼
  올바른 빈 범위는 `Some([])`가 됩니다. 빌린 슬라이스를 쓰는 동안 원본을
  유지하세요. `swap`, `reverse`와 아레나에 원소를 얕게 복사하는 `clone`도
  제공합니다.
- [`std.vec`](../../lib/std/vec.jhp)의 `push`와 `append`는 필요에 따라
  벡터를 늘립니다. `reserve`에는 필요한 전체 용량을 넘깁니다. `pop`은
  옵션을 반환하며 `clear`는 저장 공간을 유지합니다. 길이나 용량을 바꾼 뒤에는
  `view`를 다시 얻으세요.
- [`std.string`](../../lib/std/string.jhp)은 바이트 슬라이스를 다룹니다.
  `from_c`는 널로 끝나는 문자열을, `view`는 아레나 버퍼를 빌립니다.
  `append`는 중간의 0 바이트도 유지합니다. `to_c`는 아레나에 복사하며
  중간에 0이 있으면 널을 반환합니다. `trim_ascii`는 양 끝의 ASCII 공백을
  제거합니다. 동등성 비교와 해시는 정규화 없이 바이트를 사용합니다.
- [`std.sort`](../../lib/std/sort.jhp)를 따로 가져오면 `i64`에 대해
  [검증된 삽입 정렬](structural.md)과 [이진 탐색](memory.md#슬라이스의-이진-탐색)을
  사용합니다. `by(xs, less)`는 어떤 타입이든 별도 메모리 할당 없이
  제자리에서 정렬합니다. 이미 정렬됐거나 모든 원소가 엄격한 역순이면
  선형 시간이 걸립니다. 원소가 `n`개일 때 순서가 뒤바뀐 쌍(역전쌍)이
  `n`개 이하여도 마찬가지입니다. 처음 만난 내림차순 구간을 뒤집고
  이동 횟수를 제한한 삽입 정렬을 시도합니다. 순서가 많이 섞인 큰 입력은
  세 원소의 중앙값을 기준으로 나눕니다. 고정 크기 스택을 쓰고 너무 깊게
  나뉘면 힙 정렬로 전환해 최악의 경우에도 O(n log n) 시간이 걸립니다.
  정렬된 슬라이스에서 처음 삽입할 위치는 `lower_bound(xs, key, less)`로
  찾습니다. 두 함수에 같은 엄격한 순서를 정의하는 비교 함수를 넘기세요.
  이 순서로 앞에서 `k`개만 정렬해 복사하려면 `first_by(mem, xs, k, less)`를
  쓰세요. 원본은 그대로 두고 결과를 담을 공간만 할당합니다. `by`와 마찬가지로
  순위가 같은 원소끼리는 순서가 바뀔 수 있습니다. 세 함수는
  [`std.sort.generic`](../../lib/std/sort/generic.jhp)에서도 가져올 수 있습니다.
- [`std.hashmap`](../../lib/std/hashmap.jhp)은 선형 탐사를 사용합니다.
  `fn(K) -> i64`와 `fn(K, K) -> bool` 함수를 넘기세요. 같은 키는 같은
  해시를 가져야 합니다. `put`은 새로 넣으면 참, 교체하면 거짓을 반환합니다.
  `get`은 값을 옵션에 복사하며 `erase`는 키를 지웠는지 알려 줍니다.
  슬라이스 키는 바이트를 빌리므로 제거할 때까지 보관하고 바꾸지 마세요.
  수명이 짧은 키는 `slice.clone`으로 복사하세요.
  모델과 가정은 [탐색·확장·삭제 증명](pcc.md)을 참고하세요.
- [`std.counter`](../../lib/std/counter.jhp)는 문자열 키별로 정수를 더합니다.
  `let counts = counter.new(mem)`으로 시작해 단어마다
  `counter.add(counts, word, 1)`을 호출하세요. 새 키는 아레나에 복사합니다.
  `add`는 일반 `i64` 덧셈처럼 하위 64비트만 남깁니다.
  `counter.try_add(counts, name, amount)`는 범위를 넘으면 `false`를
  반환하고 이전 값을 그대로 둡니다.
  `counter.items(counts)`는 처음 나온 순서대로 행을 빌려 줍니다. 다음에
  값을 더하기 전까지 유효합니다. `counter.ranked(counts)`는 합계가 큰 순서로
  정렬한 복사본을 반환합니다. 동점이면 처음 나온 순서를 유지합니다.
  각 행에는 `name`, `count`, 0부터 시작하는 삽입 순서 `index`가 있습니다.
  [가장 자주 나온 단어 열 개](../../examples/script/top.jhp)만 필요하다면
  `counter.top(counts, 10)`을 쓰세요. 열 행까지만 복사하고 동점일 때는
  처음 나온 순서를 유지합니다. `top`과 `first_by` 모두 개수가 0 이하이면
  빈 슬라이스를 반환합니다.

컬렉션의 관리 필드는 읽기 전용으로 다루세요. 아레나를 초기화하거나 해제하면
컬렉션과 빌린 저장 공간이 모두 무효가 됩니다. 범용 맵과 정렬 함수는 검증된
정수 알고리즘과 별도로 테스트합니다.

## 선언 읽기

[option.jhp](../../lib/std/option.jhp)의 `map` 타입을 살펴봅시다.

```text
pub fn map(comptime T: type, comptime U: type, x: Option(T), comptime f: fn(T) -> U) -> Option(U)
```

입력에는 `T`가, 출력에는 `U`가 들어갑니다. `T`를 받아 `U`를 돌려주는
함수를 넘기면 컴파일러가 입력값과 함수에서 두 타입을 추론합니다.
아래 예제에서는 정수를 불리언으로 변환합니다.

```jihoop run
import "@std/io.jhp" { println }
import "@std/option.jhp" { None, Some, map, value_or }

fn positive(n: i64) -> bool { n > 0 }

fn main() {
    let answer = Some(42) |> map(positive) |> value_or(false)
    println(if answer { "yes" } else { "no" })
}
```

`Some(42)`를 `None`으로 바꿔 보세요. 이번에는 `value_or`의 기본값이
결과가 됩니다. 특수화 과정은
[타입과 함수를 인자로 전달하기](language.md#타입과-함수를-인자로-전달하기)에서
다룹니다.

## 로컬에서 검사하기

설치한 `bin/`과 `docs/` 옆의 `lib/`에서 소스를 읽을 수 있습니다.
`main`이 없는 라이브러리 파일을 검사하려면 `jihoop check --lib FILE.jhp`를 실행하세요.
수학 정리의 선언과 소스는 [libmath 레퍼런스](https://jihoop-lang.github.io/libmath/docs/ko/api/)에서 볼 수 있습니다.
