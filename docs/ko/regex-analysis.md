# 정규식을 바꾸면 어떤 입력이 달라질까

[English](../regex-analysis.md) · [패턴 문법과 일치 결과](regex.md)

티켓 번호 검사 규칙을 바꿀 때 기존 티켓 중 어떤 것이 거부될지 확인해 보세요.
왼쪽에 현재 패턴을, 오른쪽에 새 패턴을 넣습니다.

```sh
jihoop regex compare --ko --full '#[0-9]{2,4}' '#[0-9]{3,5}'
```

```text
동치가 아닙니다.
왼쪽 패턴만 허용    "#00"
오른쪽 패턴만 허용  "#00000"
```

첫 번째 티켓은 더 이상 쓸 수 없고 두 번째 티켓은 새로 허용됩니다.
양쪽 모두 해당 조건을 만족하는 문자열 중 유니코드 스칼라 수가 가장 적은
예시를 보여 줍니다. 길이가 같으면 스칼라 값의 사전순으로 첫 번째를 고릅니다.
허용하는 입력이 달라졌으므로 종료 코드는 1입니다.

`example`, `compare`, `prove`, `verify`는 **전체 입력과의 일치**를 비교합니다. `--full`은
생략해도 됩니다. 예를 들어 `a|ab`와 `ab|a`는 같은 입력을 허용하지만 `ab`에서
`find`로 찾는 구간은 다릅니다. 동치 판정에는 선택지 우선순위, 그룹 이름,
캡처 내용과 치환 결과가 포함되지 않습니다.

## 패턴과 치환 템플릿 검사하기

```sh
jihoop regex lint --ko --replace '$id' '(?<id>a|a)(b){0}c{1}'
jihoop regex lint --json --replace '$1' '(a)(b)'
jihoop regex lint --ko '\Ba'
```

첫 명령은 중복된 `a`와 반복 횟수가 0인 그룹, 생략해도 되는 `{1}`을
찾습니다. 두 번째 명령은 두 번째 캡처가 치환에 쓰이지 않는다고 알려 줍니다.
`--replace`를 생략하면 사용 여부는 검사하지 않습니다. 그룹 이름과 번호,
달러 기호, 잘못된 참조는 `replace_expand`와 똑같이 해석합니다.

`lint`는 **입력 어디에서든 일치**할 수 있는지 검사합니다. 그래서 가장
짧은 예에도 주변 문자가 있을 수 있습니다. 예를 들어 `\Ba`는 전체 일치가
불가능해도 `0a` 안의 `a`를 찾을 수 있습니다. `a^`는 어디에서도 일치할 수
없습니다. 빈 입력에서 일치하면 가장 짧은 예를 이미 찾은 셈입니다.
그 밖의 경우에 분석 한도에 닿거나 `\X`처럼 분석할 수 없는 항목을 만나면
판정을 보류합니다. 이때도 패턴 구조에 대한 경고는 확인할 수 있습니다. 종료 코드는
경고가 없으면 0, 경고가 있으면 1, 문법 오류나 판정 보류가 있으면 2입니다.
패턴이 하이픈 두 개로 시작하면 앞에 `--`를 붙이세요.

라이브러리의 `lint(mem, pattern)`과 `lint_replace(mem, pattern, template)`은
`Result(LintReport, LintError)`를 돌려줍니다. 오류의 `template`으로 바이트
위치가 가리키는 대상을 구분합니다. 보고서에는 최적화가 찾아낸 필수 접두사,
명령과 그룹 수, `matches_empty`, `example`, `inconclusive`, `warnings`가
담깁니다. 위치는 끝을 제외한 UTF-8 바이트 범위입니다. 중복 검사는 같은
괄호 단계에서 플래그 설정과 원문이 모두 같은 선택지만 비교합니다.

| 경고 코드 | 의미 |
| --- | --- |
| `duplicate-alternative` | `related` 위치에 같은 선택지가 이미 있음 |
| `unreachable-capture` | 반복 횟수가 0이라 `group`에 도달할 수 없음 |
| `unused-capture` | 템플릿에서 `group`을 사용하지 않음 |
| `unit-repeat` | 반복 횟수가 정확히 한 번임 |
| `empty-language` | 어떤 입력에서도 일치할 수 없음 |

