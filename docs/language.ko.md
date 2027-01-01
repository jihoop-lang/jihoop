# Jihoop 0.32로 프로그램 만들기

[English](language.md) · [모듈](modules.ko.md) · [증명 전술](tactics.ko.md) · [메모리](memory.ko.md) · [컴파일러](../compiler/) · [소스 빌드](bootstrap.ko.md)

프로그램은 값을 정의합니다. 정리는 그 값의 성질을 타입으로 표현하고
증명한 정의입니다. 다른 식을 계산할 때는 정리의 내용을 펼치지 않습니다.
컴파일러 소스도 같은 큐비컬 타입 검사기를 통과합니다.

## 첫 프로그램

저장소 루트에서 [인사 예제](../examples/hello.jhl)를 실행해 봅시다.
Linux와 Apple Silicon에서는 `./bootstrap/stage1`로 `out/jihoop`을
만듭니다. Windows에서는 `.\bootstrap\stage1.ps1`을 실행하세요. 설치용
패키지를 받았다면 아래 `out/jihoop` 자리에 `bin` 폴더의 실행 파일을 씁니다.

```jhl
import "@std/console.jhl" as Console

def greeting(name: Bytes): Bytes =
    "Hello, " ++ (if len(name) == 0 then "Jihoop" else name) ++ "!"

theorem helloAda(): Path(Bytes, greeting("Ada"), "Hello, Ada!") = refl

def main() = do
    let name ← Console.readLine()
    Console.println(greeting(name))
```

```sh
out/jihoop check examples/hello.jhl
out/jihoop eval 'greeting("Ada")' examples/hello.jhl
printf 'Ada\n' | out/jihoop run examples/hello.jhl
out/jihoop prove examples/hello.jhl
```

`check`가 성공하면 아무것도 출력하지 않습니다. `eval`은 `"Hello, Ada!"`를
보여 줍니다. `run`은 인사말과 줄바꿈을 출력합니다. 정리를 그대로 둔 채
인사말을 바꾸면 검사기가 서로 다른 두 값을 보여 줍니다.

`++`는 바이트열을 잇습니다. `do`는 블록의 나머지 부분을 앞 함수에
콜백으로 넘깁니다. `←`와 `<-`를 모두 쓸 수 있습니다. 이 예제의 결과는
[Process](tool.ko.md)입니다. 생성된 실행 코드가 요청을 처리합니다.
`greeting`은 터미널 없이 계산할 수 있는 함수입니다. 콜백 안에 담긴 값도
일반 식에 쓰인 값과 같은 [수명 규칙](memory.ko.md)을 따릅니다.

## 프로젝트 빌드

```sh
out/jihoop run examples/closure.jhl
out/jihoop build -o out/answer examples/closure.jhl
out/answer
out/jihoop build --target aarch64-linux -o out/answer-arm examples/closure.jhl
```

로컬에서 실행한 두 프로그램은 모두 `42`를 출력합니다. `build`는 기본으로
현재 호스트용 실행 파일을 만듭니다. Windows, macOS와 부팅 이미지의 이름은
[타깃 안내](targets.ko.md)를 참고하세요. `-o`에는 새 경로를 지정합니다.
출력 경로와 프로젝트의 출력 설정이 모두 없으면 결과를 표준 출력으로
보냅니다. 셸에서 `>`를 쓰면 컴파일러 시작 전에 기존 파일이 잘릴 수 있습니다.

진입 파일을 지정하면 그 파일에서 가져오는 모듈을 따라갑니다.
[파일 모듈](modules.ko.md)에서 비공개 이름, 별칭, 다시 내보내기를
다룹니다. 파일을 모두 지정하려면 `--` 뒤에 목록을 넣습니다. 가져오기와
공개 여부를 지정하지 않은 일반 파일들은 이름 공간을 공유합니다. 뒤에서
정의하는 함수를 앞에서 사용해도 됩니다. 진입 파일을 생략하면 `check`는
`jihoop.project`에서 진입점을 찾고, 없으면 표준 입력을 읽습니다. 소스에
오류가 있으면 파일 이름과 줄 번호, 바이트 단위 열 번호를 표준 오류로
보내고 상태 1로 종료합니다.

진입 파일 자리에 `-` 하나를 쓰면 프로젝트 안에서도 표준 입력으로
코드를 받습니다. 상대 경로는 현재 폴더 기준으로 해석합니다. 프로젝트의
패키지 설정은 유지하고 기본 진입 파일과 출력 경로는 건너뜁니다.

