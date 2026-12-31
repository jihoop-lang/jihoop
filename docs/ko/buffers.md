# 검사된 바이트 버퍼

[English](../buffers.md)

바이너리 데이터를 다룰 때는 수명이 정해진 `Bytes` 버퍼를 사용하세요.
[buffers.jihoop](../../examples/checked/buffers.jihoop)은 프레임의 처음
두 바이트에서 길이를 읽고, 본문만 쓰기 함수에 빌려줍니다.
`if let some(length) = getU16BE(header, 0)`은 길이가 0이어도 처리하고,
읽기에 실패하면 종료 코드 1로 끝납니다. 실행하면
`ABCD`와 각 바이트를 더한 값 `266`이 차례로 출력됩니다.

```sh
jihoop run --offline examples/checked/buffers.jihoop
jihoop build --offline --target jihoox examples/checked/buffers.jihoop -o out/buffers.jx
```

[브라우저에서 버퍼 예제 실행하기](https://jihoop-lang.github.io/jihoop/?example=checked/buffers.jihoop&lang=ko#playground)

## 시스템 코드에서 검사된 함수 호출하기

[시스템 코드](../../examples/checked_header.jhp)가 소유한 바이트 배열을
[검사된 모듈](../../examples/checked/header.jihoop)에 한 번의 호출 동안 빌려줍니다.
모듈은 `name=jihoop`에서 이름 부분만 창으로 열어 ASCII 대문자로 바꿉니다.
호출한 쪽에서 같은 배열을 읽으면 `NAME=jihoop`이 들어 있습니다.

[호출하는 쪽을 실행](https://jihoop-lang.github.io/jihoop/?example=checked_header&lang=ko#playground)하거나
[변환식을 바꿔서 반례를 확인](https://jihoop-lang.github.io/jihoop/?example=checked/header.jihoop&lang=ko#playground)해 보세요.
호출 예제는 항상 원래 모듈을 사용합니다.

```jihoop
import "checked/header.jihoop" { normalize }

fn main() -> i64 {
    var frame = zeroed([11]u8)
    for i, byte in "name=jihoop" { frame[i] = byte }
    if !normalize(frame[..], 0, 4) { return 1 }
    println(str(frame[..]))
    0
}
```

```sh
jihoop run --offline --static-safety examples/checked_header.jhp
jihoop test --offline checked_bridge checked_words checked_views
```

컴파일러는 가져온 모듈을 검사하고 호출한 작업을 바로 Core로 변환합니다.
중간 프로그램과 별도 런타임이 필요 없고 버퍼도 복사하지 않습니다.
작업을 호출할 때는 다음 제한을 지켜야 합니다.

* 인자가 없어도 `()`를 붙여 직접 호출합니다. 선언한 효과는 `! State`나
  `! {}`여야 합니다. 작업은 시스템 코드의 콜백으로 전달할 수 없습니다.
* `Bool`, 기계 정수, 바이트 슬라이스를 전달할 수 있습니다. `&Bytes`에는
  읽기 전용 `[]u8` 슬라이스를 넘기며 여러 인자에서 같은 공간을 읽어도 됩니다.
  `&mut Bytes`에는 쓰기 가능한 `[var]u8` 슬라이스 하나만 넘기고 다른 버퍼를
  함께 전달할 수 없습니다. 반환 타입은 기계 정수, `Bool`, `Unit` 중 하나입니다.
* 지역 스칼라 변수, 불리언 분기, 유한한 범위와 바이트 반복문, `byteCount`,
  `window`, `splitAt`, `moveWithin`, `copyInto`와 바이트 및 정수 읽기·쓰기를
  사용할 수 있습니다. `let item = getU32BE(data, offset)`처럼 읽은 결과를
  지역 변수에 바로 담고 `valueOr(item, 0u32)`나 패턴 매칭으로 값을 꺼냅니다.
  이 `Option` 값은 함수 안에서만 사용합니다. 같은 위치에 새 값을 써도
  이미 읽은 값은 유지됩니다.
* 같은 모듈에 `validUtf8`처럼 검사 모드 전용 연산을 쓰는 함수도 둘 수 있습니다.
  시스템 코드에서 그런 함수를 호출하면 컴파일러가 지원하지 않는 연산을 보고합니다.
* 검증 대상 시스템 함수와 `--certified` 빌드에서는 작업을 호출할 수 없습니다.
  예제의 증명은 어떤 바이트에든 `upper`를 두 번 적용한 결과가 한 번 적용한
  결과와 같음을 보입니다. 생성된 기계어의 동작까지 증명하지는 않습니다.

## 대여 방식 고르기

```jihoop check --checked
pub def version(image : &Bytes) : u32 ! State {
    let word = getU32LE(image, 4)
    valueOr(word, 0u32)
}
```

검사 모드에서 `version(&image)`로 호출하면 버퍼를 읽기 전용으로 빌려줍니다.
함수 안에서 바이트를 읽거나 개수를 세거나 순회할 수 있습니다. 창과 분할한
두 구간도 읽기 전용입니다. 같은 호출에서 한 버퍼를 여러 인자로 함께 읽어도
됩니다. 호출이 끝나면 대여도 끝납니다.

바이트를 바꾸는 함수는 매개변수를 `data : &mut Bytes`로 선언하고
`&mut data`로 호출합니다. 이때는 대여한 영역을 독점합니다. 한 부분을 읽으면서
다른 부분에 쓰려면 버퍼를 먼저 나누고 검사 모드 함수에 `&src`와 `&mut dst`를
함께 전달하세요. 어떤 방식으로 빌려도 호출이 끝난 뒤에 참조를 보관할 수 없습니다.

시스템 코드에서는 `[]u8` 슬라이스를 `version(image)`로 넘기면 됩니다.
`readonly fn`에서 호출할 수 있습니다. 메모리를 읽으므로 `pure fn`에서는 호출할 수 없습니다.

## 반복 범위 정하기

```jihoop check --checked
def weighted(data : &Bytes) : u64 ! State {
    var total : u64 = 0
    for i, byte in data { total += (i + 1) * (byte as u64) }
    total
}
```

* `for i in first..end`는 끝값을 제외하고 `first..=last`는 끝값까지
  포함합니다. 두 경계는 `u64`로 딱 한 번씩 계산합니다. 시작값이 끝값보다
  크면 본문을 건너뜁니다. `u64`의 최댓값까지 포함해도 반복이 종료됩니다.
* `for byte in data`는 매 반복을 시작할 때 `u8` 값 하나를 읽습니다.
  `for i, byte in data`는 0부터 시작하는 `u64` 위치도 제공합니다.
  현재 위치에 값을 써도 이미 읽은 `byte`는 그대로입니다. 뒤쪽 위치에
  쓰면 그 위치에 도달했을 때 바뀐 값을 읽습니다.
* 반복 자체는 유한합니다. 경계나 본문에서 `Div`가 필요한 연산을 할 때만
  이 효과를 선언하세요. 버퍼를 읽으려면 `State`가 필요합니다. 반복 변수는
  본문 안에서만 쓸 수 있으며 값을 바꿀 수 없습니다.

## UTF-8 읽고 쓰기

```jihoop check --checked
def firstInvalid(text : &Bytes) : u64 ! State {
    let end = byteCount(text)
    var first : u64 = end
    for offset, scalar, valid in utf8(text) {
        if !valid && first == end { first = offset }
    }
    first
}
```

이 함수는 처음 잘못된 UTF-8이 나타나는 바이트 위치를 반환합니다.
전체가 올바르면 길이를 반환합니다. 유효한지만 확인하려면 첫 오류에서
검사를 멈추고 `Bool`을 반환하는 `validUtf8(text)`를 사용하세요.
빈 입력과 NUL은 유효합니다.

* `for scalar in utf8(text)`는 유니코드 스칼라 값을 `u32`로 읽습니다.
  `for offset, scalar in utf8(text)`는 바이트 위치도 `u64`로 알려줍니다.
  세 번째 이름을 추가하면 원래 입력의 U+FFFD와 디코딩 오류를 구분하는
  `Bool`을 받습니다.
* 잘못된 인코딩을 만나면 U+FFFD와 `valid == false`를 전달한 뒤 한
  바이트만 전진합니다. 중간에 잘린 인코딩, 필요 이상으로 길게 인코딩한
  값, 서로게이트 코드 포인트, U+10FFFF보다 큰 값을 모두 거부합니다.
  빌린 범위의 끝을 넘어 읽지 않습니다. 스트림의 마지막 문자가 끊겼다면
  해당 바이트를 보관했다가 다음 입력과 합쳐서 읽으세요. 화면에 보이는 글자
  하나가 여러 스칼라 값으로 이루어질 수 있습니다.
* `putUtf8(text, offset, scalar)`는 지정한 바이트 위치에 인코딩 전체를
  쓰고 크기를 `u64`로 반환합니다. 스칼라 값이 잘못됐거나 공간이 부족하면
  버퍼를 그대로 두고 0을 반환합니다. 뒤쪽 바이트의 위치는 바뀌지 않습니다.

이 연산에는 `State`가 필요합니다. 반복 본문을 실행하기 전에 인코딩의
길이를 기억하고 다음 바이트는 쓰기가 끝난 뒤에 읽습니다. 반복이 유한해서
`Div`를 추가할 필요가 없습니다.

## 바이트 범위 빌려주기

`with buf = alloc(n) { ... } else { ... }`는 0으로 채운 저장 공간을,
`with buf = bytes(text) { ... } else { ... }`는 독립적인 복사본을
만듭니다. 둘 다 `Alloc`이 필요하며 할당 실패는 두 번째 블록에서 처리합니다.

```jihoop check --checked
def extract(data : &Bytes, lo hi : u64) : Option(String) ! State {
    with part = window(data, lo, hi) {
        let saved = copyBytes(part)
        some(saved)
    } else { none(String) }
}
```

`window`는 `lo <= hi <= byteCount(data)`일 때 `[lo, hi)` 범위를
빌립니다. 빈 범위도 허용합니다. 범위를 검사하려면 `State`가 필요합니다.
데이터는 복사하지 않습니다. 쓰기 가능한 창에서 바꾼 내용은 원본에 반영됩니다.
범위를 빌려준 동안에는
원래 이름으로 읽는 것도 금지됩니다. 빌린 범위의 일부를 다시 빌려주거나
`&part`로 전달할 수 있습니다. 독립적인 복사본은 반환할 수 있지만
빌린 범위는 성공 블록 밖으로 나갈 수 없습니다. 실패 블록과 전체 블록 뒤에서는
원본을 사용할 수 있습니다.

## 겹치지 않는 두 범위 다루기

```jihoop check --checked
def repeatPrefix(frame : &mut Bytes, n : u64) : Bool ! State {
    with prefix, rest = splitAt(frame, n) {
        copyInto(rest, prefix)
    } else { false }
}
```

`splitAt(frame, n)`은 원본의 `[0, n)`과 `[n, byteCount(frame))` 두 범위를
동시에 빌립니다. 어느 쪽이든 빈 범위일 수 있습니다. `n`이 버퍼 길이보다
크면 실패 블록만 실행합니다. 성공 블록에서는 `&mut prefix`와 `&mut rest`를
한 함수에 함께 넘길 수 있습니다. 한쪽의 일부를 다시 빌려주는 동안에도
다른 쪽은 계속 사용할 수 있습니다. 두 범위를 빌려준 동안 원본 이름인
`frame`을 쓰면 컴파일러가 오류를 보고합니다.

* `copyInto(dst, src)`는 다른 버퍼의 시작 위치에 원본 전체를 복사합니다.
  남은 바이트는 건드리지 않습니다. 예를 들어 `abcdef`가 든 버퍼에
  `repeatPrefix(&mut frame, 2)`를 호출하면 `ababef`가 됩니다.
  복사할 공간이 부족하면 아무것도 쓰지 않고 `false`를 반환합니다.
* `moveWithin(buf, to, from, count)`는 한 버퍼 안에서 범위가 겹쳐도
  안전하게 복사합니다. `abcdef`에서 0번 위치부터 네 바이트를 2번 위치로
  옮기면 `ababcd`가 됩니다. 길이가 0이어도 두 범위가 모두 유효해야 하며
  이때는 각 시작 위치가 버퍼 길이와 같아도 됩니다.

세 연산 모두 `State`만 필요합니다. 쓰기 전에 범위를 검사하고 임시 버퍼
없이 일정한 크기의 추가 공간만 사용합니다.

## 여러 바이트를 한 번에 읽고 쓰기

위치는 바이트 단위로 지정하며 정렬할 필요가 없습니다. 모든 연산에
`State`가 필요합니다. 16, 32, 64비트 중 원하는 폭을 고르고 바이트
순서는 `LE`(리틀 엔디언) 또는 `BE`(빅 엔디언)로 지정하세요.

| 식 | 성공 | 범위를 벗어난 경우 |
| --- | --- | --- |
| `getByte(buf, i)` | `Option(u8)` 타입의 `some(byte)` | `none` |
| `getU16BE(buf, i)` | `Option(u16)` 타입의 `some(word)` | `none` |
| `getU64LE(buf, i)` | `Option(u64)` 타입의 `some(word)` | `none` |
| `putByte(buf, i, x)` | `true` | `false` |
| `putU32LE(buf, i, x)` | `true` | `false` |

쓰기 전에 전체 범위를 검사합니다. 빌린 범위의 끝을 넘어가면 원본에 공간이
남아 있어도 한 바이트도 바꾸지 않고 실패합니다.

## 순회 성능 비교하기

Linux x86-64에서 Jihoop v0.29.0을 별도 경로에 준비합니다. 이전 버전의
`out/jihoop`과 `lib/`가 있어야 합니다. 현재 저장소에서 실행하세요.

```sh
out/jihoop bench/buffers.jhp -- ../baseline --repeats 15 --json out/buffers.json
```

[벤치마크](../../bench/buffers.jhp)는 두 컴파일러로 같은 네이티브
반복문을 빌드하고 새 컴파일러로 검사된 반복문 두 가지를 빌드합니다.
모두 `-O3`를 사용합니다. CPU를 고정하고 첫 실행을 제외한 다음 실행
순서를 바꿔 가며 매번 출력이 정확한지 검사합니다. 시작, 할당, 순회,
출력에 든 시간을 함께 잽니다. 4 MiB에서는 `getByte`로 인덱스를
조회하는 대조군도 측정합니다. 64 MiB에서는 직접 순회하는 세 가지
경우만 측정합니다. JSON에는 측정값과 컴파일러, 소스, 실행 파일의 해시가
담깁니다. 작은 시간 차이를 해석할 때는 먼저 네이티브 실행 파일의 해시가
같은지 확인하세요.
