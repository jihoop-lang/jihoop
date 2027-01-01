# Windows x64

[English](windows.md) · [전체 타깃](targets.ko.md) · [네이티브 도구](tool.ko.md)

Jihoop은 PE32+ 콘솔 실행 파일과 Microsoft x64 COFF 오브젝트 파일을
생성합니다. 컴파일러 자체도 Windows에서 직접 실행되는 도구입니다.
Win32를 직접 호출하므로 Jihoop 프로그램을 컴파일하고 실행하는 데
C 컴파일러나 SDK가 필요하지 않습니다.

## 빌드와 실행

Jihoop 0.32를 `out\jihoop.exe`에 두고 저장소 루트에서 PowerShell로 실행합니다.
컴파일러가 [모듈 예제](../examples/modules/main.jhl)의 `import`를 따라가며
필요한 파일을 찾습니다.

```powershell
.\out\jihoop.exe check examples/modules/main.jhl
.\out\jihoop.exe prove examples/closure.jhl
.\out\jihoop.exe run examples/closure.jhl
.\out\jihoop.exe build -o out/closure.exe examples/closure.jhl
.\out\closure.exe
.\out\jihoop.exe build selfhost -o out/jihoop-next.exe
```

[클로저 예제](../examples/closure.jhl)는 `42`를 출력합니다. 마지막 명령은
[컴파일러 소스](../compiler/)로 Jihoop 자체를 빌드합니다.
출력 파일은 매번 새 이름을 지정합니다.
일부 셸은 리디렉션한 출력을 텍스트로 해석해 다시 인코딩하므로
바이너리를 저장할 때는 `-o`를 권장합니다. `run`으로 실행하는 프로그램에
인자를 전달하려면 인자 앞에 `--`를 넣습니다.

## 교차 빌드와 파일 검사

[지원하는 다른 호스트](targets.ko.md)의 POSIX 셸에서 Windows용으로
빌드할 때는 `x86_64-windows`를 지정합니다. `windows`와
`x86_64-pc-windows-msvc`도 같은 타깃을 가리킵니다.

```sh
out/jihoop build --target x86_64-windows -o out/hello-win.exe examples/closure.jhl
out/jihoop build selfhost --target x86_64-windows -o out/jihoop.exe
out/jihoop object --target x86_64-windows -o out/abi-win.obj tests/formats/windows_abi.jhl
out/jihoop build -o out/check-windows -- compiler/common.jhl tests/formats/windows.jhl
out/check-windows < out/hello-win.exe
out/check-windows < out/jihoop.exe
out/check-windows < out/abi-win.obj
```

[호스트용 검사기](../tests/formats/windows.jhl)는 `--` 뒤에 소스 파일 목록을
직접 지정해 빌드합니다. 실행 파일에서는 PE 헤더와 외부 심볼, 섹션 접근 권한을
검사하고 COFF 파일에서는 섹션과 심볼 테이블을 검사합니다. 성공하면 아무것도
출력하지 않습니다. Windows에서 같은 소스 트리에 `out/jihoop.exe`를 복사하면
앞의 명령으로 실행을 확인할 수 있습니다.

## 프로세스 경계

- 머신 식별자는 `0x8664`입니다.
  프로그램은 실행 파일 이름을 제외한 인자 목록을 받습니다.
  Windows는 종료 상태의 하위 32비트를 사용합니다.
- 인자와 경로는 Jihoop에서 UTF-8로, Win32 경계에서 UTF-16으로
  표현합니다. 중간에 NUL이 있거나 인코딩이 잘못된 이름은 거부합니다.
  Windows의 파일 이름 규칙과 경로 길이 제한도 적용됩니다.
- 파일과 리디렉션한 표준 입출력은 바이트를 그대로 주고받습니다. 일반
  콘솔 입력과 UTF-8 출력에는 유니코드 콘솔 API를 사용합니다.
  콘솔 입력을 마치려면 빈 줄에서 Ctrl+Z를 누르고 Enter를 누릅니다.
  바이트 스트림이나 [네이티브 도구](tool.ko.md)의 지정 길이 읽기처럼 바이트
  단위로 통신할 때는 리디렉션을 사용합니다.
