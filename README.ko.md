# Jihoop 0.32.0

[English](README.md) · [다운로드](https://github.com/jihoop-lang/jihoop/releases/tag/v0.32.0) · [문서](docs/README.ko.md) · [증명 전술](docs/tactics.ko.md) · [커널 실습](examples/kernel/README.ko.md)

Jihoop은 순수 함수형 언어입니다. 함수를 쓰고 그 동작을 증명한 뒤, 같은
함수를 PC에서 실행하거나 커널에 넣어 부팅할 수 있습니다. 0.32부터
**Jihoop Lambda가 Jihoop입니다.** 소스 파일은 `.jhl`을 씁니다.
[컴파일러](compiler/)와 증명 검사기, 네이티브 코드 생성기, 언어 서버도
Jihoop으로 만들었습니다.

버튼을 누를 때마다 전등이 켜졌다 꺼집니다. 버튼을 계속 누르고 있으면
어떻게 될까요? [전등 예제](examples/kernel/lamp.jhl)의 `hold`는 처음에
불이 켜져 있든 꺼져 있든 버튼을 누른 채로 있으면 불빛이 그대로임을
증명합니다.

```jhl
def light(lit: Bool, held: Bool, pressed: Bool): Bool =
    if pressed && not(held) then not(lit) else lit

theorem hold(lit: Bool): Path(Bool, light(lit, true, true), lit) by decide
```

`pressed && not(held)`를 `pressed`로 바꿔 보세요. 프로그램을 실행하기
전에 검사기가 어떤 입력에서 약속이 깨지는지 반례를 보여 줍니다.

## 설치

| 실행 환경 | 컴파일러, 라이브러리, 예제, 소스 포함 |
| --- | --- |
| Linux x86-64 | [jihoop-0.32.0-x86_64-linux.tar.gz](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-x86_64-linux.tar.gz) |
| Linux ARM64 | [jihoop-0.32.0-aarch64-linux.tar.gz](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-aarch64-linux.tar.gz) |
| [Windows x64](docs/windows.ko.md) | [jihoop-0.32.0-x86_64-windows.zip](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-x86_64-windows.zip) |
| [macOS · Apple Silicon](docs/macos.ko.md) | [jihoop-0.32.0-aarch64-macos.tar.gz](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-aarch64-macos.tar.gz) |

받은 파일의 해시를 [SHA256SUMS](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/SHA256SUMS)와
대조하세요. 압축을 풀고 `bin`과 `lib`이 함께 들어 있는 폴더에서 터미널을
엽니다. 두 폴더를 함께 두고 현재 터미널에서 실행 경로를 설정하세요.

| 셸 | 현재 터미널에서 한 번 실행 |
| --- | --- |
| Linux 또는 macOS | `export PATH="$PWD/bin:$PATH"` |
| Windows PowerShell | `$env:Path = "$PWD\bin;$env:Path"` |

`jihoop --version`을 실행하면 `jihoop 0.32.0`이 표시됩니다. 패키지 폴더에서
`jihoop run`을 실행하면 `42`가 나옵니다. Windows용에는 게시자 서명이
없습니다. macOS용은 애드혹 서명만 있고 Apple 공증은 받지 않았습니다.

직접 빌드하려면 [소스 배포본](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-source.tar.gz)이나
[v0.32.0 태그](https://github.com/jihoop-lang/jihoop/tree/v0.32.0)를
받으세요. [빌드 안내](docs/bootstrap.ko.md)를 따라 빌드한 뒤 `out`을
실행 경로에 추가합니다. 네 환경 모두 오프라인에서 빌드할 수 있습니다.

## 전등 켜기

```sh
jihoop run examples/kernel/lamp.jhl
jihoop eval 'replay("101")' examples/kernel/lamp.jhl
jihoop prove examples/kernel/lamp.jhl
jihoop verify --entry sample examples/kernel/lamp.jhl
```

첫 명령은 `..#####...##`을 출력합니다. 두 번째는 버튼을 눌렀다가
떼고 다시 누른 결과인 `"##.\n"`을 보여 줍니다. 세 번째는 가져온 모듈까지
정리 아홉 개를 확인합니다. 마지막 명령은 두 커널이 공통으로 호출하는
함수의 [메모리 사용 한도](docs/stack.ko.md)를 검사합니다.

```text
sample  x86_64  heap == 0  stack <= 88
sample  aarch64  heap == 0  stack <= 112
```

같은 파일로 부팅 이미지 두 개를 만들고 `sample`만 [C나 C++에서 호출](docs/abi.ko.md)할
수 있습니다. `-o`에는 새 파일 경로를 지정하세요. [QEMU 실습](examples/kernel/README.ko.md)에서
두 이미지를 부팅하고 선점형 스케줄러를 만드는 법을 다룹니다.

```sh
jihoop build --target x86_64-multiboot -o out/lamp.bin examples/kernel/lamp.jhl
jihoop build --target aarch64-virt -o out/lamp.elf examples/kernel/lamp.jhl
jihoop object --entry sample -o out/sample.o examples/kernel/lamp.jhl
jihoop header --entry sample -o out/sample.h examples/kernel/lamp.jhl
```

두 커널은 타이머와 태스크별 스택이 있는 단일 코어 실습용입니다. 태스크들은
주소 공간을 공유하며 사용자 프로세스 격리와 파일 시스템은 없습니다.

## 프로그램 만들기

[인사 예제](examples/hello.jhl)는 이름을 읽어 한 줄을 출력합니다.
`jihoop run examples/hello.jhl`을 실행하고 `Ada`를 입력하세요.
정리는 그대로 두고 인사말만 바꾸면 검사기가 실제 값과 기대한 값을
함께 보여 줍니다.

```jhl
import "@std/console.jhl" as Console

def greeting(name: Bytes): Bytes =
    "Hello, " ++ (if len(name) == 0 then "Jihoop" else name) ++ "!"

theorem helloAda(): Path(Bytes, greeting("Ada"), "Hello, Ada!") = refl

def main() = do
    let name ← Console.readLine()
    Console.println(greeting(name))
```

`main`의 타입을 보고 컴파일러가 프로그램을 어떻게 시작할지 정합니다.
`do`는 블록의 나머지를 콜백으로 넘깁니다. `greeting`은 터미널 없이도
계산하고 증명할 수 있습니다. [값의 수명 규칙](docs/memory.ko.md)은
하나입니다. 값은 변하지 않으며 콜백 안에서도 참조할 수 있는 동안
유효합니다. 네 운영 환경에서 쓰지 않는 메모리는 자동으로 회수합니다.
회수 중 잠시 멈추거나 블록 전체가 남을 수 있습니다. 커널과 C용 함수는
힙 없이 동작해야 하며 컴파일러가 코드 생성 과정에서 이 조건을 검사합니다.

## 새 프로젝트 시작하기

```sh
jihoop init hello
cd hello
jihoop run -- Ada
jihoop prove
jihoop test
jihoop lock
jihoop build --locked
```

`Hello, Ada!`를 출력하고 증명과 테스트를 확인한 뒤 의존하는 소스를
기록하고 실행 파일 `hello`를 만듭니다. Windows에서는 `hello.exe`입니다.
`src/greeting.jhl`을 수정하고 다시 `jihoop prove`를 실행해 보세요.
대화형으로 실험할 때는 `jihoop repl`을, 편집기와 연결할 때는
`jihoop lsp`를 사용합니다.

## 컴파일러는 어디까지 증명했을까

[컴파일러 증명](proof/README.ko.md)은 위의 `light`와 스칼라 프로그램
16개를 네 환경용으로 컴파일한 오브젝트 코드를 검사합니다. 가능한 모든
입력에서 명령어 모델의 결과가 소스의 계산 결과와 같음을 보입니다.
별도 귀납 증명은 깊이 조건을 만족하는 식 트리를 중간 코드로 바꾸는
과정을 다룹니다. 명령어 모델, 증명 검사기와 런타임은 신뢰해야 하며,
컴파일러 전체의 정확성은 아직 증명하지 못했습니다. [문서 모음](docs/README.ko.md)에서
예제와 검사 재현 방법을 확인할 수 있습니다.

0.32는 [0.31](https://github.com/jihoop-lang/jihoop/releases/tag/v0.31.0)과
완전히 호환되지 않습니다. 지원 범위에 드는 순수 `.jhp` 코드는
[`jihoop port`](docs/port.ko.md)로 옮길 수 있습니다. 이전 `jproof`,
WASI 백엔드와 0.31 도구는 이전 릴리스에 남아 있습니다.

[릴리스 노트](docs/releases/0.32.0.md) · [Apache-2.0](LICENSE)
