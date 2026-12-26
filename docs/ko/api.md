# 라이브러리 레퍼런스

찾는 선언의 이름을 검색하거나 아래에서 모듈을 선택하세요.
각 모듈 페이지에는 그 파일이 직접 가져오는 모듈과 공개한 선언이 나옵니다.
가져온 모듈 옆의 `pub`은 [다시 공개한 이름](modules.md#공개할-이름-정하기)이
있다는 표시입니다. 이름 옆의 소스 링크를 누르면 구현이 시작되는 줄로 이동합니다.

`*`는 해당 모듈의 공개 이름 전체를 뜻합니다.
[표준 라이브러리의 진입점](../../lib/std/mod.jhp)에 나오는 `as io`처럼
별칭을 붙이면 그 이름으로 모듈을 사용할 수 있습니다.

## 숫자, 바이트와 네이티브 코드

- [`std.number`](../../lib/std/number.jhp)는 `f32`, `f64`와 `u64`를
  문자열로 만듭니다. 문자열을 다 쓴 뒤 `NumberBuffer`를 다시 사용하세요.
- [`std.file.read`](../../lib/std/file.jhp)는 일반 파일을 지정한 바이트
  한도 안에서 아레나에 읽고 오류가 나면 널을 반환합니다. 이진 데이터에는
  버퍼의 `len`을 쓰세요. 끝에 덧붙인 0 바이트는 길이에 포함되지 않습니다.
- [`std.utf8.decode`](../../lib/std/utf8.jhp)는 포인터와 바이트 수를 받아
  유니코드 스칼라 하나를 읽습니다. 잘못된 입력은 `valid = false`, U+FFFD,
  너비 1로 보고합니다. 빈 입력의 너비는 0입니다.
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

    let positions = map.new([]u8, i64, mem, string.hash, string.equal)
    let key = string.trim_ascii(string.from_c("  answer  "))
    map.put(positions, key, sort.binary_search(xs, 42))
    let i = value_or(map.get(positions, string.from_c("answer")), -1)
    if i >= 0 { print_int(xs[i]); println("") }
    release(mem)
}
```

- [`std.slice`](../../lib/std/slice.jhp)의 `get`은 인덱스가 범위 밖이면
  `None`을 반환합니다. `swap`, `reverse`와 아레나에 원소를 얕게 복사하는
  `clone`도 제공합니다.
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
  사용합니다. 다른 타입은 `by(xs, less)`로 제자리 힙 정렬을 하고
  `lower_bound(xs, key, less)`로 처음 삽입할 위치를 찾습니다. 검색 대상은
  같은 비교 함수로 정렬되어 있어야 합니다.
  [`std.sort.generic`](../../lib/std/sort/generic.jhp)에서 범용 함수 `by`와
  `lower_bound`만 가져올 수도 있습니다.
- [`std.hashmap`](../../lib/std/hashmap.jhp)은 선형 탐사를 사용합니다.
  `fn(K) -> i64`와 `fn(K, K) -> bool` 함수를 넘기세요. 같은 키는 같은
  해시를 가져야 합니다. `put`은 새로 넣으면 참, 교체하면 거짓을 반환합니다.
  `get`은 값을 옵션에 복사하며 `erase`는 키를 지웠는지 알려 줍니다.
  슬라이스 키는 바이트를 빌리므로 제거할 때까지 보관하고 바꾸지 마세요.
  수명이 짧은 키는 `slice.clone`으로 복사하세요.
  모델과 가정은 [탐색·확장·삭제 증명](pcc.md)을 참고하세요.

컬렉션의 관리 필드는 읽기 전용으로 다루세요. 아레나를 초기화하거나 해제하면
컬렉션과 빌린 저장 공간이 모두 무효가 됩니다. 범용 맵과 힙 정렬은 검증된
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
