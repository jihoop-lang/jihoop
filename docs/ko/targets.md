# 타깃과 교차 컴파일

`build`, `check`와 `emit-core`에 `--target`을 지정할 수 있습니다.
호스트 타깃에서는 `cc`도 지원합니다. 기본값은 컴파일러가 실행 중인
운영체제와 아키텍처입니다.
`run`은 현재 네이티브 호스트용 프로그램을 실행합니다. 다른 타깃이나 WASI 모듈에는
`build`를 쓰세요. 네이티브 호스트에서는 [`jihoop stage`](tools.md)에도
`--target`을 지정해 실행 파일과 필요한 리소스를 함께 묶을 수 있습니다.

소스와 타깃에 따라 필요한 검사 범위를 선택하세요.

- 시스템 코드에는 `.jhp`를 씁니다. `--verified`를 추가하면 입력 파일의
  모든 함수에 증명을 요구합니다.
- [효과와 증명](checked.md)을 검사할 때는 `.jihoop`이나 `--checked`를
  쓰세요. `.jhp` 파일의 첫 줄에 `checked`를 적어도 됩니다.
- 시스템 코드에 `--certified`를 지정하면 가져온 모듈까지 검증합니다.
  [실행 파일 증명](pcc.md)은 리눅스 x86-64와 AArch64, WASI, 일부 JX64
  명령과 상태 코드만 반환하는 UEFI 프로그램을 지원합니다. 생성한 파일은
  `jproof`로 실행 없이 검사할 수 있습니다.

| 타깃 (짧은 이름) | 파일 | 포인터 크기와 정렬 | 플랫폼 인터페이스 |
| --- | --- | --- | --- |
| `x86_64-linux` (`x86_64`) | ELF64 | 8 | 리눅스 x86-64 시스템 호출 |
| `aarch64-linux` (`aarch64`) | ELF64 | 8 | 리눅스 AArch64 시스템 호출 |
| `x86_64-jihoox` (`jihoox`) | JX64 | 8 | Jihoox 서비스, System V C 호출 규약 |
| `aarch64-macos` (`macos`) | Mach-O arm64 | 8 | Apple Silicon, libSystem |
| `x86_64-windows` (`windows`) | PE32+ x64 | 8 | Windows 콘솔, Win32 |
| `x86_64-uefi` (`uefi`) | PE32+ EFI 애플리케이션 | 8 | x64 펌웨어, EFIAPI |
| `wasm32-wasi` (`wasm32`) | WebAssembly 명령 모듈 | 4 | WASI Preview 1과 대량 메모리 연산 |

두 이름으로 같은 코드를 생성합니다. `libjihoop.target.target_id(name)`은
두 이름을 모두 받아들이며 모르는 이름에는 0을 반환합니다. `target_info(id)`의
`name`은 전체 이름이고 `suffix`는 소스 파일 선택에 쓰는 짧은 이름입니다.
`cpu`, `os`, `abi`, `format`, `extension`으로 CPU, 운영체제, C 호출 규약,
파일 형식과 실행 파일 확장자를 각각 확인할 수 있습니다.

## 플랫폼별로 빌드하기

```sh
./bootstrap/stage1
out/jihoop build --offline --target x86_64 examples/hello.jhp -o out/hello.x86
out/jihoop build --offline --target aarch64 examples/hello.jhp -o out/hello.arm
out/jihoop build --offline --target jihoox examples/hello.jhp -o out/hello.jx
out/jihoop build --offline --target macos examples/hello.jhp -o out/hello-mac
out/jihoop build --offline --target windows examples/hello.jhp -o out/hello.exe
out/jihoop build --offline --target uefi examples/checked/firmware.jihoop -o out/firmware.efi
out/jihoop build --offline --target wasm32 examples/hello.jhp -o out/hello.wasm
```

QEMU 사용자 모드 에뮬레이터와 Node.js가 설치된 x86-64 리눅스에서 다음과 같이 실행합니다.

```sh
out/hello.x86 world
qemu-aarch64 out/hello.arm world
node scripts/wasi.cjs out/hello.wasm world
```

세 명령 모두 `Hello, world`를 출력합니다. 빌드에는 jihoop만 있으면 됩니다.
에뮬레이터와 런타임은 다른 타깃의 바이너리를 실행할 때 씁니다. AArch64
리눅스에서는 `out/hello.arm`을 직접 실행합니다.

## x86-64 Jihoox

게스트에서 실행할 JX64 프로그램은 `--target jihoox`로, 커널의 펌웨어
진입점은 `--target uefi`로 빌드합니다. 이 저장소에서
`out/jihoop build --offline -O3 --target jihoox`를 실행하면 게스트용
`jihoop`과 `jproof`가 `out/native/jihoox/bin/`에 생깁니다.

