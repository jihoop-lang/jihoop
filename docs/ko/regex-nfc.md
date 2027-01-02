# 정준적으로 동등한 표기를 찾고 원본 위치 유지하기

[English](../regex-nfc.md) · [정규식](regex.md)

한글 자모를 조합해 쓴 도시 이름과 완성형 음절로 쓴 도시 이름은 바이트 수가
다를 수 있습니다. `compile_nfc`와 `find_all_nfc`로 두 표기를 모두 찾으면서
원본의 바이트 구간을 그대로 얻을 수 있습니다.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

let mem = arena()
defer release(mem)
match regex.compile_nfc(mem, `서\uC6B8`) {
    Ok(re) => {
        for city in regex.find_all_nfc(mem, re, "서울 서울") {
            println(city.start, city.end, city.text)
        }
    }
    Err(e) => println(e.offset, e.message)
}
```

첫 줄은 `0 9 서울`, 다음 줄은 `10 16 서울`입니다. 첫 음절이 첫 번째
표기에서는 UTF-8 6바이트, 두 번째 표기에서는 3바이트입니다.

## 정규화를 적용할 대상 고르기

- `compile_nfc(mem, pattern)`는 이스케이프를 해석한 뒤 연속된 리터럴을
  NFC로 정규화합니다. `prepare_nfc`는 `matcher`에 전달할 공유 프로그램을
  만듭니다. 문법 오류 위치는 원래 패턴의 바이트 기준입니다. 정규화
  전후에 각각 패턴 확장 한도를 검사합니다.
- `find_nfc(mem, re, text)`, `find_all_nfc`, `captures_nfc`,
  `full_match_nfc`와 `full_captures_nfc`는 입력에 NFC를 적용합니다.
  다섯 함수의 인자는 모두 같습니다. 반환 타입은 각각 `find`, `find_all`,
  `captures`, `full_match`, `full_captures`와 같습니다.
- 패턴이 이미 NFC이면 일반 `compile`을 써도 됩니다. 일반 검색과
  스트림 검색은 입력을 그대로 읽습니다. 정규화할 문자들이 여러 입력
  조각에 걸쳐 있을 수 있습니다.
- 정규화한 텍스트와 바이트 위치 정보를 재사용하려면
  `let input = regex.nfc_text(mem, text)`를 한 번 실행하고 정규식마다
  `regex.scan_nfc(re, input)`으로 새 커서를 만드세요. `for`, `next`,
  `next_captures`와 함께 쓸 수 있습니다. 순회 중에는 원본을 바꾸지 말고
  원본의 저장 공간과 아레나, 정규식을 유지하세요. 반환된 `Match.text`는
  원본을 빌립니다.

## 패턴의 문법 유지하기

`e\u0301`은 `é`로 합쳐집니다. 그룹 경계, 위치 조건, 플래그 변경, 문자
클래스와 수량자는 리터럴의 연속을 끊습니다. 전체 표기를 반복할 때는
`(?:e\u0301)+`로 쓰세요. `e\u0301+`의 더하기 기호는 결합 부호에만
적용됩니다. `[e\u0301]`은 여전히 두 스칼라 중 하나를 선택합니다.
캡처 이름은 원래 표기를 유지합니다. NFC는 `①`과 `1`처럼 호환 관계인
표기를 구분합니다. 잘못된 바이트는 각각 별개로 유지됩니다.

## 순서가 바뀐 구간 해석하기

NFC는 한 스칼라를 나누거나 결합 부호 순서를 바꾸거나 중간의 부호를
건너뛰어 합칠 수 있습니다. 이때 이웃한 출력 스칼라 사이에 대응하는
원본 바이트 경계가 없으면 원본 구간 하나를 공유합니다. 비어 있지 않은
일치나 캡처가 이 구간의 일부에 걸치면 구간 전체를 반환합니다. 구간 안의
빈 캡처는 구간 끝을 가리킵니다. 따라서 여러 캡처가 같은 바이트를
가리킬 수 있습니다.

예를 들어 `क़`(U+0958)는 NFC에서 `क`와 `़`로 나뉩니다. `(क)()(़)`의
1번과 3번 그룹은 모두 바이트 `[0, 3)`을, 2번 그룹은 `[3, 3)`을
가리킵니다. 순회는 공유 구간 뒤에서 이어지므로 이 입력에서 `.`은 원본
한 조각을 돌려주고 빈 패턴은 위치 0과 3만 방문합니다.