## 예시 생성하기

```sh
jihoop regex example 'aa|😀'
jihoop regex example --json 'a*'
jihoop regex compare --json 'a*' 'a+'
```

첫 명령은 스칼라 하나가 둘보다 짧으므로 `"😀"`를 출력합니다.
나머지 두 명령의 결과는 다음과 같습니다.

```text
{"example":""}
{"equivalent":false,"left_only":"","right_only":null}
```

JSON 문자열은 실제 예시입니다. 빈 문자열도 올바른 예시가 됩니다.
JSON `null`은 해당 조건을 만족하는 문자열이 없다는 뜻입니다.
예를 들어 `a^`는 어떤 입력과도 일치하지 않습니다. 기본 텍스트 출력에서도
NUL 등을 구별할 수 있도록 예시를 JSON 문자열로 표시합니다.

첫 패턴이 하이픈 두 개로 시작하면 `jihoop regex example -- '--help'`처럼
패턴 앞에 `--`를 붙이세요. 하위 명령 뒤에 `--ko` 또는 `--en`을 붙여
메시지의 언어를 선택할 수 있습니다.

## 프로그램에서 관계 검사하기

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok }

let mem = arena()
defer release(mem)
if let Ok(before) = regex.compile(mem, `#\d{2,4}`) {
    if let Ok(after) = regex.compile(mem, `#\d{3,5}`) {
        match regex.subset(mem, before, after) {
            regex.Holds => println("기존 티켓을 모두 쓸 수 있습니다")
            regex.Refuted(ticket) => println("거부된 티켓", ticket)
            regex.Unknown(reason) => println("판정 보류", reason)
        }
        let shared = regex.intersect(before, after)
        let removed = regex.difference(before, after)
        println(regex.accepts(shared, "#107"), regex.accepts(removed, "#42"))
        println(regex.shortest_example(mem, shared))
    }
}
```

`거부된 티켓 #00`, `true true`, `Ok(Some(#000))`이 출력됩니다.

| 호출 | `Holds`의 의미 | `Refuted(text)`가 주는 반례 |
| --- | --- | --- |
| `equivalent(mem, a, b)` | 허용하는 모든 입력이 같음 | 한쪽만 허용하는 문자열 |
| `subset(mem, a, b)` | `a`가 허용하는 입력은 모두 `b`도 허용함 | `a`만 허용하는 문자열 |
| `disjoint(mem, a, b)` | 공통으로 허용하는 입력이 없음 | 양쪽 모두 허용하는 문자열 |

세 함수는 `Decision`을 반환합니다. 지원 범위를 벗어나거나 자원 한도에
도달한 경우를 위해 `Unknown(reason)`을 따로 처리하세요.
`counterexample(mem, a, b)`는 두 언어를 구분하는 가장 짧은 문자열을 찾습니다.
`shortest_example(mem, x)`에는 컴파일한 `*Regex` 또는 `intersect`나
`difference`로 만든 `Language`를 넣을 수 있습니다. 두 함수의 반환 타입은
`Result(Option(str), str)`입니다. 결과는 `Ok(Some(text))`, `Ok(None)`,
`Err(reason)` 중 하나입니다.

교집합과 차집합은 두 매처를 빌리므로 사용하는 동안 양쪽을 모두 유지하세요.
`accepts`는 일반 전체 일치 검색을 수행하기 때문에 언어를 분석할 수 없는
경우에도 입력 하나를 검사할 수 있습니다. 결과 문자열과 증명서는 `mem`에
저장합니다. 검색용 임시 메모리는 반환 전에 해제합니다.

## 증명서를 만들고 다시 검사하기

ASCII 숫자 한 개 이상으로 이뤄진 문자열이 모두 단어로 인정되는지 확인해 보세요.

```sh
jihoop regex prove --subset '\d+' '\w+' |
  jihoop regex verify --ko --subset '\d+' '\w+' -
```

