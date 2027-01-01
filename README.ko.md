# Jihoop Lambda

[English](README.md) · [언어와 커널](lambda/README.ko.md) · [기계어 연산과 메모리](lambda/lib/README.md) · [컴파일러 소스](lambda/compiler/) · [부트스트랩](lambda/seed/)

`Lambda` 브랜치의 Jihoop은 순수함수형 시스템 프로그래밍 언어입니다.
함수, 타입, 증명을 하나의 큐비컬 타입 이론 커널에서 검사합니다.
컴파일러 자체를 Lambda로 작성했고 Linux x86-64와 AArch64용 정적 실행 파일을 직접
생성합니다. 빌드에 C 컴파일러, 어셈블러, 링커, LLVM, 네트워크가 필요 없습니다.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build lambda --offline -O3
out/jihoop-lambda check -- lambda/examples/cubical.jhl
out/jihoop-lambda -o out/cubical -- lambda/examples/cubical.jhl
out/cubical
```

예제는 `transport(false) = true`를 출력합니다. 다음 두 명령으로 새 컴파일러가
자기 소스를 다시 빌드해 같은 실행 파일을 만드는지 확인할 수 있습니다.

```sh
env -i PATH='' ./out/jihoop-lambda -o out/next -- lambda/compiler/*.jhl
cmp out/jihoop-lambda out/next
```

두 파일이 같으면 `cmp`는 아무것도 출력하지 않습니다. `--` 뒤에 소스 파일을
나열하거나 표준 입력으로 보낼 수 있습니다. `-o`는 새 파일만 만듭니다.
다시 실행할 때는 새 이름을 쓰세요. `-o`를 생략하면 결과가 표준 출력으로
나옵니다. 오류는 표준 오류로 보냅니다.
[테스트](tests/lambda.jhp)에서는 잘못된 증명, 재귀의 종료 여부, 클로저,
메모리 공유, 컴파일러를 수정한 뒤의 셀프호스팅을 검사합니다.

[구성적 대수 라이브러리](lambda/lib/math/README.ko.md)는 `libmath`에서
옮긴 기초 정리부터 두 원소 체 F₂까지 제공합니다. `jhl`은 진입 파일에서
가져온 모듈을 따라가며 필요한 파일을 찾습니다.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build jhl --offline -O3
out/jhl check lambda/lib/math/mod.jhl
printf 1 | out/jhl run lambda/examples/field.jhl
```

[libmath의 `lambda` 브랜치](https://github.com/jihoop-lang/libmath/tree/lambda)에는
바로 편집하고 실행할 수 있는 `.jhl` 소스가 들어 있습니다.
[다른 프로젝트에서 가져오는 방법](https://github.com/jihoop-lang/libmath/blob/lambda/LAMBDA.ko.md)도 확인해 보세요.

```sh
git clone --branch lambda --single-branch https://github.com/jihoop-lang/libmath.git ../libmath-lambda
out/jhl check ../libmath-lambda/mod.jhl
out/jhl run ../libmath-lambda/examples/vote.jhl -- 1011 1110 0010
```

[원본 libmath 사용법](lambda/pure.ko.md)에서는 `.jhp` 파일을 고치지 않고
가져오는 방법을 설명합니다. 형제 디렉터리에 libmath 저장소가 있다면
다음 명령으로 스위치 예제를 실행할 수 있습니다.

```sh
out/jhl run --package libmath ../libmath ../libmath/examples/switches.jhp
```

[`jhl port`](lambda/port.ko.md)를 쓰면 직접 편집할 수 있는 Lambda 모듈을
새 디렉터리에 만듭니다. 변환한 예제는 상대 경로로 `.jhl` 파일만 가져옵니다.
[홀짝 판별 프로그램](lambda/examples/parity.jhl)은 여기서 얻은 체의 연산을 씁니다.

```sh
out/jhl port --package libmath ../libmath -o out/switches ../libmath/examples/switches.jhp
out/jhl run out/switches/libmath/examples/switches.jhl
printf 1011 | out/jhl run --package math out/switches/libmath lambda/examples/parity.jhl
```

[libmath v0.2.2 전체 변환](lambda/port.ko.md#libmath-전체-옮기기)으로
순수 라이브러리 모듈 1,646개를 옮길 수 있습니다. `--with-tests`를 붙이면
라이브러리를 쓰는 증명 파일 321개도 옮깁니다. 아래 [다수결 예제](lambda/examples/vote.jhl)는
변환된 F₂와 [환 전술](lambda/ring.ko.md)을 사용합니다. 각 자리에서 둘 이상
일치하는 비트를 고르므로 결과는 `1010`입니다.

```sh
jh=./bootstrap/jihoop-"$(uname -m)"-linux
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --port-all out/math --with-tests
out/jhl run --package math out/math/libmath lambda/examples/vote.jhl -- 1011 1110 0010
```

## 프로그램과 증명

```jhl
def change(b: Bytes, i: U64): Bytes =
    store(b, i, 88)

theorem preservesLength(b: Bytes, i: U64):
    Path(U64, len(change(b, i)), len(b)) = refl

def main(b: Bytes): Bytes = cat(change(b, 0), b)
```

`abc`를 입력하면 `Xbcabc`가 나옵니다. 새 값을 만든 뒤에도 원본 메모리를
사용할 수 있습니다. 원본 버퍼를 다른 곳에서 관찰할 수 없다고 컴파일러가
판단하면 기계어 쓰기로 최적화합니다. 정리에서는 모든 바이트열과 인덱스에
대해 쓰기가 메모리 길이를 보존함을 확인합니다.

| 예제 | 보여 주는 내용 |
| --- | --- |
| [컬렉션](lambda/lib/data/README.ko.md) | 이전 값을 유지하는 수열, 큐와 테이블 및 연산 법칙의 증명 |
| [UTF-8](lambda/lib/text/README.ko.md) | 유니코드 텍스트 읽기, 검증, 자르기와 뒤집기 |
| [인덱스가 있는 타입 족](lambda/indexed.ko.md) | 값이 든 슬롯에서만 읽기 |
| [파일 모듈](lambda/modules.ko.md) | 비공개 함수, 선택적 가져오기와 다시 내보내기 |
| [암시적 인자](lambda/implicit.ko.md) | 타입과 경로의 양 끝점 추론 |
| [우주 다형성](lambda/examples/levels.jhl) | 값과 타입에 같은 항등 함수 적용 |
| [포트 교환](lambda/examples/ports.jhl) | 길이에 의존하는 메모리, 검증된 주소, [쓰기 후 읽기 법칙](lambda/lib/bounded_laws.jhl) |
| [워드 연산](lambda/lib/bits_laws.jhl) | 모든 유한 비트 폭에서 성립하는 올림과 빌림의 등식 |
| [유니밸런스](lambda/lib/univalence.jhl) | 모든 우주 수준에서 섬유의 수축 가능성으로 증명한 유니밸런스 |
| [스택 컴파일러](lambda/examples/verified_stack.jhl) | 임의의 수식, 뒤에 이어질 프로그램과 초기 스택에 대한 정확성 |
| [링 버퍼 읽기](lambda/examples/object_pair.jhl) | 운영체제 없이 다음 위치와 바이트를 레지스터 두 개에 반환하는 함수 |

[안내서](lambda/README.ko.md)에서 문법, 신뢰해야 하는 부분과 실험적인 커널의
한계를 확인할 수 있습니다. 새 컴파일러는 Linux x86-64, AArch64 실행 파일과
독립적으로 연결할 수 있는 ELF 오브젝트를 생성합니다.

## 부트스트랩 참고 자료

이 문서의 나머지는 1세대를 만드는 데 쓰이는 기존 0.31 도구 설명입니다.
Lambda 프로그램은 `.jhl` 파일로 작성하고 `out/jihoop-lambda`로 빌드하세요.

<details>
<summary>부트스트랩에 쓰는 Jihoop 0.31.0</summary>

[English](README.md) · [첫 프로그램과 증명](docs/ko/start.md) · [사용 설명서](docs/ko/README.md) · [릴리스 노트](docs/ko/releases.md) · [기여 안내](https://github.com/jihoop-lang/.github/blob/main/CONTRIBUTING.ko.md)

Jihoop에서는 프로그램을 작성하고 그 프로그램의 성질을 같은 파일에서 증명할 수 있습니다.
Linux, macOS, Windows, [Jihoox](docs/ko/targets.md#x86-64-jihoox)용 실행 파일과
[x86-64 UEFI 애플리케이션](docs/ko/targets.md#x86-64-uefi),
WASI용 WebAssembly를 만듭니다.

기본 설정에서는 컴파일러가 배열과 슬라이스의 범위, 뷰를 만들 때 필요한
포인터 조건과 정수 나눗셈의 안전성을 컴파일할 때 증명합니다.
[인덱스 예제](docs/ko/safety.md#컴파일할-때-범위-증명하기)에서 입력이 범위를
벗어날 때 프로그램이 어떻게 처리할지 정하는 방법을 살펴보세요.

함수 계약, `verified module`, 컴파일러 옵션이나 [프로젝트 선언](docs/ko/project.md)으로
[증명을 요구할 범위](docs/ko/safety.md)를 정할 수 있습니다. 컴파일러를 빌드한 뒤
`out/jihoop check --verified --explain examples/manual_memory.jhp`를 실행해 보세요.

[콜백에서 증명 재사용까지](docs/ko/verified-workflows.md)에서는
`xs |> count(fn x => x > limit)`에서 출발해 순차 탐색을 이진 탐색으로
바꾼 뒤에도 호출자가 쓰던 인덱스의 범위 증명을 유지하는 방법을 다룹니다.

## 효과를 검사하는 첫 프로젝트

`.jihoop` 파일에서는 함수를 호출하기 전에 필요한 효과를 확인할 수 있습니다.
다음 프로그램에서 `IO`를 빼면 컴파일러가 `println`을 가리킵니다.

```jihoop
def main() : Unit ! IO { println(6 * 7) }
```

x86-64 Linux에서는 저장소에 포함된 컴파일러를 직접 실행하세요.
AArch64 Linux에서는 첫 줄의 실행 파일을 `./bootstrap/jihoop-aarch64-linux`로 바꾸세요.

```sh
./bootstrap/jihoop-x86_64-linux build selfhost --offline -O3
out/jihoop init --checked hello
out/jihoop -C hello ci --offline
out/jihoop examples/checked/counter.jihoop Jihoop
```

[셀프호스팅 빌드](docs/ko/bootstrap.md)에는 추가 도구나 패키지, 네트워크가 필요 없습니다.
컴파일러 세 세대를 빌드해 마지막 두 세대를 비교한 뒤 새 검사기로 증명을 다시 확인합니다.
이미 Jihoop을 설치했다면 첫 명령은 건너뛰어도 됩니다.

새 프로젝트에는 인사말의 내용과 출력 동작에 대한 증명이 들어 있습니다.
카운터는 `42`와 `Jihoop`을 출력합니다. 시스템 프로그래밍에는 `.jhp`를
사용하세요. `.jhp`에서도 첫 줄에 `checked`를 적으면 같은 효과 검사를 받습니다.

[효과와 증명](docs/ko/checked.md) · [버퍼와 유한 순회](docs/ko/buffers.md) ·
[Jihoox 자식 프로그램](docs/ko/checked-jobs.md) · [프로젝트 빌드](docs/ko/ecosystem.md)

## 시작하기

[브라우저 실습](https://jihoop-lang.github.io/jihoop/?lang=ko#learn)에서 코드를 한 줄씩 고치며
첫 증명을 완성해 보세요. 실습을 마치면 [도전 문제 여섯 개](https://jihoop-lang.github.io/jihoop/?lang=ko#challenges)를 풀어 보세요.

x86-64 또는 AArch64 Linux에서는 이 저장소에서 다음 명령으로
[컴파일러를 빌드](docs/ko/bootstrap.md)하고 실습을 시작할 수 있습니다.

```sh
./bootstrap/stage1
out/jihoop learn --ko
```

실습 중에는 `:hint`로 힌트를 보고 `:quit`으로 나갈 수 있습니다.
도전 문제는 `out/jihoop learn --ko challenge`로 시작하세요.
자유롭게 실험하려면 `out/jihoop repl --ko`에서 `6 * 7`을 입력해 보세요.

Jihoox용 사용자 프로그램은
`out/jihoop build --target jihoox examples/hello.jhp -o out/hello.jihoox`로 빌드하세요.
Jihoop 0.31.0은 JX64 실행 파일을 만듭니다. 기존 `v0.28.0` 태그의 소스는
Jihoox용 ELF를 만듭니다. `./bootstrap/stage1`으로 컴파일러를 빌드하고
같은 소스 버전의 라이브러리를 쓰세요. `fn main(args: []str)`은 프로그램
이름 뒤에 오는 인수를 받습니다.
Jihoox 프롬프트에서 `kernel.inspect("/bin/jihoop").format`으로 실행 파일
형식을 확인해 보세요. [프로그램 검사와 작업 실행](docs/ko/targets.md#프로그램-검사와-작업-실행)에서
백그라운드 작업을 다루는 방법도 볼 수 있습니다.

## x86-64 UEFI 부팅

[펌웨어 예제](examples/native/uefi.jhp)를 빌드하고
[QEMU와 OVMF로 부팅](docs/ko/targets.md#x86-64-uefi)해 보세요.

```sh
mkdir -p out/uefi/esp/EFI/BOOT
out/jihoop build --target x86_64-uefi -O3 examples/native/uefi.jhp -o out/uefi/esp/EFI/BOOT/BOOTX64.EFI
```

예제는 펌웨어 콘솔에 인사를 출력한 뒤 반환합니다. `out/jihoop test uefi_boot/handoff`는
QEMU와 OVMF에서 메모리 맵을 읽고 부트 서비스를 종료하는 과정까지 검사합니다.

## 프로그램과 증명

스위치를 두 번 누르면 처음 상태로 돌아옵니다. 다음 코드를
[예제 파일](examples/learn/switch.jhp)에서 실행해 보세요.

```jihoop
def flip(on) = !on

theorem twice(on) -> flip(flip(on)) == on by decide

let light = true
println(light, flip(light), flip(flip(light)))
```

`out/jihoop run examples/learn/switch.jhp`를 실행하면 `true false true`가 나옵니다.
`twice`는 불이 꺼진 상태에서 시작해도 같은 성질이 성립함을 증명합니다.
`decide`를 `?`로 바꾸면 증명할 목표를 볼 수 있습니다.

[`Fin`과 `Vec`으로 인덱스 범위를 검사](docs/ko/safety.md#호출할-때-인덱스-검사하기)하거나
[`Sigma`로 값과 증명을 함께 반환](examples/dependent_results.jhp)할 수 있습니다.
`out/jihoop run examples/dependent_results.jhp`를 실행하면 `7 42 42`가 나옵니다.

`out/jihoop emit-core --static-safety examples/static_bounds.jhp`로
[컴파일할 때 범위를 증명](docs/ko/safety.md#컴파일할-때-범위-증명하기)하고
실행 시 인덱스 검사 없이 원소를 읽는 코드를 확인해 보세요.

메모리는 프로그래머가 직접 관리합니다. 컴파일러는 최적화 전에 호출의 전제조건을
검사하고 추적할 수 있는 메모리의 수명과 할당 범위를 확인합니다. 원시 포인터 연산이나
외부 함수 호출을 거치면 같은 메모리를 가리키는 포인터를 놓칠 수 있습니다.
자세한 내용은 [검사의 보장 범위](docs/ko/safety.md#보장-범위-확인하기)를 참고하세요.

## 프로젝트와 문서

[스크립트](docs/ko/script.md)를 바로 실행하거나 [프로젝트](docs/ko/project.md)에
의존성을 선언하고 [빌드와 CI](docs/ko/tasks.md), [테스트](docs/ko/testing.md),
[명령 설치](docs/ko/tools.md)를 같은 컴파일러로 실행할 수 있습니다.
C 코드와 함께 빌드하는 방법은 [C 컴파일](docs/ko/c.md)을 참고하세요.

```sh
export PATH="$PWD/out:$PATH"
jihoop init hello
jihoop -C hello run
jihoop -C hello ci --offline
jihoop doc --ko start
jihoop search --ko 커널
```

기본 설정으로 빌드한 `examples/hello.jhp`는 리눅스 x86-64에서 818바이트,
AArch64에서 828바이트입니다. 다섯 호스트 타깃에서 인사 예제와 증명 검사기,
컴파일러를 빌드한 [전체 파일 크기](docs/ko/optimization.md#코드-크기)를 비교해 보세요.

[검사 시간 벤치마크](docs/ko/benchmarks.md#개발-버전의-검사-시간)에서는
두 버전의 컴파일러로 Jihoop과 Jem의 같은 소스를 검사합니다. 측정 명령에
`--source FILE`을 지정하면 내 프로젝트에서도 비교할 수 있습니다.

</details>
