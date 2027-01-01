# Lambda에서 Jihoop 수학 모듈 쓰기

[English](pure.md) · [프로젝트 실행 도구](modules.ko.md) · [Lambda 수학 라이브러리](lib/math/README.ko.md)

파일 이름이 `.jhp`로 끝나면 중괄호를 쓰는 순수 선언을 읽을 수 있습니다.
`.jhl`과 `.jhp`를 한 프로젝트에 섞어도 같은 Lambda 의존성 검사기,
큐비컬 커널과 기계어 생성기를 거칩니다.

## 원본 두 원소 체로 시작하기

Jihoop 저장소와 같은 상위 디렉터리에
[libmath의 830b61f 버전](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)을
두세요. x86-64 또는 AArch64 Linux에서 Jihoop 저장소 최상위 디렉터리로
이동해 실행합니다.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build jhl --offline -O3
out/jhl check ../libmath/algebra/f2.jhp
out/jhl run --package libmath ../libmath ../libmath/examples/switches.jhp
printf 1 | out/jhl run --package libmath ../libmath lambda/examples/libmath.jhl
```

첫 번째 검사는 큐비컬 기초, 집합, 결정 가능성, 군, 환, 체에 이르는
원본 파일 12개를 읽습니다. 원본 스크립트는 `false true false`를
출력합니다. [Lambda 예제](examples/libmath.jhl)는 원본 체에서 가져온
연산으로 입력에 1을 더한 값과 곱한 값을 구합니다. 입력이 `1`이면
`0 1`, `0`이면 `1 0`이 나옵니다. 두 예제 모두 외부 정리를 이용한
다시 쓰기로 소거법칙을 증명합니다.

[통합 검사](../scripts/lambda-libmath.jhp)는 위 예제를 오프라인으로
확인합니다. `--survey`를 쓰면 `mod.jhp`에서 도달하는 각 파일을
진입점으로 삼아 의존성과 함께 검사합니다. 하나라도 실패하면 0이 아닌
종료 코드를 돌려줍니다. 같은 의존성 때문에 여러 파일이 실패할 수
있으므로 각 항목의 첫 진단을 확인하세요.

```sh
out/jihoop run --offline scripts/lambda-libmath.jhp -- ../libmath
out/jihoop run --offline scripts/lambda-libmath.jhp -- ../libmath --survey
```

`jhl`만 빌드했다면 위 두 명령에서 `out/jihoop` 자리에 저장소의
`./bootstrap/jihoop-"$(uname -m)"-linux`를 쓸 수 있습니다.

## 라이브러리의 리스트 접기

[귀납법 안내](induction.ko.md)에서 각 재귀 필드의 계산 결과를 분기에서 받는
방법을 설명합니다. [예제](examples/libmath-fold.jhp)는 원본 자연수와 리스트를
가져와 부분 적용으로 1과 2를 각각 두 배로 만들고 결과를 더해 `six`를
출력합니다. 합에 0을 더해도 값이 같다는 증명에는 원본 정리를 씁니다.

```sh
out/jhl run --package libmath ../libmath lambda/examples/libmath-fold.jhp
```

## 인덱스와 고차 생성자

[벡터 예제](examples/indexed.jhp)는 자연수를 인덱스로 쓰는 타입을
검사합니다. 꼬리에 대한 귀납 가정은 그 꼬리의 길이를 담습니다.
[트리 예제](examples/nested.jhp)에서는 트리와 자식 목록 각각에
결과 타입을 지정합니다.

고차 귀납 타입에는 경로나 정사각형도 선언할 수 있습니다.
[패널 예제](examples/higher.jhp)의 각 점에는 숫자 하나와 루프 두
개가 있습니다. 정사각형의 위아래 변은 첫 번째 루프이고 좌우 변은
두 번째 루프입니다. `tile` 분기의 결과에서 두 차원 변수의 순서를
바꿔 보세요. 꼭짓점은 모두 같지만 검사기가 첫 번째로 어긋난 변을
알려 줍니다.

```sh
out/jhl run lambda/examples/higher.jhp
out/jhl check ../libmath/foundations/quotient.jhp
out/jhl check ../libmath/topology/torus.jhp
out/jhl run --package libmath ../libmath lambda/examples/libmath-circle.jhp
```

[원 예제](examples/libmath-circle.jhp)는 원본 라이브러리의 원 위에
타입족을 만듭니다. 경로의 양 끝 타입은 모두 `Bool`이지만 루프를 한
바퀴 돌며 값을 전송하면 비트가 뒤집힙니다. `coverBeta`로 이 동작을
확인하고 두 바퀴 돌면 입력이 복원된다는 사실도 증명합니다. 실행하면
`false true false`가 출력됩니다.

인덱스가 없는 `hit`에서는 점 생성자를 먼저 선언합니다. 경로 생성자의
패턴에는 필드 뒤에 경로의 각 층에 대응하는 차원 변수를 적습니다.
모든 변에서 분기 결과가 앞선 분기와 귀납 가정이 주는 값과 일치해야
합니다. `with (x, y, p, q)`에서 재귀적으로 주어진 두 점을 잇는 경로는
두 점의 계산 결과 사이의 의존 경로를 귀납 가정으로 받습니다. 같은
매개변수를 가진 직접 재귀와 이 형태의 경로 필드를 지원합니다.
함수 안에 재귀를 숨긴 필드는 거부합니다. 계산이 미결정 상태로 남으면
기계어 생성 단계에서 진단을 표시할 수 있습니다.

## 중괄호 문법

```jhp
pub hit One { star: One }
pub theorem onePath(x: One) -> Path(One, star, x) { match x { star => refl } }
def flip(on) = !on
theorem twice(on) -> flip(flip(on)) == on by decide
let before = true
println(before, flip(before), flip(flip(before)))
```

`example.jhp`로 저장하고 `out/jhl run example.jhp`를 실행하면
`true false true`가 출력됩니다. 파일 최상위에서 불변 값을 정의하고
마지막에 불리언과 바이트열을 한 번 `println`에 넘기면 컴파일러는
바이트열을 돌려주는 `main`을 만듭니다. 프로세스 어댑터가 그 결과를
출력합니다. 스크립트 뒤에 오는 선언도 빠짐없이 검사합니다.

* 중괄호 선언에서 결정되지 않은 우주 준위는 0으로 둡니다. `.jhl`
  선언은 `.{u = 0}`처럼 기본값을 선언하면 같은 방식으로 동작합니다.
  기본값이 없으면 이 경우 준위를 직접 지정합니다. 두 문법 모두 `.{...}`를
  쓸 수 있습니다. 중괄호 문법 안쪽의 바인더는 바깥 이름을 가릴 수
  있습니다. 같은 매개변수 목록 안에서 이름이 중복되면 거부합니다.
* `.jhp` 파일마다 별도 이름 공간이 있습니다. `pub`으로 공개 범위를
  지정하고 외부에서 쓸 이름을 명시적으로 가져옵니다. 표준 입력은
  기본 Lambda 문법으로 처리합니다.
* 재귀가 없는 `def`는 결과 타입을 추론할 수 있습니다.
  [인자 추론](implicit.ko.md)에서 간단한 입력 타입을 생략하는 방법을
  볼 수 있습니다. 지역 정의를 타입에서 사용할 수 있고 타입을 명시한
  바인딩으로 익명 함수에 원하는 입력 타입을 줄 수 있습니다.
* 중괄호 문법의 정리에서 `x == y`는 `Path(x, y)`를 뜻합니다. 불리언
  명제는 그 값에서 `true`로 가는 경로를 요구합니다. `.jhp`의 `theorem`은
  검사 시 펼칩니다. `.jhl`의 `theorem`은 펼치지 않으며 `lemma`를 쓰면
  중괄호 문법의 정리처럼 펼칠 수 있습니다. 두 문법 모두
  `opaque`를 쓰면 검사한 본문을 숨길 수 있습니다.
* 두 문법 모두 인자의 일부만 넘기거나 지역 함수에 여러 인자를 넘길 수
  있습니다. 경로는 `p(i)`로 적용합니다. 차원식에서 `~i`, `i & j`,
  `i | j`는 각각 반전, 만남, 이음을 나타냅니다. 합성의 시작면과
  옆면이 겹치는 모든 곳에서 값이 맞는지 검사합니다.
* `transp(p, r, x)`는 `r = i1`인 면 전체에서 타입족이 일정해야 합니다.
  `i0`에서는 전송으로 작동하고 `i1`에서는 `x`를 돌려줍니다.
* `.jhp`의 `Equiv(A, B)`는 함수와 좌역, 우역의 증명을 담은 의존쌍입니다.
  커널은 양쪽 역함수가 달라도 상자 채우기를 검사해 Glue에 필요한 공통
  역함수를 유도합니다. `.jhl`에서는 기존 동치 생성 및 사영 문법을 씁니다.

## 지원 범위

`830b61f` 버전의 `libmath/mod.jhp`에서 도달할 수 있는 파일 174개를
각각 진입점으로 검사했습니다. 원본과 [Lambda로 변환한 소스](port.ko.md)가
모두 통과했습니다. [전체 검사](port.ko.md#libmath-전체-옮기기)에서는
전문 분야를 포함한 순수 라이브러리 모듈 1,646개를 한꺼번에 검사합니다.
Jihoop의 순수한 문법 일부를 지원합니다. 지원하지 않는 선언이나 잘못된
증명을 만나면 진단을 표시하고 빌드를 중단합니다. 실행 도구는 해당 소스를
기존 언어의 프런트엔드에 넘기지 않습니다. 명령형 `fn` 선언, 가변 상태,
외부 함수 인터페이스와 일반적인 입출력은 기존 Jihoop 도구에서 다룹니다.
