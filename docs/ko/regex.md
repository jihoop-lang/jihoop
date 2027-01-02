# 정규식

[English](../regex.md) · [패턴과 일치 결과](api.md#정규식으로-찾기) · [편집기 지원](compiler.md#정규식-편집) · [패턴 진단](regex-analysis.md#패턴과-치환-템플릿-검사하기)

[전방·후방 탐색](regex-lookaround.md) · [정적 패턴](regex-static.md) · [타입이 있는 캡처](regex-extract.md) · [정규화 검색](regex-nfc.md) · [정규식 비교](regex-analysis.md)

## 주문 한 줄을 구조체로 읽기

`사과 × 12`에서 상품명과 수량을 읽고 수량에 1을 더해 `사과 13`을 출력합니다.
그룹 이름을 필드와 맞추면 컴파일러가 패턴과 이름을 검사합니다.
실제로 입력된 수량이 `u32` 범위를 넘는지는 실행할 때 확인합니다.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

struct Order { 상품: str, 수량: u32 }
const ORDER = `\A(?<상품>\p{L}+)\s*[×x]\s*(?<수량>\d+)\z`

let mem = arena()
defer release(mem)
match regex.static_extract(Order, mem, ORDER, "사과 × 12") {
    Ok(order) => println(order.상품, (order.수량 as u64) + 1)
    Err(e) => println(e.field, e.message)
}
```

`\A`와 `\z`는 입력 전체를 검사합니다. 여러 주문을 처리할 때는
[`static_compile`](regex-static.md)로 검색기를 한 번 만들고 각 줄에
[`extract_full`](regex-extract.md)을 호출하세요.

`jihoop examples/script/regex_rewrite.jhp`로 [날짜를 읽고 순서를 바꾸는 예제](../../examples/script/regex_rewrite.jhp)를
실행하세요. 첫 번째 날짜의 일 부분인 `02`는 원본의 15번 바이트에서 시작합니다.
일반 검색과 캡처는 원본을 빌리므로 결과를 쓰는 동안 입력을 유지하세요.
구조체로 변환할 때는 `str`과 `Match.text`를 결과용 아레나에 복사합니다.

## 검색 방법 고르기

| 호출 | 결과 |
| --- | --- |
| `is_match(re, text)` | 일치하는 부분이 있는지 여부 |
| `full_match(re, text)` | 입력 전체와 일치하는지 여부 |
| `find(re, text)` | 첫 일치 결과를 담은 `Option(Match)` |
| `find_from(re, text, start)` | 지정한 바이트 위치부터 찾은 첫 결과 |
| `find_all(re, text)` | 겹치지 않는 결과의 커서 |
| `find_overlapping(re, text)` | 각 시작 위치에서 우선순위가 가장 높은 결과의 커서 |
| `count(re, text)` | `find_all`이 반환하는 결과 수 |

`is_match`는 일치가 하나라도 확인되면 즉시 끝납니다. 예를 들어
`a.*z|b`로 `abz!`를 검색하면 `b`에서 이미 참임을 알 수 있습니다.
`find`는 더 앞에서 시작한 경로를 계속 확인해 `abz`를 반환합니다.

`banana`에서 `ana`를 찾으면 두 커서가 반환하는 시작 위치는 각각 `[1]`과
`[1, 3]`입니다. 겹치는 검색은 직전 결과의 시작 위치에서 스칼라 하나만큼
이동합니다. 두 커서 모두 입력 끝의 빈 결과는 한 번만 반환합니다.
`find_from`은 앵커와 단어 경계를 원본 기준으로 검사합니다. 입력 범위 밖이나
올바른 UTF-8 스칼라 중간의 위치는 `None`입니다. 잘못된 바이트는 각각
스칼라 하나로 셉니다.

`captures(mem, re, text)`와 `full_captures(mem, re, text)`는 선택한 그룹을
`mem`에 저장합니다. 일치하지 않으면 빈 슬라이스를 반환합니다. 결과의
0번은 전체 일치이고 나머지는 여는 괄호 순서입니다.
`named(re, groups, "day")`로 이름을 조회하세요. 빈 문자열을 캡처하면 길이가
0인 뷰를 담은 `Some`을, 선택이나 반복에서 건너뛴 그룹이면 `None`을 얻습니다.

`captures_all(mem, re, text)`는 겹치지 않는 모든 결과를 한 번에 저장합니다.
한 번에 하나씩 읽거나 겹치는 결과가 필요하면 커서를 만들고 빈 슬라이스가
나올 때까지 `next_captures(mem, &cursor)`를 호출하세요. 매번 결과용 메모리를
초기화하려면 별도 아레나를 쓰세요. 다시 검색해도 원본과 결과 아레나가
살아 있는 동안 저장한 그룹은 유효합니다.

패턴이 고정되면 한 번의 검색 시간은 입력 길이에 선형으로 비례합니다.
반드시 필요한 접두사가 있고 진행 중인 후보가 없으면 그 접두사까지
건너뜁니다. 문자 클래스는 ASCII 조회 표를 공유합니다. 빈 일치와
잘못된 UTF-8, 자소 클러스터 경계의 의미는 그대로 유지됩니다. 단,
긴 `a` 문자열에서 `a.*z|a`를 반복해서 찾으면 검색할 때마다 긴 뒷부분을
다시 읽을 수 있습니다.

## 반복해서 같은 뒷부분을 읽지 않기

`aaaa`에서 `a.*z|a`를 찾을 때 첫 번째 선택지는 나머지 입력 끝까지
`z`를 찾아야 실패를 알 수 있습니다. `indexed`는 입력을 뒤에서 앞으로
한 번만 읽어 시작 위치마다 선택될 끝 위치를 기록합니다. 다음 예제는
`0 1`부터 시작해 한 바이트짜리 구간 네 개를 출력합니다.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

let mem = arena()
defer release(mem)
let re = regex.static_compile(mem, "a.*z|a")
let original = regex.find_all(re, "aaaa")
let matches = match regex.indexed(mem, original) {
    Ok(cursor) => cursor
    Err(_) => original
}
for hit in matches { println(hit.start, hit.end) }
```

`find_all`, `find_overlapping`, `scan_nfc`, `look_matches`가 돌려준 커서를
넘기세요. 일부를 읽은 커서도 쓸 수 있고 원래 커서는 그대로 남습니다.
아레나와 프로그램, 검색기, 입력의 수명을 유지하세요. 이미 인덱스가
있는 커서는 그대로 돌려줍니다. 첫 결과만 필요하다면 일반 커서가 좋습니다.

패턴이 고정되면 인덱스를 만들고 저장한 끝 위치를 모두 읽는 시간은
결과가 겹쳐도 검색 대상 길이에 선형으로 비례합니다. 역방향 계산은 끝 위치 두 행을
유지합니다. 문자를 소비하지 않는 명령을 각 시작점에서 우선순위대로
따라가므로 `(a?)*`처럼 빈 입력을 받아들이는 반복도 같은 결과를 냅니다.
`next_captures`와 `next_extract`는 실제 경계 문맥을 유지하며 선택된 구간을
다시 읽습니다. 다시 읽는 양은 구간 길이의 합에 비례하므로 캡처가 겹치면
입력 길이의 제곱에 비례할 수 있습니다. 타입 변환에는 별도의 시간이 듭니다.
`scan_nfc`에서 위치를 원본 기준으로 바꿀 때는 정규화로 바뀐 구간들을
이진 탐색합니다.

인덱스는 검색 대상 한 바이트당 4바이트와 마지막 경계용 4바이트를
유지합니다. 정규화 검색은 정규화된 입력을 기준으로 계산합니다.
표를 할당하기 전에 크기 한도 64 MiB와 명령 및 문자 범위 검사 횟수의
보수적 상한 134,217,728회를 확인합니다. `Err`이면 원래 커서로 계속
검색할 수 있습니다. `jihoop run --offline -O3 bench/regex_index.jhp`로
두 방식의 시간을 비교해 보세요.

## 일치 여부를 반복해서 확인할 때 캐시 쓰기

일치 여부만 필요할 때는 `lazy_dfa`로 한 번 계산한 상태 전이를 재사용할
수 있습니다. 준비한 프로그램이나 컴파일한 정규식을 넘기세요. 캐시를
쓰는 동안 프로그램을 유지하고 작업자마다 별도 캐시를 사용하세요.
입력 문자열은 캐시에 남지 않습니다.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok }

