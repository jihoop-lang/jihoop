# 순수 Jihoop 패키지를 Lambda로 옮기기

[English](port.md) · [파일 모듈](modules.ko.md) · [원본 .jhp 검사](pure.ko.md) · [컬렉션](lib/data/README.ko.md)

`jhl port`는 진입 파일과 그 파일이 불러오는 순수 Jihoop 모듈을 모두
편집 가능한 `.jhl` 파일로 만듭니다. 완성된 디렉터리를 옮겨도 원본 소스
없이 새 프로그램에서 가져와 쓸 수 있습니다.

[libmath의 Lambda 버전](https://github.com/jihoop-lang/libmath/tree/lambda)에는
이미 변환한 라이브러리와 증명 파일, 실행 예제 7개가 있습니다.
[사용 안내서](https://github.com/jihoop-lang/libmath/blob/lambda/LAMBDA.ko.md)에서
바로 가져와 쓰는 방법을 확인할 수 있습니다.

## 첫 예제 변환하기

x86-64 또는 AArch64 Linux에서 Jihoop 저장소 최상위 디렉터리로 이동하세요.
아래 예제는 `../libmath`에 [libmath의 830b61f 버전](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)이
있다고 가정합니다. 모든 명령은 오프라인으로 실행할 수 있습니다.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build jhl --offline -O3
out/jhl port --package libmath ../libmath -o out/switches ../libmath/examples/switches.jhp
out/jhl run out/switches/libmath/examples/switches.jhl
```

마지막 명령은 `false true false`를 출력합니다.
`out/switches/libmath/examples/switches.jhl`을 열어 보세요.
이제 두 원소 체의 연산과 증명을 `../algebra/f2.jhl`에서 가져옵니다.
소거 법칙 증명의 마지막 단계에서는 가져온 `xorZero`를 씁니다.

[홀짝 판별 예제](examples/parity.jhl)는 옮겨 온 체를 쓰는 새 Lambda
프로그램입니다. 표준 입력에 있는 `1`의 개수가 홀수인지 짝수인지 알려 줍니다.

```sh
printf 1011 | out/jhl run --package math out/switches/libmath lambda/examples/parity.jhl
printf 1001 | out/jhl run --package math out/switches/libmath lambda/examples/parity.jhl
```

두 결과는 각각 `odd`와 `even`입니다. 예제의 `sample` 정리에서 예상 결과를
바꾼 뒤 같은 패키지 경로로 `out/jhl check`를 실행해 보세요.
프로그램을 빌드하기 전에 검사기가 잘못된 증명을 찾아냅니다.

## 여러 모듈을 함께 옮기기

```sh
out/jhl port -o out/math --package libmath ../libmath \
  ../libmath/mod.jhp ../libmath/examples/switches.jhp \
  lambda/examples/libmath-fold.jhp lambda/examples/libmath-circle.jhp
out/jhl check out/math/libmath/mod.jhl
out/jhl run out/math/libmath-fold.jhl
out/jhl run out/math/libmath-circle.jhl
```

여러 파일이 공유하는 모듈은 한 번만 만듭니다. 마지막 두 프로그램은 각각
`six`와 `false true false`를 출력합니다. `mod.jhp`는 libmath의 기초 분야를
가져옵니다. 여기에 포함되지 않은 전문 분야는 진입 파일을 추가로 지정하세요.
지정한 파일과 그 파일들이 가져오는 모듈을 변환합니다.

* 이미 있는 디렉터리 아래에 **새 경로**를 지정하세요. 변환을 모두 마친 뒤
  디렉터리 이름을 한 번에 바꿔 결과를 공개합니다. 같은 이름의 파일이나
  디렉터리가 있으면 덮어쓰지 않고 중단합니다.
* `--package NAME DIR`로 지정한 소스는 `NAME/` 아래에 놓습니다. 경로가
  겹치면 가장 구체적인 경로를 따릅니다. 나머지 파일은 공통 상위 디렉터리를
  기준으로 위치를 유지합니다. 별개 프로젝트를 구분할 때 패키지 이름을
  지정하면 편리합니다. 가져오기 경로는 모두 상대 경로가 되며 `.jhl`로 끝납니다.
* 실행 도구는 변환한 진입 파일의 경로를 입력 순서대로 한 번씩 출력합니다.
  패키지 설정, 라이선스 등은 복사하지 않습니다. 재배포할 때는 해당 소스의
  라이선스와 고지 사항을 함께 제공하세요.
* 컴파일러는 원본을 검사하고 이름을 해석한 선언을 코드로 출력합니다.
  생성한 프로젝트를 패키지 매핑 없이 다시 읽어 검사합니다. 누락된 모듈,
  잘못된 증명, 지원하지 않는 문법을 만나면 중단합니다. 두 번째 검사는
  출력 코드의 타입 오류를 잡아냅니다. 동작을 확인하려면 라이브러리 자체의
  예제와 테스트도 실행하세요.

## libmath 전체 옮기기

위에서 사용한 libmath v0.2.2의 순수 라이브러리 모듈 1,646개를 한 번에
옮기려면 새 출력 경로를 지정하세요. `mod.jhp`의 의존성에 포함되지 않는
위상수학, 대수학 등 전문 분야도 함께 옮깁니다.

```sh
jh=./bootstrap/jihoop-"$(uname -m)"-linux
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --port-all out/math-all
out/jhl check out/math-all/libmath/topology/deckorbit.jhl
out/jhl check out/math-all/libmath/twist/actionlinear.jhl
printf 1011 | out/jhl run --package math out/math-all/libmath lambda/examples/parity.jhl
```

`--port-all`은 라이브러리 1,646개와 실행 예제 5개를 확인합니다.
전체 변환에는 수 GiB의 메모리가 필요합니다. 가져오는 파일만 옮기려면
위의 `jhl port` 예제를 사용하세요. 프로젝트 설정과 빌드 파일, 도구와
테스트, 다른 예제는 전체 라이브러리 개수에 포함하지 않습니다.

전체를 다시 검사할 때는 다음 두 명령으로 각 라이브러리의 모듈을
한꺼번에 연결합니다. 두 번째 명령은 원본 경로나 패키지 등록 없이
동작합니다.

```sh
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --check-all
"$jh" run --offline scripts/lambda-libmath.jhp -- out/math-all/libmath --check-all-native
```

### 옮긴 모듈로 다수결 프로그램 실행하기

[다수결 예제](examples/vote.jhl)는 같은 길이의 비트열 세 개를 받아 각
자리에서 두 개 이상 일치하는 값을 고릅니다. 다음 명령은 `1010`을 출력합니다.

```sh
out/jhl run --package math out/math-all/libmath lambda/examples/vote.jhl -- 1011 1110 0010
```

비트를 F₂의 원소로 보면 다수결의 결과는 `ab + ac + bc`입니다. 예제에서는
이를 `ab + (a + b)c`로 계산합니다. `firstTwo`, `outsideTwo`, `lastTwo`는
같은 비트 두 개가 어느 자리에 오더라도 그 비트가 선택됨을 증명합니다.
세 증명에서 [환 전술](ring.ko.md)이 `a² = a`와 `x + x = 0`을 사용합니다.
두 입력이 같은 자리에서 모두 틀리면 원래 비트를 복원할 수 없습니다.

## 라이브러리를 쓰는 증명까지 옮기기

`--with-tests`를 붙이면 `libmath/tests/` 바로 아래에 있는 순수 증명 파일
321개도 포함합니다. 예를 들어 [환 전술](ring.ko.md)을 쓰는 `ring_tactic.jhl`은
서로 다른 항 64개의 합과 곱에서 순서를 바꿔도 값이 같음을 증명합니다.

```sh
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --port-all out/math-tests --with-tests
out/jhl check out/math-tests/libmath/tests/ring_tactic.jhl
out/jhl check out/math-tests/libmath/tests/intremainders.jhl
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --check-all --with-tests
"$jh" run --offline scripts/lambda-libmath.jhp -- out/math-tests/libmath --check-all-native --with-tests
```

두 검사 명령은 각각 라이브러리와 증명 파일 1,967개를 읽습니다. 변환 명령은
여기에 실행 예제 5개를 더해 1,972개를 씁니다. `fn main`이 있는 실행
프로그램 19개와 빌드·테스트 도구는 제외합니다. 의도적으로 잘못 작성한
`*_bad.jhp` 13개는 `--reject`로 따로 검사합니다.

## 생성된 코드 읽기

| 순수 Jihoop | Lambda | 의미 |
| --- | --- | --- |
| `theorem` | `lemma` | 등가성 검사 중 증명을 펼칠 수 있습니다. Lambda의 `theorem`은 불투명합니다. |
| `Type3`, `Type17` | `Type(3)`, `Type(17)` | 우주 준위를 명시합니다. |
| `.{u}` | `.{u = 0}` | 호출 시 결정되지 않는 준위에 0을 씁니다. |
| `def flip(on)` | `def flip(on: _)` | 매개변수 타입을 추론합니다. |
| `Equiv`, `Glue`, `glue`, `unglue` | `BiEquiv`, `BiGlue`, `biGlue`, `biUnglue` | 좌역과 우역의 증명을 따로 유지합니다. |
| 라이브러리의 `List`, `nil`, `List_` | `List_`, `nil_`, `List__` | 기본 이름 및 이미 바꾼 이름과의 충돌을 피합니다. |
| 순수 스크립트의 마지막 `println` | `main` 안의 `renderLine` | 줄바꿈이 붙은 바이트열을 반환합니다. |

생성한 지역 이름에는 `jhl_` 접두사를 씁니다. 선언의 공개 범위와 가능한 한
많은 주석을 유지합니다. 공백과 주석의 위치는 달라질 수 있습니다.
`port`는 [지원하는 순수 문법](pure.ko.md)으로 쓴 `.jhp` 파일을 경로로
입력받습니다. 두 문법을 섞은 프로젝트는 `jhl check`나 `jhl run`으로
처리하세요. 명령형 `fn` 선언, 가변 상태, 외부 함수 호출과 일반 입출력은
직접 다시 설계해야 합니다.

## 통합 검사 재현하기

```sh
jh=./bootstrap/jihoop-"$(uname -m)"-linux
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --port out/ported
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --survey
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --reject
"$jh" run --offline scripts/lambda-libmath.jhp -- out/ported/libmath --survey-native
```

`--port`는 루트 모듈, 스위치 예제, `topology/world.jhp`와 이 저장소의
예제 네 개를 옮깁니다. 변환한 루트 모듈을 검사하고 생성된 프로그램과
새로 작성한 홀짝 판별 예제를 실행합니다. 두 조사 명령은 `mod`부터 시작해
도달할 수 있는 모든 파일을 하나씩 진입점으로 삼아 검사합니다.
`--survey-native`는 모든 모듈이 `.jhl`인지도 확인합니다. 위 버전에서는
양쪽 모두 174개 진입점을 검사합니다.

`--reject`는 의도적으로 틀린 `tests/*_bad.jhp` 예제 13개를 하나씩
검사합니다. 예제 파일 안에서 예상한 원인으로 거부해야 통과합니다.
의존 파일이 없거나 검사 한도에 걸려 중단되면 실패로 처리합니다.