x86-64 리눅스에서 [Jihoox](https://github.com/jihoop-lang/jihoox)와
Jihoop을 이웃한 디렉터리에 두고 전체 시스템을 빌드해 보세요.
첫 명령은 Jihoox의 `out/esp/EFI/BOOT/`에 커널 `BOOTX64.EFI`와
게스트 파일 시스템 `JIHOOX.FS`를 만듭니다. 두 번째 명령은 호스트에서
게스트 예제의 서비스 요청과 권한 상속 증명을 검사합니다.

```sh
out/jihoop -C ../jihoox build --offline -O3
out/jihoop -C ../jihoox test --offline -O3 jx/checked jx/policy
```

QEMU와 OVMF가 있다면 `out/jihoop -C ../jihoox test --offline -O3 guest/compiler interactive/checked`로
게스트에서 커널을 다시 빌드해 원본과 비교하고 `:checked` 세션도 시험하세요.
게스트 컴파일러의 기본 타깃은 `x86_64-jihoox`입니다.
Jihoox 프롬프트에서 한 줄씩 입력해 타깃과 CPU 수를 확인해 보세요.

```text
import libjihoop.platform { HOST_TARGET }
import libjihoop.target { target_info }
str(target_info(HOST_TARGET).name)
import std.thread
thread.cpu_count()
thread.current_cpu()
```

명령행 인수를 콘솔에 한 줄씩 출력하는 JX64 프로그램을 빌드해 보세요.

```sh
out/jihoop build --offline --target jihoox --services console -e 'fn main(args: []str) { for arg in args { println(arg) } }' -o out/show-args
```

`args`에는 프로그램 이름이 빠지고 빈 인수는 그대로 남습니다. 커널은 초기
스택 포인터가 가리키는 곳에 [`Launch` 레코드](../../lib/libjihoop/jihoox.jhp)를
둡니다. 이 레코드에는 허용한 서비스와 프로그램 이름, 인수, 환경 변수가
들어 있습니다. [시작 코드](../../lib/libjihoop/crt.jhp)는 `main()`과
`main(argc: i64)`, `main(argc: i64, argv: **u8)`도 지원합니다. 뒤의 두
방식에서는 프로그램 이름도 셉니다. 시작 코드를 직접 작성할 때는
`fn _start()`를 정의하거나 `libjihoop.jihoox`에서 `Launch`를 가져와
`fn _start(launch: *Launch)`를 정의하세요. 직접 작성한 시작 코드는
프로세스를 스스로 종료해야 합니다.

### 서비스 요청하기

Jihoox 실행 파일에는 `check`, `build`, `cc`와 Jihoox의 `run`에서
`--services`를 쓸 수 있습니다. `all`, `none` 또는 쉼표로 구분한 이름을
지정하세요. 일반 시스템 코드와 C 프로그램은 기본으로 `all`을 요청합니다.

| 서비스 | 비트 값 | `.jihoop`의 `main`에서 이 서비스를 요청하는 효과 |
| --- | --- | --- |
| `console` | 1 | `IO` |
| `files` | 2 | `Files` |
| `clock` | 4 | `Clock` |
| `threads` | 8 | 없음 |
| `tasks` | 16 | `Tasks` |

[자식 실행 예제](checked-jobs.md)의 `captureTask`에는 `Files`, `Clock`,
`Tasks`가 필요합니다. 여기에 `IO`를 더한 `main`의 서비스 값은 23입니다.

```sh
out/jihoop build --offline --target jihoox examples/checked/timed.jihoop -o out/timed.jx
```

서비스를 직접 지정하면 컴파일러가 선언한 효과에 필요한 서비스가 모두
있는지 확인합니다. `IO`는 `console`이나 `files` 중 하나가 있으면 됩니다.
출력이 콘솔과 파일 양쪽으로 갈 수 있다면 `--services console,files`를
쓰세요. 커널은 스트림의 실제 목적지를 확인합니다. 자식 실행이나 프로그램
교체에는 `files`와 `tasks`가 모두 필요합니다. 로더는 호출자에게 없는
서비스를 새 프로그램이 요청하면 실행을 거부합니다.

RAM 파일 시스템은 `std.file`과 `std.directory`로 다룹니다. `std.time`으로 시간을 읽거나
대기하고 `std.thread.spawn`과 `join`으로 병렬 작업을 실행하세요.
`std.time.unix_ns()`는 부팅할 때 펌웨어에서 유효한 시각을 받지 못하면 `-61`을 반환합니다.
경과 시간을 잴 때는 `monotonic_ns()`를 사용하세요.

콘솔에서는 [`std.terminal`](#네이티브-스레드와-터미널)로 원시 모드를 설정하거나
키 입력을 기다리고 화면 크기를 읽을 수 있습니다. 자식 프로세스의 표준 입력이
파일로 리디렉션될 수 있으므로 모드를 바꾸기 전에 `terminal.is_terminal(0)`을 확인하세요.

[`std.task`](tasks.md)와 [`std.process`](#네이티브-프로세스와-경로)는 [Jihoox 시스템 호출](../../lib/libjihoop/jihoox.jhp)로
자식 프로세스를 시작합니다. 자식은 지정한 세 표준 스트림을 전달받습니다.
프로그램 이름과 인수는 합쳐서 최대 64개, 환경 변수는 별도로 최대 64개까지
전달할 수 있습니다. 서술자, 문자열, 시작 레코드가 모두 4 KiB 페이지 하나에
들어가야 합니다. `libjihoop.jihoox.launch_room(argc, envc)`로 문자열에
쓸 수 있는 바이트 수를 계산하세요. 각 문자열의 끝에 붙는 0도 포함합니다.
`argc`에 프로그램 이름도 세세요. 개수가 잘못되면 음수를 반환합니다.
`capture`는 메모리에 만든 파일을 사용합니다. 부모가 종료되면 커널이 남은
하위 프로세스도 종료하므로 `main`에서 반환하기 전에 자식의 종료를 기다리세요.
`cc`에서는 정적 라이브러리를 사용하세요. Jihoox는 동적 로더, `fork`, 파이프, 유닉스
소켓과 `--watch`를 지원하지 않습니다. 지원하지 않는 시스템 호출은
`-38`(`ENOSYS`)을 반환합니다.

### 프로그램 검사와 작업 실행

Jihoox 프롬프트에서는 [`libjihoop.kernel`](../../lib/libjihoop/kernel.jihoox.jhp)을
자동으로 가져옵니다. 소스 파일에서는 직접 가져오세요. 다음 프로그램을
`--target jihoox --services console,files`로 빌드해 보세요.

```text
import libjihoop.kernel

fn main() -> i64 {
    let current = kernel.services()
    if !current.files { return 1 }
    let info = kernel.inspect("/bin/jihoop")
    if info.error != 0 { return 2 }
    println(info.format, info.entry, info.code)
    0
}
```

`kernel.services() -> Services`는 현재 프로세스가 사용할 수 있는 서비스를
불리언 값 다섯 개로 알려 줍니다. `kernel.inspect(path: str) -> Program`은
프로그램을 실행하지 않고 정보를 읽으며 `files` 서비스가 필요합니다. 먼저 `error`가
0인지 확인하세요. 성공하면 `format`, `version`, `entry`, `services`에서
파일 형식, 버전, 진입점, 요청한 서비스를 확인할 수 있습니다. `code`,
`literals`, `data`, `zeroed_bytes`, `debug`의 단위는 바이트입니다.

커널을 백그라운드에서 다시 빌드하려면 `jihoox>`에 한 줄씩 입력하세요.
프롬프트는 다음 줄에서도 `work`라는 이름으로 같은 작업을 찾습니다.

```text
let work = kernel.rebuild()
kernel.jobs()
work.status()
work.output()
work.wait()
```

`work.` 뒤에 **Tab**을 누르면 사용할 수 있는 기능이 보입니다.
`status()`는 `JobState`를 반환하고 `output()`은 모아 둔 출력을 보여 줍니다.
`wait()`는 작업이 끝나면 결과를 회수하고 `JobExit`을 반환합니다.
`code`와 `signal`은 종료 상태와 신호를, `compared`는 커널 이미지에서 일치한
바이트 수를 나타냅니다. 작업 상태가 `Input`이면 `work.foreground()`로
키보드 입력을 넘기세요. `work.cancel()`은 작업을 중단하고 결과를
회수합니다. 결과를 회수하면 이름을 다시 쓸 수 있습니다.

프로그램은 `kernel.run(path)`나 `kernel.launch(path, args)`로 실행합니다.
`kernel.build(dir)`와 `kernel.test(dir)`는 프로젝트 빌드와 테스트를
오프라인으로 실행합니다. 이 작업 제어 기능은 프롬프트에서 포그라운드로
실행하는 식에 제공됩니다. 독립 프로그램의 자식 프로세스는 `std.process`로
관리하세요.

### JX64 실행 파일 증명 검사하기

`--certified`로 상태 코드만 반환하는 프로그램을 만들 때는 서비스를
요청하지 않는 `main()`이나 `main(argc: i64)`를 쓰세요. 출력이 고정된
`main()`에는 `--services console`을 지정합니다. `jproof`는 기계어,
권한, 진입점과 증명을 검사합니다.

```sh
out/jihoop build --offline --certified --target jihoox --services console -e 'fn main() -> i64 { println("Hello, world"); 0 }' -o out/greeting.jx
out/jproof out/greeting.jx
```

[로더의 배치 계산](../../lib/libjihoop/jx_bounds.jhp)은 파일의 각 구간이
이어지고 메모리 구간은 페이지 경계에서 시작하며 진입점은 실행 코드
안에 있음을 증명합니다. 아래 증명의 범위는 산술 계산입니다.
헤더를 읽고 페이지를 매핑하는 코드는 따로 검토해야 합니다.

```sh
out/jihoop check --certified --lib --target uefi --vc-core out/jx.core lib/libjihoop/jx_bounds.jhp
out/jihoop check --certified --lib --target uefi -O3 --vc-proof out/jx.jvc lib/libjihoop/jx_bounds.jhp
out/jproof out/jx.jvc out/jx.core
```

### JX64 실행 파일 배치

`target_info`가 알려 주는 `format`은 `"jx"`이고 확장자는 빈 문자열입니다.
[JX64 작성기](../../compiler/tinyasm/jx.jhp)는 소스에서 직접 빌드할 때와
정적 링크를 할 때 같은 형식의 실행 파일을 만듭니다. `cc -c`는 재배치
가능한 ELF 오브젝트를 만듭니다. 정적 링커는 개별 파일이나 아카이브에서
이 오브젝트를 읽습니다.

버전 1의 첫 40바이트는 리틀 엔디언 헤더입니다. 처음 4바이트 `JX64` 뒤에
파일 형식 버전, 시작 ABI 버전, 진입점 종류, 플래그가 각각 1바이트씩
이어집니다. 그다음 32비트 워드 8개에는 코드 내 진입점 오프셋, 초기 데이터
크기, 메모리에서의 데이터 크기, 리터럴 크기, 코드 크기, 디버그 데이터
크기, 서비스 마스크, 예약 값 0이 들어갑니다. 모든 크기는 바이트 단위입니다.

파일에는 초기 데이터, 리터럴, 코드, 선택적 디버그 데이터가 빈틈없이
이어집니다. 로더는 쓰기 가능한 데이터, 읽기 전용 리터럴, 실행 가능한 코드를
각각 별도의 4 KiB 페이지에 배치합니다. 0으로 채우는 데이터까지 포함해
메모리에 적재할 영역이 주소 4 MiB부터 16 MiB 사이에 들어가야 합니다.
큰 버퍼는 실행 중에 `std.arena`로 할당하세요. 헤더와 디버그 영역은
메모리에 매핑하지 않습니다.

`-g`를 쓰면 디버그 레코드마다 이름 길이 1바이트, 이름 바이트, 32비트 본문
길이와 본문이 들어갑니다. `.names`의 각 항목은 코드 시작 주소를 기준으로
한 함수 오프셋과 크기를 32비트 워드 2개에 기록하고 그 뒤에 NUL로 끝나는
이름을 붙입니다. 나머지 레코드는 메모리에 적재한 주소를 쓰는 DWARF
표입니다. [`libjihoop.jx.inspect(bytes)`](../../lib/libjihoop/jx.jhp)로
헤더를 읽고 디버그 영역을 찾을 수 있습니다. 진입점 주소가 0이면 잘못된
이미지입니다. [이미지 검사](testing.md)와
[Jihoox 테스트](../../tests/cases/jihoox.jhp)를 참고하세요.

### JX64의 명령 주소에서 소스 찾기

시스템 프로그램을 `-g`로 빌드한 뒤
[`libjihoop.jx_debug`](../../lib/libjihoop/jx_debug.jhp)로 실행 파일의
바이트를 읽으세요. 호스트와 게스트 모두 외부 디버거 없이 사용할 수 있습니다.

```sh
out/jihoop build --offline --target jihoox -g -O0 examples/tree.jhp -o out/tree.jx
```

`function(bytes, "main")`은 이름이 하나뿐인 함수의 시작 위치를 찾습니다.
예제의 결과는 `examples/tree.jhp:14:4`입니다. 예외가 발생하면
`lookup(bytes, rip)`에 콘솔의 RIP 값을 절대 주소로 넣으세요.
최적화로 인라인된 코드는 호출자의 함수 이름과 피호출자의 소스 위치를
함께 표시할 수 있습니다. `start == 0`은 찾지 못했다는 뜻입니다.
어댑터에는 소스 위치가 없을 수 있고 0.29.0의 이미지는 열 번호가 0입니다.
행과 UTF-8 바이트 열은 1부터 셉니다. 반환된 경로와 함수 이름은 원본
바이트를 빌리며, 진단용 정보이므로 신뢰하기 전에 내용을 확인하세요.

## x86-64 UEFI

### 효과를 검사하는 펌웨어

[펌웨어 예제](../../examples/checked/firmware.jihoop)의
`def efi_main() : u64 ! Hardware`는 포인터를 직접 받지 않습니다.
진입 코드가 시스템 테이블의 서명을 확인한 뒤 `firmwareRevision()`으로
버전을 읽고 `firmwareWrite()`로 인사말을 출력합니다. 이 타깃의 진입점은
`Hardware`, `State`, `Div` 효과만 허용하며 64비트 EFI 상태를 반환합니다.

### 시스템 코드에서 펌웨어 호출하기

저장소에서 [펌웨어 인사 예제](../../examples/native/uefi.jhp)를 빌드해 보세요.
FAT 볼륨의 [이동식 미디어 기본 경로](https://uefi.org/specs/UEFI/2.10/03_Boot_Manager.html)에
파일을 두면 펌웨어가 애플리케이션을 찾을 수 있습니다.

```sh
mkdir -p out/uefi/esp/EFI/BOOT
out/jihoop build --offline --target x86_64-uefi -O3 examples/native/uefi.jhp -o out/uefi/esp/EFI/BOOT/BOOTX64.EFI
```

Jihoop은 DLL을 가져오지 않고 재배치할 수 있는 서명 없는 EFI 애플리케이션을
만듭니다. SDK나 외부 링커가 필요 없습니다.
[Secure Boot](https://uefi.org/specs/UEFI/2.10/32_Secure_Boot_and_Driver_Signing.html)
정책에 따라 신뢰할 수 있는 서명이 필요할 수 있습니다.

펌웨어는 [진입점](https://uefi.org/specs/UEFI/2.10/04_EFI_System_Table.html)에
이미지 핸들과 시스템 테이블 포인터를 넘깁니다. 두 번째 인자는 `*u8`이나 직접
정의한 테이블의 포인터로도 받을 수 있습니다. 호출자에게 제어를 돌려줄 때는
EFI 상태 코드 64비트를 그대로 `u64`로 반환하세요.

```text
import libjihoop.uefi as efi

fn efi_main(image: *u8, system: *efi.SystemTable) -> u64 {
    if image == null || system == null || system.header.signature != efi.SYSTEM_TABLE_SIGNATURE {
        return efi.INVALID_PARAMETER
    }
    efi.write(system.con_out, "Hello from Jihoop on x86-64 UEFI!\r\n")
}
```

`jihoop init`으로 만든 새 프로젝트에서는 이 코드를 `src/main.jhp`에 넣으세요.
`jihoop build --project --target uefi`는 `out/NAME.efi`를 만듭니다.
부팅 경로에 바로 저장하려면 `build.jhp`를 아래처럼 작성하고
`jihoop build boot --target uefi`를 실행하세요. 두 [작업](tasks.md) 모두
`project.jhp`에 선언한 진입 파일을 사용합니다.

```text
import std.build { Context, executable, project }
import "project.jhp" as config

pub fn build(ctx: *Context) {
    project(ctx)
}

pub fn boot(ctx: *Context) {
    executable(ctx, config.project().entry, "out/uefi/esp/EFI/BOOT/BOOTX64.EFI")
}
```

[펌웨어 인터페이스](../../lib/libjihoop/uefi.jhp)에는 콘솔, 메모리 할당,
메모리 맵, `Stall`, `ExitBootServices`와 시스템 재설정이 있습니다. `efi.write`는 스택에서
UTF-8을 NUL로 끝나는 UCS-2로 변환합니다. 잘못된 UTF-8, 문자열 안의 NUL,
U+FFFF를 넘는 문자는 거부합니다. 줄을 바꿀 때는 `\r\n`을 쓰세요.
펌웨어 함수는 `cfn` 필드로 호출하고 콜백은 `c_callback`으로 전달합니다.
둘 다 [x64 펌웨어 호출 규약](https://uefi.org/specs/UEFI/2.10/02_Overview.html)을 따릅니다.

[펌웨어 시계](https://uefi.org/specs/UEFI/2.10/08_Services_Runtime_Services.html#time-services)를
읽으려면 0으로 초기화한 `efi.Time`을 준비하고
`system.runtime_services.get_time(&value, null)`을 호출하세요. 시계의 세부 정보도
받으려면 두 번째 인자로 `efi.TimeCapabilities`의 포인터를 넘기세요. 결과가
`efi.SUCCESS`이면 현지 시각에 `value.timezone`분을 더해 UTC로 변환합니다.
`efi.UNSPECIFIED_TIMEZONE`이면 펌웨어가 시차를 제공하지 않은 것입니다.

`locate_protocol`로 현재 [그래픽 출력](https://uefi.org/specs/UEFI/2.10/12_Protocols_Console_Support.html)을
찾을 수 있습니다. 모드 정보는 펌웨어가 소유합니다. `efi.PIXEL_RGB`나
`efi.PIXEL_BGR`이면 부트 서비스를 종료하기 전에 프레임버퍼 주소, 바이트 크기,
해상도, 픽셀 형식과 `pixels_per_scan_line`을 저장하세요. 한 줄에는 여백이
포함될 수 있습니다. 다른 모드에는 선형 프레임버퍼가 없을 수도 있습니다.

```text
import libjihoop.uefi as efi

fn current_mode(boot: *efi.BootServices) -> *efi.GraphicsMode {
    var guid = efi.GRAPHICS_OUTPUT_GUID
    var raw: *u8 = null
    if boot.locate_protocol(&guid, null, &raw) != efi.SUCCESS || raw == null { return null }
    (raw as *efi.GraphicsOutput).mode
}
```

[같은 볼륨의 파일](https://uefi.org/specs/UEFI/2.10/13_Protocols_Media_Access.html)을
열려면 이미지 핸들과 `efi.LOADED_IMAGE_GUID`를 `handle_protocol`에 넘기세요.
그다음 `LoadedImage.device_handle`과 `efi.SIMPLE_FILE_SYSTEM_GUID`로 같은 함수를
호출하세요. `SimpleFileSystem.open_volume`으로 루트를 열고
`efi.ucs2(buf[..], path)`로 NUL로 끝나는 경로를 준비한 다음
`efi.FILE_MODE_READ`를 지정해 `File.open`으로 파일을 여세요.
각 단계에서 상태 코드를 확인하세요. 마지막 메모리 맵을 얻기 전에 파일과
루트 핸들을 모두 닫아야 합니다. `efi.configuration(system, efi.ACPI_TABLE_GUID)`는
ACPI 2.0 이상 루트 포인터를 찾습니다. 없으면 `null`을 반환합니다.

10밀리초 동안 타임스탬프 카운터가 얼마나 증가하는지 추정하려면
`boot.stall(10000)`을 호출하기 전과 후에 카운터를 읽으세요. 대기 시간의
단위는 마이크로초이며 실제로는 더 오래 걸릴 수 있습니다. 마지막 메모리 맵을
받기 전에 측정을 마치고 증가량을 저장해 두면 부트 서비스 종료 후에도 쓸 수 있습니다.

```text
import libjihoop.uefi as efi

fn timestamp() -> u64 {
    asm {
        rdtsc
        shl rdx, 32
        or rax, rdx
        out rax
    } as u64
}

fn sample(boot: *efi.BootServices) -> u64 {
    if boot.stall == null { return 0 }
    let start = timestamp()
    if boot.stall(10000) != efi.SUCCESS { return 0 }
    timestamp() - start
}
```

이 타깃은 Jihoop 소스만 받습니다. C 소스 파일과 C 헤더 가져오기는 지원하지
않습니다. 프로세스 시작 코드, `std.io`, `std.arena`, 리눅스 시스템 호출과
동적 로더가 없습니다. 콘솔 출력은 부트 서비스를 종료하기 전에 마치세요.
[`ExitBootServices`](https://uefi.org/specs/UEFI/2.10/07_Services_Boot_Services.html)가
성공하면 운영체제가 시스템을 제어합니다. 이후에는 펌웨어로 반환하거나
부트 서비스와 콘솔 프로토콜을 다시 호출하면 안 됩니다.

QEMU에서 부팅하려면 같은 버전의 OVMF 코드 파일과 변수 파일을 준비하세요.
아래 명령은 Debian 경로를 사용합니다. 가상 머신은 부팅 디렉터리를 읽기 전용으로
열고 변수 저장소의 변경 사항은 임시 스냅샷에 기록합니다.

```sh
qemu-system-x86_64 -machine q35,accel=tcg -m 128M -nic none \
  -display none -vga none -serial stdio -monitor none \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
  -drive if=pflash,format=raw,snapshot=on,file=/usr/share/OVMF/OVMF_VARS_4M.fd \
  -drive if=virtio,format=raw,readonly=on,file=fat:out/uefi/esp
```

시리얼 콘솔에 `Hello from Jihoop on x86-64 UEFI!`가 출력된 뒤 펌웨어로
돌아갑니다. Ctrl+C로 QEMU를 종료하세요. `out/jihoop test uefi images/uefi`는
에뮬레이터 없이 실행됩니다. 선택 테스트 `out/jihoop test uefi_boot/handoff`는
[테스트 전용 이미지](../../tests/uefi_boot.jhp)로 부팅해 메모리 맵을 읽고,
부트 서비스를 종료한 뒤 가상 머신의 전원을 끕니다. 실행 파일과 펌웨어 경로는
`QEMU_SYSTEM_X86_64`, `OVMF_CODE`, `OVMF_VARS`로 바꿀 수 있습니다.

### 상태 코드만 반환하는 EFI 이미지 증명 검사하기

[상태 예제](../../examples/native/verified_uefi.jhp)의 입력은 RCX의 이미지 핸들과
RDX의 시스템 테이블 포인터입니다. `--certified`를 쓰면 두 포인터가
널이거나 서로 같은지에 따라 상태를 결정할 수 있습니다. 이 범위에서는
포인터 역참조와 인라인 어셈블리, 콜백, 펌웨어 호출을 허용하지 않습니다.
별도로 검토한 [비트 벡터 그래프](symbolic.md)와 이미지를 비교하세요.

```sh
out/jihoop check --certified --target uefi --bv-proof out/status.jbv examples/native/verified_uefi.jhp
out/jihoop build --offline --certified --target uefi -O3 examples/native/verified_uefi.jhp -o out/status.efi
out/jproof out/status.efi out/status.jbv
out/jproof out/status.efi --show
```

`jproof`는 모든 입력에서 반환한 상태가 Core와 일치하는지 검사합니다.
PE32+ 헤더, 섹션 권한, 재배치 블록, 분기와 반환 명령도 확인합니다.
`-O3`에서는 최적화 전후의 그래프도 비교합니다. `--show`는 이미지에
들어 있는 그래프를 출력합니다. 소스에서 Core로의 번역과 펌웨어의
x64 호출 규약은 신뢰합니다. 서명하면 파일이 바뀌므로 서명 전에 검사하세요.

## macOS와 Windows

[직접 설치하기](https://jihoop-lang.github.io/jihoop/#install)에서 운영체제를
선택하세요. 사이트의 `SHA256SUMS`로 파일을 확인하고 압축을 푼 뒤 `bin/`,
`lib/`, `docs/`, `LICENSE`가 있는 디렉터리에서 시작합니다. 설치 위치를
옮길 때도 이 파일들을 함께 두세요. 개발용 압축 파일인
`jihoop-macos-arm64.tar.gz`와 `jihoop-windows-x64.zip`은
[Test jihoop](https://github.com/jihoop-lang/jihoop/actions/workflows/test.yml)에서
받을 수 있습니다. CI는 리눅스에서 Apple Silicon용 도구를 교차 컴파일하고
내장 서명을 확인한 뒤 압축합니다. Windows용 도구는 Windows에서 실행해 검사합니다.
Mac에서도 두 도구를 재현하려면 같은 브랜치 또는 태그를 선택해
[Apple Silicon 검사](https://github.com/jihoop-lang/jihoop/actions/workflows/macos.yml)를
수동으로 실행하세요. 이 검사는 릴리스와 독립적으로 동작합니다.

웹사이트의 Apple Silicon Mac용 파일은 이름이 `aarch64-macos.tar.gz`로 끝납니다.

```sh
./bin/jihoop --version
./bin/jihoop init hello
cd hello
../bin/jihoop run
```

웹사이트의 Windows x64용 파일은 이름이 `x86_64-windows.zip`으로 끝납니다. PowerShell에서 실행하세요.

```powershell
.\bin\jihoop.exe --version
.\bin\jihoop.exe init hello
Set-Location hello
..\bin\jihoop.exe run
```

두 환경 모두 `Hello, jihoop!`을 출력합니다. 다른 프로젝트에서도 `jihoop`과
`jproof`를 바로 실행하려면 압축을 푼 `bin/`을 `PATH`에 추가하세요. 리눅스에서는
소스 디렉터리에서 `./bootstrap/stage1`을 실행한 다음
`out/jihoop build --offline --target macos -O3` 또는 `out/jihoop build --offline --target windows -O3`로
두 도구를 교차 빌드할 수 있습니다. 결과는 `out/native/<target>/bin/`에 생성됩니다. `bin/` 옆에
`lib/`와 `docs/`를 복사하거나 버전이 일치하는 소스 트리로
[리소스 경로](packages.md)를 지정하세요.

`aarch64-macos`와 `x86_64-windows`는 각각 `macos`와 `windows`의 별칭입니다.
[Mach-O 생성기](../../compiler/tinyasm/macho.jhp)는 macOS 11 이상을 대상으로
임시 코드 서명(ad hoc)을 넣습니다. 이 배포본은 Developer ID 서명과 공증을
거치지 않습니다. [PE 생성기](../../compiler/tinyasm/pe.jhp)는 로더용 가져오기
표와 주소 재배치 정보가 있는 콘솔 프로그램을 만듭니다. 두 타깃 모두 빌드할 때
SDK나 외부 링커가 필요하지 않습니다.

Mach-O는 로드 명령 바로 뒤에 코드를 놓습니다. 가져오는 함수와 쓰기 가능한 전역
변수가 모두 없으면 16 KiB 데이터 세그먼트를 생략할 수 있습니다. Windows는
섹션을 파일에서 512바이트, 메모리에서 4 KiB 단위로 정렬합니다. 쓰기 가능한 전역
변수가 없으면 빈 재배치 블록을 읽기 전용 데이터에 넣습니다. 두 형식 모두 끝부분이
0으로 채워진 저장 공간은 로더가 초기화하도록 맡길 수 있습니다.

컴파일러는 `main`의 시그니처에 맞춰 시작 코드를 선택합니다. 매개변수가 없으면
인자 처리를 건너뜁니다. `argc`만 받으면 macOS에서는 시스템이 개수를 바로 넘깁니다.
Windows에서는 명령줄을 파싱하고 문자열 변환과 환경 변수 복사를 건너뜁니다.

진입점으로 `main`을 사용하세요. [런타임](../../lib/libjihoop/desktop.jhp)은
인자와 환경 변수를 UTF-8로 전달하며 환경 변수 목록은 `argv[argc]` 다음에
시작합니다. Windows에서는 Win32 함수를 호출할 때 경로를 UTF-16으로
변환합니다. `run`은 새 임시 디렉터리에 실행 파일을 만들고 자식 프로세스가
끝나면 파일을 지웁니다. 자식의 `argv[0]`은 소스 경로이며 자식의 종료 상태가
`run`의 종료 상태가 됩니다.

두 호스트에서 [C 소스 빌드](c.md), `std.ffi`, `std.atomic`과 `std.directory`를
사용할 수 있습니다. 동적 라이브러리를 열 때는 macOS에서
`ffi.open("/usr/lib/libSystem.B.dylib")`, Windows에서 `ffi.open("ucrtbase.dll")`을
쓰세요. [콜백 테스트](../../tests/cfn.jhp)는 두 라이브러리에서 `qsort`를 호출합니다.
Windows C ABI는 처음 네 인자를 위치에 따라 레지스터에 배정하고 스택에 32바이트를
예약합니다. Apple arm64는 작은 스택 인자를 각 타입의 정렬에 맞춰 배치합니다.

리눅스와 Jihoox에서는 사용자 정의 `_start`, 직접 시스템 호출과 ELF 오브젝트
링크를 지원합니다. `--watch`와 유닉스 소켓 모듈은 리눅스 전용입니다. `build --pcc`는
리눅스와 WASI 이미지를 지원합니다. 별도 증명 인증서는 모든 네이티브 호스트에서
`jproof`로 검사할 수 있습니다.

## 네이티브 코드

리눅스 백엔드는 기본적으로 정적 ELF 실행 파일을 출력합니다.
[ELF 작성기](../../compiler/tinyasm/elf.jhp)는 파일 안에서 세그먼트를 가깝게 배치하고
메모리에서는 코드, 상수, 쓰기 가능한 데이터를 서로 다른 페이지에 놓습니다.
각 로드 세그먼트의 파일 오프셋과 가상 주소를 x86-64에서는 4 KiB로,
AArch64에서는 64 KiB로 나눈 나머지가 같도록 맞춥니다. 덕분에 작은 실행 파일은
디스크에서 한 페이지보다 작을 수 있습니다. AArch64 실행 파일은 4, 16, 64 KiB
페이지에서 동작합니다. 동적 호출을 쓰면 로더가 RELRO로 한 페이지 전체를
보호하면서도 일반 전역 변수에는 계속 쓸 수 있습니다. 직접 빌드하거나 오브젝트를
링크할 때 모두 데이터 끝에서 0으로 채울 공간은 메모리에 예약합니다.
`-g`를 쓰면 섹션 표에서 이 범위를 `.bss`로 표시합니다.

AArch64는 기본 ARMv8-A를 대상으로 첫 여덟 워드를 X0부터 X7까지의
레지스터로 전달합니다. 나머지 워드는 스택에 놓습니다. 결과에는 X0과 X1을 사용하고
더 큰 값에는 호출자가 X8로 전달한 목적지를 사용합니다.
[arm.jhp](../../compiler/arm.jhp)와
[AArch64 인코더](../../compiler/tinyasm/aarch64.jhp)를 참고하세요. 두 리눅스
백엔드 모두 호출 시 스택을 16바이트에 정렬합니다. 이 규약은 내부용입니다.
[AArch64 레지스터 할당기](optimization.md#aarch64-코드-생성)는 호출 사이에
X0부터 X7까지와 X13부터 X16까지를 재사용할 수 있습니다. 호출 후에도 필요한 값은
보존 레지스터나 프레임에 둡니다.

## 리눅스에서 C 호출하기

C 헤더 가져오기, 호스트용 혼합 소스 빌드, 리눅스와 Jihoox용 오브젝트와 정적
라이브러리 링크는 [C 컴파일](c.md)을 참고하세요. 이 절에서는 이미 빌드된
공유 라이브러리를 다룹니다.

glibc 2.34 이상이 있는 x86-64와 AArch64에서 `std.ffi`를 쓸 수 있습니다.
[실수 예제](../../examples/native/scale.jhp)는 C의 `double ldexp(double, int)`를
호출합니다. `jihoop run examples/native/scale.jhp`를 실행하면 5.25에
2의 세제곱을 곱해 `42.0`을 출력합니다.

```text
import std.ffi
import std.io
import std.number

fn main() -> i64 {
    let math = ffi.open("libm.so.6")
    if math == null { return 1 }
    let scale = ffi.symbol(math, "ldexp") as cfn(f64, i32) -> f64
    if scale == null { ffi.close(math); return 2 }
    let result = scale(5.25, 3)
    if !ffi.close(math) { return 3 }
    number.print_f64(result)
    io.println("")
    0
}
```

`ffi.open`은 라이브러리를 즉시 로드합니다. `ffi.symbol`이 돌려준 주소를
변환할 때 C 원형에 정확히 맞는 타입을 직접 적어야 합니다. 그다음부터는 타입
검사기가 각 호출을 검사합니다. 원형이 다르면 데이터가 손상되거나 프로세스가
종료될 수 있습니다. 호출 전에 널인지 확인하세요. `ffi.error()`는 로더의
마지막 오류를 읽고 지우며 널을 반환할 수 있습니다. 다음 로더 호출 전에
문자열을 복사하세요. 라이브러리의 코드나 데이터를 사용하는 동안 핸들을
열어 두세요.

이미 타입을 정한 변수가 있다면 `ffi.bind`가 그 변수에서 시그니처를
가져옵니다. 조회가 실패하면 변수를 널로 만들고 `false`를 반환합니다.
[문자열 길이 예제](../../examples/native/ffi.jhp)는 `6 bytes`를 출력합니다.

```text
import std.ffi
import std.io
import std.number

fn main() -> i64 {
    let lib = ffi.open("libc.so.6")
    if lib == null { return 1 }
    var length: cfn(*u8) -> u64 = null
    if !ffi.bind(lib, "strlen", &length) { ffi.close(lib); return 2 }
    let n = length("Jihoop")
    if !ffi.close(lib) { return 3 }
    number.print_u64(n)
    io.println(" bytes")
    return 0
}
```

| C 원형의 구성 요소 | 리눅스에서의 Jihoop 타입 |
| --- | --- |
| `int8_t`, `int16_t`, `int32_t`, `int64_t` | `i8`, `i16`, `i32`, `i64` |
| `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` | `u8`, `u16`, `u32`, `u64` |
| `int`, `size_t`, `_Bool` | `i32`, `u64`, `bool` |
| `float`, `double`, `void *` | `f32`, `f64`, `*u8` |
| `void (*)(int)` | `cfn(i32)` |
| `double (*)(float, int)` | `cfn(f32, i32) -> f64` |

리눅스 백엔드는 정수와 부동소수점 인자에 각기 다른 레지스터를 쓰고
남는 인자를 스택에 둡니다. 구체적인 Jihoop 함수를 C로 전달하려면
`c_callback(compare)`를 쓰세요. 컴파일러가 해당 시그니처의 호출 규약을
변환하는 코드를 만듭니다. [qsort 정렬 예제](../../tests/cfn.jhp)를
참고하세요. 일반 `fn` 값에는 Jihoop의 내부 호출 규약을 사용합니다.
배열, 구조체, 유니온과 SIMD 벡터는 C에 포인터로 넘기세요. 타입이 지정된
인터페이스는 복합 타입의 값 전달, 가변 인자 시그니처와 C의 자동 인자 승격을
지원하지 않습니다.

`*u8` 주소로 `c_call(address, ...)`을 호출하면 인자를 최대 여덟 개 전달하고
정수 반환 레지스터를 `i64`로 읽습니다. 이렇게 받은 C int는 `ffi.signed32`로
변환하세요. 부동소수점 결과에는 타입을 지정한 `cfn`을 쓰세요.
시스템 ELF 인터프리터가 라이브러리를 로드합니다. Jihoop은 원래의 진입점과
리눅스 종료 방식을 유지하므로 C 스트림 버퍼를 직접 비워야 합니다. Jihoop
스레드는 libc 스레드 초기화를 거치지 않으므로 libc 호출과 콜백은 메인
스레드에서 실행하세요. WASI와 컴파일 타임 평가에서는 C 호출을 거부합니다.

### 메모리 배치 확인

필드는 자연 정렬을 따르고 레코드 끝에도 패딩이 붙습니다.
리눅스에서 `struct Header { tag: u8, count: u32, data: *u8 }`의
`offset_of(Header, count)`는 4, `offset_of(Header, data)`는 8,
`align_of(Header)`는 8, `size_of(Header)`는 16입니다. 고정 배열은
레코드 안에 들어가며 유니온의 각 필드 오프셋은 0입니다. 패킹한 데이터,
비트 필드, 더 큰 정렬이 필요한 벡터 타입은 특히 C 헤더와 대조하세요.
C 컴파일러가 있는 환경에서 `out/jihoop test abi`를 실행하면
[C 라이브러리](../../tests/abi.c)와 [Jihoop 클라이언트](../../tests/abi.jhp)를
양방향으로 검사할 수 있습니다. `abi/peer`는 `CC`와 `TARGET` 설정을 따릅니다.
에뮬레이터를 쓰려면 `--` 뒤에 실행 파일과 인자를 적으세요.
예를 들어 `CC=aarch64-linux-gnu-gcc TARGET=aarch64 out/jihoop test abi/peer -- qemu-aarch64`로
실행합니다.

## 리눅스 프로세스 진입점

ELF 진입 주소는 `_start`를 가리킵니다. 기본적으로 컴파일러가
[libjihoop의 시작 코드](../../lib/libjihoop/crt.jhp)를 소스 형태로 연결합니다.
이 코드는 `main`이 요청한 인자를 전달하고 반환된 `i64` 값으로 종료합니다.
반환값이 없으면 종료 상태는 0입니다. 컴파일러만 설치해도 이 작은 런타임이
포함됩니다. libc나 별도의 링커는 필요 없습니다.

`fn _start()` 또는 `fn _start(stack: *i64)`를 정의하면 그 함수에서 실행을
시작합니다. 이때 `main`을 생략해도 되고 다른 함수처럼 직접 호출해도 됩니다.
`stack`은 컴파일러가 지역 변수 공간을 확보하기 전의 리눅스 초기 스택을
가리킵니다. `stack[0]`에서 `argc`를 읽고 `(stack + 1) as **u8`로 `argv`를
얻습니다. 프로그램 이름과 인자 뒤에는 `argv[argc] == null`인 자리가 있고
그 뒤로 환경 변수 포인터가 이어집니다.

```text
import "@std/io.jhp" { exit, println }

fn _start(stack: *i64) {
    let argv = (stack + 1) as **u8
    if stack[0] > 1 { println(argv[1]) }
    exit(0)
}
```

`_start`는 커널에서만 진입할 수 있으며 복귀 주소와 반환값이 없습니다.
`exit(status)`로 프로세스를 종료하세요. `return`을 실행하거나 함수 끝에
도달하면 트랩이 발생합니다. [네이티브 예제](../../examples/native/start.jhp)는
[인라인 어셈블리](language.md#인라인-어셈블리)도 사용합니다.
`out/jihoop run examples/native/start.jhp -- answer`를 실행하면
`answer = 42`가 출력됩니다. wasm32에서는 `main`을 정의하면 WASI 백엔드가
`_start`를 만들어 내보냅니다.

## 네이티브 프로세스와 경로

리눅스, Jihoox, macOS, Windows에서 [`std.process`](../../lib/std/process.jhp)를 사용할 수 있습니다.
인자와 환경 변수는 각각 널로 끝나는 포인터 배열로 넘깁니다. `command`는 기본적으로
세 표준 스트림을 상속합니다. `run`은 자식이 종료될 때까지 기다립니다. `capture`는
표준 입력을 바이트로 받고 표준 출력과 오류의 크기를 각각 제한합니다. 입력으로
`null, 0`을 넘기면 표준 입력을 상속하고 `"", 0`을 넘기면 바로 EOF를 받습니다.

```text
import std.arena
import std.process
import std.io

fn main(argc: i64, argv: **u8) -> i64 {
    let a = arena.arena()
    defer arena.release(a)
    var args = ["jihoop", "--version", null]
    var cmd = process.command(&args[0], argv + argc + 1)
    cmd.timeout_ms = 5000
    let r = process.capture(a, &cmd, "", 0, 4096)
    if r.error < 0 || r.timed_out { return 1 }
    io.write_all(1, r.stdout.data, r.stdout.len)
    r.code
}
```

실행 파일은 `program`이나 경로를 직접 지정하지 않으면 자식의 `PATH`에서 찾습니다.
인자는 셸을 거치지 않습니다. `cwd`는 자식의 작업 디렉터리만 바꿉니다.
`env.with_value(a, env, name, value)`는 환경 변수 하나를 바꾸고 널 값을 받으면
그 변수를 뺍니다. `started`로 실행 실패와 종료 코드 127을 구분할 수 있습니다.
`timeout_ms`가 양수이면 `run`과 `capture`는 시간이 지났을 때 자식과 그 하위
프로세스를 함께 종료합니다. 유닉스에서 `clear_signal_mask`를 켜면 자식의 시그널
차단을 해제합니다. 리눅스와 macOS에서는 셸의 POSIX 작업 제어를 구현할 때
`os_fork()`, `os_execve(path, args, env)`와 `os_wait(pid, &status)`를 사용할 수 있습니다. 여러 스레드를
사용하는 프로세스를 fork했다면 자식에서는 exec 전까지 비동기 시그널에 안전한
연산만 사용하세요.

비동기로 실행할 때는 0으로 초기화한 `Child`를 `start`에 넘깁니다. `wait`에는
밀리초 단위로 대기 시간을 지정합니다. 0이면 즉시 확인하며 음수이면 계속
기다립니다. 종료했으면 핸들을 정리하고 1을, 실행 중이면 0을, 실패하면 음수를
반환합니다. `terminate` 다음에도 반드시 `wait`를 호출하세요.
[프로세스 테스트](../../tests/process.jhp)에서 사용 예를 볼 수 있습니다.

`std.path`의 `base`, `dir`, `join`, `root_length`는 Windows의 드라이브와 UNC
루트도 처리합니다. 네이티브 호스트에서는 `canonical`, `cwd`, `executable`,
`temp_dir`도 쓸 수 있습니다. 시각에는 `std.time.unix_ns()`를, 경과 시간에는
`monotonic_ns()` 또는 `millis()`의 차이를 사용하세요. `sleep_ms(delay)`는
밀리초 단위로 기다립니다.

## 네이티브 스레드와 터미널

x86-64 또는 AArch64에서 다음 코드를 `worker.jhp`로 저장하고
`jihoop run worker.jhp`를 실행하면 `42`가 나옵니다. 이 절의 네이티브 모듈은
각각 가져와야 하며 WASI에서는 사용할 수 없습니다.

```text
import "@std/thread.jhp" as thread
import "@std/io.jhp" { print_int, println }

fn double(n: *i64) { *n = *n * 2 }

fn main() -> i64 {
    var worker = zeroed(thread.Thread)
    var value = 21
    if thread.spawn(&worker, &value, double) < 0 { return 1 }
    if thread.join(&worker) < 0 { return 2 }
    print_int(value)
    println("")
    0
}
```

[thread.spawn](../../lib/std/thread.jhp)은 네이티브 스레드를 시작합니다. 성공하면 양수인 스레드 ID를, 실패하면 음수 오류
번호를 반환합니다. 작업 함수는 타입이 정해진 포인터 하나를 받습니다.
`join`이 성공할 때까지 인자가 유효해야 합니다. 변경할 데이터와 아레나는
스레드마다 따로 두세요. 플래그를 공유하려면 [테스트](../../tests/threads.jhp)처럼
같은 정렬된 `i64`에 [load_acquire와 store_release](../../lib/std/atomic.jhp)를 쓰세요.

핸들은 한 곳에서 관리하세요. 사용 중인 핸들을 복사하거나 동시에 여러 곳에서
`join`을 호출하면 안 됩니다. `thread.joinable(&worker)`로 아직 `join`을
호출해야 하는지 확인하세요. 작업이 끝나도 참이며 `join`이 성공하면
거짓으로 바뀝니다. `finished`는 종료 여부만 확인합니다.
`join`은 스레드 종료를 기다리고 자원을 해제합니다.
성공하면 0을, 실패하면 음수 오류 번호를 반환합니다. 작업 함수에서 반환하면
그 스레드가 끝납니다. `main`에서 반환하거나 `exit`을 호출하면 프로세스 전체가 종료됩니다.

리눅스에서 `thread.cpu_count()`는 최대 8192비트의 CPU 선호도 마스크를
읽어 호출한 스레드가 사용할 수 있는 CPU 수를 셉니다. Jihoox에서는
커널에 온라인 CPU 수를 요청합니다.
`thread.current_cpu()`는 호출 시점의 CPU 번호를 반환합니다. 스케줄러가 곧바로
스레드를 다른 CPU로 옮길 수 있고 CPU 번호가 연속적이지 않을 수 있습니다.
두 함수는 실패하면 음수 오류 번호를 반환합니다.

[terminal.raw](../../lib/std/terminal.jhp)에 파일 디스크립터와 0으로 초기화한
`RawMode`의 포인터를 넘기세요. 중단한 작업을 재개할 때처럼 현재 설정만 저장하려면
`terminal.save(fd, &mode)`를 사용하세요. 둘 중 하나가 성공했다면 어떤 경로로 종료하든 디스크립터를
닫기 전에 같은 포인터로 `restore`를 호출하세요. 두 함수는 0 또는 음수 오류
번호를 반환합니다. 원시 모드에서는 입력 반향, 줄 단위 입력과 시그널 키 처리가
꺼집니다. `wait_input(fd, ms)`는 입력 준비 시 양수, 시간 초과 시 0, 오류 시
음수를 반환합니다. `size(fd, &dimensions)`로 `Size`의 `rows`와 `cols`를 채울 수 있습니다.
Windows 콘솔에서는 `read_input(fd, buf, size)`로 UTF-8 문자를 읽을 때 버퍼에
4바이트 이상을 확보하세요. 리디렉션된 입력은 바이트 그대로 읽습니다.
`mode.active`는 복원이 필요한지, `mode.fd`는 어느 디스크립터를 복원할지
나타냅니다. 두 필드를 직접 바꾸지 마세요. 저장한 네이티브 설정은 비공개입니다.

`wait_input`이나 `read_input`을 호출한 뒤 `libjihoop.platform.os_retryable_io(status)`로
대기가 중단됐거나 아직 읽을 수 없는 상태인지 확인하세요. 참이면 남은 시간을
계산해 입력을 다시 기다리세요. EOF, 시간 초과, 읽은 바이트 수 또는 영구적인
오류에는 거짓을 반환합니다. macOS에서 당장 읽을 수 없을 때는 `-35`를 반환하며
`-11`은 교착 상태를 뜻합니다.

## 유닉스 소켓과 공유 메모리

리눅스에서는 `import libjihoop.socket`을 쓰세요. `connect_local(name, size)`는
유닉스 스트림 연결을 열고 `pair(&fds)`는 `[2]i32`에 연결된 두 파일
디스크립터를 넣습니다. `send`, `send_all`과 `receive`는 바이트 수 또는
음수인 리눅스 오류 번호를 반환합니다. 바이트와 함께 디스크립터 하나를 보낼
때는 `send_all`의 네 번째 인자로 그 번호를 줍니다. 없으면 `-1`을 줍니다.
송신자는 원래 디스크립터를 계속 소유합니다. `send`가 일부만 보내고 양수를
반환하면 다음 호출에서는 `-1`을 쓰세요. `receive(fd, bytes, size, &received)`는
`received`에 `-1`이나 수신자가 닫아야 하는 새 디스크립터를 씁니다.
여러 개가 오면 디스크립터를 닫고 잘림 오류를 반환합니다. 한 메시지로 여러 개를
받으려면 `i64` 원소 1~32개를 담을 공간을 준비한 뒤
`receive_fds(fd, bytes, size, fds, capacity, &count)`를 호출하세요.
바이트 수를 반환하며 받은 순서대로 `count`개를 채웁니다. 각각 직접 닫으세요.
잘리면 음수 오류를 반환하고 `count`는 0입니다.

로컬 서버는 양수인 대기열 크기로 `listen_local(name, size, backlog)`를 호출하세요.
전용 디렉터리를 사용하고 리스너를 닫은 뒤 소켓 경로를 지우세요. 기존 이름은
덮어쓰지 않습니다. 경로 길이에는 끝의 NUL을 빼고 리눅스 추상 주소 길이에는
맨 앞의 0을 포함합니다. `accept_local(listener, nonblocking)`은 exec 시 닫히는
연결을 반환합니다. 플래그는 새 연결에 적용됩니다. 대기 중인 연결이 없을 때
`-11`을 받으려면 리스너 자체도 논블로킹으로 설정하세요. 연결된 소켓의
`peer_pid(fd)`는 연결 당시 상대 프로세스의 PID 또는 음수 오류를 반환합니다.

`libjihoop.linux.os_duplicate(fd)`는 exec 시 닫히는 3번 이상의 디스크립터를
만듭니다. 두 디스크립터의 파일 위치는 공유됩니다. 위치를 바꾸지 않고 읽으려면
`os_read_at(fd, data, size, offset)`을 쓰세요. 파일이 줄어들면 일부만 읽을 수
있으므로 반환된 바이트 수를 확인하세요.

이벤트에 맞춰 읽고 쓰려면 `libjihoop.linux.os_nonblocking(fd, true)`를
사용하세요. `os_write_pipe(fd, bytes, size)`는 실제로 쓴 바이트 수나
음수 오류를 반환합니다. 읽는 쪽이 닫히면 `-32`를 반환하며 호출한 스레드에서
새로 발생한 SIGPIPE를 처리한 뒤 원래 신호 마스크를 복원합니다. `os_memfd` 등으로
만든 파일과 `libjihoop.linux`의 `os_resize_file`, `os_map_shared`,
`os_unmap`으로 메모리를 공유할 수 있습니다. 소유권과 정리 방법은
[소켓 테스트](../../tests/socket.jhp)에서 확인하세요.

패킷을 다룰 때는 `import std.socket_stream as stream`을 쓰고 0으로 초기화한
`stream.Stream`에 `stream.attach(arena, &s, fd, capacity)`로 연결된 디스크립터를
넘기세요. 성공하면 소유권이 넘어갑니다. 디스크립터도 받으려면 읽기 전에
`s.rights = true`로 설정하세요. 용량은 32바이트에서 16MiB까지입니다.
`stream.need(&s, n, stream.deadline(ms))`은 n바이트 이상 읽을 수 있으면 1,
시간이 지나면 0, 실패하면 −1을 반환합니다. `stream.data(&s)`가 가리키는
앞부분을 다음 작업 전에 읽고 `stream.consume(&s, n)`으로 진행하세요.
`stream.take_fd(&s)`는 다음 디스크립터의 소유권을 넘기며 없으면 −1을
반환합니다. 아레나를 해제하기 전에 `stream.close(&s)`로 연결과 남은
디스크립터를 닫으세요.

## 파일과 디렉터리

`libjihoop.platform.os_file_info(path, follow)`는
[FileInfo](../../lib/libjihoop/file.jhp)를 반환합니다. 먼저 `status`를
확인하세요. 0은 성공이고 음수는 오류입니다. 마지막 심볼릭 링크 자체를
보려면 `false`를 넘깁니다. `kind`를 `OS_REGULAR`, `OS_DIRECTORY`,
`OS_SYMLINK`와 비교할 수 있습니다. WASI에서 inode는 0일 수 있고
`mode`에는 파일 종류만 들어갑니다. `uid`는 -1입니다.

Windows에서 `mode`의 하위 비트는 읽기 전용 속성에 따라 `0o444` 또는 `0o666`이고
`uid`는 -1입니다. `follow`가 거짓이면 마지막 경로 요소의 재분석 지점을 링크로 봅니다.

리눅스, Jihoox, macOS에서 `os_set_permissions(fd, mode)`는 열린 파일의 접근 권한을 지정합니다.
`0`부터 `0o777`까지의 값을 프로세스의 umask와 관계없이 설정합니다. 성공하면
0, 범위를 벗어나면 -22를 반환합니다. Windows와 WASI에서는 -38을 반환합니다.

네이티브 호스트에서 `os_fd_info(fd)`로 열린 파일을 검사합니다. `mtime_ns`는
유닉스 기준 시각부터 수정 시각까지의 나노초 수입니다. `os_rename_new(src, dst)`는
대상이 이미 있으면 실패합니다. 리눅스와 macOS에서 `os_symlink(target, link)`는
아직 없는 이름으로 심볼릭 링크를 만듭니다. `os_rename_exchange(left, right)`는
같은 파일시스템에 이미 있는 두 경로를 원자적으로 맞바꿉니다. 두 함수 모두 성공하면
0, 실패하면 음수 오류를 반환합니다. 네이티브 호스트에서
`std.directory.create_all(a, path, follow_links)`는 없는 상위 디렉터리까지 만들고
완료 시 해당 디렉터리가 있으면 참을 반환합니다. 경로 중간에 심볼릭 링크가 있어도
실패하게 하려면 거짓을 넘기세요. 파일은 `os_remove`로, 빈 디렉터리는 `os_rmdir`로
지웁니다. `os_chdir`는 프로세스 전체의 작업 디렉터리를 바꿉니다.
`os_open_output(path, append)`는 파일을 만들거나 열고, `append`가 거짓이면
내용을 비웁니다. `os_duplicate(fd)`로 스트림을 복제해 두고 `os_dup(saved, 1)`로
표준 출력을 복원한 뒤 `saved`를 따로 닫으세요. `os_pipe(&pair)`는 자식이 자동 상속하지 않는 파이프를 만듭니다. `var pair = zeroed(Pipe)`로 준비하세요. 반환값이 0이면
`pair.open`이 참이고 `pair.read_fd`로 읽고 `pair.write_fd`로 쓸 수 있습니다.
오류가 나면 음수를 반환합니다. 각 끝을 따로 닫거나 두 끝을 모두 가지고 있다면
`os_close_pipe(&pair)`로 함께 닫으세요.

[빈 파이프에서 기다리지 않고 읽으려면](../../tests/nonblocking.jhp)
`libjihoop.platform`의 `os_nonblocking(pair.read_fd, true)`를 호출하세요.
`false`를 넘기면 다시 블로킹 모드로 설정합니다. 두 경우 모두 성공하면 0을,
실패하면 음수를 반환합니다. 리눅스와 macOS에서는 논블로킹 입출력을 지원하는
파일 디스크립터에 쓸 수 있습니다. Windows에서는 모드를 조회하고 바꿀 권한이
있는 파이프 핸들이 필요합니다. 쓰는 쪽이 열려 있고 파이프가 비어 있으면
`os_read`가 재시도 가능한 오류를 반환합니다. 리눅스와 Windows에서는 `-11`,
macOS에서는 `-35`입니다. 쓰는 쪽이 모두 닫히고 남은 데이터가 없으면 0을 반환합니다.

리눅스와 Jihoox에서 `os_wait_fd(fd, POLLIN, ms)`는 입력이나 EOF를 기다립니다. 쓰기에는
`POLLOUT`을 사용하세요. 준비되면 1, 시간 초과면 0, 잘못된 파일 번호나
호출 실패에는 음수 오류를 반환합니다. 대기 시간이 음수면 계속 기다립니다.
여러 파일을 기다리려면 `poll_fd(fd, events)`로 `PollFd` 항목을 연속해서
배치하고 `os_poll_fds(first, count, ms)`에 첫 주소와 개수를 전달합니다.
파일 번호가 0에서 2³¹−1 사이를 벗어나면 그 항목은 건너뜁니다.
결과는 준비된 항목 수 또는 음수 오류입니다. 성공하면 `poll_events(entry)`로
각 항목의 결과를 읽습니다. `POLLERR`, `POLLHUP`, `POLLNVAL`도 올 수 있습니다.

네이티브 호스트의 [std.directory](../../lib/std/directory.jhp)는 파일 이름을 하나씩
읽습니다. `open_dir(a, path)`로 열고 `next_file(dir)`이 `null`을 반환할
때까지 반복하세요. 파일 이름은 다음 호출 전까지 유효하므로 저장하려면
복사하세요. `.`과 `..`만 건너뛰며 다른 숨김 파일은 파일 시스템 순서대로
반환합니다. 중간에 멈춰도 `close_dir(dir)`을 호출하세요. 성공하면 0,
오류가 있으면 열기, 읽기, 닫기 중 처음 발생한 음수 오류를 반환합니다.
[디렉터리 테스트](../../tests/directory.jhp)에서 사용 예를 볼 수 있습니다.

`std.directory.open_child(parent_fd, name)`는 열린 디렉터리를 기준으로
심볼릭 링크를 따라가지 않고 경로 요소 하나를 엽니다. 디렉터리 디스크립터는
`os_open_private`로 얻습니다. `os_fd_info`로 파일 종류를 확인하고 사용한
디스크립터마다 `os_close`를 호출하세요. 빈 이름, `.`, `..`, 경로 구분자를
포함한 이름은 허용하지 않습니다.

## WebAssembly

[모듈 작성기](../../compiler/wasm/module.jhp)는 `memory`와 `_start`를 내보냅니다.
필요한 WASI 함수만 가져옵니다. [함수 생성기](../../compiler/wasm/function.jhp)는
순방향 분기에 구조화된 블록을, 되돌아가는 간선에 루프를 씁니다. 슬롯에는 i64
워드를 저장합니다. 작은 직접 호출은 최대 여덟 워드를 매개변수로 받고 한 워드를
바로 반환할 수 있습니다. 더 큰 결과는 마지막 i32 매개변수로 저장할 주소를 받습니다.
진입점과 콜백 등 일반 호출 규약을 쓰는 경우에는 선형 메모리의 인자와 결과 저장
공간을 가리키는 i32 포인터 두 개를 씁니다.
부동소수점 산술에는 Wasm의 `f32`와 `f64` 명령을 씁니다.
실수를 정수로 변환할 때는 트랩 없는 변환 기능, 명시적 벡터 산술에는 Wasm SIMD
기능이 필요합니다. 함수 주소는 함수 테이블의 인덱스이며 0은 널입니다.
포인터 필드는 4바이트를 차지하며 포인터로 캐스팅하면 32비트에서
잘리고 i64로 바꾸면 주소를 0으로 확장합니다.

메모리 배치에는 시작 공간, 리터럴 데이터와 8 MiB 스택이 예약됩니다. 정적 저장
공간에서 0이 길게 이어지는 구간은 데이터 세그먼트 사이에 비워 둘 수 있습니다.
함수는 프레임을 할당하기 전에 경계를 검사합니다. 두 최적화 수준 모두 중간값을
[재사용 가능한 지역 변수](optimization.md#webassembly-코드-생성)에 둘 수 있습니다.
`-O3`에서는 스칼라 리프 함수가 프레임 자체를 생략할 수도 있습니다.
스택 뒤에는 인자와 아레나 페이지가 있습니다. 해제한
페이지는 프로세스 안에서 다시 쓸 수 있습니다. 리터럴 저장소는 읽기 전용으로
다루세요. Wasm 선형 메모리에서는 세그먼트마다 이 규칙을 강제할 수 없습니다.

[Node 실행기](../../scripts/wasi.cjs)는 표준 `node:wasi` 모듈을 씁니다. Preview
1을 지원하는 최신 Node.js를 사용하세요. 실행기는 모듈 경로 앞에 선택적으로
`--dir DIRECTORY`를 받습니다. 이 옵션으로 신뢰하는 프로그램에 파일 디스크립터 3을
통해 작업 디렉터리를 줍니다. 그 안에서 상대 경로로 입력과 출력을 지정하세요. 이
실행기는 신뢰하는 코드에 사용합니다.

```sh
out/jihoop build --offline --target wasm32 compiler/main.jhp -o out/jihoop.wasm
node scripts/wasi.cjs --dir . out/jihoop.wasm build compiler/main.jhp -o out/again.wasm
cmp out/jihoop.wasm out/again.wasm
node scripts/wasi.cjs --dir . out/jihoop.wasm build --target aarch64 examples/hello.jhp -o out/from-wasm
chmod +x out/from-wasm
```

WASI 호스트는 실행 권한 없이 파일을 만들 수도 있습니다. WASI 안에서 만든 리눅스
실행 파일에는 필요에 따라 `chmod`를 실행합니다.

## 소스 선택과 검증

`import "platform.jhp" as os`를 만나면 로더는 같은 디렉터리의
`platform.ARCH.jhp`를 먼저 찾고 그 파일이 없으면 `platform.jhp`를 사용합니다.
`include`에도 같은 규칙을 적용합니다. 명령줄에 지정한 루트
경로에는 이 규칙을 적용하지 않습니다. [x86-64 기본 구현](../../lib/libjihoop/platform.jhp),
[AArch64 리눅스](../../lib/libjihoop/platform.aarch64.jhp),
[Jihoox](../../lib/libjihoop/platform.jihoox.jhp),
[macOS](../../lib/libjihoop/platform.macos.jhp),
[Windows](../../lib/libjihoop/platform.windows.jhp),
[UEFI](../../lib/libjihoop/platform.uefi.jhp)와
[WASI 구현](../../lib/libjihoop/platform.wasm32.jhp)을 참고하세요. 호스트용 애플리케이션에는
이식 가능한 [io](../../lib/std/io.jhp)와 [arena](../../lib/std/arena.jhp) 도우미를 쓰세요.

검사 모드에서 `import "stats.jihoop" as stats`도 같은 규칙을 따릅니다.
`--target jihoox`를 지정하면 `stats.jihoox.jihoop`을 먼저 찾고, 없으면
`stats.jihoop`을 사용합니다.

아키텍처를 명시한 별칭을 쓰더라도 접미사는 `.jihoox.jhp`, `.macos.jhp`,
`.windows.jhp`, `.uefi.jhp`입니다. 예를 들어 Jihoox에서 `platform.jihoox.jhp`가
없으면 바로 `platform.jhp`를 사용합니다. [Jihoox](../../tests/cases/jihoox.jhp),
[데스크톱](../../tests/cases/desktop.jhp), [UEFI 테스트](../../tests/cases/uefi.jhp)에서
파일 선택과 플랫폼별 기능의 오류 진단을 검사합니다.

Node와 다른 리눅스 아키텍처용 QEMU를 준비하고 `out/jihoop test cross`를
실행하세요. 실행 파일 경로는 `NODE`, `QEMU_AARCH64`, `QEMU_X86_64`로 지정할 수
있습니다. `PATH`에 QEMU가 없으면 테스트 드라이버가 `out/`도 확인합니다.
[테스트 모음](../../tests/cases/cross.jhp)은 두 리눅스 타깃과 WASI에서 같은 프로그램을 실행하고
아키텍처별 메모리 배치를 확인하며 각 호스트에서 모든 컴파일러를 다시 빌드합니다.
각 타깃의 결과 바이트를 따로 비교하고 컴파일러 진단도 검사합니다.
