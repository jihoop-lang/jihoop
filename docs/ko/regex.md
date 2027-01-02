# 정규식

[English](../regex.md) · [패턴과 일치 결과](api.md#정규식으로-찾기)

`jihoop examples/script/regex_rewrite.jhp`로 [날짜를 읽고 순서를 바꾸는 예제](../../examples/script/regex_rewrite.jhp)를
실행하세요. 첫 번째 날짜의 일 부분인 `02`는 원본의 15번 바이트에서 시작합니다.
일치한 문자열은 원본을 빌리므로 결과를 쓰는 동안 입력을 유지하세요.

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