마지막 명령이 `검증 성공`을 출력합니다. 저장한 증명서는 `-` 대신 JSON 파일
경로를 넣어 다시 검사하세요. 검증기는 최대 1 MiB를 읽고 패턴 두 개의 표기와
요청한 관계를 대조한 뒤 증명서를 검사합니다. 두 명령에 같은 관계 옵션을 쓰세요.
기본값은 `--equivalent`이고 `--subset`과 `--disjoint`도 지원합니다. 관계가
성립하지 않으면 `prove`는 가장 짧은 반례를 표준 오류로 출력하며 표준 출력은
비워 둡니다.

프로그램에서는 `prove(mem, relation, a, b)`에 `regex.Equivalent`,
`regex.Subset` 또는 `regex.Disjoint`를 넘깁니다. 성공하면 `Ok(edges)`이고
실패하면 `Err(Refuted(text))` 또는 `Err(Unknown(reason))`입니다.
`verify(relation, a, b, edges)`는 올바른 증명서에 `Ok(true)`, 검증이 실패한
트리에 `Ok(false)`, 판정을 보류할 때 `Err(reason)`을 반환합니다.

| 종료 코드 | 의미 |
| --- | --- |
| 0 | 예시 발견, 두 언어가 동치, 증명이나 검증 성공 |
| 1 | 빈 언어, 입력 집합 변경, 반례 발견 또는 증명서 검증 실패 |
| 2 | 잘못된 명령이나 패턴, 입출력 오류 또는 판정 보류 |

## 검증 원리

각 상태는 두 패턴에서 실행을 기다리는 명령 집합과 앵커 및 ASCII 단어 경계에
필요한 직전 문맥을 기록합니다. 유니코드 범위를 각 검사 결과가 일정한 구간으로
나누고 구간을 대표하는 스칼라로 너비 우선 탐색을 합니다. 어떤 문자열을
덧붙여도 반례가 될 수 없는 상태들은 하나로 합칠 수 있습니다.

JSON 형식 버전 1에서 `tree[i]`는 `i + 1`번 상태를 만드는
`[부모 상태 번호, 스칼라 값]`입니다. 0번은 초기 상태입니다. 검증기는 상태를
재구성하고 잘못된 간선이나 중복된 상태를 거부합니다. 각 접두사에서 입력이
끝날 때의 일치 여부를 확인하고, 모든 전이의 목적지가 집합 안에 있는지도
확인합니다. 이렇게 분석이 적용되는 모든 입력에 대해 관계가 성립하는지
검사합니다. 검증기는 표준 라이브러리의 정규식 컴파일러와 구간 분할 및 전이
코드를 공유합니다. 이 검증 절차는 Jihoop 증명 커널에
정리를 추가하지 않습니다.

스칼라 패턴, 그룹, 플래그, 앵커, ASCII 단어 경계와 유니코드 속성을
지원합니다. `\X`처럼 추가 문맥이 필요한 패턴은 판정을 보류합니다.
검색 한 번의 한도는 상태 16,384개, 전이 1,048,576개, 저장한 명령 참조
2,097,152개, 가중치 합계 16,777,216의 명령 방문입니다. 알파벳을 만들 때는
구간 경계 262,144개와 범위 방문 1,048,576회까지 허용합니다. 증명서의 상태
재구성과 모든 전이를 확인하는 단계마다 한도를 별도로 적용합니다.
[테스트](../../tests/regex_automata.jhp)에서 전체 일치 검색 결과와 반례를
대조하는 방법을 볼 수 있습니다.

## 전체 전이 표 내보내기

`full_machine(mem, source)`에 준비한 `*Program`이나 컴파일한 `*Regex`를
넘기면 `Result(Machine, str)`를 반환합니다. 표의 데이터는 `mem`에 저장하므로
원래 프로그램을 해제한 뒤에도 쓸 수 있습니다. 이 예제는 `true false`를
출력합니다.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok }
import std.utf8 { decode_at }

