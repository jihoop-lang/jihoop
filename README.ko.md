# Jihoop 0.32.0

[English](README.md) · [언어 안내](docs/language.ko.md) · [증명 전술](docs/tactics.ko.md) · [예제](examples/) · [컴파일러 증명](proof/README.ko.md) · [커널 부팅](examples/kernel/README.ko.md)

Jihoop은 프로그램을 만들고 그 코드의 성질을 증명하는 순수 함수형 언어입니다.
0.32부터 Jihoop Lambda가 Jihoop의 기본 언어입니다. 파일 확장자는 `.jhl`입니다.
[컴파일러, 타입 검사기, 기계어 생성기, 편집기 서버](compiler/)도 Jihoop으로 작성했습니다.

[스케줄러 예제](examples/kernel/round_robin.jhl)는 실행할 수 있는 작업만 선택한다는
사실을 증명합니다. 아래 `choose` 함수가 타이머 인터럽트에서도 그대로 실행됩니다.
`a`와 `b`가 모두 잠들어 있을 때만 `0`을 반환합니다.

```jhl
def choose(preferB: Bool, a: Bool, b: Bool): U64 =
    if a && (not(preferB) || not(b)) then 1 else if b then 2 else 0

def legal(job: U64, a: Bool, b: Bool): Bool =
    if job == 1 then a else if job == 2 then b else job == 0 && not(a || b)

theorem selectsReady(t: Bool, a: Bool, b: Bool):
    Path(Bool, legal(choose(t, a, b), a, b), true) by decide
```

## 바로 실행하기

x86-64 또는 Arm64 Linux에서 저장소에 포함된 네이티브 컴파일러로 빌드합니다.
패키지 다운로드, 외부 어셈블러, C 컴파일러가 필요 없습니다.

```sh
git clone --branch Lambda --single-branch https://github.com/jihoop-lang/jihoop.git
cd jihoop
./bootstrap/stage1
export PATH="$PWD/out:$PATH"
jihoop --version
jihoop run
jihoop prove examples/kernel/round_robin.jhl
```

저장소의 [기본 프로그램](examples/closure.jhl)이 `42`를 출력합니다.
다음 명령으로 새 프로젝트를 만듭니다. `src/greeting.jhl`에서 인사말을 바꾼 뒤
`jihoop prove`를 실행하면 이전 문구를 기대했던 증명이 어느 줄에서 실패하는지 볼 수 있습니다.

```sh
jihoop init hello
(
    cd hello
    jihoop run -- Ada
    jihoop prove
    jihoop test
    jihoop lock
    jihoop build --locked
)
```

## 직접 해 보기

| 명령 | 결과 |
| --- | --- |
| `jihoop repl` | 식을 계산하고 새 정의를 검사합니다. `:help`로 명령을 확인합니다. |
| `jihoop eval 'twice(plus(20), 2)' examples/closure.jhl` | 타입 검사를 거쳐 식을 `42`로 계산합니다. |
| `jihoop prove examples/tactics.jhl` | 귀납법, 경우 나누기, 단순화, 증명 탐색을 확인합니다. |
| `jihoop run examples/modules/main.jhl` | 진입 파일 하나에서 시작해 필요한 모듈을 읽습니다. |
| `jihoop lsp` | 편집기에 오류 위치, 타입, 정의 이동, 자동완성, 문서 심볼을 제공합니다. |
| `jihoop test` | [프로젝트](jihoop.project)에 지정한 성공 및 실패 사례를 검사합니다. |
| `jihoop build selfhost -o out/second` | 현재 컴파일러로 컴파일러를 다시 만듭니다. |

## 프로그램에서 커널까지

[Linux x64와 Arm64](docs/targets.ko.md), [Windows x64](docs/windows.ko.md),
[Apple Silicon macOS](docs/macos.ko.md) 실행 파일을 직접 생성합니다.
`jihoop targets`로 대상 이름을 확인하고 `-o`에 새 경로를 지정하세요.
다른 운영체제용 실행 파일을 만들 때 그 운영체제를 실행할 필요는 없습니다.

```sh
jihoop build --target x86_64-windows -o out/answer.exe examples/closure.jhl
jihoop build --target aarch64-macos -o out/answer-mac examples/closure.jhl
jihoop object -o out/step.o examples/object_pair.jhl
jihoop kernel --target x86_64-multiboot -o out/round.bin examples/kernel/round_robin.jhl
jihoop kernel --target aarch64-virt -o out/round.elf examples/kernel/round_robin.jhl
```

[QEMU 실행 안내](examples/kernel/README.ko.md)를 따라 두 이미지를 부팅해 보세요.
작업 두 개가 번갈아 한 글자씩 `Jihoop 0.32`를 출력합니다.
타이머 선점, 보호 페이지가 있는 스택, 공유 메모리를 제공하는 단일 코어 실습용 커널입니다.
사용자 프로세스와 파일 시스템은 없습니다. 독립 실행 코드에는 호스트 힙이 필요 없습니다.
[정수와 메모리](lib/) · [대수 라이브러리](lib/math/README.ko.md) · [운영체제와의 통신](docs/tool.ko.md)

## 증명한 범위

[기계어 증명](proof/README.ko.md)은 소스 프로그램 16개에서 생성한 x86-64와
AArch64 함수가 모든 `U64` 입력 쌍에 대해 올바른 값을 낸다는 것을 검사합니다.
이 함수들을 조합한 식의 실행 순서는 귀납법으로 증명합니다.
컴파일러 전체, 부팅 코드, 운영체제 인터페이스, 증명 검사기 자체의 정확성은 아직 증명 범위 밖입니다.

```sh
jihoop prove -- compiler/*.jhl lib/word.jhl proof/*.jhl
```

[.jhp 읽기](docs/pure.ko.md) · [순수 프로젝트 변환](docs/port.ko.md) · [0.31 보관소](legacy/) · [Apache-2.0](LICENSE)
