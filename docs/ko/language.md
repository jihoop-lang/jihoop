# 언어 가이드

jihoop 소스 파일의 확장자는 `.jhp`입니다. 이 페이지의 프로그램을 하나씩
`demo.jhp`로 저장하고 `jihoop run demo.jhp`를 실행해 보세요.
첫 프로그램의 출력은 `42`입니다. [표준 라이브러리](packages.md#설치된-라이브러리)는
컴파일러와 함께 설치됩니다.

## 첫 프로그램

```jihoop run
import "@std/io.jhp" { print_int, println }

fn square(x: i64) -> i64 { x * x }

fn main() {
    let answer = square(6) + 6
    print_int(answer)
    println("")
}
```

첫 줄은 공개된 함수 두 개를 현재 모듈로 가져옵니다. `import std.io` 또는
`import "@std/io.jhp" as io`로
가져오면 `io.print_int`와 `io.println`으로 호출합니다. 모듈마다 이름 공간이
있습니다. 선언을 공개하려면 `pub`을, 가져온 이름을 다시 공개하려면
`pub import`를 씁니다. [모듈과 공개 범위](modules.md)에서 예제를 살펴보세요.

`@math` 같은 [패키지 별칭](packages.md)은 디렉터리를 지정합니다. 상대 경로는
그 경로가 적힌 파일의 디렉터리를 기준으로 합니다. 리눅스에서는 절대 경로도
쓸 수 있습니다. [타깃](targets.md)에 따라 같은 디렉터리의 다른 파일을
고르기도 합니다. 컴파일러는 같은 소스를 한 번만 읽고 순환 참조를 보고합니다.
토큰에는 원래 파일 이름과 줄 번호, 바이트 단위의 열 번호가 남습니다.

`main`의 매개변수는 생략하거나 `argc: i64` 또는 `argc: i64, argv: **u8`로
지정할 수 있습니다. 인자 개수에는 프로그램 이름도 포함됩니다. 반환한
`i64`가 종료 상태가 되며 결과 타입이 없는 `main`은 0으로 종료합니다.
리눅스에서는 [`_start`를 직접 정의](targets.md#리눅스-프로세스-진입점)할 수도 있습니다.

## 이름과 값, 표현식

아래 규칙은 일반 선언인 `fn`, `const`, `type`, `struct`에 적용합니다.
같은 파일에 `def`, `theorem`, `opaque`, [`hit`](hit.md),
[`mutual` 블록](families.md)도 쓸 수 있습니다.
이 [큐비컬 선언](cubical.md)들은 별도의 타입 검사기가 담당합니다.

- 식별자는 ASCII 영문자나 밑줄로 시작하며 그 뒤에는 숫자도 올 수 있습니다.
  한 줄 주석은 `//`로 시작하고 `/*`와 `*/`로 감싼 블록 주석은 중첩할 수 있습니다.
- 줄바꿈, 세미콜론, 닫는 중괄호로 문장을 끝냅니다. 식을 다음 줄로 이어
  쓰려면 이항 연산자를 줄 끝에 두세요. 매개변수, 필드, 인자, 패턴 분기는
  쉼표나 줄바꿈으로 구분합니다.
- 블록의 값은 마지막 식의 값입니다. 끝에 세미콜론을 쓰면 이 값을 버립니다.
  `return`으로 중간에 나갈 수 있습니다. 결과 타입을 쓰지 않은 함수도 마지막 값을 버립니다.
- `let`은 값의 복사본에 이름을 붙이고 `var`는 복사본을 수정 가능한 공간에
  둡니다. 인자를 전달할 때도 값이 복사됩니다. 포인터를 복사하면 두 포인터가
  같은 공간을 가리킵니다. 쓰기 가능한 위치는 `=`, `+=`, `-=`, `*=`로 갱신합니다.
- `if`의 조건은 불리언입니다. 두 분기에서 같은 타입의 값을 낼 수 있습니다.
  `else`를 생략하면 식의 값이 없습니다. `while`은 `break`와 `continue`를 지원합니다.

```jihoop run
import "@std/io.jhp" { print_int, println }

fn sum(n: i64) -> i64 {
    var total = 0
    var i = 1
    while i <= n {
        total += i
        i += 1
    }
    total
}

fn main() {
    print_int(sum(9))
    println("")
}
```

### 스칼라와 연산자

`i64`는 부호 있는 64비트 정수, `u8`은 부호 없는 한 바이트입니다.
`bool`은 `true` 또는 `false`입니다. 10진수와 16진수(`0x`), 8진수(`0o`),
2진수(`0b`) 리터럴의 숫자 사이에 밑줄을 넣을 수 있습니다. 정수의 기본
타입은 `i64`입니다. 범위에 맞는 정수 리터럴로 `u8`도 초기화할 수 있습니다.
`'a'`처럼 작은따옴표를 쓴 리터럴은 한 바이트입니다.

함수 인자와 반환값, 생성자 인자, 변수나 필드의 타입이 `i64`이면 `u8` 값을 그대로
넘길 수 있습니다. 예를 들어 `push(b, ' ')`로 공백 한 바이트를 추가합니다.
0에서 255까지의 값은 식을 계산한 뒤 그대로 `i64`에 들어갑니다. 값이 255인
`u8` 변수 `x`에 대해 `let n: i64 = x + 1`은 0을 저장하고
`let n: i64 = (x as i64) + 1`은 256을 저장합니다. 정수 타입이 다른 변수끼리
계산할 때는 명시적으로 변환하세요. 포인터와 제네릭 컨테이너의 타입은 그대로 유지합니다.

덧셈, 뺄셈, 곱셈은 범위를 넘으면 정해진 비트 수에 맞춰 순환합니다.
나눗셈은 0을 향해 버리고 나머지의 부호는 피제수를 따릅니다. 0으로
나누거나 `i64`의 최솟값을 `-1`로 나누면 실행 중 트랩이 발생하며
컴파일 타임 평가에서는 오류가 납니다. 시프트 횟수에는 하위 6비트만 씁니다.
`i64`를 오른쪽으로 시프트할 때는 부호를 확장합니다. 스칼라의 명시적 변환에는
`as`를 씁니다. 예를 들어 `300 as u8`은 하위 바이트만 남깁니다.

아래는 우선순위가 낮은 연산자부터 나열한 표입니다.

```text
|>
||
&&
==  !=  <  <=  >  >=
|
^
&
<<  >>
+  -
*  /  %
as
prefix -  !  ~  *  &
call, indexing, field access
```

이항 연산자는 왼쪽부터 결합합니다. 피연산자와 인자는 왼쪽부터 평가하고
`&&`와 `||`는 결과가 정해지면 나머지를 평가하지 않습니다.
`x |> f(y) |> g`는 `g(f(x, y))`를 호출하며 `x`를 한 번만 평가합니다.
일반 호출과 마찬가지로 `f`의 첫 매개변수가 `x`의 기대 타입을 정합니다.
결과의 타입 표기가 빠진 타입 인자를 채울 수는 있지만 이미 추론한
페이로드 타입을 바꾸지는 않습니다.

## 레코드와 메모리

```jihoop run
import "@std/io.jhp" { print_int, println }

struct Point { x: i64, y: i64 }

fn move_right(p: *Point) { p.x += 1 }

fn main() {
    var p = Point { x: 20, y: 0 }
    let old = p
    move_right(&p)
    print_int(old.x + p.x + 1)
    println("")
}
```

레코드 리터럴에는 각 필드의 이름과 값을 한 번씩 씁니다. 필드 순서는
자유롭습니다. 각 식은 작성한 순서대로 한 번씩 평가하며, 다음 식을 평가하기
전에 앞선 값을 복사합니다. 필드 사이는 쉼표나 줄바꿈으로 구분합니다.
타입 인자가 있으면 `Pair(i64, u8) { first: 40, second: 2 }`처럼 명시합니다.
필드를 바꾸거나 주소를 얻으려면 리터럴을 `var`에 담으세요.

`zeroed(T)`는 모든 바이트가 0인 값을 만듭니다. 레코드 필드는 자연 정렬을
지키며 선언 순서로 배치됩니다. `size_of(T)`와 `align_of(T)`의 단위는
바이트입니다. 점 연산자는 레코드 포인터를 자동으로 따라갑니다. `&place`는
쓰기 가능한 위치의 주소를 구합니다. `*p`로 포인터를 통해 읽거나 쓰고,
`p[i]`로 원소를 선택하며, `p + n`으로 원소 `n`개만큼 전진합니다.

문자열 리터럴은 0으로 끝나는 `*u8`입니다. 바이트는 읽기 전용으로
다루세요. 문자열 안에는 UTF-8을 쓸 수 있습니다. 이스케이프에는
`\n`, `\r`, `\t`, `\0`, `\\`, `\"`, `\'`, `\xNN`이 있습니다.
백틱으로 감싼 원시 문자열은 줄바꿈과 역슬래시를 그대로 보존하며 다음 백틱에서 끝납니다.
[io.jhp](../../lib/std/io.jhp)의 함수들은 첫 0 바이트에서 멈춥니다.

**포인터는 검사하지 않습니다.** 대상의 수명, 정렬, 범위를 지키고 쓰기
가능한 공간에만 기록해야 합니다. 지역 변수의 주소는 함수가 반환하면
무효가 됩니다. 컴파일러는 더 오래 쓸 데이터를 위해 [arena.jhp](../../lib/std/arena.jhp)를
사용합니다. `arena()`로 아레나를 만들고 `alloc(a, n)`으로 0으로 초기화한
메모리를 확보하며 `release(a)`로 모든 매핑을 해제합니다.

포인터 크기는 두 리눅스 타깃에서 8바이트, wasm32에서 4바이트입니다.

아레나에 0으로 채운 레코드 하나를 만들 때는 `alloc_one(Node, a)`를,
널 포인터 `n`개를 담는 배열에는 `alloc_array(*Node, a, n)`을 씁니다.
각각 `*Node`와 `**Node`를 반환합니다. 배열은 타깃의 원소 크기를 곱하기 전에
원소 수가 1 GiB 할당 한도를 넘는지 검사합니다. 원소 수는 0이어도 됩니다.
`a`를 초기화하거나 해제하면 두 포인터 모두 더 이상 사용할 수 없습니다.

배열을 늘릴 때는 포인터 `data`를 널로, 용량 `cap`을 0으로 시작합니다.
`reserve_array(a, &data, len, &cap, need)`의 `need`는 필요한 전체 칸 수입니다.
용량이 부족하면 2의 거듭제곱으로 늘리고 앞의 `len`개 원소를 복사한 뒤
남은 칸을 0으로 채웁니다. 포인터와 용량이 바뀌므로 원소의 주소는 다시
구하세요. `copy_array(dst, src, n)`은 같은 타입의 원소 `n`개를 인덱스가
작은 순서대로 복사합니다. 양쪽 모두 `n`개를 담을 공간이 있어야 합니다.

## 문자열 만들기

`equal_bytes(left, right, count)`는 중간에 0이 있어도 지정한 바이트 수만큼
비교합니다. 양쪽 모두 최소 `count`바이트를 읽을 수 있어야 합니다.

0으로 끝나는 문자열은 `std.bytes`의 `has_prefix`, `has_suffix`, `compare`로
비교합니다. 빈 접두사와 접미사는 항상 일치합니다. `compare` 결과의 부호는
바이트를 부호 없는 값으로 비교한 사전 순서를 나타냅니다. `ascii_digit`은
ASCII 숫자만 판별하고 `ascii_lower`는 ASCII 대문자만 소문자로 바꿉니다.

```jihoop run
import std.arena *
import std.io { println }

fn main() {
    let a = arena()
    let b = buffer(a)
    append_string(b, "score =")
    push(b, ' ')
    append_int(b, -42)
    println(as_c_string(b))
    release(a)
}
```

이 프로그램은 `score = -42`를 출력합니다. `as_c_string`은 `b.len`을 그대로
두고 끝에 0을 씁니다. 반환된 포인터는 버퍼를 다시 수정하기 전까지 유효합니다.
중간에 0이 들어갈 수 있는 바이너리 데이터에는 `append(b, data, count)`와
`write_all(fd, b.data, b.len)`을 사용하세요. 복사본은
`substring(a, b.data, b.len)`으로 만듭니다.

`int_string(a, value)`는 아레나에 10진 문자열을 만듭니다. 잠깐 사용할 때는
`std.bytes.IntBuffer` 지역 변수의 주소를 `format_int`에 넘기세요. 결과는
그 변수 안을 가리킵니다. 세 정수 변환 함수 모두 부호 있는 64비트 정수의
전체 범위를 처리합니다.

## 인라인 어셈블리

네이티브 타깃의 `asm` 식에는 입력 레지스터와 실행할 명령어를 쓰고, 결과를
얻으려면 마지막에 출력 레지스터 하나를 지정합니다. 이 x86-64 함수는
인자의 두 배를 반환합니다.

```text
fn twice(n: i64) -> i64 {
    asm {
        in rax = n
        add rax, rax
        out rax
    }
}
```

[AArch64 구현](../../examples/native/double.aarch64.jhp)에서는
`in x1 = n`, `add x0, x1, x1`, `out x0`을 씁니다. 두 아키텍처용으로
빌드하려면 [타깃별 파일](targets.md)을 `include`로 불러오세요.

- `in`에는 `i64`, `u8`, `bool` 또는 포인터 타입의 식을 씁니다. 컴파일러는
  입력식을 위에서부터 한 번씩 평가해 값을 복사한 뒤 레지스터에 한꺼번에
  배치합니다. 같은 레지스터를 입력으로 두 번 지정할 수 없습니다.
- 줄바꿈이나 세미콜론으로 명령어를 구분합니다. 명시적으로 읽는 레지스터에는
  앞서 입력이나 명령어로 값을 써야 합니다. 마지막에 `out`을 쓰면 결과는
  `i64`이고 생략하면 값이 없습니다.
- 컴파일러는 모든 블록에 메모리 쓰기 같은 부수 효과가 있다고 가정합니다.
  주소의 유효성과 운영체제의 레지스터 규약은 작성자가 책임집니다.
  라벨, 점프, 함수 호출, 스택 조작은 지원하지 않습니다.

| 타깃 | 레지스터 | 명령어 |
| --- | --- | --- |
| x86-64 | `rax rcx rdx rdi rsi r8 r9 r10 r11` | `mov add sub imul and or xor shl sar neg not nop pause syscall ud2` |
| AArch64 | `x0`부터 `x12`까지 | `mov add sub mul and orr eor lsl asr neg mvn ldr str ldar stlr nop yield svc brk` |

피연산자는 64비트입니다. 메모리를 읽을 때는 `mov rax, [rdi]` 또는
`ldr x0, [x1]`을, 쓸 때는 `mov [rdi], rax` 또는 `str x0, [x1]`을 씁니다.
시프트 횟수를 상수로 쓸 때는 0부터 63까지 허용합니다. AArch64 즉시값 앞에는
`#`을 붙일 수 있습니다. x86-64의 `syscall`은 `rcx`와 `r11`을 덮어쓰므로
다시 값을 쓴 뒤에 읽어야 합니다. `comptime`과 wasm32에서는 인라인
어셈블리를 쓸 수 없습니다.

`import "@std/prelude.jhp" *`로 모든 타깃에서 입출력과 메모리 할당을
사용할 수 있습니다. [리눅스 함수](../../lib/libjihoop/linux.jhp)는
[타깃별 어셈블리 코드](../../lib/libjihoop/crt.jhp)를 호출합니다. 기존의
`syscall(number, ...)`도 이 코드를 거칩니다. 번호 뒤에 정수나 포인터 인자를
최대 여섯 개까지 받으며 남는 자리는 0으로 채웁니다. Wasm은 WASI를 사용합니다.

## 합 타입과 패턴

```jihoop run
import "@std/io.jhp" { print_int, println }

type Token = End | Number(i64) | Pair(i64, i64)

fn score(t: Token) -> i64 {
    match t {
        End => 0
        Number(n) => n
        Pair(a, b) => a + b
    }
}

fn main() {
    print_int(score(Pair(19, 23)))
    println("")
}
```

생성자가 만드는 값에는 태그와 가장 큰 페이로드를 담을 수 있는 공간이
포함됩니다. 암묵적인 메모리 할당은 없습니다. 재귀 자료구조에는
[tree.jhp](../../examples/tree.jhp)처럼 포인터를 명시하세요.

`match`는 대상을 한 번만 평가합니다. 컴파일러는 생성자 이름과 인자 수,
바인딩 중복, 결과 타입, 빠진 경우를 검사합니다. `_` 패턴은 나머지 생성자를
처리합니다. 페이로드를 사용하지 않을 때도 `_`로 받을 수 있습니다.
중첩된 합 타입은 `match`를 한 번 더 사용합니다. 생성자는 정의한 모듈 안에서 이름을
공유합니다. Option 모듈을 `opt`로 가져왔다면 패턴에 `opt.Some(n)`을 쓸 수 있습니다.

## 컴파일 타임 실행

```jihoop run
import "@std/io.jhp" { print_int, println }

const SIX = 2 * 3

fn twice(n: i64) -> i64 { n + n }

fn main(argc: i64) {
    let base = comptime { twice(SIX) + 28 }
    print_int(base + twice(argc))
    println("")
}
```

컴파일러는 `const`의 초기화 식과 명시적인 `comptime` 식을 평가합니다.
계산 전체를 포함하려면 괄호나 블록으로 묶으세요. 위에서는 `base`를
40으로 미리 계산하고 실행할 때 `argc`를 읽습니다.

계산 안에서 지역 바인딩과 반복문, 재귀 호출, 패턴 매칭을 쓸 수 있습니다.
지역 레코드와 그 안에 중첩된 레코드의 필드도 읽고 쓸 수 있습니다.
다음 계산은 레코드를 값으로 돌려줍니다.

```jihoop run
import "@std/io.jhp" { print_int, println }

struct Pair(A, B) { first: A, second: B }

const DATA = comptime {
    var p = Pair(i64, u8) { first: 39, second: 2 }
    p.first += 1
    p
}

fn main() {
    print_int(DATA.first + DATA.second as i64)
    println("")
}
```

이 식은 바깥 함수의 런타임 지역 변수를 읽을 수 없습니다. 시스템 호출,
문자열 주소, 포인터를 통한 메모리 접근도 사용할 수 없습니다. 결과에
포인터 타입이 포함되어서도 안 됩니다. 평가 한 번당 명령어, 프레임 슬롯,
복사한 워드를 합쳐 100만 단위까지 허용하고 호출 깊이는 128로 제한합니다.
상수 사이의 순환 의존성과 아직 완성되지 않은 함수 본문은 오류입니다.

## 타입과 함수를 인자로 전달하기

```jihoop run
import "@std/io.jhp" { print_int, println }
import "@std/option.jhp" { Option, Some, map, value_or }

fn double(n: i64) -> i64 { n * 2 }

fn main() {
    let x: Option(i64) = Some(21)
    let answer = x |> map(double) |> value_or(0)
    print_int(answer)
    println("")
}
```

`type Option(T) = None | Some(T)`는 합 타입족을 정의합니다. 레코드와
합 타입은 타입 매개변수를 여러 개 가질 수 있습니다. `Pair(i64, u8)`처럼
순서대로 타입을 넘기면 됩니다. `Some(21)`의 타입은 `Option(i64)`입니다.
페이로드가 없는 생성자는 `let x: Option(i64) = None`처럼 기대 타입을
이용하거나 `Option(i64).None`처럼 타입을 직접 지정할 수 있습니다.

제네릭 함수 앞에는 `comptime T: type, comptime U: type` 같은 매개변수를
여러 개 둘 수 있습니다. 앞부분의 타입 인자만 직접 지정해도 됩니다.
`map(i64, Some(21), double)`에서는 출력 타입을 추론합니다. 컴파일러는
일반 인자를 앞에서부터 사용하고 이어 마지막에 전달한 함수의 시그니처를
살핍니다. 그래도 비어 있는 부분은 기대 결과 타입으로 채울 수 있습니다.

생성자 인자의 페이로드만으로 타입을 알 수 없을 때 콜백이 단서를 줄 수
있습니다. `even`이 `i64`를 받아 `bool`을 돌려주면 `map(None, even)`과
`None |> map(even)`의 결과는 모두 `Option(bool)`입니다. `null`만으로는
타입 정보가 주어지지 않습니다. 실제 사용하는 구체적인 인스턴스마다
본문의 타입을 한 번 검사합니다.

마지막 매개변수로 이름 있는 함수를 받을 수 있습니다.
[map](../../lib/std/option.jhp)의 `comptime f: fn(T) -> U`는 원소 타입을
바꿀 수 있습니다. 시그니처가 맞는 함수를 넘기면 컴파일러가 모든 타입
인자와 함수의 정체성에 따라 특수화한 뒤 직접 호출을 생성합니다.
콜백은 런타임 환경을 담지 않습니다. [콜백 테스트](../../tests/callback.jhp)에는
인자 두 개를 받는 함수를 전달하고 콜백을 다른 함수를 거쳐 넘기는 예도 있습니다.

## 값 또는 오류 반환하기

[Result](../../lib/std/result.jhp)는 `type Result(T, E) = Ok(T) | Err(E)`를
정의합니다. 변수, 인자, 함수 결과의 타입 표기로 두 타입을 지정할 수 있습니다.
`Ok(42)`만 쓰면 오류 타입이 정해지지 않습니다. 이때는 `Result(i64, u8).Ok(42)`처럼
생성자 앞에 타입을 명시하세요.

```jihoop run
import "@std/io.jhp" { println }
import "@std/result.jhp" { Ok, Result, map_ok, result_or }

fn even(n: i64) -> bool { n % 2 == 0 }

fn main() {
    let parity: Result(bool, *u8) = Ok(42) |> map_ok(even)
    if result_or(parity, false) { println("42") }
}
```

여기서는 `42`가 입력 타입 `i64`를 결정하고 `even`은 `bool`을 반환하며
타입 표기가 오류 타입 `*u8`을 채웁니다. 같은 표기를 사용하면 일반 호출
`map_ok(Ok(42), even)`도 동작합니다. 표기를 빼면 오류 타입이 미정으로 남습니다.

콜백은 성공한 경우에만 실행합니다. 오류를 변환할 때는 `map_err`를,
같은 오류 타입으로 실패할 수 있는 다른 함수를 호출할 때는 `and_then`을
쓰세요. `is_ok`와 `is_err`는 불리언을 반환합니다. `result_or`의 기본값은
호출 전에 평가합니다. [나눗셈 예제](../../examples/result.jhp)는 두 경로를
패턴 매칭으로 처리합니다.
