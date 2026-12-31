# Jihoop에서 효과와 증명 검사하기

Jihoop의 검사 모드에서는 값과 증명, 실행할 작업을 모두 `def`로 정의합니다.
[카운터 예제](../../examples/checked/counter.jihoop)의 결과 타입을 읽으면
각 정의가 어떤 역할을 하는지 알 수 있습니다.

```jihoop run --checked
pub def flip(b : Bool) : Bool = !b

pub def twice(b : Bool) : Path(Bool, flip(flip(b)), b) = by decide

pub def increment(x : &mut u64) : Unit ! State {
    x.* += 1
}

def main() : Unit ! {IO, State, Div} {
    var count : u64 = 40
    while count < 42 {
        increment(&mut count)
    }
    println(count)
    for arg in getArgs() { println(arg) }
}
```

`flip`은 참과 거짓을 뒤집습니다. `twice`는 두 입력 모두에서 값을 두 번 뒤집으면
처음 값으로 돌아온다는 사실을 증명합니다. `increment`는 빌린 정수의 값을
바꿉니다. `Unit` 뒤의 `!`는 호출하는 쪽에서 허용해야 하는 효과를 표시합니다.

[브라우저에서 카운터 실행하기](https://jihoop-lang.github.io/jihoop/?example=checked/counter.jihoop&lang=ko#playground)

## 카운터 실행하기

x86-64 또는 AArch64 Linux에서 저장소 루트로 이동한 뒤 저장소에 포함된
시드로 두 도구를 빌드하세요.

```sh
./bootstrap/stage1
out/jihoop check --offline examples/checked/counter.jihoop
out/jihoop run --offline examples/checked/counter.jihoop -- "two words" "" Jihoop
out/jihoop test --offline checked checked_state checked_sources checked_buffers checked_utf8 checked_jobs
```

카운터는 `42`, `two words`, 빈 줄, `Jihoop`를 차례로 출력합니다. 빈 줄은
두 번째 인자로 전달한 빈 문자열입니다. `out/jihoop examples/checked/counter.jihoop Jihoop`처럼
파일을 직접 실행할 수도 있습니다. `.jihoop` 파일은 언제나 검사 모드로 읽습니다.
시스템 프로젝트의 `.jhp` 파일에는 첫 줄에 `checked`를 적거나 명령에
`--checked`를 추가하세요. 문법이나 타입에 오류가 있으면 그 자리에서 멈춥니다.

`out/jihoop init --checked hello`를 실행하면 프로그램, 순수한 프로젝트 선언,
인사말의 내용과 출력 동작을 검사하는 증명이 생깁니다. `hello/src/main.jihoop`에서
인사말을 바꾸고 `out/jihoop -C hello test --offline`으로 어떤 명제가 깨지는지
확인해 보세요. `out/jihoop repl --checked`에서 `:type readLine`을 입력하면
실제로 입력을 읽지 않고 타입을 살펴볼 수 있습니다.

시스템 프로그램에서 검사된 모듈을 가져와 원본 바이트 슬라이스를 수정할 수도
있습니다. [헤더 예제와 지원 연산](buffers.md#시스템-코드에서-검사된-함수-호출하기)을 참고하세요.

## 효과 표기 읽기

효과 목록은 허용 범위를 나타냅니다. 다른 모듈에서 가져온 함수도 호출하는
쪽에서 허용한 효과만 사용할 수 있습니다. 한 가지라면 `! IO`, 여러 가지라면
`! {IO, State}`처럼 적습니다. 같은 효과는 한 번만 쓸 수 있습니다.
`Unit ! {}`도 작업을 나타내므로 매개변수가 없는 `main`의 결과 타입으로
사용할 수 있습니다. 카운터의 효과 목록에서 `Div`를 빼고 `check`를 실행하면
`while`이 있는 줄에 오류가 표시됩니다.

`JH1047`은 작업에 필요한 효과와 선언의 `!` 위치를 함께 알려 줍니다.
예를 들어 `! IO` 안에서 `sleepMillis(2)`를 호출하면 `Clock`이 필요합니다.
대기를 의도했다면 `! {IO, Clock}`으로 바꾸고, 필요 없다면 호출을 빼세요.
Jihoox 진입점의 효과를 늘리면 서비스 요청도 늘어날 수 있어 자동으로
수정하지 않습니다. `jihoop doc --ko JH1047`로 도움말을 볼 수 있습니다.

| 효과 | 허용하는 작업 |
| --- | --- |
| `IO` | 콘솔 입출력, `getArgs()`와 `exit(1u8)` |
| `State` | 기계 정수와 `Bool` 변수 변경, 공유·배타적 대여와 바이트 접근 |
| `Div` | 종료 증명을 요구하지 않는 `while` 루프 |
| `Alloc` | `with`와 `else`로 범위를 한정한 메모리 할당 |
| `Files` | `readFile`과 `createFile` |
| `Clock` | 시간 조회, 대기와 제한 시간 설정 |
| `Tasks` | 자식 프로그램 실행과 출력 수집 |
| `Hardware` | UEFI 버전 조회와 펌웨어 콘솔 출력 |

효과가 있는 블록에서는 `let line = readLine()`으로 입력 결과에 이름을
붙입니다. 순수한 `def`에서도 입력 요청을 표현할 수 있지만 그 요청을 실행해
문자열을 얻을 수는 없습니다. `var`의 초깃값에는 순수한 식을 사용합니다.
`let before = count`는 그 시점의 정숫값을 저장하므로 나중에 `count`를
바꿔도 `before`는 그대로입니다. `return`은 함수의 최종 결과를 돌려주는
위치에서만 쓸 수 있습니다.

블록 하나에는 문장을 512개까지 쓸 수 있습니다. 컴파일러는 연속된 작업을
순서대로 묶어 얕은 트리로 만듭니다. 이름의 유효 범위는 선언한 곳부터
블록 끝까지 유지됩니다. 깊게 중첩된 식이나 서로 의존하는 선언이 긴 경우에는
별도의 깊이 제한이 적용됩니다. 깊이 오류가 나면 일부를 함수로 분리해 보세요.

부호 없는 정수는 선언한 비트 수를 넘으면 값이 순환합니다. 예를 들어
`255u8 + 1u8`의 결과는 `0u8`입니다. `x`의 타입이 `u8`이면
`x + (1 + 2)`와 `x + (if b then 1 else 2)`의 리터럴도 `u8`입니다.
접미사를 붙이면 비트 수가 고정되므로 `x + (1u16 + 2)`에는 형 변환이
필요합니다. 부호 있는 `i64`의 덧셈, 뺄셈, 곱셈은 `MathInt`를 반환하므로
`i64` 변수에는 `+=`와 `-=`를 쓸 수 없습니다.

`&mut count`는 이름이 있는 함수의 인자로 직접 넘기고 한 번에 모든 인자를
제공하세요. 호출이 끝나면 대여도 끝납니다. 배타적으로 빌린 변수는 같은 호출에서
다시 전달할 수 없습니다. [헤더 검사 예제](../../examples/checked/inspect.jihoop)처럼
버퍼를 읽기만 할 때는 `&Bytes`로 선언하고 `&buf`를 넘기세요. 쓸 때는
`&mut Bytes`로 선언하고 `&mut buf`를 넘깁니다. 자세한 내용은
[대여 방식 고르기](buffers.md#대여-방식-고르기)를 참고하세요.

## 조건에 따라 작업 고르기

`else if`로 조건을 이어 쓰면 위에서부터 검사해 처음으로 참이 되는 분기를
실행합니다. 다음 루프는 `first`, `second`, `last`를 한 줄씩 출력합니다.

```jihoop run --checked
def main() : Unit ! IO {
    for n in 0..3 {
        if n == 0 { println("first") }
        else if n == 1 { println("second") }
        else { println("last") }
    }
}
```

분기 안에서 선언한 이름은 그 분기에서만 쓸 수 있습니다. 결과 타입이
`Unit`이면 마지막 `else`를 생략할 수 있습니다. 바이트처럼 값을 돌려주는
경우에는 마지막 `else`를 포함해 모든 분기에서 값을 지정하세요.

## 리스트의 원소 타입 지정하기

`let`이나 작업의 결과에 타입을 적으면 리스트 리터럴의 원소 타입이 정해집니다.
아래 예제에서는 `List(u8)` 덕분에 빈 리스트 `[]`의 타입을 알 수 있고
`42`도 바이트로 읽습니다. 실행하면 `42`와 `0`이 차례로 출력됩니다.

```jihoop run --checked
def first(ready : Bool) : u8 ! {} {
    let values : List(u8) = if ready then [42] else []
    valueOr(headList(values), 0u8)
}

def main() : Unit ! IO {
    let a = first(true)
    let b = first(false)
    println(a)
    println(b)
}
```

`match`에서도 모든 분기에 같은 타입이 적용됩니다. `42`를 `256`으로
바꿔 보세요. 한 바이트에 담을 수 없는 값을 적은 위치에 오류가 표시됩니다.

## 리스트 안에 원소 펼치기

리스트 리터럴 안에 `..xs`를 쓰면 `xs`의 원소가 차례로 들어갑니다.
맨 앞이나 맨 뒤를 포함해 여러 곳에 리스트를 펼칠 수 있습니다. 다음
프로그램은 `0`부터 `5`까지 한 줄에 하나씩 출력합니다.

```jihoop run --checked
def join(xs : List Nat, ys : List Nat) : List Nat =
    [0, ..xs, 3, ..ys]

theorem order : join [1,2] [4,5] ≡ [0,1,2,3,4,5] by refl

def main() : Unit ! IO {
    for n in join([1,2], [4,5]) { println(n) }
}
```

모든 원소의 타입이 같아야 합니다. `[1, ..[2u8]]`에서는 펼친 리스트 덕분에
`1`의 타입도 `u8`로 정해집니다. `[..[], ..[]]`처럼 원소가 하나도 없으면
`List Nat`처럼 타입을 지정하세요.

마지막에 펼친 리스트는 그대로 꼬리가 됩니다. 따라서 `[..xs]`는 `xs`와
같고 `[x, ..xs]`는 `x :: xs`와 같습니다. 그 앞에서 펼칠 때는 `appendList`를
사용합니다. [트리 예제](../../examples/checked/mirror.jihoop)에서는
`[..inorder l, x, ..inorder r]`로 왼쪽과 오른쪽 부분 트리의 원소 사이에
루트 값을 넣습니다. 리스트 패턴에서는 `[first, ..middle, last]`처럼
`..`를 한 번만 쓸 수 있습니다.

## 리스트 변환하기

`[for x in xs => f(x)]`는 순서대로 각 원소에 `f`를 적용합니다.
`if` 조건을 하나 이상 쓰면 모든 조건을 만족하는 원소만 남깁니다.
다음 프로그램은 `4`와 `16`을 한 줄씩 출력합니다.

```jihoop run --checked
def evenSquares(xs : List Nat) : List Nat =
    [for n in xs if n > 0 if n % 2 == 0 => n * n]

theorem example : evenSquares [0, 2, 3, 4] ≡ [4, 16] by refl

def main() : Unit ! IO {
    forEach(evenSquares([0, 2, 3, 4]), printlnNat)
}
```

입력은 `List`여야 합니다. 빈 리스트를 입력으로 쓰려면 `nil(Nat)`처럼
원소 타입을 적거나 타입을 명시한 변수에 담으세요. 명령줄 인자는
`let args = getArgs()`로 먼저 읽은 뒤 `args`를 입력으로 쓰면 됩니다.
이 구문은 검사를 마친 `mapList`와 `filterList` 정의를 사용합니다.

## 중간값에 이름 붙이기

리스트 내포식에서 `let`을 쓰면 현재 원소로 계산한 값에 읽기 전용 이름을
붙일 수 있습니다. 뒤따르는 `let`, `if`, `for` 절과 결과 식에서 이 이름을
쓸 수 있습니다. 예를 들어 `[for x in xs let y = f(x) if y > 0 => y + y]`는
조건과 결과 식에서 같은 `y`를 사용합니다.

```jihoop run --checked
data Line = line Nat Nat

def totals(items : List Line) =
    [for item in items
        let line(count, price) = item
        let total : Nat = count * price
        if total >= 10 => total]

def main() : Unit ! IO {
    for total in totals([line(3,4), line(1,2), line(5,6)]) { println(total) }
}
```

실행하면 `12`와 `30`이 출력됩니다. `Line`의 생성자는 `line` 하나이므로
첫 번째 패턴은 모든 `Line` 값에 맞습니다. 두 번째 `let`은 `total`의 타입을
직접 지정합니다. `let none = x`처럼 이름만 쓰면 `none`은 `x`의 값을 받는
새 이름입니다. 패턴에 맞지 않는 원소를 건너뛰려면 `if let`이나 `for let`을
쓰세요. 예를 들어 `if let none = x`는 값이 없는 원소만 남깁니다.

내포식의 `let`은 접기 함수 안에서 일반적인 `let`과 같은 규칙을 따르며
요청을 실행하지 않습니다. 예를 들어 `let action = readLine()`은
`IO String` 값에 이름을 붙입니다. 문자열을 얻으려면 작업 블록에서
한 줄을 읽으세요.

## 패턴에 맞는 값만 모으기

리스트를 만들 때 `if let`으로 계산 결과에 패턴을 맞출 수 있습니다.
패턴에 맞지 않는 원소는 건너뜁니다. 패턴에서 꺼낸 이름은 뒤따르는
조건과 결과 식에서 쓸 수 있습니다. 아래 예제는 각 문자열을 한 번씩
숫자로 변환해 보고, `14`와 `28`을 한 줄씩 출력합니다.

```jihoop run --checked
def main() : Unit ! IO {
    let words = ["14", "skip", "0", "28"]
    let positive = [for s in words if let some(n) = parseNat(s) if n > 0 => n]
    forEach(positive, printlnNat)
}
```

리스트 패턴도 쓸 수 있습니다. `[for row in rows if let [a, b] = row => a + b]`는
원소가 두 개인 행만 골라 각 행의 합을 구합니다. `for`가 하나인 식에
패턴 조건을 넣으면 검사를 마친 `foldList` 호출 하나로 변환됩니다.
[숫자 예제](../../examples/checked/numbers.jihoop)는 명령줄 인자에서
양수를 골라 합계도 출력합니다.

## 여러 리스트를 순회하며 값 모으기

`[for row in rows for x in row => x]`로 여러 행을 하나의 리스트로
펼칠 수 있습니다. 첫 행의 원소를 순서대로 모두 꺼낸 뒤 다음 행으로
넘어갑니다. 각 `for`에서는 앞선 패턴이나 조건에서 꺼낸 이름을 쓸 수 있습니다.

`for let`을 쓰면 패턴에 맞지 않는 원소를 건너뜁니다. 아래 예제는 각 행의
첫 수를 기준으로 삼아 그보다 큰 측정값만 모읍니다. 빈 행은 건너뛰고
`5`, `4`, `8`을 차례로 출력합니다.

```jihoop run --checked
def above(rows : List (List Nat)) : List Nat =
    [for let [limit, ..readings] in rows
        for n in readings if n > limit => n]

theorem order : above [[3, 5, 1, 4], [], [6, 8, 6]] ≡ [5, 4, 8] by refl

def main() : Unit ! IO {
    for n in above([[3, 5, 1, 4], [], [6, 8, 6]]) { println(n) }
}
```

각 입력은 `List` 타입의 순수한 식이어야 합니다. `for`를 여러 번 쓰면
각 `for`는 검사를 마친 `foldList` 호출 하나로 변환됩니다. 안쪽 호출은
바깥쪽 호출이 모아 둔 리스트 앞에 결과를 바로 붙입니다.

## 같은 위치의 원소끼리 묶기

입력을 쉼표로 구분하면 여러 리스트를 함께 순회합니다. 가장 짧은 리스트의
길이만큼 원소를 묶습니다. 다음 예제는 `8`, `14`, `20`을 출력합니다.
마지막 점수에는 짝이 되는 가중치가 없습니다.

```jihoop run --checked
def points(scores : List Nat, weights : List Nat) =
    [for score in scores, weight in weights => score * weight]

theorem totals : points [8,7,10,5] [1,2,2] ≡ [8,14,20] by refl

def main() : Unit ! IO {
    for n in points([8,7,10,5], [1,2,2]) { println(n) }
}
```

타입이 서로 다른 리스트를 세 개 이상 묶어도 됩니다. 각 입력 식에는
그룹을 시작하기 전에 보이던 이름만 쓸 수 있습니다. 현재 원소로 다른
입력을 만들려면 그룹 뒤에 `for`를 하나 더 쓰세요.

`[for i, let some(n) in readings, w in weights if w > 0 => [i,n*w]]`에서
`i`는 0부터 시작하는 공통 `Nat` 인덱스입니다. 패턴이나 조건이 맞지 않으면
그 위치의 원소를 모두 건너뜁니다. 다음 측정값에는 원래 위치의 가중치를
적용합니다.

## 리스트 내포식에서 원래 위치 유지하기

`[for i, x in xs => ...]`에서 `i`는 리스트 `xs`에서 원소 `x`가 있던
위치입니다. 타입은 `Nat`이고 0부터 시작합니다. 조건이나 패턴에
맞지 않는 원소를 건너뛰어도 그 뒤 원소의 위치는 그대로입니다.

아래 예제에서 `i`는 빈 행까지 포함해 행 번호를 셉니다. `j`는 각
행에서 다시 0부터 시작합니다. 실행하면 `0:1=14`, `2:0=28`,
`2:2=42`가 차례로 출력됩니다.

```jihoop run --checked
def offsets(rows : List (List (Option Nat))) : List String =
    [for i, row in rows
        for j, let some(n) in row if n > 0 =>
            showNat(i) ++ ":" ++ showNat(j) ++ "=" ++ showNat(n)]

def main() : Unit ! IO {
    let rows = [[none, some(14)], [], [some(28), some(0), some(42)]]
    for entry in offsets(rows) { println(entry) }
}
```

`for i, let pattern in xs`로 위치와 패턴의 필드를 함께 꺼낼 수 있습니다.
위치만 모으려면 `[for i, _ in xs => i]`를 씁니다. 검사를 마친
`foldList`는 입력 원소마다 위치를 한 번씩 늘립니다.

## 리스트를 하나의 값으로 접기

`fold total = 0 for x in xs => total + x`는 0에서 시작해 리스트를
왼쪽부터 순회합니다. 누적값 `total`은 읽기 전용입니다. `=>` 뒤의 식이
다음 누적값이 됩니다. 리스트가 비었거나 조건에 맞는 원소가 하나도 없으면
초깃값을 그대로 돌려줍니다.

다음 예제는 숫자로 변환한 값 중 10보다 작은 것만 골라 십진수를
만듭니다. 출력은 `42`입니다. 조건이 여러 개면 `if`를 한 번 쓰고
조건을 쉼표로 구분하세요.

```jihoop run --checked
def digits(words : List String) : Nat =
    fold n = 0 for word in words
        if let some(d) = parseNat(word), d < 10 => n * 10 + d

theorem order : digits ["4", "bad", "12", "2"] ≡ 42 by refl
theorem empty : digits [] ≡ 0 by refl

def main() : Unit ! IO {
    println(digits(["4", "bad", "12", "2"]))
}
```

`for i, let some(x) in xs`를 쓰면 패턴에 맞는 원소의 원래 위치도
알 수 있습니다. `fold s = 0 for x in xs, y in ys => s + x * y`는
더 짧은 리스트의 길이만큼 원소를 짝지어 곱한 값을 더합니다.
`for`를 한 번 더 쓰면 안쪽 반복이 시작됩니다. 안쪽 반복의 입력과
그 앞의 `let`에 붙인 이름은 반복을 시작할 때의 값을 유지합니다.

초깃값과 첫 입력 그룹에는 바깥쪽 이름을 씁니다. 이후의 조건과 바인딩,
안쪽 반복의 입력에서는 현재 누적값도 읽을 수 있습니다. 초깃값만으로
타입이 분명하지 않으면 `fold ys : List Nat = [] for x in xs => x :: ys`처럼
타입을 적으세요.

왼쪽 피연산자가 부호 없는 정수이면 그 비트 폭을 오른쪽 `fold`에도
적용할 수 있습니다. `offset : u8`일 때
`offset + (fold n = 0 for b in bytes => n + b)`는 초깃값과 매 단계의
누적값에 `u8`을 씁니다. 시프트 횟수의 비트 폭은 별개입니다. 한 바이트를
시프트할 때도 `fold n : u16 = 0`처럼 횟수의 타입을 따로 정할 수 있습니다.

초깃값에 비트 폭을 쓰지 않으면 누적값을 갱신하는 식에서도 폭을
추론할 수 있습니다. `bytes : List u8`일 때
`fold n = 0 for b in bytes => n + b`는 `u8`로 계산하므로
`[255u8, 2]`를 넣으면 `1u8`이 됩니다. 반면
`fold n = 0 for b in bytes if b > 0 => n + 1`에서는 조건만 `b`를
읽으므로 개수는 `Nat`입니다. 더 넓은 비트 폭으로 합을 구하려면
`fold n = 0 for b in bytes => n + (b as u16)`처럼 쓰세요.
갱신하는 식만으로 폭이 분명하지 않으면 누적값의 타입을 적으세요.
모든 분기에서 이 타입을 지켜야 합니다.

이 순수한 식은 검사를 마친 `foldList` 정의를 사용해 새 누적값을
다음 단계로 넘깁니다. `getArgs()`처럼 요청으로 리스트를 얻을 때는
먼저 작업 블록에서 결과에 이름을 붙인 뒤 그 리스트를 접으세요.

## 리스트의 각 원소에 작업 수행하기

작업 블록에서 `for x in xs { ... }`는 첫 원소부터 차례로 순회합니다.
입력으로 리스트나 리스트를 반환하는 요청을 쓸 수 있습니다. 카운터의
`for arg in getArgs() { println(arg) }`는 명령줄 인자를 한 번만 읽습니다.
한 원소의 작업이 끝나면 다음 원소로 넘어갑니다.

`for let`을 쓰면 패턴에 맞지 않는 원소를 건너뜁니다. 다음 예제는
`"skip"`을 무시하고 누적 합계 `14`와 `42`를 차례로 출력합니다.

```jihoop run --checked
def main() : Unit ! {IO, State} {
    let words = ["14", "skip", "28"]
    let numbers = [for s in words => parseUInt(s)]
    var total : u64 = 0
    for let some(n) in numbers {
        total += n
        println(total)
    }
}
```

패턴으로 꺼낸 값은 반복문의 조건과 본문에서 쓸 수 있고 변경할 수 없습니다.
본문은 `Unit`을 반환하며 바깥 변수를 바꿀 수 있습니다. 리스트 순회 자체에는
`Div`나 `State`가 필요 없습니다. 위 예제에서는 `total`을 갱신할 때 `State`가,
출력할 때 `IO`가 필요합니다. 입력이 빈 리스트여도 컴파일러는 본문을 검사합니다.

작업 안에서 원래 위치를 쓰려면 `for i, x in xs`로 순회합니다.
예를 들어 `for i, arg in getArgs() { println(i); println(arg) }`는
명령줄 인자를 한 번만 읽고 각 인자 앞에 0부터 시작하는 `Nat`
타입의 위치를 출력합니다. 중첩된 리스트 루프는 실행될 때마다
0부터 다시 셉니다.

쉼표 뒤에 `let`을 쓰면 원소를 패턴으로 꺼낼 수 있습니다. 아래 예제에서
빈 명령도 위치 1을 차지하므로 `0=build`와 `2=test`가 출력됩니다.

```jihoop run --checked
def main() : Unit ! IO {
    let commands = [["build", "release"], [], ["test"]]
    for i, let [name, ..] in commands {
        println(showNat(i) ++ "=" ++ name)
    }
}
```

## 같은 위치의 원소끼리 한 번씩 작업하기

여러 리스트를 쉼표로 구분하면 같은 위치의 원소를 함께 처리합니다.
다음 예제에서는 세 가중치를 적용한 합계 `42`를 출력합니다.
마지막 점수에는 가중치가 없어 그 전에 반복을 마칩니다.

```jihoop run --checked
def main() : Unit ! {IO, State} {
    let scores : List u64 = [8, 7, 10, 5]
    let weights : List u64 = [1, 2, 2]
    var total : u64 = 0
    for score in scores, weight in weights if weight > 0 {
        total += score * weight
    }
    println(total)
}
```

리스트와 리스트를 반환하는 요청을 섞어 쓸 수 있습니다. 반복을 시작하기
전에 왼쪽부터 한 번씩 평가합니다. 앞의 리스트가 비어 있어도 뒤의 요청은
실행합니다. 앞에서 바꾼 값은 뒤의 입력에 반영됩니다. 각 입력 식에는
반복문 바깥에서 보이던 이름만 쓸 수 있습니다. 인덱스와 원소에는 새로운
이름을 붙이세요.

`for i, let some(x) in xs, let some(y) in ys if x > 0, y > 0 { ... }`에서는
두 패턴이 모두 맞으면 조건을 검사합니다. 패턴이나 조건이 맞지 않아도 다음
쌍의 인덱스는 0부터 센 원래 위치입니다. 리스트를 세 개 이상 함께 순회해도
가장 짧은 리스트가 끝나면 반복을 마칩니다.

## 조건에 맞지 않는 원소 건너뛰기

입력 뒤에 `if`를 쓰면 조건이 맞을 때만 본문을 실행합니다. 조건이 여러 개면
쉼표로 구분합니다. 아래 첫 번째 반복문은 값이 없거나 숫자로 읽을 수 없거나
0인 항목을 건너뜁니다. 원래 위치를 유지하므로 `0=14`와 `4=28`이 출력됩니다.
이어서 범위를 순회하며 `2`와 `4`를 출력합니다.

```jihoop run --checked
def main() : Unit ! IO {
    let entries = [some("14"), none, some("0"), some("bad"), some("28")]
    for i, let some(text) in entries if let some(n) = parseNat(text), n > 0 {
        println(showNat(i) ++ "=" ++ showNat(n))
    }
    for k in 1..=4 if k % 2 == 0 { println(k) }
}
```

입력은 한 번만 평가합니다. 각 원소에 먼저 패턴을 맞추고 왼쪽부터 조건을
검사합니다. 조건이 거짓이거나 패턴이 맞지 않으면 남은 검사와 본문을 건너뛰고
다음 원소로 넘어갑니다. 패턴에서 꺼낸 이름은 뒤의 조건과 본문에서 쓸 수
있습니다.

작업 블록의 `if`처럼 참과 거짓을 검사하는 식은 순수해야 합니다. `let`
조건에서는 해당 조건에 도달할 때마다 요청을 한 번 실행할 수 있습니다.
예를 들어
`for arg in getArgs() if arg != "", let some(s) = readLineOption() { println(s) }`은
빈 문자열이 아닌 인자에 대해서만 한 줄을 읽습니다. 뒤의 검사가 실패해도 앞에서
바꾼 값은 유지됩니다. 바이트나 UTF-8을 순회할 때도
`for i, cp, valid in utf8(buf) if valid { println(i) }`처럼 조건을 쓸 수 있습니다.

## 리스트 길이에 따라 패턴 맞추기

`match`나 함수 정의의 패턴에서 `[src, dst]`는 원소가 정확히 두 개인
리스트와 일치합니다. 앞쪽 원소를 적은 뒤 `..extra`를 붙이면 나머지
리스트에 이름을 붙일 수 있고, `..`만 쓰면 나머지를 무시합니다. 패턴을
위에서부터 검사하므로 아래의 마지막 분기에는 원소가 세 개 이상인
리스트만 도달합니다.

```jihoop run --checked
def describe(words : List(String)) : String =
    match words {
        [] => "missing file"
        [file] => file
        [src, dst] => src ++ " -> " ++ dst
        [_, _, ..extra] => "extra arguments = " ++ showNat(lengthList(extra))
    }

def main() : Unit ! IO {
    println(describe(["a", "b"]))
    println(describe(["a", "b", "c"]))
}
```

실행하면 `a -> b`와 `extra arguments = 1`이 출력됩니다. `[x, ..xs]`는
`x :: xs`와 같습니다. `xs`는 첫 원소만 떼어 낸 꼬리이므로 재귀 호출의
인자로 쓸 수 있습니다. `[x, y, ..ys]`의 `ys`는 두 원소를 떼어 낸
리스트이므로 직접 재귀 호출의 인자로 쓸 수 없습니다.

## 리스트 끝에서 패턴 맞추기

`[first, ..middle, last]`는 원소가 두 개 이상인 리스트에 맞습니다.
`middle`은 원래 순서를 유지하며, 빈 리스트일 수도 있습니다.
마지막 두 원소를 꺼내고 앞쪽을 따로 보관하려면 `[..prefix, a, b]`를
씁니다. 건너뛴 원소가 필요 없으면 이름 없이 `..`만 씁니다.

```jihoop run --checked
def main() : Unit ! IO {
    let routes = [["A", "B", "C", "D"], ["E", "F"], ["G"], []]
    for let [start, ..via, finish] in routes {
        println(start ++ " -> " ++ finish ++ " via " ++ showNat(lengthList(via)))
    }
    let ends = [for let [.., stop] in routes => stop]
    for stop in ends { println(stop) }
}
```

반복문은 `A -> D via 2`와 `E -> F via 0`을 출력합니다. 리스트 내포식은
정류장이 하나뿐인 경로도 받아들이므로 결과는 `["D", "F", "G"]`입니다.

한 리스트 패턴에는 `..`를 한 번만 쓸 수 있으며, 그 앞이나 뒤에 원소
패턴이 하나 이상 있어야 합니다. 끝에서부터 맞추려면 `reverseList`로
남은 리스트를 한 번 순회합니다. 가운데 부분에 이름을 붙이면 그 부분을
한 번 더 뒤집어 원래 순서로 돌려놓습니다. 구조적 재귀 호출에는
`[x, ..xs]`의 `xs`처럼 첫 원소만 떼어 낸 꼬리를 씁니다. 계산해서 얻은
가운데 부분은 더 작은 인자로 쓸 수 없습니다.

## 패턴에 맞은 값 전체에 이름 붙이기

값을 분해하면서 원래 값도 쓰려면 `이름 @ 패턴`을 씁니다.
아래에서 `suffixes`는 현재 리스트를 `row`로 보관하고 꼬리로 재귀 호출합니다.
반복문은 `a -> 3`, `b -> 2`, `c -> 1`을 차례로 출력합니다.

```jihoop run --checked
def suffixes {A} : List A → List (List A)
  | [] => []
  | row @ [_, ..rest] => row :: suffixes rest

def main() : Unit ! IO {
    for let row @ [first, ..] in suffixes(["a", "b", "c"]) {
        println(first ++ " -> " ++ showNat(lengthList(row)))
    }
}
```

`match`, `if let`, `while let`, `for let`과 리스트 내포식에서는 패턴이
맞은 경우에만 그 이름을 쓸 수 있습니다. 예를 들어
`if let line @ some(s) = readLineOption() { println(s) }`은 한 줄만
읽습니다. 이 분기에서 `line`을 `Option String` 값으로 다른 함수에
넘길 수도 있습니다.

`row @ x :: xs`에서 `row`는 리스트 전체입니다.
`(item @ some(x)) :: xs`에서 `item`은 첫 원소인 옵션입니다.
`match`에서 나머지 모든 경우에 해당하는 값을 쓰려면 `other @ _`로
이름을 붙입니다. `if let`, `while let`, `for let`에는 생성자, 리스트 패턴,
또는 이미 있는 값을 가리키는 `^이름`을 씁니다.

구조적 재귀를 정의할 때는 함수의 패턴별 등식을 쓰거나 `with (ih)` 없이
매개변수에 직접 `match`를 적용합니다. 위의 `rest`처럼 생성자의 직접
재귀 필드만 더 작은 인자로 인정됩니다. `suffixes row`로 호출하면
같은 입력을 다시 넘기게 됩니다.

## 이미 있는 값과 비교하기

패턴에 `^tag`를 쓰면 현재 `tag`의 값과 비교합니다. 아래 예제는 첫 원소가
요청한 태그와 같을 때만 두 번째 원소를 점수로 가져옵니다. 출력은
`20`과 `22`입니다.

```jihoop run --checked
def scores(tag : Nat, rows : List (List Nat)) =
    [for let [^tag, score] in rows => score]

theorem chosen : scores(7, [[7, 20], [8, 99], [7, 22]]) ≡ [20, 22] by refl

def main() : Unit ! IO {
    let rows = [[7, 20], [8, 99], [7, 22]]
    for score in scores(7, rows) { println(score) }
}
```

비교할 두 값은 타입이 같아야 합니다. `Nat`, `Bool`, `String`, `u8`처럼
검사 모드에서 `==`를 지원하는 타입에 쓸 수 있습니다. 함수 호출 결과를
비교하려면 먼저 이름을 붙이세요. `[x, ^x]`에서 `^x`는 바깥의 `x`를
읽습니다. 한 패턴의 두 필드를 비교하려면 `[x, y] if x == y`를 씁니다.
`[for i, let [^i, x] in rows => x]`처럼 인덱스나 앞에서 꺼낸 값도
비교에 쓸 수 있습니다.

값이 다르면 다음 대안이나 분기를 시도합니다. 상수와 비교할 때도
나머지 경우를 처리하는 분기가 필요합니다. 작업 블록에서
`if let some(^key) = readLineOption() { println(key) }`는 한 줄을 읽어
`key`와 같을 때만 출력합니다. 변경 가능한 변수와 비교할 때는 요청을
마친 뒤의 값을 읽고 반복문에서는 매번 다시 읽습니다.

## 여러 패턴에서 같은 코드 실행하기

같은 코드를 실행할 패턴은 `|`로 구분합니다. 아래에서는 측정값과
추정값 모두에서 숫자 `n`을 꺼냅니다. `missing`은 건너뛰므로
`14`와 `28`이 차례로 출력됩니다.

```jihoop run --checked
data Reading = measured Nat | estimated Nat | missing

def main() : Unit ! IO {
    let readings = [measured(14), missing, estimated(28)]
    let values = [for r in readings if let measured(n) | estimated(n) = r => n]
    for n in values { println(n) }
}
```

`match`, `if let`, `while let`, `for let`과 패턴 인자가 하나인 함수 등식에서
사용할 수 있습니다. 각 패턴은 `@`로 붙인 이름까지 포함해 같은 이름을
같은 타입으로 바인딩해야 합니다. 필요 없는 필드는 `_`로 무시합니다.
중첩된 값을 비교하려면 `some(measured(n)) | some(estimated(n))`처럼
바깥 생성자까지 적은 패턴 전체를 나열합니다.

비교할 식은 한 번만 평가하고 처음 일치한 패턴에서 값을 꺼냅니다.
예를 들어 `[a, b] | [b, a, ..]`에서 리스트의 길이가 2이면 `a`는
첫 원소이고, 3 이상이면 두 번째 원소입니다. 뒤의 조건이 거짓이어도
다음 패턴을 다시 시도하지 않습니다. 재귀 호출의 인자는 모든 패턴에서
생성자의 직접 재귀 필드여야 합니다.

## 패턴이 맞을 때 조건 확인하기

패턴과 `=>` 사이에 `if`를 넣으면 패턴에서 꺼낸 값에 조건을 걸 수
있습니다. 아래 함수는 복사 매수로 1부터 100까지 받습니다. 잘못된
값을 지정하면 0장, 인자를 생략하면 1장으로 처리합니다. 실행하면
`42`, `0`, `0`, `1`이 차례로 출력됩니다.

```jihoop run --checked
def copies(argument : Option String) : Nat =
    match argument {
        some(text) if let some(n) = parseNat(text), n > 0, n <= 100 => n,
        some(_) => 0,
        none => 1
    }

def main() : Unit ! IO {
    println(copies(some("42")))
    println(copies(some("200")))
    println(copies(some("bad")))
    println(copies(none))
}
```

조건은 왼쪽부터 순서대로 확인합니다. 각 `let` 패턴으로 꺼낸 이름은
이후 조건과 해당 분기의 결과에서 쓸 수 있습니다. 조건이 실패하면
원래 값과 이름 범위로 다음 분기를 시도합니다. 한 분기에 패턴을
`|`로 여러 개 적으면 처음 일치한 패턴에서 꺼낸 값으로만 조건을
확인합니다. 조건이 항상 참이어도 조건 없는 분기들로 모든 입력을
처리해야 합니다.

조건에는 순수한 식을 씁니다. 액션에서는 비교할 값을 `match` 전에
읽고, 추가 요청은 선택된 분기 안에서 실행하세요. 함수 등식에도
`| [x, ..xs], limit if x > limit => x`처럼 조건을 붙일 수 있습니다.
조건과 결과에서 재귀 호출을 할 때도 생성자의 직접 재귀 필드를
넘겨야 합니다. `with (ih)`, `return`, `generalizing`을 명시한
`match`에서는 각 분기의 결과에 `if test { value } else { fallback }`을
넣으세요.

## 식에서 패턴으로 값 꺼내기

한 패턴이 맞을 때와 그 외의 경우를 나누려면 `if let`을 씁니다.
다음 함수는 파일이 비어 있는 경우와 읽기에 실패한 경우를 구별합니다.
실행하면 `bytes = 0`과 `read failed`가 차례로 출력됩니다.

```jihoop run --checked
def describe(contents : Option(String)) : String =
    if let some(text) = contents
    then "bytes = " ++ showNat(lengthString(text))
    else "read failed"

def main() : Unit ! IO {
    println(describe(some("")))
    println(describe(none(String)))
}
```

이 예제에서 `text`는 `then` 뒤의 식에서만 쓸 수 있습니다. 패턴이 맞지 않으면
`else` 뒤의 식을 계산합니다. `if let [file] = args then file else ""`처럼
리스트 패턴도 쓸 수 있습니다. 파일을 읽을 때는 먼저
`let contents = readFile(path)`로 결과를 받아 `describe`에 넘기세요.
구조적 재귀를 정의할 때는 함수의 패턴별 등식이나 매개변수에 직접 적용한
`match`를 사용합니다.

`some(closed)`처럼 패턴을 중첩할 때 `closed`가 기본 생성자이거나 앞선
`data` 선언에 나온 생성자이면 해당 생성자와 일치하는지 검사합니다.
그 밖의 이름은 값을 가리키는 변수가 됩니다. 다른 모듈에서 가져온
필드 없는 생성자는 `some(closed())`처럼 쓰거나 앞에 모듈 별칭을 붙이세요.

## 작업 블록에서 요청 결과에 패턴 맞추기

블록 안에서 `if let`은 값에 패턴을 맞추거나 요청을 한 번 실행한 뒤
그 결과에 패턴을 맞춥니다. 다음 예제에서는 버퍼에 한 바이트만 들어
있으므로 `65`와 `short header`가 차례로 출력됩니다.

```jihoop run --checked
def main() : Unit ! {Alloc, State, IO} {
    with buf = bytes("A") {
        if let some(byte) = getByte(buf, 0) { println(byte) }
        if let some(word) = getU16BE(buf, 0) { println(word) }
        else { println("short header") }
    } else { exit(1u8) }
}
```

패턴 변수에는 새 이름을 쓰세요. 이 변수는 값을 바꿀 수 없고 뒤따르는 조건과
패턴이 맞은 블록 안에서 쓸 수 있습니다. 바깥에서 선언한 `var`는 어느 분기에서나
갱신할 수 있습니다. `else if let`으로 조건을 이어 쓸 수 있고, 결과 타입이
`Unit`이면 마지막 `else`를 생략할 수 있습니다. 값을 돌려줄 때는 모든
분기에서 값을 지정하세요.

## if에서 조건과 패턴 이어 쓰기

조건을 쉼표로 구분하면 왼쪽부터 차례로 검사합니다. 조건이 거짓이거나
패턴이 맞지 않으면 남은 검사를 건너뛰고 같은 `else`로 넘어갑니다.
패턴에서 꺼낸 이름은 뒤따르는 조건과 성공한 분기에서 쓸 수 있습니다.
`else`에서는 `if` 앞에서 보이던 이름만 쓸 수 있습니다.

다음 프로그램은 첫 바이트가 `P`일 때만 뒤의 두 자리를 읽고, 양수인
경우에만 그 수를 출력합니다. 실행하면 `42`가 출력됩니다.

```jihoop run --checked
def positive(text : String) : Option Nat =
    if let some(n) = parseNat(text), n > 0 then some(n) else none

theorem skipZero : positive "0" ≡ none(Nat) by refl

def main() : Unit ! {Alloc, State, IO} {
    with buf = bytes("P42") {
        if let some(tag) = getByte(buf, 0), tag == 'P',
            let some(text) = sliceBytes(buf, 1, 3),
            let some(n) = positive(text) {
            println(n)
        } else { println("invalid") }
    } else { exit(1u8) }
}
```

참과 거짓을 검사하는 식은 순수해야 합니다. 작업 블록에서는 각 `let`
조건에서 요청을 한 번 실행할 수도 있습니다. 다음 조건은 앞선 요청이 바꾼
값을 읽습니다. `then`을 쓰는 식에서는 요청 결과를 미리 받아 두세요.
[헤더 검사 예제](../../examples/checked/inspect.jihoop)는 파일 길이와
매직 넘버, 버전을 확인한 뒤에만 서비스 마스크를 읽습니다.

## 패턴이 맞는 동안 반복하기

`while let`을 쓰면 반복할 때마다 새 값을 읽고 패턴을 확인합니다.
아래 코드는 `42px`의 앞부분에서 숫자가 몇 자리인지 셉니다. `p`에서
반복을 멈추고 `42`를 출력합니다. 버퍼에 숫자만 있다면 끝에 이르렀을
때 `getByte`가 `none`을 돌려주므로 반복이 끝납니다.

```jihoop run --checked
def main() : Unit ! {Alloc, State, IO, Div} {
    with buf = bytes("42px") {
        var i : u64 = 0
        while let some(c) = getByte(buf, i), c >= '0', c <= '9' {
            i += 1
        }
        if let some(digits) = sliceBytes(buf, 0, i) { println(digits) }
    } else { exit(1u8) }
}
```

매번 첫 조건부터 다시 검사합니다. `if`처럼 순수한 불리언 식과 `let` 패턴을
섞어 쓸 수 있습니다. 각 요청은 해당 조건에 도달했을 때 한 번만 실행합니다.
조건이 거짓이거나 패턴이 맞지 않으면 뒤의 조건과 본문을 건너뛰고 반복을
끝냅니다. 예를 들어
`while let some(s) = readLineOption(), s != "" { println(s) }`은
첫 번째 빈 줄까지 읽고 그 뒤의 줄은 남겨 둡니다.

패턴으로 바인딩한 이름은 뒤따르는 조건과 본문에서만 쓸 수 있고 값을
바꿀 수 없습니다. 본문의 결과 타입은 `Unit`입니다. 반복에 필요한 `Div`와
함께 실행하지 않을 수도 있는 조건과 본문의 효과까지 모두 선언하세요.

## 버퍼 밖으로 값 복사하기

다음 프로그램을 `out/prefix.jihoop`로 저장하고 `out/jihoop out/prefix.jihoop`를
실행하세요. 프로그램은 버퍼를 해제한 뒤 `Ax`를 출력합니다.

```jihoop run --checked
def prefix() : String ! {Alloc, State} {
    with buf = bytes("ABC") {
        let ok = putByte(buf, 1, 120)
        let piece = sliceBytes(buf, 0, 2)
        if ok { valueOr(piece, "bad range") } else { "bad offset" }
    } else {
        "allocation failed"
    }
}

def main() : Unit ! {Alloc, State, IO} {
    let text = prefix()
    println(text)
}
```

`bytes(text)`는 문자열을 수정 가능한 버퍼로 복사합니다. `alloc(n)`은
0으로 채운 버퍼를 요청합니다. `n`의 타입은 `u64`이고 요청할 수 있는
크기는 0~536,870,911바이트입니다. 크기가 범위를 벗어나거나 메모리 매핑에
실패하면 필수 분기인 `else`로 넘어갑니다. 버퍼는 성공한 분기에서만
사용할 수 있으며 이 분기를 벗어나면 자동으로 해제됩니다. 컴파일러는 참조가
이 범위를 벗어나면 오류를 냅니다.

| 연산 | 결과 |
| --- | --- |
| `byteCount(buf)` | 바이트 수를 나타내는 `u64` |
| `getByte(buf, i)` | `Option(u8)`. 범위를 벗어나면 `none` |
| `putByte(buf, i, x)` | 쓰면 `true`, 범위를 벗어나면 `false` |
| `validUtf8(buf)` | 전체가 유효한 UTF-8이면 `true` |
| `putUtf8(buf, i, code)` | UTF-8로 쓴 바이트 수를 나타내는 `u64`. 스칼라 값이나 범위가 잘못되면 0 |
| `sliceBytes(buf, start, end)` | `start`부터 `end` 직전까지의 복사본을 담은 `Option(String)`. 잘못된 범위에는 `none` |
| `copyBytes(buf)` | 모든 바이트를 복사한 독립적인 `String` |
| `copyInto(dst, src)` | `src` 전체를 다른 버퍼에 복사합니다. 공간이 부족하면 `false` |
| `moveWithin(buf, to, from, count)` | 한 버퍼에서 겹치는 구간도 복사합니다. 어느 한쪽이라도 범위를 벗어나면 `false` |

`with head, body = splitAt(buf, n) { ... } else { ... }`로 복사 없이
경계 양쪽을 함께 사용할 수 있습니다. 각 부분을 따로 빌려주고 잘못된
범위를 처리하는 방법은 [버퍼 가이드](buffers.md)를 참고하세요.

`readFile(path)`는 일반 파일을 읽어 `Option(String)`을 돌려줍니다.
`createFile(path, data)`는 새 파일의 생성 여부를 `Bool`로 돌려주며 기존
파일을 덮어쓰지 않습니다. 두 연산 모두 데이터 안의 0바이트를 보존합니다.
경로는 1~4,095바이트이고 NUL을 포함할 수 없습니다. 파일 내용과
`bytes(text)` 입력의 크기 제한은 각각 16 MiB입니다.

## 원본에서 멈추기

Linux에서 `-g`를 추가하면 중단점을 효과 블록의 문장에 걸 수 있습니다.
GDB를 설치한 환경이라면 다음 명령으로 `increment`가 빌린 값을 갱신하는
6행에서 멈춥니다.

```sh
out/jihoop build --offline -g examples/checked/counter.jihoop -o out/counter
gdb -ex 'break counter.jihoop:6' -ex run out/counter
```

다른 파일에서 가져온 함수가 인라인되어도 해당 파일의 위치가 남습니다.
Jihoox에서는 `-g --target jihoox`로 빌드하면 JX64 주소를 원본 파일의
행과 바이트 열로 찾을 수 있습니다. 최적화가 없앤 문장에는 중단점을
걸 수 없습니다. 검사 모드는 생성된 임시 변수를 숨기며, 순수 계산과
`IO` 값으로 작성한 진입점은 문장마다 위치를 기록하지 않습니다.

## 증명 따로 검사하기

[서비스 권한 예제](../../examples/checked/services.jihoop)는 자식이 부모에게
받은 권한만 다시 넘길 수 있음을 증명합니다. 권한 검사 함수의 두 구현 사이에
경로를 만든 뒤 `transport`로 첫 번째 구현의 증명을 두 번째 구현에 재사용합니다.

```sh
out/jihoop check --trust-summary examples/checked/services.jihoop
out/jihoop check --cubical-proof out/services.jcube examples/checked/services.jihoop
out/jihoop check --cubical-goals out/services.jgoals examples/checked/services.jihoop
out/jproof out/services.jcube out/services.jgoals
```

신뢰 규칙 요약에는 `bv_decide`가 표시됩니다. 독립 검사기는 증명 네 개를
검사하고 `matched expected cubical goals`를 출력합니다. 증명을 내보낼 때는
진입 모듈에서 매개변수를 모두 적용한 뒤 결과 타입을 정규화하면 경로가 되는
정의를 고릅니다. 증명 하나만 확인하려면 두 내보내기 명령에
`--theorem same`을 추가하세요.

증명을 테스트로 등록하려면 `pub def test_name`의 결과 타입을 경로로
지정하세요. 테스트 명령은 선택한 파일의 모든 증명을 검사하며 입출력 같은
작업은 실행하지 않습니다. [테스트 예제](../../tests/checked/state.jihoop)의
`test_store`는 `x.* += 1`과 `x = x + 1`이 같은 갱신을 나타낸다고 증명합니다.

## Jihoox와 UEFI용으로 빌드하기

```sh
out/jihoop build --offline -O3 --target jihoox examples/checked/counter.jihoop -o out/counter.jx
out/jihoop run --offline examples/checked/inspect.jihoop -- out/counter.jx
out/jihoop build --offline -O3 --target uefi examples/checked/firmware.jihoop -o out/BOOTX64.EFI
```

헤더 검사 프로그램은 호스트에서 JX64 v1 헤더를 읽습니다. Jihoox의 `main`은
기본적으로 `IO`에 콘솔 권한(1), `Files`에 파일 권한(2)을 요청합니다.
카운터가 요청하는 값은 1이고 헤더 검사 프로그램을 Jihoox용으로 빌드하면
3입니다. 이 프로그램은 파일을 읽으므로 `--services console`만 지정하면
빌드에 실패합니다. Jihoox 로더는 전체 실행 파일을 검증하고 부모가 허용한
권한에 요청한 권한이 포함되는지 확인합니다.

[UEFI 예제](../../examples/checked/firmware.jihoop)의 진입점은
`def efi_main() : u64 ! Hardware`입니다. 시스템 테이블에서 버전을 읽고
UEFI 2 이상이면 정해진 문구를 쓴 뒤 EFI 상태 코드를 반환합니다. x86-64용
진입점은 힙을 쓰지 않는 코드와 `Hardware`, `State`, `Div`를 지원합니다.
두 펌웨어 포인터는 진입점을 연결하는 코드에서만 다룹니다.

## 검사 범위

유한한 순회에는 `Div`가 필요 없습니다. [버퍼 가이드](buffers.md)에서 부분
영역을 복사 없이 빌리고 정수를 읽는 방법을 다룹니다. [Jihoox의 자식 프로그램](checked-jobs.md)에서는
서비스 권한을 제한하고 제한 시간 안에 결과를 받습니다.

큐비컬 커널은 호출하는 쪽에서 요청한 모든 효과를 허용하는지 검사합니다.
검사 중에 프로그램의 입출력은 일어나지 않습니다. 컴파일러는 대여 범위를,
런타임은 바이트 접근 범위를 검사합니다. `jproof`는 소스의 명제를 따로 검사합니다.
실행 파일의 정확성은 코드 생성기와 런타임, 대상 플랫폼에도 달려 있습니다.

Jihoop은 [자기 소스](bootstrap.md)와 [Jihoox 커널](ecosystem.md)을 직접 빌드합니다.
[번역기 예제](../../examples/checked/translator/README.ko.md)는 일부 문법을
GNU C11로 옮기는 별도 실험입니다.