```sh
printf 'def main(): Bytes = "42\\n"\n' | out/jihoop run -
printf 'theorem twice(): Path(U64, 21 + 21, 42) = refl\n' | out/jihoop prove -
```

`check`, `prove`, `build`, `run`, `object`, `header`, `verify`에서 이 방식을
지원합니다. 컴파일러가 표준 입력을 끝까지 읽으므로 프로그램이 입력을
받아야 할 때는 소스 파일 이름을 지정하세요. `run - -- Ada`처럼 인자를
넘길 수 있습니다. 소스 잠금에는 디스크에 저장된 파일이 필요합니다.

## 라이브러리 사용하기

[컬렉션 예제](../lib/data/README.ko.md)는 입력 순서대로 줄별 출현 횟수를
셉니다. [텍스트 예제](../lib/text/README.ko.md)는 UTF-8을 검증하고
유니코드 스칼라 수를 셉니다.

```sh
printf 'red\nblue\nred\n' | out/jihoop run examples/collections.jhl
printf '한글🙂' | out/jihoop run examples/utf8.jhl
out/jihoop run examples/slots.jhl
out/jihoop run examples/ring.jhl
```

[슬롯 예제](indexed.ko.md)는 불리언 인덱스로 빈 슬롯과 초기화된 슬롯을
구분합니다. [환 전술](ring.ko.md)은 가환환 등식의 증명을 만듭니다. 기존
순수 `.jhp` 프로젝트에서 지원하는 부분은 [`jihoop port`](port.ko.md)로
독립된 `.jhl` 소스 트리로 변환할 수 있습니다.

## 함수와 증명

```jhl
def plus(x: U64): U64 -> U64 = λ y: U64 => x + y
def twice(f: U64 -> U64, n: U64): U64 = f(f(n))
def identity(A: Type, x: A): A = x

def checked(n: U64): Sigma(x: U64, Path(U64, x, n)) =
    (n, refl)

def answer(): U64 = fst(checked(twice(plus(20), identity(U64, 2))))
theorem answerIs42(): Path(U64, answer(), 42) = refl
```

`plus(20)`은 20을 기억하는 함수를 돌려줍니다. `twice`는 그 함수를 두 번
적용합니다. `checked`는 결과와 그 결과가 입력과 같다는 증명을 묶고,
`fst`로 값을 꺼냅니다. 마지막 정리에서 42를 41로 바꿔서 검사해 보세요.

람다는 `λ` 또는 `\`, 화살표는 `→` 또는 `->`로 씁니다. 함수는 `f(x)(y)`나
`f(x, y)`로 적용합니다. 앞쪽 인자만 넘겨 나머지 인자를 받는 함수를 만들 수 있습니다.
지역 값은 `let x = 식 in 본문`, 분기는 `if 조건 then 식 else 식`으로
씁니다. 이름에는 ASCII를 사용하고 한 줄 주석은 `//`로 시작합니다.

`Type`은 `Type(0)`이며 그 타입은 `Type(1)`입니다. `Pi(x: A, B)`는
결과 타입 B가 인자 x에 의존할 수 있는 함수 타입입니다. `Sigma(x: A, B)`는
두 번째 값의 타입이 첫 번째 값에 의존할 수 있는 쌍입니다.
`Path(A, x, y)`는 A 안에서 x와 y를 잇는 경로입니다. 양 끝이 계산으로
같아지면 `refl`로 증명할 수 있습니다.

[암시적 인자](implicit.ko.md)로 타입과 경로의 끝점을 추론할 수 있습니다.
[우주 매개변수](../examples/levels.jhl)는 자연수 수준을 나타냅니다.
`def id.{u}[A: Type(u)](x: A): A = x`를 정의하면 `id(true)`에는 수준 0을,
`id(Bool)`에는 수준 1을 추론합니다. `Type(u)`의 타입은 `Type.{u+1}`입니다.
입력과 출력 타입의 수준이 `u`, `v`이면 함수 타입의 수준은 `max(u,v)`입니다.
필요하면 `id.{1}[Type](Bool)`처럼 명시할 수 있습니다. 수준은 실행 시 지워집니다.

```jhl
data Empty = {}
def absurd[A: Type](e: Empty): A = match e with end
opaque twice(x: U64): U64 = x + x
theorem doubleNeg(b: Bool): Path(not(not(b)), b) by decide
theorem sym[A: Type, x: A, y: A](p: Path(x, y)): Path(y, x) by { rw p; refl }
```

