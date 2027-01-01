# 네이티브 타깃

[English](targets.md) · [Windows x64](windows.ko.md) · [Apple Silicon](macos.ko.md) · [네이티브 도구](tool.ko.md)

`out/jihoop`에 Jihoop 0.32를 준비하고 저장소 루트에서 실행하세요.
출력 파일에는 새 이름을 사용합니다. 먼저 [모듈 예제](../examples/modules/main.jhl)를
검사해 봅니다.

```sh
out/jihoop targets
out/jihoop check examples/modules/main.jhl
out/jihoop prove examples/modules/main.jhl
out/jihoop run examples/modules/main.jhl
```

컴파일러가 진입 파일의 `import`를 따라가며 필요한 파일을 찾습니다.
이 예제에서 `prove`는 파일 세 개에 걸친 정리 두 개를 검사하고 `run`은
`south`를 출력합니다. 소스 파일 목록을 모두 직접 지정할 때는 `-- FILE...`을
사용하세요.

## 함수 하나만 골라서 쓰기

[전등 예제](../examples/kernel/lamp.jhl)에 원하는 버튼 입력을 넣어 봅니다.
첫 명령은 두 번 켜지고 한 번 꺼진 결과인 `##.`을 출력합니다. 두 번째
명령은 불을 전환하는 불리언 함수의 자원 사용량을 두 아키텍처에서 검사합니다.

```sh
printf 101 | out/jihoop run --entry replay examples/kernel/lamp.jhl
out/jihoop verify --entry light examples/kernel/lamp.jhl
out/jihoop object --entry sample -o out/sample.o examples/kernel/lamp.jhl
```

`--entry 이름`에는 모듈 접두사 없이 함수 이름을 씁니다. 전체 입력 파일에서
정의가 하나여야 합니다. `build`, `run`, `object`, `header`, `verify`에서 실행하거나
내보내거나 측정할 함수를 선택합니다. 소스에 적힌 조건과 증명은 여전히 모두
검사합니다. 일반 프로그램은 `main`을 사용하고 보드는 `kernel`을 먼저 찾은 뒤
없으면 `main`을 사용합니다.

## 프로그램과 오브젝트 파일

`build`, `object`에서 `--target`을 생략하면 현재 호스트가
선택됩니다. `run`은 항상 호스트용으로 컴파일합니다. 교차 컴파일로 만든
파일은 선택한 환경으로 옮겨서 사용할 수 있습니다.

| 타깃 | 실행 파일 | 오브젝트 | 머신 식별자 | 실행 환경 |
|---|---|---|---:|---|
| `x86_64-linux` | 정적 ELF64 | ELF64 | `62` | Linux 시스템 호출 |
| `aarch64-linux` | 정적 ELF64 | ELF64 | `183` | Linux 시스템 호출 |
| `x86_64-windows` | PE32+ 콘솔 | COFF | `0x8664` | Win32 |
| `aarch64-macos` | Mach-O arm64 PIE | Mach-O | `0x100000c` | dyld와 libSystem |

별칭 `x86_64`와 `aarch64`는 어느 호스트에서나 Linux를 가리킵니다.
`windows`는 Windows x64, `macos`는 Apple Silicon입니다. `main`의 선택적
세 번째 인자에는 실행 중인 프로그램의 머신 식별자가 들어갑니다.
`Process`를 반환하는 `main(args, machine)`도 같은 식별자를 받습니다.

```sh
out/jihoop build --target x86_64-windows -o out/compass.exe examples/modules/main.jhl
out/jihoop build --target aarch64-macos -o out/compass-mac examples/modules/main.jhl
out/jihoop build --target aarch64-linux -o out/lines-arm examples/stream.jhl
out/jihoop build --target x86_64-linux -o out/echo-x64 examples/tool.jhl
out/jihoop object --target aarch64-linux -o out/ring-arm.o examples/object_pair.jhl
out/jihoop build selfhost --target x86_64-windows -o out/compiler-win.exe
```

- `build`의 진입점은 `main`입니다. `build selfhost`는 [컴파일러 소스](../compiler/)를
  파일 이름순으로 정렬하고 선택한 타깃용 도구로 Jihoop 자체를 빌드합니다.
- [`main`](../examples/stream.jhl)이 `Transition`을 반환하면 한 바이트씩
  처리하며 `U64` 상태를 이어 갑니다. [`Process`](tool.ko.md)를 반환해 입력,
  파일 접근 등의 작업을 요청할 수도 있습니다.
- [`object`와 `header`](abi.ko.md)는 C에서 호출할 함수와 선언을 만듭니다.
  기본 심볼은 `jihoop_main`입니다. `--entry sample`이면 `jihoop_sample`입니다.
  [링 버퍼 예제](../examples/object_pair.jhl)는 바이트 범위를 빌려 읽고
  두 워드를 반환합니다. 링크할 때는 선택한 타깃의 C ABI를 따르세요.
  컴파일러는 힙이 필요한 코드를 거부합니다.

## 부팅 가능한 커널

`build --target`으로 보드를 선택하세요. 같은 [스케줄링 정책](../examples/kernel/round_robin.jhl)을
두 종류의 단일 코어 QEMU 보드에서 실행할 수 있습니다.

```sh
out/jihoop targets kernel
out/jihoop build --target x86_64-multiboot -o out/schedule.bin examples/kernel/round_robin.jhl
out/jihoop build --target aarch64-virt -o out/schedule.elf examples/kernel/round_robin.jhl
```

컴파일러가 초기화 코드와 타이머 인터럽트 처리, 태스크 전환 코드를 생성합니다.
커널 진입점과 실행 방법은 [부팅 안내와 제한 사항](../examples/kernel/README.ko.md)과
[커널 연산](../lib/kernel.jhl)을 참고하세요.

## 프로그램 실행

- Linux에서 `run`은 실행 권한이 있는 익명 파일과 `execveat`을 사용합니다.
  커널이 실행 가능한 `memfd` 파일을 허용해야 합니다.
- [Windows](windows.ko.md)는 UTF-8 경로와 인자를 UTF-16으로 변환하고
  `CreateProcessW`로 임시 실행 파일을 시작합니다. 소스의 `import` 경로에는
  슬래시를 사용하세요.
- [Apple Silicon](macos.ko.md)에서는 macOS 11 이상이 필요합니다. `run`은
  전용 임시 파일과 `posix_spawn`을 사용합니다. 컴파일러가 로컬 무결성
  확인용 애드혹 서명을 만들며 실행 여부는 시스템 정책에 따릅니다.

운영체제 정책으로 실행이 차단되면 실행 가능한 볼륨에 `build -o NEW`로
저장하세요. [기계어 증명](../proof/README.ko.md)은 명시된 연산에 적용됩니다.
로더와 운영체제 서비스, 서명 구현은 증명 범위 밖입니다.
