# Jihoop Script

Jihoop Script는 자동화와 데이터 처리를 위한 동적 타입 언어입니다. `.jhps` 파일을
첫 줄부터 실행하며 `.jhp` 파일의 공개 함수를 호출할 수 있습니다. 컴파일러와
런타임 모두 Jihoop으로 작성했습니다. 저장소 최상위 디렉터리에서 `./dev`로
빌드하면 아래 명령을 사용할 수 있습니다.

웹 안내서에서는 `jhps` 예제를 고치고 Ctrl+Enter나 Cmd+Enter로 실행해 보세요.
각 예제는 새 작업 공간에서 실행되며 인자로 `red blue red`를 받습니다.
`scores.jhps`와 `math.jhp`는 원본을 불러옵니다. 인자를 바꾸거나 표준 입력을
붙여 넣으려면 [플레이그라운드](https://jihoop-lang.github.io/jihoop/?example=script/top.jhps#playground)를
사용하세요.

## 스크립트 실행하기

[파이프라인 예제](../../examples/script/pipeline.jhps)를 `demo.jhps`로 저장하세요.
짝수 2와 4를 골라 각각 제곱한 뒤 더하면 20이 됩니다.

```jhps
let result = [1, 2, 3, 4, 5]
    |> filter(x => x % 2 == 0)
    |> map(x => x * x)
    |> sum()

println(result)  // 20
```

```sh
out/jihoop check demo.jhps
out/jihoop run demo.jhps
out/jihoop repl
```

[플레이그라운드](https://jihoop-lang.github.io/jihoop/?example=script/pipeline.jhps#playground)에서도
같은 예제를 실행해 볼 수 있습니다. 리눅스의 대화형 환경인 REPL은 앞서 정의한
변수와 함수를 기억합니다. `let n = 6`을 입력하고 다음 줄에 `n * 7`을 입력하면
`42`가 나옵니다. 블록은 여러 줄에 걸쳐 입력할 수 있습니다. `:quit`이나
Ctrl+D로 종료합니다. 같은 세션에서 스크립트 모듈을 가져와 함수를
호출해 보세요.

```text
>>> import "@std/statistics.jhps" { mean }
>>> mean([1, 2, 3, 4])
2.5
```

REPL은 작업 디렉터리를 기준으로 상대 경로를 해석하고 한 번 불러온 모듈을
세션이 끝날 때까지 유지합니다. 변경된 파일을 다시 읽으려면 REPL을 새로
시작하세요. 네이티브 `.jhp` 함수를 가져오는 모듈은 `run`이나 `build`로 사용하세요.

짧은 코드는 `-c`로 실행하세요. `-`는 표준 입력 전체를 프로그램으로
읽습니다. `.jhps` 파일은 `run`을 생략해도 됩니다. 세 명령은 차례로 `45`,
`42`, 두 단어의 빈도를 출력합니다.

```sh
out/jihoop -c 'println(sum(range(10)))'
printf 'println(6 * 7)\n' | out/jihoop -
out/jihoop examples/script/count.jhps red blue red
```

직접 실행할 때는 프로그램 뒤의 옵션도 모두 `args`에 들어갑니다. 인자 앞의
`--`는 생략할 수 있습니다. `run`을 명시하면 인자 앞에 `--`를 쓰세요.
리눅스에서 `jihoop`이 PATH에 있다면 실행 권한을 준 파일 첫 줄에
`#!/usr/bin/env jihoop`을 쓸 수 있습니다.

`check`, `run`, `build`는 모두 `-c CODE`와 `-`를 지원합니다. 두 모드에서
가져올 모듈의 경로는 작업 디렉터리를 기준으로 합니다. `-c`로 실행하면
스크립트에서 표준 입력을 읽을 수 있습니다. 오류 위치에는 `<command>`나
`<stdin>`이 표시됩니다.

## 이름과 제어 흐름

한 번만 값을 지정할 이름은 `let`으로, 다시 대입할 변수는 `var`로 선언합니다.
리스트, 딕셔너리, 집합은 여러 변수가 공유할 수 있고 `let`으로 선언해도 내용을
바꿀 수 있습니다. [단어 세기 예제](../../examples/script/count.jhps)는 단어가
처음 등장한 순서로 횟수를 출력합니다.

```jhps
let counts = {}
for word in args {
    counts[word] = counts.get(word, 0) + 1
}
for word in counts {
    println("{word} {counts[word]}")
}
```

`out/jihoop run examples/script/count.jhps -- red blue red`를 실행하면 첫 줄에
`red 2`, 다음 줄에 `blue 1`이 나옵니다. `args`는 `--` 뒤에 전달한 문자열
목록입니다. 단독 실행 파일에서는 프로그램 이름 뒤에 전달한 인자들입니다.

변수와 함수 이름을 한글로 지을 수 있습니다. 아래 장바구니에서 물건의
개수를 바꿔 가며 합계를 계산해 보세요.

```jhps
fn 금액(단가, 수량 = 1) { 단가 * 수량 }
let 장바구니 = [[1200, 3], [800, 2]]
let 합계 = sum(금액(가격, 개수) for 가격, 개수 in 장바구니)
println("합계 {합계:,}원")
```

이름의 첫 글자는 `_` 또는 유니코드 18의 `XID_Start` 문자입니다. 다음
글자부터는 숫자를 포함해 `XID_Continue` 문자를 쓸 수 있습니다. 기본적으로
무시되는 문자(`Default_Ignorable_Code_Point`)는 제외합니다. 대소문자를
구분하며 유니코드 정규화를 하지 않아 코드 포인트가 다르면 다른 이름입니다.
네이티브 `.jhp` 파일의 이름 규칙은 기존의 ASCII 범위를 유지합니다.

`let name, price = row`로 여러 값을 한 번에 꺼내거나
`for i, word in enumerate(args) { println(i, word) }`로 번호와 단어를 함께
읽을 수 있습니다. `var [label, [x, y], _] = point`처럼 대괄호로 패턴을
중첩해도 됩니다. 패턴 안에서 `_`는 해당 값을 버립니다. 딕셔너리는 키를
순서대로 내놓습니다.

기본적으로 각 단계의 값 개수는 패턴과 일치해야 합니다. 단계마다 한 곳에서
나머지 값을 모을 수 있습니다. `let first, ...middle, last = range(5)`에서
`middle`은 새 리스트 `[1, 2, 3]`입니다. 남은 값이 없으면 빈 리스트가 됩니다.
`..._`로 리스트를 만들지 않고 건너뛸 수도 있습니다. 반복문과 컴프리헨션에도
같은 패턴을 쓸 수 있습니다.
생성기나 파일의 줄을 `let 첫째, ..._, 마지막 = 자료`처럼 나누면 끝까지 읽되
필요한 두 항목만 보관합니다. 나머지를 받을 이름이 없으면 필요한 개수보다
한 항목 더 읽은 순간 오류가 납니다.

여러 이름을 선언할 때는 `var a, b = 0, 1`처럼 값을 쉼표로 구분해도 됩니다.
`a, b = b, a + b`처럼 기존 `var` 변수에 다시 대입할 수 있습니다. 이때 왼쪽에는
변수 이름과 `_`, 나머지 값을 받는 이름 하나를 쓸 수 있습니다. 오른쪽을 왼쪽부터
계산하고 값 개수와 타입을 모두 확인한 다음에 대입합니다. 그래서 `a, b = b, a`로
두 값을 교환할 수 있습니다.

- 줄바꿈, 세미콜론 또는 닫는 중괄호로 문장을 끝냅니다. 주석은 `//` 또는
  중첩 가능한 `/* … */`로 씁니다.
- `if`와 `while`의 조건은 불리언입니다. `if` 식은 선택한 분기만 계산합니다.
  실행할 분기가 없으면 결과는 `null`입니다. `while`과 `for` 안에서는
  `break`와 `continue`를 쓸 수 있습니다.
- `range(stop)`은 0부터 시작합니다. `range(start, stop, step)`은 끝값을
  포함하지 않습니다. 간격의 기본값은 1이며 음수도 가능합니다. 범위 자체가
  차지하는 공간은 원소 수와 무관합니다. 시작값, 끝값, 간격, 원소 개수가
  각각 부호 있는 64비트 정수 범위에 들면 두 끝값의 차이가 더 커도 됩니다.
- [Jihoop의 연산자 우선순위](language.md#스칼라와-연산자)를 따릅니다.
  `&&`와 `||`는 왼쪽 값으로 결과가 정해지면 오른쪽을 계산하지 않습니다.
  `==`는 리스트와 딕셔너리의 내용을 비교합니다.
- `=`로 대입하고 `+=`, `-=`, `*=`, `/=`, `%=`, `**=`, `&=`, `|=`, `^=`,
  `<<=`, `>>=`로 변수나 원소를 갱신합니다. `xs[index()] **= 2`에서
  `index()`는 한 번만 호출됩니다. 복합 대입은 해당 이항 연산의 결과를
  저장합니다. 예를 들어 `d |= extra`는 새 딕셔너리를 `d`에 대입하며,
  다른 변수가 가리키는 기존 딕셔너리는 그대로 남습니다.

## 함수와 파이프라인

함수는 마지막 식의 값이나 `return`에 넘긴 값을 반환합니다. 마지막 식 뒤에
세미콜론을 붙이면 그 값을 버립니다. 이름은 사용하기 전에 선언하세요.
이름이 있는 함수는 자기 자신을 호출할 수 있습니다. 블록마다 이름의 유효
범위가 따로 있습니다.

```jhps
fn counter(start: int) -> fn {
    var total = start
    fn add(n: int) -> int {
        total += n
        total
    }
    add
}

let next = counter(10)
println(next(2), next(3))  // 12 15
```

`next`를 호출할 때마다 같은 `total`을 갱신합니다. 함수는 `x => x * x`,
`(x, y) => x + y`, `fn(x) { x * x }`로도 쓸 수 있습니다.
`items |> map(f)`와 `items.map(f)`는 모두 `map(items, f)`를 호출합니다.
다음 줄에서 `|>`로 이어 쓸 수 있고 입력은 한 번만 계산합니다.

뒤쪽 매개변수에는 기본값을 지정할 수 있습니다.
`fn copy(x, n: int = 2) { [x] * n }`에서 `copy(7)`은 `[7, 7]`을 반환합니다.
인자를 생략하면 호출 시점에 기본값을 계산합니다. 앞선 매개변수를 참조할 수
있고 `[]`는 매번 새 리스트를 만듭니다. `null`을 전달하면 그 값을 사용합니다.

마지막에 `...rest`를 쓰면 남은 위치 인자를 새 리스트로 받습니다. 예를 들어
`fn total(...xs) { sum(xs) }`는 인자를 원하는 만큼 받습니다. 호출이나 리스트
안에서는 `...`로 순회할 수 있는 값을 펼칩니다. `total(1, ...[2, 3])`은 `6`이고
`[0, ...range(1, 4)]`는 `[0, 1, 2, 3]`입니다. 다음 식을 계산하기 전에
원소를 모두 읽습니다. 인자를 펼칠 때는 이름이 있는 인자보다 앞에 쓰며, 최종
인자 목록은 실행 중에 검사합니다.

위치 인자를 먼저 쓰면 그 뒤에는 `이름=값`을 순서에 상관없이 쓸 수 있습니다.
예를 들어 `sorted([2, 1, 4], reverse=true)`는 기본 정렬 키를 사용해
`[4, 2, 1]`을 반환합니다. 인자는 적은 순서대로 계산한 다음 생략된 기본값을
선언 순서대로 계산합니다. 없는 이름, 중복 인자, 필수 인자 누락은 오류입니다.
직접 호출은 컴파일할 때, 변수에 담은 함수는 실행할 때 검사합니다. 네이티브
`.jhp` 함수와 `println` 같은 가변 인자 내장 함수에는 위치 인자만 전달합니다.

타입 표기는 선택 사항입니다. 타입을 적으면 초기화, 재대입, 함수 호출과 반환
시점에 값을 검사합니다. `any`, `null`, `bool`, `int`(`i64`), `float`, `str`(`string`),
`bytes`, `list`, `dict`, `set`, `range`, `lines`, `generator`, `fn`을 지원합니다. `type(value)`로 값의 타입 이름을
확인할 수 있습니다.

정수는 부호 있는 64비트 값입니다. 덧셈·뺄셈·곱셈에서 범위를 넘으면 하위
64비트를 취합니다. 나눗셈은 0을 향해 버립니다. 0으로 나누거나 최솟값을
`-1`로 나누면 오류가 납니다. 임의 정밀도 정수는 지원하지 않습니다.

`int(text, base=10)`은 문자열이나 바이트열을 정수로 변환합니다. 2진수부터
36진수까지 ASCII 숫자와 영문 대소문자를 쓸 수 있습니다. 예를 들어
`int("AC00", 16)`은 `44032`입니다. 진법을 0으로 지정하면 `0b`, `0o`, `0x`
접두사를 인식하며 0이 아닌 십진수의 앞자리 0은 허용하지 않습니다.
진법과 일치하는 접두사, 양쪽의 ASCII 공백, 부호, 숫자 사이나 접두사 바로
뒤의 밑줄을 허용합니다.

거듭제곱은 `base ** exponent` 또는 `pow(base, exponent)`로 쓰며 지수는 정수입니다.
오른쪽부터 계산하므로 `2 ** 3 ** 2`는 `512`이고, `-2 ** 2`는 `-4`입니다.
밑이 정수이고 지수가 0 이상이면 곱셈과 같이 하위 64비트를 취합니다. 밑이
실수이거나 지수가 음수이면 실수가 됩니다. `0 ** 0`은 `1`이고 0을 음수로
거듭제곱하면 0으로 나누기 오류가 납니다.

`2.5`, `.5`, `6.02e23`처럼 소수점이나 지수를 적으면 유한한 64비트 부동소수점
값인 `float`가 됩니다. 산술 연산에서 한쪽이 `float`이면 정수도 `float`로
변환합니다. 따라서 `5 / 2`는 `2`, `5.0 / 2`는 `2.5`입니다. 나머지의 부호는
나누어지는 수를 따릅니다. `float("1.25e2")`는 `125.0`이고 `int(-3.9)`는
`-3`입니다. 비교 연산은 정수의 모든 자릿수를 유지합니다.

각 결과는 가장 가까운 binary64 값으로 반올림합니다. 거리가 같으면 유효숫자의
마지막 비트가 0인 쪽을 택합니다. 예를 들어 `0.1 + 0.2`의 출력은
`0.30000000000000004`입니다. 오버플로와 0으로 나누기는 오류입니다.
[산술 연산](../../lib/std/script/float.jhp)과
[십진수 변환](../../lib/std/script/decimal.jhp)은 세 환경에서 같은 정수 연산으로
구현했습니다.

## 문자열과 자료 구조

큰따옴표 안의 중괄호에는 식을 넣을 수 있습니다. 중괄호 자체는 `{{`와 `}}`로
씁니다. 작은따옴표 안에서는 이스케이프만 처리합니다. 백틱으로 감싸면 줄바꿈과
역슬래시까지 그대로 보존합니다.

`"{value:spec}"`으로 서식을 지정합니다. 서식을 실행 중에 정할 때는
`format(value, spec)`을 사용하세요. `"{0.025:+8.1%}"`는 `"   +2.5%"`를,
`format(42, "#06x")`는 `"0x002a"`를 반환합니다.

| 지정 순서 | 선택 사항 |
| --- | --- |
| 채움과 정렬 | 채울 문자 하나를 선택한 뒤 `<`(왼쪽), `>`(오른쪽), `^`(가운데), `=`(부호와 진법 접두사 뒤에 채우기) 중 하나를 씁니다. |
| 부호와 접두사 | `+`, `-`, 공백 중 하나로 부호를 표시합니다. 뒤에 `#`을 쓰면 진법 접두사나 소수 자릿수가 0일 때 소수점을 표시합니다. |
| 너비 | 맨 앞에 0을 쓰면 빈칸을 0으로 채웁니다. 최소 너비는 1,000,000까지 지정할 수 있습니다. `"{7:04d}"`는 `"0007"`입니다. |
| 자릿수 구분 | `,`나 `_`로 십진수 세 자리마다 구분합니다. 다른 진법에서는 `_`로 네 자리마다 구분합니다. |
| 정밀도 | 점 뒤에 0~350을 씁니다. `s`는 최대 글자 수, `f`, `e`, `E`, `%`는 소수점 아래 자릿수(기본 6)를 정합니다. |
| 표시 형식 | 문자열은 `s`, 정수는 `d`, `x`, `X`, `o`, `b`, 고정소수점은 `f`, 지수 표기는 `e` 또는 `E`, 백분율은 `%`를 씁니다. |

너비와 문자열 정밀도는 유니코드 스칼라 수로 셉니다. 숫자는 저장된 값에서
가장 가까운 값으로 반올림하고 정확히 중간이면 짝수 쪽을 택합니다.
표시 형식과 정밀도를 모두 생략하면 평소 출력 형식을 사용합니다.

```jhps
let names = ["지후", "Alice", "Bob"]
let user = {"name": names[0], "last": names[-1]}
println("Hello, {user.name}! {len(user.name)}")  // Hello, 지후! 2
println(names |> map(s => s[0]) |> join(" / "))  // 지 / A / B
```

UTF-8 문자열의 길이와 인덱스는 유니코드 스칼라 값을 기준으로 합니다.
인덱스는 0부터 시작하고 음수는 끝에서부터 셉니다. 없는 키나 범위를 벗어난
인덱스에 접근하면 오류가 납니다. 딕셔너리의 키에는 문자열, 바이트열, 숫자, 불리언,
`null`을 쓸 수 있습니다. `1`과 `1.0`처럼 같은 수는 같은 키로 취급합니다.
`user.name`은 `user["name"]`을 읽습니다.

`item in xs`는 리스트나 범위의 원소, 딕셔너리 키, 부분 문자열이 있는지
확인합니다. `"ab" * 3`이나 `[0] * 5`로 문자열과 리스트를 반복할 수 있습니다.
리스트를 반복하거나 잘라 내면 내부에 있는 객체는 원본과 공유합니다.

`xs[start:stop:step]`으로 리스트, 문자열, 범위의 일부를 가져옵니다. 끝값은
제외합니다. 경계를 벗어난 위치는 조정하고, 생략한 위치는 진행 방향에 맞춰
양 끝으로 정합니다. 간격의 기본값은 1이며 0은 오류입니다. `xs[:3]`은
앞에서 최대 세 개, `xs[1::2]`는 인덱스 1부터 두 칸씩 가져옵니다.
`"지후"[::-1]`은 `"후지"`입니다. 범위를 잘라 내면 새 범위도 일정한 크기의
메모리만 사용합니다.

| 작업 | 함수 |
| --- | --- |
| 조회와 변환 | `len(x)`, `type(x)`, `str(x)`, `int(x)`, `get(x, key, fallback)`, `contains(x, item)`. `fallback`의 기본값은 `null`입니다. |
| 리스트 변경 | `push(list, item)`은 끝에 추가합니다. `pop(list)`는 마지막 원소를, `pop(list, i)`는 `i`번째 원소를 꺼내 반환합니다. |
| 딕셔너리 변경 | `pop(d, key)`는 항목을 지우고 값을 반환합니다. 키가 없을 때 반환할 값을 셋째 인자로 줄 수 있습니다. `left \| right`는 두 딕셔너리를 새 딕셔너리로 합칩니다. 중복된 키는 오른쪽 값을 사용합니다. |
| 비우기 | `clear(xs)`는 리스트, 집합, 딕셔너리의 모든 항목을 지웁니다. |
| 딕셔너리 조회 | `keys(d)`, `values(d)`, `items(d)`는 삽입 순서를 따릅니다. `items`는 `[키, 값]` 쌍을 담습니다. |
| 생성 | `list(xs)`, `dict(pairs)`, `dict(d)`에서 인자를 생략하면 빈 자료 구조를 만듭니다. |
| 변환 | `map(xs, f)`, `filter(xs, f)`, `enumerate(xs, start = 0)`, `zip(xs, ys, …)`은 리스트를 반환합니다. `zip`은 가장 짧은 입력에 맞춥니다. |
| 집계 | `sum(xs, start = 0)`, `reduce(xs, initial, f)`, `any(xs, test)`, `all(xs, test)`. 불리언을 순회할 때는 검사 함수를 생략할 수 있습니다. |
| 정렬 | `sorted(xs, key, reverse)`, `min(xs, key)`, `max(xs, key)`에서 키 함수를 생략하면 값 자체를 비교합니다. |
| 검색 | `find(xs, item, start = 0)`은 `start`부터 찾은 첫 위치 또는 −1을 반환합니다. 음수는 끝에서부터 셉니다. `count(xs, item)`은 리스트의 일치 횟수나 문자열에서 겹치지 않는 일치 횟수를 반환합니다. |
| 문자열 처리 | `trim(s)`, `split(s, separator)`, `join(parts, separator)`, `replace(s, old, new)`, `starts_with(s, prefix)`, `ends_with(s, suffix)` |
| 문자 | `ord(ch)`와 `chr(code)`로 문자와 유니코드 스칼라 값을 변환합니다. `lower(s)`, `upper(s)`, `casefold(s)`는 유니코드 18을 따릅니다. |
| 수 계산 | `abs(x)`, `sqrt(x)`, `floor(x)`, `ceil(x)`. 제곱근은 실수, 내림과 올림은 정수를 반환합니다. |
| 반올림 | `round(x)`는 가장 가까운 정수를 반환하며 중간값은 짝수로 반올림합니다. `round(x, digits)`는 입력의 타입을 유지합니다. `round(145, -1)`은 `140`, `round(2.675, 2)`는 `2.67`입니다. |
| 나눗셈 | `floor_div(-7, 3)`은 아래로 내림해 −3을 반환합니다. |

대소문자는 언어별 예외 없이 유니코드 기본 규칙에 따라 변환합니다.
`"ΟΣ".lower()`의 결과는 끝 글자에 어말 시그마를 쓴 `"ος"`입니다. 대소문자를
구분하지 않고 비교하려면 `casefold()`를 쓰세요. `"Straße".casefold()`와
`"STRASSE".casefold()`는 모두 `"strasse"`가 됩니다. 이 함수들은 악센트 같은
결합 문자를 정규화하지 않습니다.

`split(text)`는 연속된 유니코드 공백을 하나의 구분자로 처리합니다. 구분자를
지정하면 빈 항목도 유지합니다. [단어 빈도 순위 예제](../../examples/script/top.jhps)는
표준 입력에 `casefold()`를 적용하고 `sorted(pairs, key=p => p[1], reverse=true)`로 빈도가 높은 단어부터
나열합니다. 정렬은 새 리스트를 만들고 원소마다 키를 한 번만 계산합니다.
키가 같은 원소의 순서는 유지하며 기본값은 오름차순입니다.

```sh
printf 'Blue 봄 BLUE\n봄 봄 여름\n' | out/jihoop run examples/script/top.jhps -- 2
```

## 생성기

`yield`가 들어간 함수를 호출하면 한 번만 순회할 수 있는 생성기가 생깁니다.
호출할 때 인자를 검사하고 기본값을 계산합니다. 첫 항목을 요청하면 본문 실행을
시작하고, `yield`를 만날 때마다 값을 하나 건넨 뒤 다음 요청까지 멈춥니다.

```jhps
fn countdown(n: int) -> generator {
    var i = n
    while i > 0 {
        yield i
        i -= 1
    }
    yield null
}

let stream = countdown(3)
println(next(stream), next(stream))  // 3 2
println(list(stream))                // [1, null]
println(next(stream, "done"))        // done
```

- `iter(xs)`는 순회 가능한 값에서 생성기를 만듭니다. 이미 생성기라면 그대로
  반환합니다. 값이 더 없을 때 `next(g)`는 오류를 내고 `next(g, fallback)`은
  지정한 기본값을 반환합니다. `yield null`도 항목 하나를 건넵니다.
- `for`, 컴프리헨션, `sum`이나 `any` 같은 함수로 생성기를 순회할 수 있습니다.
  호출한 쪽에서 `break`로 빠져나와도 나중에 이어서 읽을 수 있습니다.
  `list(g)`는 남은 항목을 모두 모으므로 무한 생성기에는 쓰지 마세요.
- 값 없는 `return`, 함수 끝, 처리하지 않은 오류를 만나면 생성기가 끝납니다.
  호출한 쪽에 항목을 건넬 때는 `yield`를 씁니다. 일찍 끝내려면 `close(g)`를
  호출하세요. 멈춰 있던 `for line in lines(path)` 반복문이 연 파일도 닫습니다.
  끝난 생성기를 다시 닫아도 됩니다. 실행 중인 생성기는 자기 자신에 대해
  `next`나 `close`를 호출할 수 없습니다.
- `yield from xs`는 `xs`의 항목을 하나씩 전달한 후 다음 문장으로 넘어갑니다.
  `fn both(a, b) { yield from a; yield from b }`로 두 입력을 이어 보세요.
  `a`가 생성기라면 `a`를 읽던 도중 바깥 생성기를 닫을 때 `a`도 함께 닫힙니다.
  일반 `for x in a { yield x }` 반복문은 `a`를 열어 둡니다.

`(x * x for x in xs if x > 0)`처럼 생성기 표현식을 쓸 수도 있습니다. 첫 번째
순회 대상은 즉시 계산하고 조건, 중첩 반복, 항목 계산은 값이 필요할 때 진행합니다.
함수에 인자를 하나만 줄 때는 `sum(x * x for x in range(1000))`처럼 괄호를 한 겹
생략할 수 있습니다. 다른 인자도 있다면 `sum((x * x for x in xs), start=10)`처럼
생성기 표현식을 괄호로 감싸세요.

## 스트림 처리

[itertools 모듈](../../lib/std/itertools.jhps)의 함수는 생성기를 반환합니다.
아래 예제에서는 계속 수를 세는 생성기에서 짝수 다섯 개만 꺼낸 다음 두 개씩
묶어서 합계를 출력합니다.

```jhps
import "@std/itertools.jhps" as it
let readings = it.count(1) |> it.filter(x => x % 2 == 0) |> it.islice(5)
for batch in it.batched(readings, 2) { println(batch, sum(batch)) }
```

- `it.count(start=0, step=1)`은 값을 하나 보낼 때마다 일반 산술 규칙에 따라
  간격을 더합니다. `it.repeat(value, times)`는 같은 값을 반복합니다.
  `times`를 생략하면 무한히 반복합니다. `it.chain(a, b, …)`은 여러 입력을 잇습니다.
- `it.islice(xs, stop)`은 최대 `stop`개를 읽습니다. `it.islice(xs, start, stop, step=1)`은
  앞의 `start`개를 건너뛰고 `step` 간격으로 고릅니다. 시작과 끝은 음수가 될 수
  없고 끝 위치는 포함하지 않습니다. 끝을 `null`로 주면 마지막까지 읽습니다.
  간격은 양수여야 합니다.
- `it.map(xs, transform)`, `it.filter(xs, keep)`, `it.enumerate(xs, start=0)`,
  `it.zip(a, b, …)`은 요청이 들어올 때마다 다음 항목을 계산합니다.
  `it.zip`은 왼쪽 입력부터 차례로 읽고 가장 짧은 입력이 끝나면 멈춥니다.
- `it.takewhile(xs, test)`는 처음으로 조건이 거짓이 되는 항목까지 읽고 그 앞의
  항목들만 전달합니다. `it.dropwhile(xs, test)`는 그 앞부분을 건너뛰고 나머지
  항목을 전달합니다.
- `it.pairwise(xs)`는 이웃한 두 항목을 짝짓습니다. `it.batched(xs, n)`은 `n`개씩
  리스트로 묶습니다. `strict=true`이면 마지막 묶음이 짧을 때 오류를 냅니다.
- `it.accumulate(xs)`는 누적 합계를 전달합니다. `combine`으로 연산을 바꾸거나
  `initial`을 지정해 항목을 읽기 전에 초깃값을 먼저 받을 수 있습니다.

## 집합

`{3, 1, 3}`과 `set([1, 3])`은 원소가 같은 집합입니다. 빈 집합은 `set()`으로,
빈 딕셔너리는 `{}`로 만듭니다. 딕셔너리 키로 쓸 수 있는 값은 모두 집합의
원소가 될 수 있습니다. 처음 넣은 순서대로 순회하며 같은 집합인지 비교할
때는 순서를 무시합니다. `{x % 3 for x in range(10)}`은 `{0, 1, 2}`입니다.

`x in a`로 원소인지 확인합니다. 합집합은 `a | b`, 교집합은 `a & b`, 차집합은
`a - b`, 대칭차집합은 `a ^ b`로 구합니다. 부분집합은 `a <= b`, 진부분집합은
`a < b`로 검사합니다. `a.add(x)`는 원소를 추가하고 `a.discard(x)`는 해당 원소가
있으면 지웁니다. `a.pop()`은 마지막에 넣은 원소를 꺼내 반환합니다. 인덱싱하거나
JSON으로 변환하려면 먼저 `list(a)`를 쓰세요.

## 바이너리 데이터

`bytes`는 0부터 255까지의 정수를 담는 불변 바이트열입니다. `b"\x00\xff"`와
`b'abc'` 모두 이스케이프를 지원하며 중괄호는 그대로 읽습니다.
`bytes(text)`는 문자열을 UTF-8로 인코딩하고 `decode(data)`는 UTF-8을
검사해 문자열로 변환합니다. `bytes()`는 빈 바이트열, `bytes(n)`은 0으로
채운 n바이트, `bytes([65, 66])`는 `b"AB"`입니다.

```jhps
let header = b"JH\0" + to_bytes(513, 2, "little")
println(to_hex(header))                          // 4a48000102
println(int_from_bytes(header[3:], "little"))   // 513
println(bytes("지후").decode())                   // 지후
```

`from_hex("00 FF")`는 두 자리씩 16진수를 읽습니다. 바이트 사이의 공백은
생략할 수 있습니다. `to_bytes(n, width, order, signed)`는 정수를 1~8바이트에
담고 `int_from_bytes(data, order, signed)`는 최대 8바이트를 정수로 읽습니다.
기본값은 빅 엔디언(`"big"`)과 부호 없는 수(`false`)입니다. 하위 바이트부터
쓰려면 `"little"`을, 2의 보수로 부호를 표현하려면 `true`를 지정하세요.
값이 정한 바이트 폭이나 스크립트 정수 범위를 넘으면 오류가 납니다.

인덱싱, 순회, 슬라이스, 이어 붙이기, 반복은 바이트 단위로 동작합니다.
`in`, `find`, `count`는 한 바이트를 나타내는 정수나 바이트열을 찾습니다.
`split`, `join`, `replace`, `starts_with`, `ends_with`에는 구분자나 찾을 값도
바이트열로 전달합니다. JSON에 담으려면 `to_hex`나 `decode`로 먼저 변환하세요.

## 리스트와 딕셔너리 컴프리헨션

[도시별 평균 예제](../../examples/script/averages.jhps)는 누락된 측정값을
건너뜁니다. 측정값이 하나도 없는 도시의 평균은 `null`로 둡니다.

```jhps
let samples = {"서울": [18.5, null, 21], "부산": [20, 23.5], "제주": []}

fn average(values) {
    let valid = [x for x in values if x != null]
    if len(valid) == 0 { return null }
    sum(valid, 0.0) / len(valid)
}

let means = {city: average(xs) for city, xs in samples.items()}
println(json_stringify(means))
```

출력은 `{"서울":19.75,"부산":21.75,"제주":null}`입니다. 컴프리헨션에서는
`for`와 `if`를 왼쪽부터 실행하고 조건에 맞는 행에서만 결과 식을 계산합니다.
반복마다 이름이 새로 만들어집니다. `[x for row in rows for x in row]`로
중첩된 리스트를 한 단계 펼칠 수 있습니다.
[플레이그라운드에서 도시별 평균을 계산해 보세요.](https://jihoop-lang.github.io/jihoop/?example=script/averages.jhps#playground)

## 오류 처리

`try { int(text) } catch err { 0 }`은 정수 변환에 성공하면 그 값을, 실패하면
0을 반환합니다. 호출한 함수에서 발생한 오류도 처리할 수 있습니다.
`throw "필드가 없습니다"`로 직접 오류를 발생시킬 수도 있습니다.
`err` 딕셔너리에는 `message`, `file`, `line`, 바이트 단위 `column`이 들어갑니다.
`trace`는 최근 호출 위치부터 최대 8개를 담습니다.

오류가 나기 전까지 수행한 변경은 유지됩니다. 문법 오류는 컴파일을 중단하며
`exit`는 `try` 안에서도 프로그램을 종료합니다.
[JSON Lines 예제](../../examples/script/jsonl.jhps)는 파일이나 표준 입력을
한 줄씩 읽습니다. 잘못된 줄은 건너뛰고
`eprintln`으로 진단을 표준 오류에 보냅니다. 표준 출력에는 최종 결과만 남습니다.

```sh
printf '%s\n' '{"quantity":12}' 'bad' '{"quantity":30}' | out/jihoop run examples/script/jsonl.jhps
```

## 파일과 JSON, 프로세스

`print`와 `println`은 인자를 공백으로 구분해 출력합니다. `input(prompt)`는
한 줄을 읽고 입력이 끝나면 `null`을 반환합니다. 안내 문구는 생략할 수 있습니다.
`eprint`와 `eprintln`은 표준 오류로 출력합니다.
`assert(condition, message)`는 조건이 거짓일 때 오류를 냅니다. 메시지는
생략할 수 있습니다. `exit(status)`는 0부터 255까지의 종료 코드를 받습니다.

```jhps
let orders = json_parse(`[{"price": 12}, {"price": 30}]`)
let total = orders |> map(order => order.price) |> sum()
println(json_stringify({"total": total}))  // {"total":42}
```

- `read_text(path)`와 `write_text(path, text)`는 UTF-8을 사용합니다. 상대 경로는
  작업 디렉터리를 기준으로 합니다. 쓸 내용을 모두 기록한 뒤에 기존 일반 파일을
  교체합니다.
- `write_text`는 문자열을, `write_bytes`는 바이트열을 내보내는 생성기도 받습니다.
  각 조각 사이에 구분자를 추가하지 않습니다. 생성기에서 오류가 나거나 잘못된
  타입의 값을 내보내면 원래 파일을 유지합니다. 빈 생성기는 빈 파일을 씁니다.
- `for line in lines(path) { println(line) }`은 UTF-8 파일을 한 줄씩 읽습니다.
  반복할 때마다 파일을 새로 열고, 끝까지 읽거나 `break`, `return`, 오류로
  중단하면 닫습니다. `lines()`는 표준 입력의 현재 위치부터 읽습니다. 기본적으로
  LF와 CRLF를 제거합니다. 줄바꿈을 보존하려면 `lines(path, keepends=true)`나
  `lines(null, keepends=true)`를 쓰세요.
- `lines`는 반복문, 컴프리헨션, 여러 이름에 나눠 담기, 인자 펼치기, `any`,
  `min`, `reduce` 등에 바로 쓸 수 있습니다. 인덱싱, `len`, `zip`에 쓰려면
  `list(lines(path))`로 모든 줄을 리스트에 담으세요.
- `read_bytes(path)`와 `write_bytes(path, data)`는 바이트를 그대로 읽고 씁니다.
  `read_stdin()`은 남은 표준 입력을 바이트열로 읽고 `write_stdout(data)`는
  바이트열을 그대로 출력합니다. `print(data)`는 이스케이프가 든 리터럴을 출력합니다.
- `exists(path)`, `is_file(path)`, `is_dir(path)`, `is_link(path)`로 경로를
  검사합니다. `is_link`만 심볼릭 링크 자체를 검사합니다. `file_size(path)`는
  일반 파일의 바이트 수를 반환합니다. 리눅스의 `cwd()`는 현재 디렉터리를,
  `listdir(path)`는 숨김 파일을 포함한 항목의 이름을 반환합니다. 경로를
  생략하면 현재 디렉터리를 사용합니다. 항상 같은 순서로 읽으려면
  `sorted(listdir(path))`를 쓰세요. `mkdir(path)`는 디렉터리 하나를 만듭니다.
- 리눅스에서 `tempdir(parent)`는 지정한 위치에 소유자 전용 임시 디렉터리를
  만들고 경로를 반환합니다. 기본 위치는 현재 디렉터리입니다. 사용 후에는
  `unlink(path)`로 파일이나 심볼릭 링크를 지우고 `rmdir(path)`로 빈 디렉터리를
  지우세요. 자동으로 삭제되지는 않습니다.
- JSON에서는 문자열, 숫자, 불리언, `null`, 리스트와 문자열 키를 가진 객체를
  다룹니다. 정수는 `i64` 범위에 있어야 합니다. 소수나 지수 표기는 `float`로
  읽습니다. 직렬화한 숫자를 다시 읽으면 같은 값이 됩니다.
- 리눅스에서는 `time_ns()`로 유닉스 기준 시각부터 지난 시간을 나노초 단위의
  정수로 구합니다. 경과 시간을 재려면 `monotonic_ns()`의 차이를 구하세요.
  `sleep_ms(ms)`로 0에서 2,147,483,647밀리초까지 기다릴 수 있습니다.
- 리눅스에서 `env(name, fallback)`은 환경 변수를 읽습니다. 기본값은 `null`입니다.
  `env()`는 전체 환경 변수를 복사한 딕셔너리를 반환합니다. 복사본을 수정해
  하위 프로세스에 전달할 수 있습니다.
  `run(["program", "arg"])`은 프로그램에 인자 목록을 직접 전달합니다. 결과는
  `status`, `stdout`, `stderr`가 든 딕셔너리입니다. 기본적으로 두 출력을 UTF-8로
  읽습니다. 두 번째 인자로 `{"binary": true}`를 전달하면 바이트열로 받습니다.
  같은 옵션 딕셔너리의 `input`은 표준 입력에 전달할 문자열이나 바이트열,
  `cwd`는 하위 프로세스의 작업 디렉터리, `env`는 `PATH`를 포함한 전체 환경을
  지정합니다. 생략한 옵션은 부모의 설정을 따릅니다.
  `run(["cat"], {"input": "hello"}).stdout`은 `"hello"`를 반환합니다.
  옵션에 `"timeout_ms": 5000`을 넣으면 5초까지만 기다립니다. 기본으로는
  제한이 없습니다. 제한 시간은 1에서 2,147,483,647밀리초까지입니다.
  시간이 지나면 `run`이 직접 실행한 자식 프로세스를 종료하고 종료를 확인한
  뒤 `catch`로 처리할 수 있는 오류를 냅니다. 자식이 따로 실행한 프로세스는
  계속 실행될 수 있습니다.
- `http_get(url)`은 리눅스의 `PATH`에서 `curl`을 찾아 HTTP 또는 HTTPS로 텍스트를
  가져옵니다. 다른 기능에는 curl이 필요하지 않습니다. JSON 응답은
  `http_get(url) |> json_parse()`로 읽을 수 있습니다.
- WASI는 미리 열어 둔 디렉터리를 사용합니다. `cwd()`는 `"."`을 반환하고
  `env(name, fallback)`은 기본값, `env()`는 빈 딕셔너리를 반환합니다.
  하위 프로세스와 디렉터리 관리 기능은 지원하지
  않습니다. 리눅스에서는 사용자의 권한으로
  스크립트를 실행하므로 신뢰하는 코드만 실행하세요.

`./dev test --script`로 Python 없이 테스트 자동화를 실행해 볼 수 있습니다.
[Writer 테스트](../../tests/monad.jhps)는 Jihoop 소스를 생성하고 컴파일러를
호출해 올바른 증명이 통과하는지, 틀린 증명에 예상한 진단이 나오는지 확인합니다.

## 명령줄 인자

[argparse 모듈](../../lib/std/argparse.jhps)로 프로그램이 받는 인자를 정의합니다.
테스트할 때는 `parse`에 문자열 리스트를 직접 넘길 수 있습니다.

```jhps
import "@std/argparse.jhps" as cli
let spec = [
    cli.flag("json", "j"),
    cli.option("top", "n", convert=int, default=5, help="Max rows"),
    cli.positional("file"),
]
let opts = cli.parse(spec, ["-jn3", "orders.csv"])
println(opts.file, opts.top, opts.json)
```

결과는 `orders.csv 3 true`입니다.
[단어 세기 예제](https://jihoop-lang.github.io/jihoop/?example=script/count.jhps#playground)에서
**실행 인자와 표준 입력**을 열고 `"a b" c "a b"`를 넣어 보세요. 따옴표 안의
공백도 한 인자에 포함됩니다. Ctrl+Enter나 Cmd+Enter로 실행합니다.

실제 명령줄 인자 `args`를 읽으려면
`cli.parse_args(spec, prog="report")`를 사용하세요. `-h`나 `--help`를 받으면
도움말을 출력하고 상태 코드 0으로 종료합니다. 입력이 잘못되면 사용법과
원인을 표준 오류로 출력하고 상태 코드 2로 종료합니다. 직접 처리하려면
`cli.parse(spec, argv=args)`를 사용하세요. 도움말 요청에는 `null`을 반환하고
잘못된 입력에는 오류를 던집니다. `cli.usage`와 `cli.help_text`는 문자열을 반환합니다.

- `--top 3`, `--top=3`, `-n 3`, `-n3`은 같습니다. 파일 이름이 `-`로 시작하면
  그 앞에 `--`를 넣으세요. `--output-mode`의 값은 `opts.output_mode`로 읽습니다.
- 옵션과 위치 인자에 변환 함수 `convert`와 변환 후 허용할 값의 목록 `choices`를
  지정할 수 있습니다. 기본값은 그대로 사용합니다. 옵션에 `repeat=true`를 주면
  모든 값을 리스트로 모읍니다. 생략하면 마지막 값을 사용합니다.
- 위치 인자는 기본적으로 필수입니다. 생략을 허용하려면 `required=false`를,
  마지막 위치 인자에 나머지 값을 모으려면 `many=true`를 지정합니다.
  플래그의 기본값은 `false`입니다.

## 경로와 파일 검색

`import "@std/path.jhps" as path`로 [POSIX 경로 모듈](../../lib/std/path.jhps)을
가져옵니다. `path.join("data", "2026", "sales.csv")`는
`"data/2026/sales.csv"`를 반환합니다. `/`로 시작하는 부분이 나오면 거기서
다시 시작합니다. `path.normalize`는 심볼릭 링크를 읽지 않고 `.`, `..`과
중복된 슬래시를 정리합니다.

- `path.dirname`, `path.basename`, `path.stem`, `path.suffix`로 경로의 각
  부분을 구합니다. `path.splitext("a/b.csv")`는 `["a/b", ".csv"]`를 반환합니다.
  `path.is_absolute`는 맨 앞의 슬래시를 확인합니다. `path.absolute`와
  `path.relative(target, start=".")`는 상대 경로를 입력하면 리눅스의 현재
  작업 디렉터리를 기준으로 해석합니다.
- 리눅스의 `path.files("src")`는 숨김 파일을 포함한 일반 파일의 경로를
  반환합니다. 이름순으로 각 디렉터리의 내부까지 살핀 뒤 다음 항목으로
  넘어갑니다. 한 단계만 보려면 `recursive=false`, 일반 파일로 이어지는 링크도
  포함하려면 `file_links=true`를 사용합니다. 아래에서 만난 디렉터리 링크는
  따라가지 않습니다.
- `path.glob("**/*.jhps", root="lib")`는 `lib` 아래에서 일반 파일을 찾습니다.
  검색 패턴은 시작 디렉터리에 대한 상대 경로이고 `*`, `?`, `[a-z]`, `[!abc]`를
  지원합니다. `**`는 여러 단계의 디렉터리에 대응합니다. 숨김 항목은 해당 부분을
  점으로 시작하거나 `hidden=true`를 지정해야 찾습니다. 두 검색 함수 모두
  시작 디렉터리를 생략하면 현재 디렉터리에서 찾습니다.

## 기술 통계

`fsum(numbers, divisor = 1)`은 리스트에 있는 정수와 실수를 정확히 합산한 뒤
양의 정수로 나누고, 마지막에 한 번 반올림해 실수로 반환합니다.
예를 들어 `fsum([1e16, 1, -1e16])`은 `1.0`입니다. 기본 `sum`은 순서대로
값을 더합니다.

[통계 모듈](../../lib/std/statistics.jhps)은 숫자가 든 리스트를 처리합니다.

```jhps
import "@std/statistics.jhps" { mean, median, mode, pstdev }
let samples = [2, 4, 4, 4, 5, 5, 7, 9]
println(mean(samples), median(samples), mode(samples), pstdev(samples))  // 5.0 4.5 4 2.0
```

- 평균 `mean`과 중앙값 `median`은 값이 하나 이상 필요합니다. 정수들의
  평균도 실수로 반환합니다. 값이 홀수 개이면 중앙값은 정렬한 뒤 가운데 값입니다.
- 표본 분산 `variance`와 표본 표준편차 `stdev`는 값이 두 개 이상 필요하며
  편차 제곱의 합을 **n − 1**로 나눕니다. 모집단을 다루는 `pvariance`와
  `pstdev`는 **n**으로 나눕니다. 계산 중에 기준점과 단위를 조정하며,
  중간 실수 연산에서 반올림 오차가 생길 수 있습니다.
- `frequencies`는 순회한 값을 키로 삼아 빈도 딕셔너리를 만듭니다.
  `multimode`는 모든 최빈값을 처음 나타난 순서대로 반환합니다. `mode`는
  그중 첫 값을 반환하며 입력이 비어 있으면 오류가 납니다.

## 날짜와 시각

[datetime 모듈](../../lib/std/datetime.jhps)은 1970년 1월 1일 0시 UTC부터
지난 초를 정수로 나타냅니다. 시차는 UTC보다 빠른 시간을 분 단위로 표시합니다.
아래 회의는 한국에서 3월 1일에 시작하지만 UTC 기준으로는 2월 29일입니다.

```jhps
import "@std/datetime.jhps" as dt
let start = dt.parse_iso("2024-03-01T00:20:00+09:00")
println(dt.isoformat(start))
println(dt.isoformat(start + 90 * 60, offset=540))
```

- `timestamp(year, month, day, hour=0, minute=0, second=0, offset=0)`은 시각을
  초로 변환합니다. `from_timestamp(seconds, offset=0)`은 이 필드들과
  `weekday`를 담은 딕셔너리를 반환합니다. 현지 연도는 1부터 9999까지입니다.
- `parse_iso(text, offset=0)`은 `YYYY-MM-DD`를 읽습니다. 날짜 뒤에 `T` 또는
  공백을 두고 `HH:MM`이나 `HH:MM:SS`를 붙일 수 있습니다. 시각 뒤에 `Z`나
  `±HH:MM`을 붙이면 기본 시차보다 우선합니다. `isoformat(seconds, offset=0)`은
  초와 시차를 포함하며 UTC는 `Z`로 씁니다. 시차의 절댓값은 24시간 미만이어야
  합니다. 지역 이름으로 지정하는 시간대, 서머타임, 소수 초, 윤초는 지원하지 않습니다.
- `weekday(year, month, day)`는 월요일(0)부터 일요일(6)까지입니다.
  `is_leap_year(year)`와 `days_in_month(year, month)`는 그레고리력 규칙을
  따릅니다. `now()`는 리눅스 시스템 시계를 읽습니다. 나머지 함수는 브라우저에서도
  실행할 수 있습니다.

## CSV 읽기와 쓰기

[CSV 모듈](../../lib/std/csv.jhps)은 따옴표 안의 쉼표와 줄바꿈, 연속된 두
따옴표, 빈 행과 빈 필드를 처리합니다. 값은 앞자리의 0까지 문자열로
보존합니다. 숫자를 계산할 때는 타입을 직접 변환하세요.

```jhps
import "@std/csv.jhps" { csv_dicts }
let rows = csv_dicts('product,quantity,price\n"노트, A5",2,3500\n연필,3,800')
let total = sum(int(r.quantity) * int(r.price) for r in rows)
println("{total:,}원")  // 9,400원
```

- `csv_parse(text, delimiter)`는 행을 리스트로 반환합니다. 빈 줄은 `[]`,
  `""`만 든 줄은 `[""]`가 됩니다.
- `csv_rows(text, delimiter)`는 행을 하나씩 전달하고 `csv_dicts(text, delimiter)`는
  딕셔너리를 하나씩 전달합니다. 두 생성기 모두 해당 행을 읽을 때 검사합니다.
- `csv_each(text, visit, delimiter)`는 행마다 `visit(row)`를 호출합니다.
- `csv_records(text, delimiter)`는 비어 있지 않은 첫 행을 딕셔너리 키로
  사용합니다. 빈 줄은 건너뛰며 열 이름이 비어 있거나 중복되거나 행의 필드
  개수가 다르면 오류가 납니다. `csv_each_record(text, visit, delimiter)`로
  딕셔너리 전체를 리스트에 모으지 않고 한 행씩 처리할 수 있습니다. 뒤쪽 행에서
  오류가 나더라도 그 전에 호출한 `visit`의 효과는 유지됩니다.
- `csv_stringify(rows, delimiter, ending)`는 필드를 이스케이프하고 각 행을
  기본적으로 `"\r\n"`으로 끝냅니다. `null`은 빈 필드로 씁니다. 구분자의
  기본값은 쉼표입니다. 탭으로 구분할 때는 `"\t"`를 쓰세요.
  `csv_lines(rows, delimiter, ending)`는 줄바꿈까지 포함해 CSV 형식으로
  변환한 레코드를 하나씩 전달합니다. 큰 표도 `write_text("output.csv", csv_lines(rows))`로
  한 문자열에 모으지 않고 저장할 수 있습니다.

모든 읽기 함수는 문자열, `lines` 또는 한 줄씩 전달하는 생성기를 받습니다.
큰 파일에는 `csv_dicts(lines(path, keepends=true))`를 사용하세요. 파일
전체를 메모리에 올리지 않고 한 레코드씩 읽으며 따옴표 안에 있는 CRLF도
그대로 유지합니다. `lines(path)`로 읽으면 줄바꿈이 LF로 통일됩니다.
중간에 읽기를 끝내고 파일이 더 필요 없으면 `close(rows)`로 닫으세요.

[매출 집계 예제](../../examples/script/sales.jhps)는 파일 여러 개를 받습니다.
`-`로 표준 입력을 읽을 수 있고 파일을 생략하면
[브라우저에서 실행하는 예시 데이터](https://jihoop-lang.github.io/jihoop/?example=script/sales.jhps#playground)를
사용합니다. `--top`으로 표시할 상품 수를 제한해도 합계에는 모든 주문이 들어갑니다.
플레이그라운드에서 실행 인자에 `--top 1 --json -`를 넣고 **표준 입력**에
`product,quantity,price`로 시작하는 CSV를 붙여 넣어 보세요.

```sh
out/jihoop examples/script/sales.jhps --top 1 --json
out/jihoop examples/script/sales.jhps jan.csv feb.csv
printf 'product,quantity,price\nPen,2,800\n' | out/jihoop examples/script/sales.jhps -
```

## 정규식

[정규식 모듈](../../lib/std/re.jhps)로 유니코드 문자열을 검색합니다. 백틱으로
패턴을 감싸면 역슬래시를 그대로 쓸 수 있습니다.

```jhps
import "@std/re.jhps" as re
let line = "서울 12ms, 대전 24ms"
for city, ms in re.findall(`([가-힣]+)\s+(\d+)ms`, line) {
    println(city, int(ms))
}
```

- `re.search(pattern, text)`는 처음 일치한 결과를 반환하며 없으면 `null`을
  반환합니다. 결과에는 `text`, `start`, `end`, `groups`가 있습니다. 위치는
  유니코드 스칼라 단위로 0부터 세고 끝 위치는 포함하지 않습니다. 일치하지
  않은 그룹의 값은 `null`입니다. `start=...`로 검색을 시작할 위치를 정할 수
  있습니다. `re.match`는 맨 앞부터, `re.fullmatch`는 전체가 일치해야 합니다.
- `re.finditer`는 서로 겹치지 않는 일치 결과를 리스트로 반환합니다.
  `re.findall`은 캡처 그룹이 없거나 하나이면 문자열을, 여러 개이면 리스트를
  모읍니다. 이때 일치하지 않은 그룹은 빈 문자열입니다.
- `re.split(pattern, text, maxsplit=0)`은 캡처한 구분자도 남깁니다.
  `re.sub(pattern, repl, text, count=0)`의 `repl`은 일치 결과를 받아 문자열을
  반환하는 함수 또는 치환 문자열입니다. 첫 그룹은 `\1`이나 `\g<1>`, 일치한
  전체는 `\g<0>`으로 씁니다. 횟수가 0이면 제한이 없습니다. `re.subn`은
  `[새 문자열, 치환 횟수]`를 반환합니다.
- `re.compile(pattern, flags)`로 패턴을 재사용합니다. 결과는 검색 함수이며
  위 함수들의 패턴 자리에도 쓸 수 있습니다. 옵션은 `|`로 조합합니다.
  `re.I`는 ASCII 대소문자를 구분하지 않고, `re.M`은 `^`와 `$`로 줄 경계도
  찾으며, `re.S`는 `.`로 줄바꿈도 찾습니다. `re.escape(text)`는 주어진
  문자열을 그대로 찾을 수 있도록 특수 문자를 이스케이프합니다.

문자 클래스와 범위, 선택, 그룹, `(?:...)`, `\b`, `\A`, `\Z`, 그리고
`*`, `+?`, `?`, `{2,4}`처럼 최대 또는 최소 횟수부터 시도하는 반복을 지원합니다.
`\w`, `\s`, `\d`와 그 여집합은 ASCII를 기준으로 합니다. 전후방 탐색과 패턴 안의
역참조는 지원하지 않습니다. 패턴은 최대 8,192자, 캡처 그룹은 64개, 반복 횟수
지정은 1,000까지이며 패턴을 전개한 크기에도 제한이 있습니다.

브라우저에서 [요청 로그 분석](https://jihoop-lang.github.io/jihoop/?example=script/logs.jhps#playground)을
실행해 보세요. 로컬에서 `out/jihoop examples/script/logs.jhps access.log`를
실행하면 [같은 예제](../../examples/script/logs.jhps)로 파일을 분석합니다.

## 모듈 가져오기

첫 파일을 `scores.jhps`로, 두 번째 파일을 같은 디렉터리의 `main.jhps`로 저장하세요.

```jhps
let bonus = 2
pub fn score(n) { n + bonus }
```

```jhps
import "scores.jhps" { score as adjust }
println(adjust(40))
```

`import "@std/statistics.jhps" as stats`로 모듈에 별명을 붙일 수 있습니다.
`stats.mean([2, 4])`는 `3.0`을 반환하고 `let f = stats.mean`은 함수를 저장합니다.
별명은 컴파일할 때 해석하는 이름공간입니다. 뒤에 점과 멤버 이름을 붙여 쓰세요.
네이티브 `.jhp` 파일에서 가져올 때는 중괄호에 이름을 나열합니다.

`pub fn`과 `pub let`으로 공개한 이름만 가져올 수 있습니다. 스크립트 모듈은
처음 가져올 때 한 번 실행합니다. 경로는 가져오는 파일을 기준으로 해석하고
순환하는 의존 관계는 오류로 처리합니다. [프로젝트 의존성이나 설치된
라이브러리](packages.md)에 있는 모듈은 `@name/path.jhps`로 가져옵니다.
네이티브 함수를 가져올 때도 `@name`은 가져오는 패키지를 기준으로 해석합니다.
설치된 라이브러리는 `lib/name/` 또는 `$JIHOOP_LIB/name/` 아래에 있습니다.
프로젝트의 `entry`를 `.jhps` 파일로 설정하면 디렉터리에서 `jihoop run`이나
`jihoop build`를 바로 쓸 수 있습니다.

[네이티브 예제](../../examples/script/native.jhps)는 [math.jhp](../../examples/script/math.jhp)의
함수를 콜백으로 사용합니다. 공개된 일반 Jihoop 함수는 `i64`와 `bool` 인자를
받고 두 타입 중 하나를 반환할 수 있습니다. 반환값이 없는 함수의 결과는
Script에서 `null`입니다.

```jhps
import "math.jhp" { square, even }

let numbers = range(1, 6)
println(numbers |> filter(even) |> map(square) |> sum())
```

## 검사와 빌드

```sh
out/jihoop build examples/script/count.jhps -o out/count
out/count red blue red
out/jihoop build --target wasm32 examples/script/pipeline.jhps -o out/pipeline.wasm
node scripts/wasi.cjs out/pipeline.wasm
```

`check`는 스크립트를 실행하지 않고 문법과 이름, 확인 가능한 호출의 인자 수를
검사합니다. 실행 중 오류가 나면 파일과 행, 바이트 단위 열 번호, 호출 위치를
표시합니다. `--lib`, `--incremental`, `--watch`는 `.jhp`에서 지원합니다.

`run`은 스크립트를 바이트코드로 컴파일해 내장
[가상 머신](../../lib/std/script.jhp)에서 실행합니다. 런타임은 순환 참조를 포함해
더 이상 접근할 수 없는 객체를 회수합니다. `build`는 같은 바이트코드와
런타임을 하나의 리눅스 실행 파일이나 WASI 모듈에 담습니다. 결과물을 실행할
때는 컴파일러, 소스 파일, Python이 필요하지 않습니다. 빌드하거나 `.jhp`
함수를 호출할 때는 컴파일러와 함께 설치한 `@std` 소스가 필요합니다.
리눅스에서는 `.jhp`를 가져오는 스크립트를 네이티브로 빌드해 실행합니다.
WASI에서는 먼저 빌드한 다음 결과 모듈을 실행하세요.