분기가 없는 패턴 매칭에는 기대 타입이나 반환 타입을 지정하는 `motive`가 필요합니다.
`opaque`의 본문은 검사하고 실행할 수 있지만 타입 비교 시에는 펼치지 않습니다.
증명 블록에서 `intro`로 인자를 도입하고 `cases b`로 불리언의 두 경우를 나눕니다.
`rw p` 또는 `rw <- p`로 경로를 따라 식을 바꾼 뒤 `exact e`나 `refl`로 마칩니다.
`decide`는 반사성을 시도하고 각 분기에서 불리언을 최대 여덟 번 나눕니다.
생성한 증명 항도 커널이 검사합니다. `?`를 쓰면 현재 문맥과 목표를 볼 수 있으며
구멍이 남아 있으면 컴파일에 실패합니다.

`path i => 본문`은 구간의 차원 변수 i에 대한 경로입니다. `papp(p, i)`로
경로를 적용합니다. `i0`, `i1`, `rev`, `meet`, `join`으로 차원식을 구성하면
커널이 양 끝에서의 값을 확인합니다. 차원 변수를 Bool로 분기할 수는 없습니다.
`PathP`에서는 경로를 따라 타입이 달라질 수 있습니다. `comp`와 `hcomp`는
시작면과 옆면, 서로 겹치는 부분에서 값이 맞는지 검사합니다.
[큐비컬 예제](../examples/cubical.jhl)는 불리언 반전의 역함수 법칙을 증명하고,
`ua`로 타입 사이의 경로를 만듭니다. 생성된 실행 파일에서도 이 경로를 따른
`transport`가 실제로 불리언을 뒤집습니다.

[역방향 전송 라이브러리](../lib/paths.jhl)는 `Type` 안의 경로에서 동치를
만듭니다. [왕복 법칙](../lib/path_laws.jhl)은 임의의 경로 `p`에 대해
`ua(pathToEquiv(A, B, p))`가 `p`와 같고, 반대쪽으로 왕복하면 두 함수의
결과가 모든 입력에서 같음을 증명합니다. 기본 `Equiv`에는 두 역함수 법칙의
증명도 들어 있습니다. 이 정리들은 임의로 고른 증명들 사이의 동일성까지
주장하지 않습니다. [바이트 순서 변환 예제](../examples/inverse.jhl)는
양방향을 모두 계산해 `YX XY`를 출력합니다.

```sh
out/jihoop check lib/path_laws.jhl
out/jihoop build -o out/inverse examples/inverse.jhl
printf 'XY' | out/inverse
```

### 모든 우주 수준에서의 유니밸런스

[동치 라이브러리](../lib/equivalence.jhl)는 섬유의 수축 가능성으로 동치를
정의합니다. 함수 `f : A -> B`와 임의의 `y : B`에 대해 섬유
`Sigma(x: A, Path(B, f(x), y))`의 중심과 그 중심에서 섬유의 모든 점으로
가는 경로를 줍니다.

[유니밸런스 정리](../lib/univalence.jhl)는 타입 사이의 경로를 전송
함수와 그 동치 증명으로 보내는 사상 자체가 동치임을 보입니다. 구체적으로
임의의 `A, B : Type(u)`와 `e : Equivalence(A, B)`에 대해 아래 타입이
수축 가능함을 증명합니다.

```jhl
Sigma(p: Path(Type(u), A, B), Path(Equivalence(A, B), pathToEquivalence(A, B, p), e))
```

이 타입은 `Type(u+1)`에 속합니다. 증명은 커널에 있는 Glue와 `ua`의 계산
규칙을 사용합니다. [핀 예제](../examples/univalence.jhl)는 중심과 수축 경로를
증명에 사용합니다. 실행할 때는 실제로 계산되는 함수와 그 역함수를 씁니다.
입력 `1`은 `low 1`로 출력됩니다.

```sh
out/jihoop build -o out/pin examples/univalence.jhl
printf 1 | out/pin
```

### 실행 중의 고차 경로

[원 예제](../examples/circle.jhl)는 점 `circleBase()`와 그 점에서 출발해 다시
돌아오는 경로 `circleLoop()`를 가진 고차 귀납 타입을 사용합니다. `circleRec`과
`circleInd`는 점에서의 값과 그에 맞는 경로를 함께 검사합니다. 예제에서는
원을 한 바퀴 돌면 불리언 값이 뒤집히고, 두 바퀴 돌면 원래 값을 얻음을 증명합니다.