- `run`과 도구의 요청 4는 임시 실행 파일을 새로 만들고
  `CreateProcessW`를 직접 호출합니다. 자식은 표준 핸들을 상속합니다.
  호스트는 자식이 종료될 때까지 기다렸다가 종료 상태를 전달하고
  임시 파일 삭제를 시도합니다. 도중에 중단하면 `jhl-*.exe`가 남을 수
  있습니다. 임시 디렉터리에서 실행이 차단되면 실행 가능한 디렉터리에
  `build -o`로 저장한 뒤 직접 실행합니다.
- 요청 4의 첫 인자는 프로그램 이름입니다. 이름에는 큰따옴표를 넣을 수
  없습니다. 나머지 인자에는 큰따옴표, 공백, 끝 부분의 역슬래시를 넣을
  수 있습니다. 따옴표 처리까지 끝난 명령줄은 종료 문자를 포함해
  UTF-16 코드 단위 32,767개 이내여야 합니다.

## C에서 COFF 오브젝트 파일 호출하기

[함수 선택과 헤더 생성](abi.ko.md)을 참고하세요. 아래는 기본 진입점 `main`의 예입니다.

`object`는 `jihoop_main` 함수 하나를 외부에 공개합니다. 읽기와 실행이
가능한 단일 섹션에 위치 독립 코드와 내부 함수 오프셋 표를 넣습니다.
미정의 심볼과 런타임 초기화가 없습니다. 프로세스 어댑터나 힙이
필요한 코드는 컴파일러가 거부합니다.

| Jihoop 진입점 | Microsoft x64 C 인터페이스 |
|---|---|
| `U64` 또는 `Bool` 인자 0개에서 6개 | 인자마다 `uint64_t` 하나 |
| 첫 인자 `Bytes`와 뒤따르는 `U64` 또는 `Bool` 최대 4개 | `const unsigned char *`, 길이 `uint64_t`, 나머지 워드 순서 |
| `U64` 또는 `Bool` 결과 | RAX의 `uint64_t` |
| 두 필드가 각각 `U64` 또는 `Bool`인 레코드 | 원래 필드 순서대로 `uint64_t` 두 개를 담는 C 구조체. 논릿값도 한 워드 전체를 차지하며 값은 0 또는 1 |

호출이 끝날 때까지 입력 범위를 읽을 수 있도록 유지하고 내용을
변경하지 않습니다. 길이가 0이면 널 포인터를 전달할 수 있습니다.
16바이트 구조체를 반환할 때 C 컴파일러가 RCX에 결과를 저장할 포인터를
전달합니다. 이때 처음 세 기계어 인자는 RDX, R8, R9로 이동하며 나머지는
스택의 32바이트 홈 영역 뒤에 놓입니다. 래퍼는 두 필드를 저장하고 RAX에
결과 포인터를 반환합니다. 일반 C 선언을 사용하고 C++에서는
`extern "C"`를 붙입니다.

[C 호출 프로그램](../tests/formats/windows_abi.c)이 [Jihoop 함수](../tests/formats/windows_abi.jhl)의
포인터와 길이, 스택 인자, 구조체 반환을 검사합니다. x64용 Visual Studio
개발자 명령 프롬프트에서 실행하세요.

```bat
out\jihoop.exe object -o out\sample.obj tests\formats\windows_abi.jhl
cl /nologo /O2 /std:c11 /Foout\caller.obj /Feout\caller.exe tests\formats\windows_abi.c out\sample.obj
out\caller.exe
echo %ERRORLEVEL%
```

성공하면 호출 프로그램의 종료 상태는 0입니다. 이 경계는 일반적인
함수 호출과 반환을 지원합니다. 생성 코드에는 Windows 예외용 스택
해제 메타데이터가 없으므로 Jihoop 호출 경계 밖에서 예외를 처리합니다.
이 대상은 x64 사용자 모드 프로그램과 독립형 오브젝트 파일을 생성합니다.
Windows 드라이버, DLL 내보내기, 32비트 Windows 및 Arm용 Windows의
ABI는 지원 범위에 포함되지 않습니다.
