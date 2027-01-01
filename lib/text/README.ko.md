# Jihoop Lambda에서 UTF-8 다루기

[English](README.md) · [공개 API](mod.jhl) · [명령행 예제](../../examples/utf8.jhl)

이 라이브러리는 순수 `.jhl` 코드로 `Bytes`를 검사해 유니코드 스칼라 값과
UTF-8 문자열을 만듭니다. 위치는 0부터 바이트 단위로 셉니다. 스칼라 하나는
1~4바이트를 차지합니다. 화면에서 한 글자로 보이는 문자도 `e`와 결합 악센트처럼
여러 스칼라로 구성될 수 있습니다.

## 바로 실행하기

[Jihoop을 빌드](../../docs/bootstrap.ko.md)한 뒤 저장소 루트에서 실행하세요. `printf`를 쓰면 입력 끝에
줄바꿈이 붙지 않습니다.

```sh
out/jihoop check lib/text/mod.jhl
printf '한글🙂' | out/jihoop run examples/utf8.jhl
printf '한글🙂' | out/jihoop run examples/utf8.jhl -- --reverse
```

첫 실행은 `scalars=3 bytes=10`을, 두 번째 실행은 `🙂글한`을 출력합니다.
스칼라 단위로 순서를 뒤집기 때문에 결합 문자나 CR과 LF의 순서도 바뀝니다.
두 예제 모두 입력 중간의 NUL 바이트를 그대로 읽습니다.

```sh
printf '한\360\237' | out/jihoop run examples/utf8.jhl
```

위 입력은 3번 바이트부터 시작한 4바이트 문자가 도중에 끊겼습니다.
프로그램은 표준 오류로 `invalid UTF-8 at byte 3`을 출력하고 종료 코드 1을
반환합니다. 표준 출력에는 아무것도 쓰지 않습니다. 잘못된 인수에는 종료 코드
2를 반환합니다. `-- --help`로 사용법을 볼 수 있습니다.

## 바이트 범위 검사하기

아래 코드를 `out/word.jhl`로 저장하세요. `Utf8()`은 바이트열과 그 전체가
유효하다는 증명을 한 쌍으로 묶습니다. 상수의 증명은 컴파일러가 계산으로
확인합니다. 실행 중에 들어오는 데이터는 `checkedText`로 검사합니다.

```jhl
import "@lib/text/mod.jhl" { Utf8, Option, Some, None, checkedText, sliceUtf8, sliceBetween, getOr }

def sample(): Utf8() = ("A한🙂", refl)

theorem middle(): Path(Option(Bytes), sliceUtf8(sample(), 1, 4), Some(Bytes, "한")) =
    sliceBetween(sample(), 1, 4, refl, refl, refl)

def main(input: Bytes): Bytes =
    match checkedText(input) with
        None => "invalid UTF-8\n",
        Some(text) => cat(getOr(sliceUtf8(text, 1, 4), "bad cut"), "\n")
    end
```

```sh
printf 'A한🙂' | out/jihoop run --package lib lib out/word.jhl
printf 'A🙂' | out/jihoop run --package lib lib out/word.jhl
```

첫 명령은 `한`을 출력합니다. 두 번째는 4번 바이트가 이모지의 한가운데에
있어 `bad cut`을 출력합니다. 범위에는 시작 위치를 포함하고 끝 위치는
제외합니다. 입력 끝도 유효한 경계입니다. 같은 경계를 시작과 끝으로
지정하면 빈 문자열을 얻습니다.

## 연산 선택하기

| 모듈 | 동작 |
| --- | --- |
| [scalar.jhl](scalar.jhl) | `isScalar(n)`은 U+0000~U+10FFFF에서 U+D800~U+DFFF를 제외한 값을 허용합니다. `scalarWidth(n)`은 1~4를, 실패하면 0을 반환합니다. `checkedScalar(n)`의 결과는 `Option(Scalar())`입니다. `encode(s)`는 검사된 스칼라를 받습니다. `encodeScalar(n)`은 임의의 `U64`를 받아 `Option(Bytes)`를 반환합니다. |
| [decode.jhl](decode.jhl) | `decodeAt(input, i)`는 `i`번 바이트에서 한 스칼라를 읽습니다. `Point(s, next)`는 검사된 값과 바로 다음 바이트의 절대 위치를 줍니다. 코드 포인트는 `fst(s)`로 읽습니다. 정확히 입력 끝이면 `End`입니다. 잘못된 바이트열, 연속 바이트에서 시작한 경우, 입력 끝을 넘긴 경우에는 `Invalid`입니다. |
| [decode.jhl](decode.jhl) | `inspectUtf8(input)`은 `Complete(count)` 또는 `Malformed(offset, prefix)`를 반환합니다. `offset`은 첫 오류가 있는 바이트열의 시작 위치이고 `prefix`는 그 앞의 유효한 스칼라 개수입니다. `validUtf8`은 참·거짓을 반환하고 `countUtf8`은 오류가 하나라도 있으면 `None`을 반환합니다. |
| [boundary.jhl](boundary.jhl) | `checkedText(input)`의 결과는 `Option(Utf8())`입니다. `isBoundary(text, i)`는 위치 하나를 검사합니다. `sliceUtf8(text, start, stop)`은 경계가 아닌 위치나 범위 밖의 위치, 거꾸로 지정한 범위에 대해 `None`을 반환합니다. |
| [reverse.jhl](reverse.jhl) | `reverseUtf8(text)`는 스칼라의 순서를 뒤집은 바이트열을 반환합니다. `reverseLength(text)`는 결과의 바이트 길이가 원본과 같음을 증명합니다. |

디코더는 필요 이상으로 긴 인코딩, 서로게이트, 허용 범위를 벗어난 값,
도중에 끊긴 입력을 거부합니다. 실제 U+FFFD와 비문자, 바이트 순서 표식은
보존합니다. 유니코드 정규화는 수행하지 않습니다. 유효성 검사와 개수 세기는
각각 꼬리 재귀로 입력을 한 번 순회합니다. 검사된 문자열의 경계 확인은
상수 시간이 걸립니다. 뒤집기 예제는 `isComplete(report)`로 `inspectUtf8`의
검사 결과를 재사용하고 입력을 한 번 더 순회해 순서를 뒤집습니다. 네이티브
백엔드는 출력용 버퍼 하나를 사용합니다. 입력이 더 큰 바이트열의 일부여도
원본은 그대로 유지됩니다.

## 검증 범위

라이브러리는 개수를 얻을 수 있는 조건과 유효성 검사가 일치한다는 점,
검사된 문자열은 항상 개수를 얻을 수 있다는 점, 순서가 올바른 두 경계로
자르면 원래 바이트 구간을 얻는다는 점을 증명합니다. ASCII 인코딩과 너비,
임의의 ASCII 바이트 하나를 읽는 동작, 잘못된 스칼라가 인코딩되지 않는다는
성질도 확인합니다. [laws.jhl](laws.jhl)과 각 정의 옆의 증명을 참고하세요.

`out/jihoop test utf8 library`로 유효한 정의와 실패해야 하는 증명을
확인하세요. [왕복 검사](../../tests/utf8_roundtrip.jhl)는 입력의 첫 바이트를
블록 번호로 사용합니다. 0부터 67까지 실행하면 유효한 스칼라 1,112,064개와
서로게이트 2,048개를 전부 검사합니다. 잘못된 스칼라는 `ff`로 표시합니다.

```sh
out/jihoop build -o out/roundtrip tests/utf8_roundtrip.jhl
printf '\000' | out/roundtrip | wc -c
```