[채널 예제](../examples/paths.jhl)는 실행 중에 경로를 고릅니다. 우주 안의
경로는 정방향과 역방향 함수를 모두 가집니다. 입력이 비면 양방향에서
빨간색을 유지합니다. 입력이 있으면 정방향은 녹색, 역방향은 파란색입니다.
[Kan 합성 예제](../examples/kan.jhl)는 세 함수를 적용하는 순서를 검사합니다.

원 예제에서 입력이 `0`으로 시작하면 상수 경로를 고르고, 빈 입력이면
원을 한 바퀴 돕니다. [코드 생성 전 단계](../compiler/lower_choice.jhl)에서
두 경로의 작용을 각각 계산하고 경로 증명을 지웁니다. 실행할 때는
입력에서 얻은 불리언으로 분기합니다. [함수나 쌍 안의 경로](../tests/choices.jhl)를
고를 때도 같은 원리를 적용합니다.

지역 변수로 고른 경로를 바로 `transport`에 사용하거나, 첫 번째 값 인자가
경로이고 본문이 `transport`인 `def`에 전달할 수 있습니다. 두 경우 모두
각 선택지의 작용을 실행 가능한 코드로 바꿀 수 있어야 합니다. 계산이
남아 있는 고차 연산이나 불투명한 `theorem`을 실행할 우주 경로로 쓰면
빌드가 거부됩니다. 실행할 경로는 `def`로 정의하세요.

## 분기 조건의 증명

```jhl
def checkedAt(b: Bytes, i: U64, h: Path(Bool, i < len(b), true)): U64 =
    at(b, i)

def lookup(b: Bytes, i: U64): U64 =
    if i < len(b) as h then checkedAt(b, i, h) else 256
```

`if test as h then yes else no`에서 참인 분기에는
`h : Path(Bool, test, true)`를, 거짓인 분기에는
`h : Path(Bool, test, false)`를 줍니다. 각 분기에서 얻은 증명을 사용해
함수의 전제 조건을 만족시킬 수 있습니다. 분기 밖으로 나오는 추론된 타입에는
지역 증명의 이름이 남을 수 없습니다. 생성되는 기계어에는 일반 분기만 필요합니다.

결과 타입까지 조건에 의존할 때는 `if test motive P then yes else no`를
사용합니다. 각 분기의 타입은 `P(true)`와 `P(false)`이고 전체 식의 타입은
`P(test)`입니다. 둘을 함께 쓸 때는 `as h motive P` 순서로 씁니다.

## 귀납 자료형

```jhl
data Tree(A: Type) = Leaf(value: A) | Fork(left: Tree(A), right: Tree(A))

def sum(t: Tree(U64)): U64 =
    match t with
        Leaf(x) => x,
        Fork(l, r) => sum(l) + sum(r)
    end
```

`Leaf(U64, 21)`처럼 생성자에는 타입 인자를 명시합니다. 패턴은 실제 필드만
받습니다. 생성자마다 분기를 정확히 하나씩 작성해야 하며 순서는 자유롭습니다.
[트리 예제](../examples/tree.jhl)는 원소 타입을 바꿀 수 있는 함수 `map`을
정의합니다. [귀납법 예제](../examples/induction.jhl)는 자연수를 직접 정의하고
오른쪽 항등원 법칙과 덧셈의 결합법칙을 증명합니다. 이때
`match n motive (λ k: Nat => ... ) with ... end`에서 `motive`가 각 생성자에
따른 결과 타입을 결정합니다. [안전한 바이트 접근](../examples/safe_byte.jhl)에서는
인덱스를 그 값이 해당 메모리의 범위 안에 있다는 증명과 묶습니다.

[전송 예제](../examples/transport.jhl)에서는 함수와 의존쌍에 대한 합성을
계산합니다. 함수의 인자는 정의역 경로를 거꾸로 따라갑니다. 의존쌍의 두 번째
성분은 첫 번째 성분의 중간값에 맞는 타입을 따라갑니다.

[리스트와 귀납적 자료형](../examples/transport_data.jhl)의 경우 각 생성자의
필드가 사용하는 매개변수를 따라 값을 옮깁니다. 예제는 실행 중 입력으로
결정되는 불리언을 중첩된 패킷과 리스트 안에서 반전합니다.