fn run(m: regex.Machine, text: str) -> bool {
    var state = 0
    var pos = 0
    while pos < text.len {
        let ch = decode_at(text, pos)
        var col = 0
        for cut in m.cuts {
            if cut.start > ch.code { break }
            col = cut.column
        }
        let i = state * m.width + col
        let next = m.next
        if i < 0 || i >= next.len { return false }
        state = next[i]
        pos += ch.width
    }
    let bits = m.accepting
    0 <= state < bits.len && bits[state]
}

let mem = arena()
defer release(mem)
if let Ok(code) = regex.prepare(mem, `(?i:k)\d+`) {
    if let Ok(m) = regex.full_machine(mem, code) {
        println(run(m, "K42"), run(m, "xK42"))
    }
}
```

0번 상태에서 시작하세요. 각 구간은 `start`부터 다음 구간의 시작값 직전까지이며
첫 구간은 0에서 시작하고 마지막 구간의 끝은 0x110000 미만입니다. 입력은
서로게이트 범위를 제외한 유니코드 스칼라입니다. `decode_at`은 잘못된 입력
바이트마다 U+FFFD 하나를 반환합니다. 예제는 스칼라 이하인 마지막 시작값을
찾습니다. 구간이 많으면 이진 검색을 쓰세요.

`next`는 상태 `accepting.len`개와 열 `width`개로 이뤄진 행 우선 표입니다.
모든 상태에서 전이가 같은 구간은 열을 공유하고 같은 열을 쓰는 이웃 구간은
합칩니다. 각 상태에는 앵커와 단어 경계에 필요한 문맥이 들어 있습니다.
입력을 모두 읽은 뒤 일치 여부를 검사하세요. 표 생성에도 위 검색 한도를
적용합니다. 상태는 최대 16,384개, 열을 압축하기 전 전이는 최대
1,048,576개입니다.

## jproof로 큐비컬 증명 검사하기

작은 정규식 두 개를 비교할 때 `prove --cubical`로 독립적인 Jihoop 파일을
만들 수 있습니다. `--subset`, `--disjoint` 또는 기본값 `--equivalent`를
고르세요. 실행 경로에 `jihoop`과 `jproof`가 있다면 다음 명령을 실행하세요.

```sh
jihoop regex prove --cubical --subset '\d+' '\w+' > digits.jhp
jihoop check --cubical-proof digits.jcube digits.jhp
jihoop regex prove --cubical --subset '\d+' '\w+' > expected.jhp
jihoop check --cubical-goals expected.jgoals expected.jhp
jproof digits.jcube expected.jgoals
```

마지막에 `matched expected cubical goals`가 출력됩니다. 다른 사람이 준
증명을 검사할 때는 검증할 패턴 두 개와 관계를 직접 지정해서 예상 목표를
생성하세요. 목표에는 입력 스칼라 분류 함수와 양쪽 전이 표가 포함됩니다.
예를 들어 `a*`를 `b*`로 바꾸면 그래프 모양은 같아도 입력 분류가 달라집니다.

생성된 `preserves` 정리는 임의 길이의 단어에 대한 귀납법을 사용합니다.
빈 단어 분기마다 두 상태의 일치 여부를 검사합니다. 기호를 읽는 각 분기는
두 기계가 실제로 이동한 상태 쌍에 귀납 가설을 적용해야 합니다. 두 번째
정리는 입력 스칼라를 분류한 뒤 두 기계를 0번 상태에서 시작합니다.
[큐비컬 검증기](kernel.md)는 이 모델에 대한 정리를 검사합니다. 유니코드
표를 포함해 정규식 텍스트를 모델로 바꾸는 과정은 여전히 컴파일러와 표준
라이브러리에 의존합니다.

이 방식은 기계별 상태 64개, 도달 가능한 상태 쌍 64개, 서로 다른 공통 기호
64개, 스칼라 구간 4,096개, 소스 256 KiB까지 지원합니다. 한도를 넘으면 종료
코드 2를 반환합니다. 더 큰 그래프에는 별도 한도를 쓰는 JSON 증명서 방식을
사용할 수 있습니다.