let mem = arena()
defer release(mem)
if let Ok(code) = regex.prepare(mem, `#\d+`) {
    let d = regex.lazy_dfa(mem, code)
    for input in ["서울 #42", "#42", "#x"] {
        let text = str(input)
        println(regex.dfa_is_match(d, text), regex.dfa_full_match(d, text))
    }
}
```

차례로 `true false`, `true true`, `false false`가 출력됩니다. 첫 열은
일치하는 부분이 있는지, 둘째 열은 입력 전체가 일치하는지 보여 줍니다.
일치 범위나 캡처가 필요하면 일반 매처를 쓰세요.

`dfa_stats(d)`는 상태 수와 전이 수, 입력 끝을 포함한 캐시 적중 횟수를
알려 줍니다. 캐시 하나에는 상태 최대 1,024개, 전이 16,384개, 명령 참조
65,536개를 저장합니다. 저장 한도나 계산량 한도에 도달하거나 `\X`처럼
캐시에서 지원하지 않는 요소를 만나면 일반 매처로 처음부터 다시 검사하고
이후에도 일반 매처를 씁니다. `reason`에서 이유를, `fallbacks`에서 이렇게
처리한 호출 횟수를 확인하세요.

처음 전이를 계산하는 비용이 한 번 검색하는 비용보다 클 수 있습니다.
`jihoop run --offline -O3 bench/regex.jhp`로 [첫 검색과 캐시를 채운 뒤의
반복 검색](../../bench/regex.jhp)을 직접 비교해 보세요.

## 치환과 분할

`escape(mem, text)`로 일반 문자열을 이스케이프하면 문자 클래스 바깥에서
패턴에 끼워 넣을 수 있습니다. `replace(mem, re, text, replacement)`는
달러 기호를 포함한 치환 문자열을 그대로 넣습니다.

- `replace_first`는 같은 인자를 받아 첫 번째 결과만 바꿉니다.
- `replace_n(mem, re, text, replacement, n)`은 최대 `n`개를 바꿉니다.
  0이면 원문을 유지하고 음수이면 전부 바꿉니다.
- `replace_with(mem, re, text, fn m => format(mem, f"[{m.text}]"))`는
  일치할 때마다 함수를 호출하고 반환값을 복사합니다.
- `split_n(mem, re, text, n)`은 최대 `n`개의 필드를 반환하고 나머지를
  마지막 필드에 보존합니다. 0이면 빈 목록, 1이면 입력 전체를 담은 목록을
  반환하고 음수이면 `split`과 같습니다.

`replace_expand(mem, re, text, template)`는 `Result(str, RegexError)`를
반환합니다. `$0`은 전체 일치, `$1` 또는 `${1}`은 번호 그룹, `$day` 또는
`${day}`는 이름 그룹, `$$`는 달러 하나입니다. 이름 바로 뒤에 글자나 숫자가
이어지면 중괄호로 구분하세요. 일치하지 않은 선택 그룹은 빈 문자열이 됩니다.
알 수 없는 그룹이나 잘못된 참조는 입력에 일치하는 부분이 없어도 템플릿에서
달러 기호가 있는 바이트 위치를 알려 줍니다.

## 플래그와 유니코드

`(?im)`은 현재 그룹의 나머지에 적용하고 `(?i:abc)`는 그룹 하나에 적용합니다.
`(?i-s:abc)`처럼 켜고 끌 플래그를 함께 지정할 수도 있습니다. 안쪽 그룹이
끝나면 바깥의 설정으로 돌아갑니다.

| 플래그 | 효과 |
| --- | --- |
| `i` | 문자, 범위와 속성에 유니코드 18 단순 대소문자 접기 적용 |
| `m` | `^`는 LF 다음에도, `$`는 LF 앞에서도 일치 |
| `s` | 점이 LF와도 일치 |
| `x` | 문자 클래스 밖의 ASCII 공백과 `#`부터 LF까지의 주석 무시 |