입력에 따라 생성자가 달라지면 [자료형별 변환 함수](../compiler/lower_map.jhl)를
생성합니다. 각 타입 인자에 적용할 함수를 클로저에 담습니다. 리스트는 꼬리
재귀로 두 번 순회합니다. [신호 예제](../examples/transport_runtime.jhl)는
문자 0과 1로 이루어진 입력을 동치에 따라 반전합니다.
[역방향 Glue 예제](../examples/reverse_glue.jhl)는 값을 다시 포장한 결과가
원래 값과 계산만으로 같아지지 않을 때 역함수 법칙의 경로를 사용합니다.

## 작은 컴파일러의 정확성 증명

[스택 컴파일러](../examples/verified_stack.jhl)는 수식을 스택 프로그램으로
번역합니다. 귀납법으로 임의의 수식 `e`, 뒤에 이어질 프로그램 `k`, 초기 스택
`s`에 대해 다음 등식을 증명합니다.

```text
execute(emit(e, k), s) = execute(k, Push(evaluate(e), s))
```

두 귀납 가설을 큐비컬 합성으로 연결합니다. 기계에서 피연산자의 순서를
바꾸면 증명이 실패합니다. 이 정리는 예제의 수식 컴파일러에 관한 것입니다.
네이티브 백엔드에 대해서는 [명령어 증명](../proof/README.md)이 따로 있습니다.

## 종료하는 재귀

서로 재귀 호출하는 함수 묶음에서는 타입 인자 다음에 오는 첫 값 인자가 모든 내부 호출에서 작아져야 합니다.
0보다 큰 `U64`는 1을 빼거나 2 이상의 상수로 나누거나, 실제 이동량이 0이
아닌 상수만큼 오른쪽으로 시프트할 수 있습니다. 비어 있지 않은 리스트는
`tail`을 넘길 수 있습니다. 0에서 1을 빼면 최댓값으로 돌아가고 빈 리스트의
꼬리는 여전히 비어 있으므로, 커널이 해당 분기에서 감소를 확인해야 합니다. 귀납 자료형을 분해하면 생성자에서 꺼낸 더 작은 값으로 재귀 호출할 수 있습니다.

```jhl
def fill(n: U64, b: Bytes): Bytes =
    if n == 0 then b else fill(n - 1, store(b, n - 1, n + 64))

def main(input: Bytes): Bytes = cat(fill(len(input), input), input)
```

`abc`를 입력하면 `ABCabc`를 얻습니다. 함수가 반환한 새 값과 원본을 함께
사용할 수 있습니다. [사용 분석](../compiler/x64ownership.jhl)을 통해 다른 코드가
볼 수 없는 버퍼를 찾으면 반복할 때마다 기계어 쓰기 한 번으로 갱신합니다.

## 기계어와 입출력

| 표현 | 의미 |
| --- | --- |
| `U64` | 2⁶⁴를 법으로 하는 부호 없는 정수. 0으로 나눌 때 몫과 나머지는 모두 0이고 시프트는 이동량의 하위 6비트를 사용합니다. |
| `Bool` | `true`, `false`, `not`, 단락 평가 논리 연산 |
| `Bytes` | 길이가 있는 불변 바이트열. 0도 보존합니다. 문자열에서 `\xNN`, `\n`, `\r`, `\t`, `\\`, `\"`를 쓸 수 있습니다. |
| `len(b)`, `at(b,i)` | 길이와 바이트 읽기. 범위를 벗어나면 읽은 값은 0입니다. |
| `byte(x)`, `store(b,i,x)` | 하위 8비트를 사용합니다. 범위를 벗어난 쓰기는 원본을 돌려줍니다. |
| `slice(b,i,n)`, `a ++ b` 또는 `cat(a,b)`, `same(a,b)`, `joinBytes(xs)` | 가능한 범위만 잘라내기, 연결, 내용 비교, 여러 바이트열 연결 |
| `List[A]` | `nil[A]()`, `cons(x,xs)`, `empty(xs)`, `tail(xs)`, `headOr(xs,기본값)` |
| `record R(a: A, b: B)` | 엄격히 양인 불변 필드. `R(a,b)`로 만들고 `r.a`로 읽습니다. |

간단한 `main`은 인자를 생략하거나 표준 입력 `Bytes`를 받습니다. 그 뒤에
실행 파일 이름을 뺀 인자 목록 `List[Bytes]`와 [타깃 식별자](targets.ko.md)
`U64`를 차례로 추가할 수 있습니다. 반환값은 종료 코드 `U64`, 표준 출력
`Bytes` 또는 `record Output(status: U64, stdout: Bytes, stderr: Bytes)`입니다.
[바이너리 프레임](../examples/frame.jhl)은 실패를 반환하는 예입니다.

