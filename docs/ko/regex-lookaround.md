# 앞뒤 조건으로 원하는 부분만 찾기

[English](../regex-lookaround.md) · [정규식](regex.md)

`compile_with_lookaround`를 쓰면 일치 구간의 앞뒤를 검사하면서
결과에는 필요한 부분만 담을 수 있습니다. 다음 예제는 `#` 뒤에 공백이
몇 글자 있든 숫자 바로 다음에 단위 `원`이 오는 가격을 찾습니다.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

let mem = arena()
defer release(mem)
let text = "#42원 #333점 # 7원"
match regex.compile_with_lookaround(mem, `(?<=#\s*)(?<price>\d+)(?=원)`) {
    Ok(code) => {
        match regex.look_matches(mem, code, text) {
            Ok(cursor) => {
                for price in cursor { println(price.start, price.end, price.text) }
            }
            Err(message) => println(message)
        }
    }
    Err(e) => println(e.offset, e.message)
}
```

첫 줄에는 `1 3 42`, 둘째 줄에는 `17 18 7`이 출력됩니다. 시작과 끝은 UTF-8
바이트 단위입니다. 가운데 숫자는 단위가 달라서 전방 탐색에 실패합니다.

## 입력을 소비하지 않는 네 가지 조건

| 문법 | 현재 위치에서 검사하는 조건 |
| --- | --- |
| `(?=p)` | 여기서 시작하는 `p`가 있습니다. |
| `(?!p)` | 여기서 시작하는 `p`가 없습니다. |
| `(?<=p)` | 여기서 끝나는 `p`가 있습니다. |
| `(?<!p)` | 여기서 끝나는 `p`가 없습니다. |

전방 탐색과 후방 탐색 모두 길이가 다른 선택지, 횟수 제한이 없는 반복,
중첩된 조건을 허용합니다. 앵커와 ASCII 단어 경계, `\X`는 원래 입력의
문맥을 기준으로 판단합니다. `(?=\X)`는 글자소가 시작하는 위치를 모두
찾습니다. 조건만 쓰면 일치한 구간의 길이는 0입니다. `ababa`에서 `(?=aba)`를
찾으면 위치 0과 2를 차례로 방문합니다.

조건 안에서 묶을 때는 `(?:...)`를 쓰세요. 조건 내부의 캡처와 역참조,
조건 자체에 바로 붙인 수량자는 컴파일 오류입니다. 조건 밖의 캡처는
기존 이름과 번호, 우선순위를 유지합니다.

## 컴파일한 프로그램 사용하기

- `compile_with_lookaround(mem, pattern)`은
  `Result(*Lookaround, RegexError)`를 돌려줍니다. 이 불변 프로그램은
  여러 입력에 재사용할 수 있습니다. 일반 `compile`은 전후방 탐색을 거부합니다.
- `look_matches(mem, code, text)`의 결과는 `Result(Matches, str)`입니다.
  `for`나 `next`로 순회하세요. `next_captures(mem, &cursor)`로 캡처한 뒤
  `look_named(code, groups, "price")`로 이름을 찾거나 `next_extract`로
  구조체를 읽을 수도 있습니다. 순회 중에는 프로그램과 원본 입력, 커서용
  아레나를 유지하세요. 일반 일치와 캡처 결과는 원본을 빌립니다. 구조체로
  변환한 결과는 텍스트를 결과용 아레나에 복사합니다.
- `look_full_match(mem, code, text)`는 입력을 소비하는 부분이 전체 입력과
  일치하는지 `Result(bool, str)`로 돌려줍니다.

## 시간과 메모리

함수는 호출마다 안쪽 조건부터 한 번씩 계산합니다. 정방향으로 훑어서
후방 탐색이 성공하는 끝 위치를 모두 기록하고 역방향으로 훑어서 전방
탐색이 성공하는 시작 위치를 기록합니다. 바깥쪽 검색은 각 조건의 결과를
상수 시간에 확인합니다. 패턴이 고정되어 있으면 준비 단계와 한 번의 검색은
각각 입력 길이에 비례하는 시간이 걸립니다. 일반 커서처럼 짧은 선택지가
우선할 때는 다음 검색에서 입력 일부를 다시 볼 수 있습니다.

최대 32개의 조건을 쓸 수 있습니다. 8,192단계 한도에는 모든 조건의 본문과
각각의 종료 명령도 포함됩니다. 입력이 `n`바이트라면 커서용 아레나에 조건마다
`floor(n / 8) + 1`바이트를 저장합니다. 전방 탐색에서 `\X`를 쓰면 같은 크기의
행이 하나 더 필요합니다. 표의 크기가 아레나의 단일 할당 한도를 넘으면
오류를 돌려줍니다. 입력이 많으면 입력마다 별도 아레나를 쓰는 편이 좋습니다.
전후방 탐색에는 전체 입력이 필요하며 스트리밍 및 오토마타 API와 별도의
프로그램 타입을 사용합니다.