`\A`와 `\z`는 항상 전체 입력의 처음과 끝입니다. 확장 모드에서 번호 기호는
`\#` 또는 `[#]`로, 공백은 `[ ]`로 쓰세요. `(?i)Σ`는 `ς`와 `σ`에 일치합니다.
스칼라 하나를 하나로 접기 때문에 `(?i)ß`는 `ss`와 일치하지 않습니다.
`\d`, `\w`, `\s`와 단어 경계 `\b`, `\B`는 모든 모드에서 ASCII 기준입니다.

`\p{L}`은 글자, `\p{Nd}`는 십진 숫자, `\p{Hangul}`은 한글 스크립트,
`\p{Emoji}`는 Emoji 속성을 나타냅니다. 여집합은 `\P`로 씁니다. 문자 클래스
안에서도 `[\p{L}\p{Nd}_]+`처럼 쓸 수 있습니다. 종류를 명시할 때는 `gc=Lu`,
`Script=Greek`, `scx=Hira`를 사용하세요. 속성 이름과 별칭은 ASCII 대소문자,
공백, 밑줄과 하이픈을 구분하지 않습니다. `\u{1F600}`처럼 최대 여섯 자리
16진수로 스칼라 하나를 지정할 수 있습니다.

유니코드 18 확장 문자소 하나를 찾을 때는 `\X`를 쓰세요. `é`, `한`, `🇰🇷`,
결합된 이모지와 CRLF는 각각 하나입니다. 원본의 문자소 경계에서만 시작하므로
`find_from`은 앞 문자소에 남은 부분을 건너뜁니다. 잘못된 UTF-8 바이트는 하나씩
독립된 문자소로 봅니다. `.`은 여전히 스칼라 하나를 읽습니다. 같은 규칙을
점진적으로 적용하려면 `zeroed(Segmenter)`로 상태를 만들고 `std.utf8.decode_at`으로
읽은 스칼라를 `std.grapheme.starts_cluster(&state, scalar)`에 넘기세요.