[입출력 요청](tool.ko.md)을 돌려주는 `main`은 인자를 생략하거나
`List[Bytes]`, 또는 `List[Bytes]`와 `U64`를 받습니다. 생성한 실행 코드가
입출력을 처리합니다. 계산 중에 숨겨진 프로세스 상태를 읽지 않습니다.

### 파일을 값으로 받기

호출자가 여러 파일을 한 번에 지정하는 도구에는 아래 형태도 쓸 수 있습니다.
첫 입력을 그대로 반환합니다. 목록이 비어 있으면 빈 바이트열을 반환합니다.

```jhl
record Source(name: Bytes, contents: Bytes)
record Output(status: U64, stdout: Bytes, stderr: Bytes)
def main(files: List[Source], args: List[Bytes], machine: U64): Output =
    let file = headOr(files, Source("", "")) in
    Output(0, file.contents, "")
```

파일 이름은 호출자가 정합니다. 실행 코드는 첫 `--` 앞에서 `-o 새경로`를
빼고 나머지를 실행 인자로 넘깁니다. 그 뒤의 인자는 `-o`를 포함해 모두 입력
파일 이름입니다. `--` 뒤가 비면 빈 목록을 받습니다. `--`를 생략하면 이름이
비어 있는 파일 하나에 표준 입력을 담아 넘깁니다. 단독 옵션 `--help`나
`--version`에는 표준 입력을 기다리지 않고 빈 목록을 넘깁니다. 이 규칙은
위 형태의 진입점에만 적용합니다.

`-o`가 있을 때 함수가 실패를 반환하면 출력 파일을 만들지 않습니다. 읽기 실패는
66, 새 파일 생성 실패는 73, 결과 쓰기 실패는 74로 종료합니다. 쓰기 도중
실패하면 새 파일에 일부 내용이 남을 수 있습니다. `-o`를 중복 사용하거나
경로가 없으면 2로 종료합니다. 반환하는 `Output`으로 다른 파일을 열도록
요청할 방법은 없습니다.

## 비트 폭을 검사하는 워드

[Word(n)](../lib/width.md)은 U64 값과 두 가지 증명을 묶습니다. 폭이 1~64이고
하위 n비트만 취해도 값이 그대로라는 증명입니다. `exactWord`는 두 증명을 모두
요구합니다. `truncateWord`는 하위 비트를 취하고, `checkedWord`는 범위를
벗어난 경우를 구별해 반환합니다. 축소와 부호 확장, 영 확장은 변환 방향도
검사합니다. [온도 센서 예제](../examples/width.jhl)는 12비트 부호 있는 값을
읽습니다. 다음 입력은 `-10.1250 C`로 표시됩니다.

```sh
out/jihoop build -o out/sensor examples/width.jhl
printf '\365\340' | out/sensor
```

## 자연수에서 증명한 덧셈과 뺄셈

[비트 연산](../lib/bits.jhl)은 길이가 유한한 두 비트열을 자릿수별로 처리합니다.
[증명](../lib/bits_laws.jhl)에서는 비트열의 값을 귀납적으로 정의한 자연수로
해석합니다. 비트 폭 n, 입력값 x와 y, 들어오는 비트 c, 나가는 플래그 f에
대해 다음 등식이 성립합니다.

- 덧셈에서 `합 + f × 2ⁿ = c + x + y`
- 뺄셈에서 `x + f × 2ⁿ = c + 차 + y`

두 귀납 증명은 폭이 0인 경우도 포함합니다. 아래 입력의 합은 `1000`에
올림 1이고 차는 `1110`에 빌림 1입니다. 이 증명은 비트 단위로 계산하는
알고리즘에 관한 것입니다. 레지스터 명령어의 증명은 아래에서 다룹니다.

```sh
out/jihoop build -o out/ripple examples/ripple.jhl
printf '1011 1101\n' | out/ripple
```

## 상위 워드까지 구하는 곱셈

[자연수 모델](../lib/product.jhl)은 양의 기수 b에 대해 두 수를 각각
`xl + b × xh`와 `yl + b × yh`로 나타냅니다. `exactProduct`는 곱의 하위 값
lo, 상위 값 hi, 남은 거리 d와 함께 두 등식의 증명을 반환합니다.

- `lo + b² × hi = (xl + b × xh) × (yl + b × yh)`
- `d + lo = b² − 1`