그룹 이름은 Jihoop 식별자 규칙을 따릅니다. 첫 글자는 `XID_Start` 또는
`_`로, 나머지는 `XID_Continue`로 쓰세요. 폭이 0인 결합 문자(ZWJ)처럼
기본적으로 무시되는 문자는 이름에서 제외합니다. 속성 이스케이프는 유니코드
속성 전체를 그대로 사용합니다. 이름은 UTF-8로 256바이트까지 허용하며
바이트 그대로 비교합니다.
`(?<도시>\p{Hangul}+) (?<번호>\p{Nd}+)`로 `서울 ٤٢`를 찾고
`$번호-${도시}`로 치환하면 `٤٢-서울`이 됩니다.

## 바이트 스트림 검색

첫 번째 일치 범위는 `stream(mem, re)`로, 스트림 전체의 유효성은
`full_stream(mem, re)`로 검사하세요. 둘 다 `Result(*Stream, RegexError)`를
반환합니다. 스트림마다 검색용 메모리가 따로 있으며 컴파일된 프로그램은
빌립니다. 조각을 차례로 넘기고 마지막에 `finish`로 입력 끝을 알리세요.

```jihoop run
import std.arena { arena, release }
import std.option { Some }
import std.regex
import std.result { Ok }

let mem = arena()
defer release(mem)
if let Ok(re) = regex.compile(mem, `#(?<id>\d+)`) {
    if let Ok(s) = regex.stream(mem, re) {
        regex.feed(s, "서울 #4")
        regex.feed(s, "2")
        regex.finish(s)
        if let Some(id) = regex.stream_named(s, "id") { println(id.start, id.end) }
    }
}
```

결과는 `8 10`입니다. UTF-8 스칼라, 확장 문자소와 그룹의 어느 바이트 사이에서든
입력을 나눌 수 있습니다. 입력 조각을 보관하지 않으며 잘린 스칼라의 앞부분만
최대 3바이트까지 복사합니다. 입력이 끝나면 남은 잘못된 바이트를 하나씩
대체 문자로 읽습니다.

`feed`와 `finish`는 절대 바이트 위치를 담은 `Option(Span)`을 반환합니다.
입력 도중의 `None`은 더 높은 우선순위의 경로가 아직 살아 있다는 뜻일 수
있습니다. 예를 들어 `a.*z|b`로 `ab`까지 읽었다면 뒤에 `z`가 올 수 있습니다.
범위를 한 번 반환하면 다음 호출에서도 같은 결과가 나옵니다.
`stream_group(s, index)`와 `stream_named(s, name)`으로 확정된 그룹의 위치를
조회하세요. 실제 문자열이 필요하면 해당 입력을 보관해 두세요.

### 겹치지 않는 모든 일치 결과 받기

`jihoop examples/script/regex_stream.jhp`로
[티켓 스트림 예제](../../examples/script/regex_stream.jhp)를 실행해 보세요.
첫 티켓은 7번 바이트부터 9번 바이트까지이고 `id`는 8번에서 시작합니다.
두 번째 티켓은 입력이 끝날 때 전달됩니다.

1. `stream_all(mem, re, replay_bytes)`로 `s`를 만듭니다.
2. 바이트 조각마다 `feed_all(s, chunk, show)`를 호출합니다.
3. `finish_all(s, show)`로 남은 결과를 받습니다.

두 호출은 그동안 전달한 결과 수를 `Result(i64, RegexError)`로 돌려줍니다.
콜백 `show(hit: regex.Span, groups: *regex.Stream)`은 확정된 범위와
임시 캡처 뷰를 받습니다. 콜백 안에서 `stream_group`이나 `stream_named`를
호출하고 필요하다면 반환된 범위를 보관하세요. 입력 조각은 `feed_all`이
돌아오면 해제할 수 있습니다. `finish_all`을 다시 호출하면 결과 수는 0입니다.

다시 읽기 한도는 잠정적인 일치 이후의 바이트 수를 셉니다. 예를 들어
`a.*z|a`는 `z`가 끝내 오지 않으면 첫 `a` 뒤의 입력 전체가 필요할 수 있습니다.
스트림은 한도에 디코더용 4바이트를 더한 공간을 확보합니다. 한도를 넘으면
검색을 중단하고 해당 스칼라의 절대 바이트 위치와 함께 오류를 돌려줍니다.
이미 전달한 결과는 유효합니다. 처리 시간은 같은 구간을 다시 읽는 양에
따라 달라집니다. 입력 전체를 가지고 있다면 `indexed`로 반복되는 긴 검색을
줄일 수 있습니다.

## 여러 규칙 검사하기

`compile_set(mem, patterns)`는 비어 있지 않은 `[]str`을 명령 그래프 하나로
컴파일합니다. 성공하면 `set_is_match(set, text)`로 일치 여부를 확인하거나
`matching(mem, set, text)`로 일치한 모든 규칙 번호를 구하세요.
`matching_full(mem, set, text)`는 입력 전체와 일치하는 규칙만 고릅니다.
번호는 0부터 시작하고 선언 순서대로 한 번씩 나타납니다.
예를 들어 `["b", "a", "a"]`로 `"abb"`를 찾으면 `[0, 1, 2]`입니다.
각 패턴은 독립된 그룹 이름과 플래그를 쓸 수 있습니다.

식을 토큰으로 나누려면 [`jihoop examples/script/regex_lexer.jhp`](../../examples/script/regex_lexer.jhp)를
실행해 보세요. `lexer(mem, rules)`에 `Rule { kind, pattern }` 슬라이스를
넘깁니다. 렉서는 현재 위치에서 시작하는 가장 긴 결과를 고르고 길이가 같으면
먼저 선언한 규칙을 씁니다. `if`는 뒤에 오는 식별자 규칙보다 우선하지만
`iffy`는 더 긴 식별자가 됩니다. 최소 반복이나 `=|==` 같은 선택지에서도
가능한 가장 긴 토큰을 고릅니다.

`for tok in tokenize(lex, text)`로 순회하거나 `next_token(&cursor)`로 커서를
직접 이동하세요. 각 토큰에는 `kind`, `rule`, 원본을 빌린 `text`와 바이트 범위
`[start, end)`가 있습니다. 인식하지 못한 스칼라는 하나씩 소비하며 규칙
`-1`과 빈 종류를 반환합니다. 렉서는 경계 검사만 있는 규칙처럼 빈 경로가
가능한 규칙을 거부합니다. 종류는 1~256바이트입니다. 집합과 렉서는 최대
1,024개 규칙, 패턴 합계 131,072바이트, 규칙 사이 분기를 포함한 명령
8,192개까지 허용합니다. `RuleError`에는 규칙 번호(집합 전체 오류는 `-1`),
바이트 위치와 메시지가 들어 있습니다.