d가 자연수이므로 lo는 b²보다 작고 hi는 곱을 b²으로 나눈 정확한 몫입니다.
[십진수 예제](../examples/product.jhl)는 b = 10을 사용합니다. `9973`을 입력하면
99와 73을 곱해서 `7227`을 출력합니다. 이 예제에서는 귀납적으로 정의한
자연수를 씁니다. 기계어 워드 계산에는 [mulWide](../lib/word.jhl)를 사용하세요.
[명령어 검증 문서](../proof/README.md)에 남은 가정을 정리했습니다.

```sh
out/jihoop build -o out/product examples/product.jhl
printf '9973\n' | out/product
```

## 길이로 구분하는 메모리

[메모리 라이브러리](../lib/bounded.jhl)에서 `Image(n)`은 바이트열과 길이
증명을 묶습니다. `Address(n)`에는 인덱스가 n보다 작다는 증명이 필요합니다.
`Word(8)`을 쓴 결과도 `Image(n)`이므로 이미 검증한 주소를 계속 쓸 수
있습니다. [메모리 법칙](../lib/bounded_laws.jhl)은 쓴 주소를 읽으면 새 값이
나오고 다른 주소를 읽으면 원래 값이 나옴을 증명합니다. 이 두 정리를 조합해
두 바이트를 맞바꾸는 함수의 동작도 증명합니다.

[포트 예제](../examples/ports.jhl)는 8바이트 이상인 입력을 받아 UDP 헤더의 두
포트 번호를 맞바꿉니다. 아래 명령의 출력은 `00 35 1f 90 00 09 00 00 58`입니다.

```sh
out/jihoop build -o out/ports examples/ports.jhl
printf '\037\220\000\065\000\011\000\000X' | out/ports | od -An -tx1
```

## 입력에 즉시 반응하거나 다른 프로그램에 연결하기

[스트림 예제](../examples/stream.jhl)는 줄바꿈을 LF로 통일합니다.
`record Transition(next: U64, output: Bytes)`를 정의하고 순수함수
`main(state: U64, input: U64): Transition`을 작성합니다. 실행 어댑터는
상태 0에서 시작해 매 바이트마다 함수를 한 번 호출합니다. 입력의 끝을
기다리지 않고 즉시 응답합니다. 다음 호출로 전달하는 값은 U64 하나이므로
응답을 보낸 뒤 임시 메모리를 회수할 수 있습니다.

```sh
out/jihoop build -o out/filter examples/stream.jhl
printf 'one\r\ntwo\r' | out/filter
out/jihoop object -o out/pages.o examples/object.jhl
```

[오브젝트 예제](../examples/object.jhl)는 덧셈 오버플로 없이 필요한 페이지 수를
계산합니다. [`object`와 `header`](abi.ko.md)로 타깃 호출 규약에 맞는
오브젝트와 헤더를 만듭니다. `jihoop_main`은 `U64` 또는 `Bool`을 최대
여섯 개 받습니다. 첫 인자가 `Bytes`인 경우 포인터와 길이 두 자리를 쓰고
추가로 최대 네 워드를 받습니다.

[UDP 예제](../examples/object_bytes.jhl)는
`uint64_t jihoop_main(const unsigned char *data, uint64_t length, uint64_t offset)`을
내보냅니다. 호출자는 반환될 때까지 해당 구간을 읽을 수 있게 유지하고
내용을 변경하지 않아야 합니다. 스택에 구간 정보를 두고 원본을 그대로
읽습니다. 길이가 0일 때만 널 포인터를 쓸 수 있습니다. 할당기나 운영체제
런타임이 필요한 코드는 거부합니다. 생성한 오브젝트에는 시작 코드, 시스템 콜,
외부 라이브러리 의존성이 없습니다.

[12비트 덧셈 예제](../examples/object_width.jhl)는 센서와 같은 `Word(12)`를
사용합니다. 호출되는 모든 함수를 확인한 뒤 증명이 지워진 필드를 생략하고
값 하나를 기계 워드 하나로 나타냅니다. 생성된 오브젝트는 힙을 사용하지
않습니다.

```sh
out/jihoop object -o out/bias.o examples/object_width.jhl
```

### 힙 없이 고차 함수 사용하기

[두 채널 예제](../examples/object_fold.jhl)에서는 같은 재귀 함수에 서로 다른
함수를 인자로 전달합니다. 입력 바이트를 둘씩 묶어서
`a × 왼쪽 값 + b × 오른쪽 값`을 2⁶⁴로 나눈 나머지로 누적합니다.
마지막에 한 바이트만 남으면 건너뜁니다. 첫 번째 함수는 또 다른 함수를
캡처합니다.

```sh
out/jihoop object -o out/fold.o examples/object_fold.jhl
out/jihoop test object
```

```c
#include <stdint.h>
extern uint64_t jihoop_main(const unsigned char *samples, uint64_t length,
                            uint64_t a, uint64_t b);
```

호출할 함수를 컴파일 시점에 알 수 있으면 [컴파일러](../compiler/lower_object.jhl)가
각 경우의 코드를 만들고 캡처한 값을 일반 인자로 넘깁니다. 재귀할 때는
캡처한 값이 바뀌어도 같은 코드를 다시 쓸 수 있습니다. 캡처가 없으면 추가
인자도 없습니다. 입력에 따라 실행 중에 함수를 고르거나 재귀마다 캡처가
계속 늘어나는 경우에는 일반 실행 파일을 사용하세요.

### 상태와 결과를 함께 반환하기

필드 두 개가 각각 `U64` 또는 `Bool`인 레코드는 선언 순서대로 64비트
정수 두 개를 돌려줍니다. Linux x86-64에서는 RAX와 RDX, ARM64에서는 X0과 X1을
씁니다. Windows에서는 호출자가 구조체를 저장할 주소를 전달합니다. 불리언도 워드 한 개를 차지하며 값은 0 또는 1입니다.
[링 버퍼 예제](../examples/object_pair.jhl)는 다음 위치와 바이트를 반환합니다.
위치가 올바르지 않으면 그대로 두고 바이트 자리에 256을 반환합니다.

```sh
out/jihoop object -o out/ring.o examples/object_pair.jhl
```

```c
#include <stdint.h>
struct sample { uint64_t next, value; };
extern struct sample jihoop_main(const unsigned char *, uint64_t, uint64_t);
```

반환 위치에서 두 필드를 만들 수 있고 그 앞에 `let`이나 `if`를 사용할 수
있습니다. `mulWide`처럼 인식된 산술 연산의 결과를 꼬리 호출로 바로
전달할 수도 있습니다. [지역 레코드](../tests/storage-fields.jhl)의 필드를
개별 변수로 둘 수 있지만 일부 쌍은 분해할 수 없습니다. C 컴파일러가 있다면
[호출 규약 검사](../tests/formats/README.md)에서 함수를 여러 개 연결해 보세요.

## 컴파일러 검증과 재현

[컴파일러 증명](../proof/README.ko.md)은 스칼라 프로그램 16개와
[전등 함수](../examples/kernel/lamp.jhl)를 네 환경용으로 컴파일한 뒤
오브젝트 코드의 모델과 소스의 결과를 연결합니다. 식 트리를 중간 표현으로
바꾸는 과정은 정해진 깊이 한도 안에서 귀납법으로 증명합니다. 이 예보다 작은
[스택 기계 예제](../examples/verified_stack.jhl)도 직접 확인할 수 있습니다.

```sh
out/jihoop prove examples/verified_stack.jhl
out/jihoop prove -- compiler/*.jhl lib/word.jhl proof/*.jhl
out/jihoop build selfhost -o out/next
cmp out/jihoop out/next
out/jihoop test
```

[부트스트랩 안내](bootstrap.ko.md)에서 네 초기 컴파일러의 출처와 빌드
방법을 설명합니다. `build selfhost`는 `compiler` 아래의 소스를 바이트
순으로 정렬해 읽습니다. 컴파일러도 같은 `main` 검사와 코드 생성을 거칩니다.

## 검증 범위와 한계

실험적인 큐비컬 타입 이론 구현입니다. 열린 항의 계산이 멈추거나 구현상
계산 한도에 걸리면 검사가 실패할 수 있습니다. 실행에 필요한 큐비컬 연산을
기계어로 변환할 수 없을 때는 빌드를 거부합니다.

[명령어 선택기](../compiler/x64select.jhl)는 플래그 계산을 포함한 식 전체의
구조가 맞을 때 최적화합니다. 함수의 이름을 바꿔도 의미가 유지됩니다.
소스 수준의 증명과 바이너리 재현만으로 코드 생성 전체의 정확성이 보장되지는
않습니다. 시드, 커널, 실행 코드 추출기, 기계어 생성기와 운영체제 경계를
신뢰해야 합니다. [메모리 회수](memory.ko.md) 중에는 실행이 잠시 멈출 수
있습니다. 데이터 크기와 재귀 깊이에 따라 자원이 소진될 수 있습니다.
[보드와 C 함수](stack.ko.md)에는 힙이 필요 없는 코드가 요구됩니다.
